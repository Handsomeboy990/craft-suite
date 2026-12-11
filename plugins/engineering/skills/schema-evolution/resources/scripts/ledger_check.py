#!/usr/bin/env python3
"""Check a change's schema migrations against the project's schema ledger.

Reads git and files; needs only python3 and git.

    python3 ledger_check.py --base main
    python3 ledger_check.py --base main --ledger docs/db/schema-ledger.md --json

The ledger is the project's record of every schema change and the source of
truth for its phase: a `Current phase: pre-production` or `production` line
near the top. Each entry is a `## ` heading followed by `Field: value` lines;
the fields read here are Migration, Removed, Expand and Rows affected.

Errors, which fail the check:
  - a migration file added or changed since the branch left BASE that no ledger
    entry cites on a Migration line;
  - a name an entry lists as Removed that the code still uses;
  - in production, a migration that was already on BASE edited in place;
  - in production, a destructive migration whose entry has no Expand line
    naming an earlier entry, or no Rows affected line;
  - no ledger, or no Current phase line, while migrations exist.

Exit status: 0 with no error, 1 with errors, 2 when git cannot answer.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MIGRATION_FILE = re.compile(
    r"(^|/)migrations?/.+\.(sql|py|ts|js|rb)$|(^|/)alembic/versions/.+\.py$"
    r"|(^|/)prisma/migrations/.+/migration\.sql$|(^|/)db/migrate/.+\.rb$|(^|/)[^/]+\.up\.sql$"
    r"|(^|/)drizzle/.+\.sql$")
DESTRUCTIVE = re.compile(
    r"\bDROP\s+(TABLE|COLUMN|INDEX|TYPE|SCHEMA)\b|\bALTER\s+TABLE\b[^;]*\bDROP\b|\bRENAME\s+(COLUMN|TO)\b"
    r"|\bALTER\s+COLUMN\b.*\bTYPE\b|\bTRUNCATE\b|\bDELETE\s+FROM\b"
    r"|op\.drop_(table|column)|op\.alter_column|remove_column|drop_table|rename_column", re.I)
PHASE = re.compile(r"^\s*Current phase:\s*(pre-production|production)\s*$", re.M | re.I)
FIELD = re.compile(r"^\s*([A-Za-z][A-Za-z ]*?):\s*(.*?)\s*$")
CODE_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".rb", ".go", ".java", ".kt",
            ".cs", ".php", ".rs", ".sql", ".prisma", ".graphql", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", ".next", "__pycache__", ".venv", "venv", "coverage",
             "build", "target", "vendor"}


def git(root, *args):
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout
    return out.decode("utf-8", errors="replace")


def file_at(root, ref, path):
    try:
        return git(root, "show", f"{ref}:{path}")
    except subprocess.CalledProcessError:
        return ""


def parse_ledger(text):
    """(phase or None, [entries]); an entry is {'title', 'fields': {name: [values]}}."""
    m = PHASE.search(text)
    phase = m.group(1).lower() if m else None
    entries, current = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            current = {"title": line[3:].strip(), "fields": {}}
            entries.append(current)
            continue
        if current is None:
            continue
        f = FIELD.match(line)
        if f:
            current["fields"].setdefault(f.group(1).strip().lower(), []).append(f.group(2))
    return phase, entries


def listed(entry, field):
    """The comma separated values of a field, without backticks and without a
    parenthesised note: a Removed line holding a.b in backticks, then c with a
    note in parentheses, gives a.b and c."""
    out = []
    for value in entry["fields"].get(field, []):
        for v in value.split(","):
            v = re.sub(r"\([^)]*\)", "", v).replace("`", "").strip()
            if v:
                out.append(v)
    return out


def code_files(root, exclude):
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if (p.is_file() and p.suffix in CODE_EXT and not SKIP_DIRS.intersection(rel.parts)
                and not MIGRATION_FILE.search(rel.as_posix()) and rel.as_posix() not in exclude):
            yield p


def check(root, base, ledger_path="docs/db/schema-ledger.md"):
    root = Path(root).resolve()
    start = git(root, "merge-base", base, "HEAD").strip()
    errors = []
    changed, gone = {}, {}
    fields = git(root, "diff", "--name-status", "-z", "-M", start).split("\0")
    k = 0
    while k < len(fields) and fields[k]:
        status = fields[k]
        n = 2 if status[0] in "RC" else 1
        paths = fields[k + 1:k + 1 + n]
        k += 1 + n
        if status[0] == "D" and MIGRATION_FILE.search(paths[0]):
            gone[paths[0]] = "deleted"
        elif status[0] == "R" and MIGRATION_FILE.search(paths[0]):
            gone[paths[0]] = f"renamed to {paths[-1]}"
            if MIGRATION_FILE.search(paths[-1]):
                changed[paths[-1]] = "A"
        elif MIGRATION_FILE.search(paths[-1]):
            changed[paths[-1]] = status[0]
    for path in git(root, "ls-files", "-z", "--others", "--exclude-standard").split("\0"):
        if path and MIGRATION_FILE.search(path):
            changed[path] = "A"

    ledger = root / ledger_path
    if not ledger.is_file():
        if changed or gone:
            errors.append(f"{ledger_path}: missing, while {len(changed)} migration(s) changed")
        return errors
    phase, entries = parse_ledger(ledger.read_text(errors="replace"))
    if phase is None:
        errors.append(f"{ledger_path}: no 'Current phase: pre-production|production' line")

    if phase == "production":
        for path, what in sorted(gone.items()):
            errors.append(f"{path}: an applied migration {what}, in production")
    base_titles = {e["title"] for e in parse_ledger(file_at(root, start, ledger_path))[1]}
    cited = {}
    for e in entries:
        for m in listed(e, "migration"):
            cited[m.rstrip("/")] = e
    titles = [e["title"] for e in entries]

    for path, status in sorted(changed.items()):
        entry = cited.get(path) or next((e for c, e in cited.items() if path.startswith(c + "/")), None)
        if entry is None:
            errors.append(f"{path}: migration with no ledger entry citing it")
            continue
        if phase != "production":
            continue
        if status == "M":
            errors.append(f"{path}: a migration already on the base edited in place, in production")
        text = (root / path).read_text(errors="replace")
        if DESTRUCTIVE.search(text):
            here = entries.index(entry)
            earlier = [e["title"] for e in entries[:here]]
            expand = listed(entry, "expand")
            if not expand or not any(x == t or (len(x) >= 10 and t.startswith(x)) for x in expand for t in earlier):
                errors.append(f"{path}: destructive in production, and its entry names no earlier Expand entry")
            if not any(re.search(r"\d", v) for v in entry["fields"].get("rows affected", [])):
                errors.append(f"{path}: destructive in production, and its entry has no Rows affected count")

    # Only the entries this change adds are checked: an old Removed line is not
    # re-litigated forever against code written long after it.
    removed = [(e["title"], name) for e in entries if e["title"] not in base_titles
               for name in listed(e, "removed")]
    if removed:
        texts = [(p, p.read_text(errors="replace")) for p in code_files(root, {ledger_path})]
        for title, name in removed:
            word = name.split(".")[-1]
            pattern = re.compile(rf"\b{re.escape(word)}\b")
            hits = [p.relative_to(root).as_posix() for p, t in texts if pattern.search(t)]
            if hits:
                errors.append(f"'{name}', removed in '{title}', still used in: {', '.join(sorted(hits)[:5])}")
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="the branch the change will merge into, or a commit")
    ap.add_argument("--project", default=".")
    ap.add_argument("--ledger", default="docs/db/schema-ledger.md")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        errors = check(a.project, a.base, a.ledger)
    except subprocess.CalledProcessError as e:
        print(f"ledger_check: git failed: {e.stderr.strip()}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"errors": errors}, indent=2))
    else:
        for e in errors:
            print(f"error {e}")
        print(f"ledger_check: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
