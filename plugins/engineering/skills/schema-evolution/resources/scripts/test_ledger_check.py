#!/usr/bin/env python3
"""Tests for ledger_check.py. Plain assertions: python3 test_ledger_check.py.

Each scenario builds a throwaway repository with a schema, a ledger and some
code, branches, makes one change, and checks what the script reports.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger_check  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


LEDGER = """# Schema ledger

Current phase: {phase}

## 2026-12-01 bookings: initial schema
Phase: pre-production
Migration: prisma/migrations/0001_init
Data: none yet
"""

INIT = "CREATE TABLE bookings (id text PRIMARY KEY, is_cancelled boolean, status text);\n"
CODE = "export const isOpen = (b: Booking) => b.status === 'active';\n"


def sh(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def write(root, path, text, append=False):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "a" if append else "w") as fh:
        fh.write(text)


def scenario(change, phase="pre-production", ledger=True):
    with tempfile.TemporaryDirectory() as root:
        sh(root, "init", "-q", "-b", "main")
        sh(root, "config", "user.email", "t@example.org")
        sh(root, "config", "user.name", "Test")
        write(root, "prisma/migrations/0001_init/migration.sql", INIT)
        write(root, "src/bookings.ts", CODE)
        if ledger:
            write(root, "docs/db/schema-ledger.md", LEDGER.format(phase=phase))
        sh(root, "add", "-A")
        sh(root, "commit", "-q", "-m", "base")
        sh(root, "switch", "-q", "-c", "feature")
        change(root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = ledger_check.main(["--base", "main", "--project", root, "--json"])
        errors = json.loads(out.getvalue())["errors"] if out.getvalue().strip() else None
        return code, errors


def add_migration(name, sql, entry):
    def change(root):
        write(root, f"prisma/migrations/{name}/migration.sql", sql)
        write(root, "docs/db/schema-ledger.md", entry, append=True)
    return change


DROP = "ALTER TABLE bookings DROP COLUMN is_cancelled;\n"

code, e = scenario(add_migration("0002_status", "CREATE INDEX bookings_status ON bookings(status);\n",
                                 "\n## 2026-12-11 bookings: index status\nPhase: pre-production\nMigration: prisma/migrations/0002_status\n"))
check("a migration its ledger entry cites: no error", e == [] and code == 0)

code, e = scenario(lambda r: write(r, "prisma/migrations/0002_status/migration.sql", "SELECT 1;\n"))
check("a migration no entry cites: error", code == 1 and any("no ledger entry" in x for x in e))

code, e = scenario(add_migration("0002_drop", DROP,
                                 "\n## 2026-12-11 bookings: drop is_cancelled\nPhase: pre-production\n"
                                 "Migration: prisma/migrations/0002_drop\nRemoved: bookings.is_cancelled\n"))
check("a removed name the code no longer uses: no error, even destructive before production", e == [])


def drop_but_still_used(root):
    add_migration("0002_drop", DROP,
                  "\n## 2026-12-11 bookings: drop is_cancelled\nPhase: pre-production\n"
                  "Migration: prisma/migrations/0002_drop\nRemoved: bookings.is_cancelled\n")(root)
    write(root, "src/cancel.ts", "export const cancel = (b) => { b.is_cancelled = true; };\n")


code, e = scenario(drop_but_still_used)
check("a removed name the code still uses: error naming the file",
      code == 1 and any("'bookings.is_cancelled'" in x and "src/cancel.ts" in x for x in e))

code, e = scenario(lambda r: write(r, "prisma/migrations/0002_x/migration.sql", "SELECT 1;\n"), ledger=False)
check("migrations with no ledger at all: error", any("missing" in x for x in e))

code, e = scenario(lambda r: write(r, "src/other.ts", "export const x = 1;\n"), ledger=False)
check("no ledger and no migration in the change: nothing to say", e == [] and code == 0)


def no_phase(root):
    write(root, "docs/db/schema-ledger.md", LEDGER.format(phase="pre-production").replace("Current phase: pre-production\n", ""))


code, e = scenario(no_phase)
check("a ledger without its current phase: error", any("no 'Current phase" in x for x in e))

code, e = scenario(lambda r: write(r, "prisma/migrations/0001_init/migration.sql", INIT + "ALTER TABLE bookings ADD COLUMN note text;\n"),
                   phase="production")
check("production: an applied migration edited in place: error", any("edited in place" in x for x in e))

code, e = scenario(lambda r: write(r, "prisma/migrations/0001_init/migration.sql", INIT + "-- note\n"))
check("pre-production: rewriting an early migration is allowed", e == [])

code, e = scenario(add_migration("0003_contract", DROP,
                                 "\n## 2027-01-20 bookings: drop is_cancelled\nPhase: production\n"
                                 "Migration: prisma/migrations/0003_contract\nRows affected: 0\n"), phase="production")
check("production: destructive with no Expand entry: error", any("no earlier Expand" in x for x in e))

code, e = scenario(add_migration("0003_contract", DROP,
                                 "\n## 2027-01-20 bookings: drop is_cancelled\nPhase: production\n"
                                 "Migration: prisma/migrations/0003_contract\n"
                                 "Expand: 2026-12-01 bookings: initial schema\n"), phase="production")
check("production: destructive with no Rows affected line: error", any("no Rows affected" in x for x in e))

code, e = scenario(add_migration("0003_contract", DROP,
                                 "\n## 2027-01-20 bookings: drop is_cancelled\nPhase: production\n"
                                 "Migration: prisma/migrations/0003_contract\n"
                                 "Expand: 2026-12-31 bookings: something that never happened\nRows affected: 0\n"),
                   phase="production")
check("production: an Expand naming no earlier entry: error", any("no earlier Expand" in x for x in e))

code, e = scenario(add_migration("0003_contract", DROP,
                                 "\n## 2027-01-20 bookings: drop is_cancelled\nPhase: production\n"
                                 "Migration: prisma/migrations/0003_contract\n"
                                 "Expand: 2026-12-01 bookings: initial schema\n"
                                 "Rows affected: 0 after the backfill, counted 2027-01-19\n"
                                 "Removed: bookings.is_cancelled\n"), phase="production")
check("production: a contract step with its Expand and its count: no error", e == [] and code == 0)

code, e = scenario(lambda r: write(r, "db/migrations/0002.sql", "SELECT 1;\n"))
check("an untracked migration in another folder is still found", any("db/migrations/0002.sql" in x for x in e))


def removed_name_only_in_history(root):
    add_migration("0002_drop", DROP,
                  "\n## 2026-12-11 bookings: drop is_cancelled\nPhase: pre-production\n"
                  "Migration: prisma/migrations/0002_drop\nRemoved: bookings.is_cancelled\n")(root)


code, e = scenario(removed_name_only_in_history)
check("a removed name still present in old migrations and the ledger: not counted as use", e == [])

# Regressions from the devils-advocate review of 2026-12-11: each passed the
# first version.
code, e = scenario(lambda r: sh(r, "mv", "prisma/migrations/0001_init", "prisma/migrations/0001_initial"), phase="production")
check("challenge: an applied migration renamed in production: error", any("renamed to" in x for x in e))

code, e = scenario(lambda r: os.remove(os.path.join(r, "prisma/migrations/0001_init/migration.sql")), phase="production")
check("challenge: an applied migration deleted in production: error", any("deleted" in x for x in e))

code, e = scenario(lambda r: os.remove(os.path.join(r, "prisma/migrations/0001_init/migration.sql")))
check("challenge: deleting a migration before production is allowed", e == [])

def drizzle_drop(root):
    write(root, "drizzle/0002_drop.sql", "ALTER TABLE bookings DROP notes;\n")
    write(root, "docs/db/schema-ledger.md",
          "\n## 2027-01-20 bookings: drop notes\nPhase: production\nMigration: drizzle/0002_drop.sql\n", append=True)


code, e = scenario(drizzle_drop, phase="production")
check("challenge: a Drizzle migration with a bare DROP is seen as destructive",
      any("drizzle/0002_drop.sql" in x and "Expand" in x for x in e))


def annotated_removed(root):
    add_migration("0002_drop", DROP,
                  "\n## 2026-12-11 bookings: drop is_cancelled\nPhase: pre-production\n"
                  "Migration: prisma/migrations/0002_drop\n"
                  "Removed: `bookings.is_cancelled`, bookings.notes (unused since March)\n")(root)
    write(root, "src/api.ts", "export const open = (b) => !b.is_cancelled;\n")


code, e = scenario(annotated_removed)
check("challenge: a Removed value in backticks with a note is still searched",
      any("'bookings.is_cancelled'" in x and "src/api.ts" in x for x in e))


def old_entry_common_word(root):
    sh(root, "switch", "-q", "main")
    write(root, "docs/db/schema-ledger.md",
          "\n## 2026-12-02 users: drop name\nPhase: pre-production\nMigration: prisma/migrations/0001_init\nRemoved: users.name\n",
          append=True)
    sh(root, "commit", "-q", "-am", "old entry")
    sh(root, "switch", "-q", "feature")
    sh(root, "merge", "-q", "--ff-only", "main")
    write(root, "src/form.ts", "export const field = { name: 'email' };\n")


code, e = scenario(old_entry_common_word)
check("challenge: an old entry's Removed name is not re-checked against new code", e == [] and code == 0)

code, e = scenario(add_migration("0003_contract", DROP,
                                 "\n## 2027-01-20 bookings: drop is_cancelled\nPhase: production\n"
                                 "Migration: prisma/migrations/0003_contract\nExpand: 2\nRows affected: unknown\n"),
                   phase="production")
check("challenge: Expand: 2 is not an earlier entry, Rows affected: unknown is not a count",
      any("no earlier Expand" in x for x in e) and any("no Rows affected count" in x for x in e))

with tempfile.TemporaryDirectory() as root:
    sh(root, "init", "-q")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        code = ledger_check.main(["--base", "nope", "--project", root])
    check("git cannot answer: exit 2", code == 2)

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
