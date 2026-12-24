#!/usr/bin/env python3
"""Tests for blind_guard.py. Plain assertions: python3 test_blind_guard.py."""
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blind_guard  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


SCOPE = {
    "read": ["docs/SPEC.md", "src/bookings/booking.dto.ts", "tests/**"],
    "write": ["tests/**"],
    "run": ["npx vitest run", "npm test"],
}

root = Path(tempfile.mkdtemp()).resolve()
for p in ("docs/SPEC.md", "src/bookings/booking.dto.ts", "src/bookings/booking.service.ts", "tests/booking.test.ts"):
    (root / p).parent.mkdir(parents=True, exist_ok=True)
    (root / p).write_text("x\n")


def call(tool, scope=SCOPE, **inp):
    if scope is None:
        (root / blind_guard.SCOPE_FILE).unlink(missing_ok=True)
    else:
        (root / blind_guard.SCOPE_FILE).write_text(json.dumps(scope))
    err = io.StringIO()
    old = sys.stderr
    sys.stderr = err
    try:
        code = blind_guard.main(io.StringIO(json.dumps({"tool_name": tool, "tool_input": inp, "cwd": str(root),
                                                        "agent_type": "test-author"})))
    finally:
        sys.stderr = old
    return code, err.getvalue()


check("read: the criteria are readable", call("Read", file_path=str(root / "docs/SPEC.md"))[0] == 0)
check("read: the interface file in scope is readable", call("Read", file_path="src/bookings/booking.dto.ts")[0] == 0)
code, err = call("Read", file_path=str(root / "src/bookings/booking.service.ts"))
check("read: the implementation is refused, with the reason", code == 2 and "outside the read scope" in err)
check("read: a path outside the project is refused", call("Read", file_path="/etc/passwd")[0] == 2)
check("read: climbing out with .. is refused", call("Read", file_path="tests/../src/bookings/booking.service.ts")[0] == 2)

check("grep: inside a read folder", call("Grep", pattern="it\\(", path="tests")[0] == 0)
check("grep: with no path is refused", call("Grep", pattern="cancel")[0] == 2)
check("grep: on the implementation folder is refused", call("Grep", pattern="cancel", path="src")[0] == 2)
check("glob: names only, allowed", call("Glob", pattern="src/**/*.ts")[0] == 0)

check("write: a new test is allowed", call("Write", file_path="tests/cancel.test.ts", content="")[0] == 0)
check("write: the implementation is refused", call("Edit", file_path="src/bookings/booking.service.ts")[0] == 2)

check("write: a test importing the module it tests is allowed",
      call("Write", file_path="tests/cancel.test.ts",
           content="import { cancel } from '../src/bookings/booking.service';\nit('AC1', () => {});")[0] == 0)
code, err = call("Write", file_path="tests/leak.test.ts",
                 content="import fs from 'fs';\nconsole.log(fs.readFileSync('src/bookings/booking.service.ts', 'utf8'));")
check("write: a test that reads the implementation file by its path is refused",
      code == 2 and "src/bookings/booking.service.ts" in err)
check("write: an edit that adds such a read is refused",
      call("Edit", file_path="tests/booking.test.ts", old_string="x",
           new_string="open(\"src/bookings/booking.service.ts\").read()")[0] == 2)
check("write: naming a file inside the read scope is fine",
      call("Write", file_path="tests/spec.test.ts", content="readFileSync('docs/SPEC.md')")[0] == 0)
check("run: the test command", call("Bash", command="npx vitest run")[0] == 0)
check("run: the test command with a test file argument", call("Bash", command="npx vitest run tests/cancel.test.ts")[0] == 0)
check("run: cat on the implementation is refused", call("Bash", command="cat src/bookings/booking.service.ts")[0] == 2)
check("run: chaining after the test command is refused",
      call("Bash", command="npm test && cat src/bookings/booking.service.ts")[0] == 2)
check("run: a pipe is refused", call("Bash", command="npm test | grep cancel")[0] == 2)
check("run: a substitution is refused", call("Bash", command="npx vitest run $(cat src/x)")[0] == 2)
check("run: a redirection is refused", call("Bash", command="npm test > out.txt")[0] == 2)
check("run: an absolute path argument is refused", call("Bash", command="npx vitest run /etc/passwd")[0] == 2)
check("run: a command that only starts like an allowed one is refused", call("Bash", command="npm testing")[0] == 2)

(root / blind_guard.SCOPE_FILE).write_text(json.dumps(SCOPE))
other = blind_guard.main(io.StringIO(json.dumps({"tool_name": "Read", "agent_type": "qa-engineer",
                                                 "tool_input": {"file_path": "src/bookings/booking.service.ts"},
                                                 "cwd": str(root)})))
mine = blind_guard.main(io.StringIO(json.dumps({"tool_name": "Read", "agent_type": "test-author",
                                                "tool_input": {"file_path": "src/bookings/booking.service.ts"},
                                                "cwd": str(root)})))
check("agent_type: another agent is never restricted, test-author is", other == 0 and mine == 2)

main_session = blind_guard.main(io.StringIO(json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status | tail"},
                                                        "cwd": str(root)})))
check("main session: no agent_type, never restricted (seen in a live run)", main_session == 0)
check("test-author may read its own scope file", call("Read", file_path=blind_guard.SCOPE_FILE)[0] == 0)

code, err = call("Read", scope=None, file_path="docs/SPEC.md")
check("no scope: every read refused, the reason says who must write it", code == 2 and "dispatcher" in err)
check("no scope: every command refused", call("Bash", scope=None, command="npm test")[0] == 2)
check("no scope: glob still allowed, names only", call("Glob", scope=None, pattern="**")[0] == 0)

(root / blind_guard.SCOPE_FILE).write_text("not json")
code = blind_guard.main(io.StringIO(json.dumps({"tool_name": "Read", "tool_input": {"file_path": "docs/SPEC.md"},
                                               "cwd": str(root), "agent_type": "test-author"})))
check("a broken scope file refuses rather than opens", code == 2)
check("unreadable hook input refuses", blind_guard.main(io.StringIO("{")) == 2)

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
