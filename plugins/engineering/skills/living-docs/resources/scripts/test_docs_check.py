#!/usr/bin/env python3
"""Tests for docs_check.py. Plain assertions: python3 test_docs_check.py.

Each scenario writes a small project, its code and its living docs, changes
one thing, and checks what the script reports. They ship with the skill so an
installed copy can prove itself.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_check  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


SERVICE = """import { Injectable } from '@nestjs/common';

export enum BookingStatus { Active, Cancelled }

@Injectable()
export class BookingService {
  constructor(private readonly repo: BookingRepository) {}
  async book(slotId: string): Promise<Booking> { return this.repo.insert(slotId); }
  async cancel(id: string): Promise<void> { await this.repo.markCancelled(id); }
}

export interface BookingRepository {
  insert(slotId: string): Promise<Booking>;
  markCancelled(id: string): Promise<void>;
}

export class Booking {
  id: string;
  status: BookingStatus;
}
"""

PAYMENTS = """class Refund:
    amount_minor: int

    def issue(self, booking_id):
        return booking_id
"""

CLASSES = """# bookings

```mermaid
classDiagram
%% source: src/modules/bookings
class BookingService {
  +book(slotId) Booking
  +cancel(id) void
}
class BookingRepository {
  <<interface>>
  +insert(slotId) Booking
  +markCancelled(id) void
}
class Booking {
  +id string
  +status BookingStatus
}
BookingService --> BookingRepository
BookingService ..> Booking
Booking --> BookingStatus
```
"""

FLOW = """# cancel a booking

```mermaid
sequenceDiagram
%% source: src/modules/bookings/service.ts
%% external: Client
participant Client
participant BookingService
participant BookingRepository
Client->>BookingService: cancel(id)
BookingService->>BookingRepository: markCancelled(id)
```
"""

PACKAGES = """# Packages

| Package | Responsibility |
|---|---|
| `bookings` | booking and cancellation |
| `payments` | refunds |
"""

KNOWN = """# Known issues

| Id | Kind | Where | What | Reproduce | Impact | Decision | Found by |
|---|---|---|---|---|---|---|---|
| KI-001 | defect | `src/modules/bookings/service.ts:9` | cancel does not refund | cancel a paid booking | money kept | fix next | review |
"""


def project(change=None, git_history=False):
    root = tempfile.mkdtemp()
    files = {
        "src/modules/bookings/service.ts": SERVICE,
        "src/modules/payments/refund.py": PAYMENTS,
        "docs/architecture/packages.md": PACKAGES,
        "docs/architecture/bookings/classes.md": CLASSES,
        "docs/architecture/payments/classes.md": "```mermaid\nclassDiagram\n%% source: src/modules/payments\nclass Refund {\n  +amount_minor int\n  +issue(booking_id)\n}\n```\n",
        "docs/architecture/flows/cancel.md": FLOW,
        "docs/KNOWN_ISSUES.md": KNOWN,
    }
    for path, text in files.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write(text)
    if git_history:
        for args in (["init", "-q"], ["config", "user.email", "t@x"], ["config", "user.name", "t"],
                     ["add", "-A"], ["commit", "-q", "-m", "docs and code"]):
            subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)
    if change:
        change(root)
    return root


def edit(path, old, new):
    def change(root):
        full = os.path.join(root, path)
        text = open(full).read()
        assert old in text, (path, old)
        with open(full, "w") as fh:
            fh.write(text.replace(old, new))
    return change


def run(root, *extra):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = docs_check.main([root, "--json", "--package-root", "src/modules", *extra])
    data = json.loads(out.getvalue()) if out.getvalue().strip() else {"errors": None, "warnings": None}
    return code, data["errors"], data["warnings"]


code, e, w = run(project())
check("matching docs and code: no error, exit 0", e == [] and code == 0)
check("matching docs and code: no warning either", w == [])

code, e, _ = run(project(edit("src/modules/bookings/service.ts", "class BookingService", "class ReservationService")))
check("class renamed in the code: the diagram is caught", code == 1 and any("'BookingService'" in x for x in e))

code, e, _ = run(project(edit("src/modules/bookings/service.ts", "async cancel(id", "async cancelBooking(id")))
check("method renamed in the code: the member is caught",
      code == 1 and any("member 'cancel'" in x for x in e))

code, e, _ = run(project(edit("src/modules/payments/refund.py", "def issue(", "def emit(")))
check("Python method renamed: caught too", code == 1 and any("member 'issue'" in x for x in e))

code, e, _ = run(project(edit("src/modules/bookings/service.ts", "status: BookingStatus;", "state: BookingStatus;")))
check("property renamed: caught", any("member 'status BookingStatus'" in x for x in e))

code, e, _ = run(project(edit("src/modules/bookings/service.ts", "export enum BookingStatus", "export enum Status")))
check("relation end renamed: caught", any("'BookingStatus'" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/bookings/classes.md", "%% source: src/modules/bookings\n", "")))
check("diagram without a source line: error", any("without '%% source" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/bookings/classes.md", "src/modules/bookings\n", "src/modules/booking\n")))
check("source path that does not exist: error", any("does not exist" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/flows/cancel.md", "%% external: Client\n", "")))
check("participant the code does not define: error unless declared external",
      any("'Client'" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/flows/cancel.md", "participant BookingRepository", "participant BookingStore")))
check("sequence participant renamed: caught", any("'BookingStore'" in x for x in e))


def new_package(root):
    os.makedirs(os.path.join(root, "src/modules/invoices"))
    with open(os.path.join(root, "src/modules/invoices/invoice.ts"), "w") as fh:
        fh.write("export class Invoice {}\n")


code, e, w = run(project(new_package))
check("package missing from packages.md: error, and no class diagram: warning",
      any("'src/modules/invoices' not listed" in x for x in e)
      and any("invoices/classes.md: no class diagram yet" in x for x in w))

code, e, _ = run(project(edit("docs/KNOWN_ISSUES.md", "| money kept |", "|  |")))
check("known issue with an empty cell: error", any("7 of 8 columns" in x for x in e))

code, e, _ = run(project(edit("docs/KNOWN_ISSUES.md", "| KI-001 |", "| 1 |")))
check("known issue id that is not KI-NNN: error", any("is not KI-NNN" in x for x in e))


def duplicate_issue(root):
    with open(os.path.join(root, "docs/KNOWN_ISSUES.md"), "a") as fh:
        fh.write("| KI-001 | gap | payments | no test for zero | n/a | low | accepted | mutation |\n")


code, e, _ = run(project(duplicate_issue))
check("known issue id used twice: error", any("used twice" in x for x in e))

code, e, w = run(project(edit("docs/KNOWN_ISSUES.md", "service.ts:9", "service.ts:400")))
check("known issue pointing past the end of its file: warning, not error",
      code == 0 and any("has no line 400" in x for x in w))

code, e, w = run(project(edit("docs/KNOWN_ISSUES.md", "bookings/service.ts:9", "bookings/old.ts:9")))
check("known issue pointing at a file that is gone: warning", any("old.ts no longer exists" in x for x in w))


code, e, w = run(project(edit("docs/KNOWN_ISSUES.md", "`src/modules/bookings/service.ts:9`", "service.ts:9")))
check("known issue citing a bare file name: resolved to the one file that has it", w == [] and code == 0)


def two_services(root):
    os.makedirs(os.path.join(root, "src/modules/payments"), exist_ok=True)
    with open(os.path.join(root, "src/modules/payments/service.ts"), "w") as fh:
        fh.write("export class PaymentService {}\n")
    edit("docs/KNOWN_ISSUES.md", "`src/modules/bookings/service.ts:9`", "service.ts:9")(root)


code, e, w = run(project(two_services))
check("a bare name two files share: ambiguity warned, never guessed", any("matches 2 files" in x for x in w))


def source_moves_on(root):
    import time
    time.sleep(1.1)
    path = os.path.join(root, "src/modules/bookings/service.ts")
    with open(path, "a") as fh:
        fh.write("// touched\n")
    subprocess.run(["git", "-C", root, "commit", "-q", "-am", "code moves on"], check=True, capture_output=True)


code, e, w = run(project(source_moves_on, git_history=True))
check("source committed after its diagram: a staleness warning",
      code == 0 and any("bookings/classes.md: its source changed" in x for x in w))

code, e, w = run(project(git_history=True))
check("same commit for code and diagram: no staleness warning", w == [])

# Regressions from the devils-advocate review of 2026-12-11: each passed the
# first version.
def collide(root):
    with open(os.path.join(root, "src/modules/bookings/http.ts"), "w") as fh:
        fh.write("export const reply = () => ({ status: 200, cancel: true });\n")
    edit("src/modules/bookings/service.ts", "status: BookingStatus;", "state: BookingStatus;")(root)
    edit("src/modules/bookings/service.ts", "async cancel(id", "async cancelBooking(id")(root)


code, e, _ = run(project(collide))
check("challenge: a renamed property is caught though a sibling file has a status key",
      any("member 'status BookingStatus' not found in Booking" in x for x in e))
check("challenge: a renamed method is caught though a return value has a cancel key",
      any("member 'cancel' not found in BookingService" in x for x in e))


def py_twin(root):
    with open(os.path.join(root, "src/modules/payments/refund.py"), "a") as fh:
        fh.write("\n\nclass Audit:\n    def issue(self):\n        return 1\n")
    edit("src/modules/payments/refund.py", "    def issue(self, booking_id):", "    def emit(self, booking_id):")(root)


code, e, _ = run(project(py_twin))
check("challenge: a Python method renamed in its class, kept in another, is caught",
      any("member 'issue' not found in Refund" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/flows/cancel.md", "BookingService->>BookingRepository: markCancelled(id)",
                              "BookingService->>BookingRepository: markCancelled(id)\nBookingService->>RefundService: refund(id)")))
check("challenge: a participant only implied by a message is checked", any("'RefundService'" in x for x in e))

code, e, _ = run(project(edit("docs/architecture/flows/cancel.md", "participant Client", "actor Clerk\nparticipant Client")))
check("challenge: an actor is checked like a participant", any("'Clerk'" in x for x in e))


def prose_billing(root):
    os.makedirs(os.path.join(root, "src/modules/billing"))
    with open(os.path.join(root, "src/modules/billing/invoice.ts"), "w") as fh:
        fh.write("export class Invoice {}\n")
    with open(os.path.join(root, "docs/architecture/packages.md"), "a") as fh:
        fh.write("\nBilling is planned; see billing notes.\n")


code, e, _ = run(project(prose_billing))
check("challenge: a package named only in prose is still unlisted", any("'src/modules/billing' not listed" in x for x in e))

reordered = project()
with open(os.path.join(reordered, "docs/KNOWN_ISSUES.md"), "w") as fh:
    fh.write("# Known issues\n\n| Kind | Id | What |\n|---|---|---|\n| defect | KI-001 | cancel keeps the money |\n\n"
             "## Severity legend\n\n| Level | Meaning |\n|---|---|\n| high | money or data at risk |\n")
code, e, _ = run(reordered)
check("challenge: the Id column found by its header, a legend table ignored", e == [] and code == 0)

code, e, w = run(project(edit("docs/architecture/flows/cancel.md", "%% external: Client", "%% external: Client, BookingService")))
check("challenge: a name listed external that the code defines is warned",
      any("'BookingService' is listed as external" in x for x in w))

with tempfile.TemporaryDirectory() as empty:
    code, e, _ = run(empty)
    check("no docs directory: exit 2, nothing claimed", code == 2 and e is None)

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
