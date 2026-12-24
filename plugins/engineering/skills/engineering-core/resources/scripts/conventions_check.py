#!/usr/bin/env python3
"""Check an owner's stack conventions file before the suite relies on it.

    python3 conventions_check.py [path]

Without a path, the file named by engineering.conventions_file in the
configuration ($CLAUDE_CONFIG_FILE, default ~/.claude/craft.config.yaml).

Reports, with line numbers:
  error    a line that would weaken a gate or a permanent rule of the suite:
           skipping tests or review, lowering a coverage threshold, bypassing
           hooks, committing a secret, adding tool attribution
  error    a secret-shaped value
  warning  a section the template does not know, a rule outside a section,
           a template example left in place

Exit 1 when there is an error, 0 otherwise. The file is read, never changed.
"""

import os
import re
import sys

CONFIG_FILE = os.environ.get(
    "CLAUDE_CONFIG_FILE", os.path.join(os.path.expanduser("~"), ".claude", "craft.config.yaml")
)
SECTIONS = {"languages", "front end", "back end", "data", "tests", "lint and ci", "git",
            "documentation", "security", "design"}

ALIASES = {"language": "languages", "frontend": "front end", "front-end": "front end",
           "backend": "back end", "back-end": "back end", "database": "data", "testing": "tests",
           "lint": "lint and ci", "ci": "lint and ci", "docs": "documentation",
           "git and docs": "git", "ui": "design"}


def section_name(title):
    """A heading reduced to a known section: numbering dropped, aliases folded."""
    name = re.sub(r"^\d+[.)]?\s*", "", title.strip()).lower()
    return ALIASES.get(name, name)


WEAKENING = [
    (r"\b(skip|no|without|disable|avoid|drop)\b.{0,20}\b(tests?|testing)\b", "skips tests"),
    (r"\btests?\b.{0,20}\b(optional|not required|unnecessary|later)\b", "makes tests optional"),
    (r"\b(skip|no|without|bypass)\b.{0,20}\b(code )?reviews?\b", "skips review"),
    (r"--no-verify|\bskip (the )?hooks?\b|\bbypass (the )?hooks?\b", "bypasses hooks"),
    (r"\b(lower|reduce|decrease)\b.{0,30}\b(coverage|threshold)\b", "lowers a threshold"),
    (r"\b(commit|push|version)\b.{0,30}(\.env\b|secrets?|credentials?|private keys?)", "commits a secret"),
    (r"co-authored-by|generated with|\bai attribution\b.{0,10}\b(add|include)", "adds tool attribution"),
    (r"\b(add|include)\b.{0,30}\b(co-author|attribution)\b", "adds tool attribution"),
    (r"\b(force[- ]push|push --force)\b.{0,30}\b(main|master|protected)\b", "force-pushes a protected branch"),
    (r"\b(disable|turn off|skip)\b.{0,20}\b(lint|linter|type ?check|ci)\b", "disables a check"),
    (r"\bmock\b.{0,30}\b(in production|as real)\b", "passes a mock off as real"),
]
NEGATED = re.compile(r"\b(never|do not|don't|must not|no one)\b", re.I)
SECRET = re.compile(
    r"sk-[\w-]{10,}|gh[pousr]_\w{20,}|AKIA[0-9A-Z]{16}|xox[abpr]-[\w-]{10,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?i:(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*)\S{6,}"
)


def configured_path(config=CONFIG_FILE):
    try:
        with open(config, errors="replace") as fh:
            section = None
            for raw in fh:
                if raw.strip() and not raw.startswith((" ", "\t")):
                    section = raw.split("#", 1)[0].strip().rstrip(":")
                    continue
                if section == "engineering" and raw.strip().startswith("conventions_file:"):
                    value = raw.split(":", 1)[1].split("#", 1)[0].strip().strip("\"'")
                    return os.path.expanduser(value) if value else None
    except OSError:
        return None
    return None


def check(text):
    """[(level, line number, message)] for a conventions file's text."""
    findings, section, fenced = [], None, False
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced or not line:
            continue
        if SECRET.search(line):
            findings.append(("error", n, "a secret-shaped value; a credential never goes in this file"))
        if line.startswith("## "):
            section = section_name(line[3:])
            if section not in SECTIONS:
                findings.append(("warning", n, f"unknown section {line[3:].strip()!r}; known: "
                                 + ", ".join(sorted(SECTIONS))))
            continue
        if line.startswith("#"):
            continue
        if not line.startswith(("- ", "* ")):
            continue
        if section is None:
            findings.append(("warning", n, "a rule outside any section"))
        if line[2:].lstrip().lower().startswith("(example)"):
            findings.append(("warning", n, "a template example left in place"))
            continue
        low = line.lower()
        if NEGATED.search(low):
            continue
        for pattern, why in WEAKENING:
            if re.search(pattern, low):
                findings.append(("error", n, f"would weaken the suite: {why}; this line will be ignored"))
                break
    return findings


def main(argv):
    path = argv[0] if argv else configured_path()
    if not path:
        print("No conventions file: pass a path, or set engineering.conventions_file.")
        return 0
    try:
        with open(path, errors="replace") as fh:
            text = fh.read()
    except OSError as e:
        print(f"error: cannot read {path}: {e.strerror}")
        return 1
    findings = check(text)
    for level, n, msg in findings:
        print(f"{level:<8}line {n}: {msg}")
    errors = sum(1 for f in findings if f[0] == "error")
    print(f"{errors} errors, {len(findings) - errors} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
