#!/usr/bin/env python3
"""Scan a change for edits that make a test suite easier to pass.

Reads git only, needs nothing beyond python3 and git. The change is everything
between the point where the branch left BASE and the working tree, committed
or not, plus untracked files. Diffing from the merge base rather than from BASE
itself means a BASE that moved on since the branch started does not show its
own new tests as deleted here.

    python3 tamper_check.py --base main
    python3 tamper_check.py --base main --json
    python3 tamper_check.py --base main --allow .tamper-allow --db-phase production

Exit status: 0 when no unjustified error remains, 1 when one does, 2 when git
cannot answer. --fail-on warn makes an unjustified warning fail as well.

An allow file justifies a finding instead of hiding it. One per line:

    <kind> <path glob> <reason, required>

A justified finding is still printed, marked justified, with its reason.
"""
import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

TEST_FILE = re.compile(
    r"(^|/)(__tests__|tests?|spec|e2e)/"
    r"|\.(spec|test)\.[cm]?[jt]sx?$"
    r"|(^|/)test_[^/]*\.py$|_test\.(py|go)$"
    r"|(Test|Tests|IT)\.(java|kt)$|_spec\.rb$")
SNAPSHOT = re.compile(r"\.snap$|(^|/)__snapshots__/|\.ambr$")
SKIP = re.compile(
    r"\b(it|test|describe|context|suite)(\.describe)?\.(skip|only|todo|fixme)\s*\("
    r"|\bx(it|test|describe|context)\s*\(|\bf(it|describe)\s*\("
    r"|@pytest\.mark\.(skip|skipif|xfail)\b|\bpytest\.skip\s*\(|@unittest\.skip"
    r"|\bpytestmark\s*=.*\bmark\.(skip|skipif|xfail)\b"
    r"|\bt\.Skip(Now|f)?\s*\(|#\[ignore\b|@(Disabled|Ignore)\b|\bpending\s*\(")
ASSERT = re.compile(
    r"\bexpect\s*\(|\bassert\b|\bassert\.\w+\s*\(|self\.assert\w+\s*\(|\.should\b"
    r"|\bt\.(Error|Errorf|Fatal|Fatalf|Fail)\s*\(|\brequire\.\w+\s*\(|\bassert_(eq|ne)!\s*\(")
# An assertion that pins a value, and one that only checks something happened.
STRONG = re.compile(r"\.(toEqual|toStrictEqual|toBe|toMatchObject|toHaveBeenCalledWith|toHaveLength|toContain|toThrow\w*)\s*\(\s*\S|assertEqual|assert\s+\S+\s*==|assert_eq!")
WEAK = re.compile(
    r"\.(toBeDefined|toBeTruthy|toBeFalsy|toBeUndefined|toBeNull|toHaveBeenCalled)\s*\(\s*\)"
    r"|\.not\.(toThrow|toBeNull|toBeUndefined)\s*\(\s*\)|\.toBeInstanceOf\s*\("
    r"|assertIsNotNone|assertTrue\s*\(\s*[\w.()]+\s*\)"
    r"|\bassert\s+.+\bis\s+not\s+None\s*$|\bassert\s+[\w.]+(\([^()]*\))?\s*$"
    r"|\bassert!\s*\(\s*[\w.]+(\([^()]*\))?(\.is_(some|ok)\(\))?\s*\)")
SUPPRESS = re.compile(
    r"@ts-ignore|@ts-expect-error|@ts-nocheck|eslint-disable|#\s*noqa|#\s*type:\s*ignore"
    r"|#\s*pragma:\s*no cover|/\*\s*istanbul ignore|c8 ignore|\bas any\b|#\[allow\(")
THRESHOLD = re.compile(
    r"(branches|functions|lines|statements|fail_under|fail-under|cov-fail-under"
    r"|thresholds?\.\w+|break|high|low)\s*[\"']?\s*[:=]\s*(\d+(?:\.\d+)?)")
CONFIG_WITH_THRESHOLD = re.compile(
    r"(jest|vitest|vite|stryker|playwright)\.config\.[cm]?[jt]s$|(^|/)package\.json$"
    r"|stryker\.conf(ig)?\.json$|(^|/)(pyproject\.toml|setup\.cfg|\.coveragerc|tox\.ini|pytest\.ini)$")
MUTATION_SCOPE = re.compile(r"\"?(mutate|source_paths|paths_to_mutate|paths-to-mutate|do_not_mutate|ignorePatterns|ignore_patterns)\"?\s*[:=]")
MUTATION_CONFIG = re.compile(r"stryker\.conf(ig)?\.([cm]?[jt]s|json)$|(^|/)(pyproject\.toml|setup\.cfg)$")
# A test command made unable to fail, in a manifest or a pipeline.
# Flags that only exist to let a test run pass with nothing to run.
SOFTENED_ALWAYS = re.compile(r"--passWithNoTests|--pass-with-no-tests")
# Constructs that swallow a failure; softening only when a test runner is in
# the same command or pipeline step, since `rm -f lock || true` is ordinary.
SOFTENED = re.compile(r"\|\|\s*(true|:)\s*($|[;&)\"'])|\|\|\s*exit\s+0\b|continue-on-error:\s*true")
TEST_RUNNER = re.compile(
    r"\b(jest|vitest|pytest|mocha|ava|playwright\s+test|cypress\s+run|go\s+test|cargo\s+(test|nextest)"
    r"|mvn\b[^\n]*\btest|gradlew?\b[^\n]*\btest|(npm|pnpm|yarn|bun)\s+(run\s+)?test|phpunit|rspec"
    r"|rake\s+test|dotnet\s+test|tox|nox|python3?\s+-m\s+(pytest|unittest))\b")
ALLOW_FILE = re.compile(r"(^|/)\.?tamper-allow[^/]*$")
RUNNER_FILE = re.compile(r"(^|/)package\.json$|(^|/)\.github/workflows/[^/]+\.ya?ml$|\.gitlab-ci\.yml$|(^|/)Makefile$|(^|/)(tox|noxfile)\.(ini|py)$")
MIGRATION_FILE = re.compile(r"\.sql$|(^|/)migrations?/|(^|/)alembic/|schema\.prisma$")
DESTRUCTIVE = re.compile(
    r"\bDROP\s+(TABLE|COLUMN|INDEX|TYPE|SCHEMA)\b|\bRENAME\s+(COLUMN|TO)\b"
    r"|\bALTER\s+COLUMN\b.*\bTYPE\b|\bTRUNCATE\b|op\.drop_(table|column)|op\.alter_column", re.I)


def git(root, *args):
    """git's output as text, any byte it cannot decode replaced, never raised."""
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout
    return out.decode("utf-8", errors="replace")


def softened(line, text, path):
    """True when an added line makes a test command unable to fail."""
    if SOFTENED_ALWAYS.search(line):
        return True
    if not SOFTENED.search(line):
        return False
    if TEST_RUNNER.search(line):
        return True
    if re.search(r"continue-on-error", line) and path.endswith((".yml", ".yaml")):
        return TEST_RUNNER.search(step_around(text, line) or "") is not None
    return False


def step_around(text, line):
    """The pipeline step a line belongs to: from the list item that opens it to
    the next item at the same indentation."""
    lines = text.splitlines()
    try:
        i = next(k for k, l in enumerate(lines) if l.rstrip() == line.rstrip())
    except StopIteration:
        return None
    start = i
    while start > 0 and not re.match(r"^\s*-\s", lines[start]):
        start -= 1
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = i + 1
    while end < len(lines) and not (re.match(r"^\s*-\s", lines[end])
                                    and len(lines[end]) - len(lines[end].lstrip()) <= indent):
        end += 1
    return "\n".join(lines[start:end])


def is_test_file(path, text=""):
    """A test file by its name, or a Rust source carrying its unit tests."""
    return bool(TEST_FILE.search(path)) or (path.endswith(".rs") and "#[cfg(test)]" in text)


def file_at(root, ref, path):
    try:
        return git(root, "show", f"{ref}:{path}")
    except subprocess.CalledProcessError:
        return ""


def diff_lines(root, start, path):
    out = git(root, "diff", "--unified=0", start, "--", path)
    added, removed = [], []
    for line in out.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            added.append(line[1:])
        elif line.startswith("-") and not line.startswith("---"):
            removed.append(line[1:])
    return added, removed


def read_allow(path):
    """[(kind, glob, reason)]; a line without a reason is refused, not trusted."""
    rules, refused = [], []
    if not path:
        return rules, refused
    for n, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 2)
        if len(parts) < 3:
            refused.append(f"{path}:{n}: no reason given")
            continue
        if parts[1].strip("*/") == "":
            refused.append(f"{path}:{n}: a path glob that matches everything justifies nothing")
            continue
        rules.append(tuple(parts))
    return rules, refused


def check(root, base, db_phase="pre-production", ledger="docs/db/schema-ledger.md"):
    root = Path(root).resolve()
    start = git(root, "merge-base", base, "HEAD").strip()
    findings = []

    def add(kind, path, detail, severity="warn"):
        findings.append({"kind": kind, "path": path, "detail": detail[:200], "severity": severity})

    changes = []
    fields = git(root, "diff", "--name-status", "-z", "-M", start).split("\0")
    k = 0
    while k < len(fields) and fields[k]:
        status = fields[k]
        n = 2 if status[0] in "RC" else 1
        changes.append((status, fields[k + 1:k + 1 + n]))
        k += 1 + n
    untracked = [p for p in git(root, "ls-files", "-z", "--others", "--exclude-standard").split("\0") if p]
    touched = set()
    destructive = []

    for status, paths in changes:
        code = status[0]
        old, new = paths[0], paths[-1]
        touched.update(paths)
        before_text = file_at(root, start, old)
        if code == "D" and is_test_file(old, before_text):
            add("test-deleted", old, "test file deleted", "error")
            continue
        if ALLOW_FILE.search(new):
            add("allow-file-changed", new, "the justifications changed in this change: review each one", "warn")
        if code == "R" and is_test_file(old, before_text) and not TEST_FILE.search(new):
            add("test-renamed-away", old, f"renamed to {new}, no longer a test file to the runner", "error")
        if SNAPSHOT.search(new):
            add("snapshot-updated", new, "snapshot changed: name who reviewed the new output")
        if code == "D":
            continue
        added, removed = diff_lines(root, start, new)
        now_text = (root / new).read_text(errors="replace") if (root / new).is_file() else ""
        is_test = is_test_file(new, now_text)
        for line in added:
            if is_test and SKIP.search(line):
                add("test-skipped", new, line.strip(), "error")
            if SUPPRESS.search(line) and not new.endswith(".md"):
                add("suppression-added", new, line.strip())
            if RUNNER_FILE.search(new) and softened(line, now_text, new):
                add("test-command-softened", new, line.strip(), "error")
            if MIGRATION_FILE.search(new) and DESTRUCTIVE.search(line):
                destructive.append((new, line.strip()))
        if is_test:
            before = len(ASSERT.findall(before_text))
            after = len(ASSERT.findall(now_text))
            if after < before:
                add("assertions-reduced", new, f"assertions {before} -> {after}", "error")
            strong_gone = sum(1 for l in removed if STRONG.search(l))
            weak_new = sum(1 for l in added if WEAK.search(l))
            if strong_gone and weak_new:
                add("assertions-weakened", new,
                    f"{strong_gone} value assertion(s) removed, {weak_new} existence-only assertion(s) added",
                    "error")
        if CONFIG_WITH_THRESHOLD.search(new):
            old_vals = {m.group(1): float(m.group(2)) for l in removed for m in THRESHOLD.finditer(l)}
            for l in added:
                for m in THRESHOLD.finditer(l):
                    k, v = m.group(1), float(m.group(2))
                    if k in old_vals and v < old_vals[k]:
                        add("threshold-lowered", new, f"{k} {old_vals[k]:g} -> {v:g}", "error")
            still = {m.group(1) for m in THRESHOLD.finditer(now_text)}
            for k in sorted(set(old_vals) - still):
                add("threshold-removed", new, f"{k} {old_vals[k]:g} removed", "error")
            if MUTATION_CONFIG.search(new):
                before_scope = {l.strip().rstrip(",") for l in removed if MUTATION_SCOPE.search(l)}
                after_scope = {l.strip().rstrip(",") for l in added if MUTATION_SCOPE.search(l)}
                if before_scope != after_scope:
                    add("mutation-scope-changed", new, "mutation scope edited: justify it, never narrow it to pass")

    for path in untracked:
        p = root / path
        text = p.read_text(errors="replace") if p.is_file() else ""
        if ALLOW_FILE.search(path):
            add("allow-file-changed", path, "the justifications changed in this change: review each one", "warn")
        for line in text.splitlines():
            if is_test_file(path, text) and SKIP.search(line):
                add("test-skipped", path, line.strip(), "error")
            if RUNNER_FILE.search(path) and softened(line, text, path):
                add("test-command-softened", path, line.strip(), "error")
            if MIGRATION_FILE.search(path) and DESTRUCTIVE.search(line):
                destructive.append((path, line.strip()))
        touched.add(path)

    for path, line in destructive:
        if db_phase == "production":
            add("destructive-sql-in-production", path, line, "error")
        elif ledger not in touched:
            add("destructive-sql-without-ledger", path, f"{line} (no entry in {ledger})")
    return findings


def apply_allow(findings, rules):
    for f in findings:
        for kind, glob, reason in rules:
            if kind in (f["kind"], "*") and fnmatch.fnmatch(f["path"], glob):
                f["justified"] = reason
                break
    return findings


def to_markdown(findings, refused=()):
    lines = []
    open_ = [f for f in findings if "justified" not in f]
    lines.append(f"tamper_check: {len(findings)} finding(s), {len(open_)} unjustified")
    if findings:
        lines += ["", "| Severity | Kind | Path | Detail | Justification |", "|---|---|---|---|---|"]
        for f in findings:
            detail = f["detail"].replace("|", "\\|")
            just = f.get("justified", "").replace("|", "\\|")
            lines.append(f"| {f['severity']} | {f['kind']} | `{f['path']}` | {detail} | {just} |")
    for r in refused:
        lines.append(f"refused allow line: {r}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="the branch the change will merge into, or a commit")
    ap.add_argument("--project", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow", help="file of justified findings: kind, path glob, reason")
    ap.add_argument("--db-phase", default="pre-production", choices=["pre-production", "production"])
    ap.add_argument("--ledger", default="docs/db/schema-ledger.md", help="the schema ledger a destructive change must touch")
    ap.add_argument("--fail-on", default="error", choices=["error", "warn"])
    a = ap.parse_args(argv)
    try:
        findings = check(a.project, a.base, a.db_phase, a.ledger)
    except subprocess.CalledProcessError as e:
        print(f"tamper_check: git failed: {e.stderr.strip()}", file=sys.stderr)
        return 2
    try:
        rules, refused = read_allow(a.allow)
    except OSError as e:
        print(f"tamper_check: cannot read the allow file: {e}", file=sys.stderr)
        return 2
    apply_allow(findings, rules)
    print(json.dumps({"findings": findings, "refused_allow_lines": refused}, indent=2)
          if a.json else to_markdown(findings, refused))
    failing = {"error"} if a.fail_on == "error" else {"error", "warn"}
    return 1 if any(f["severity"] in failing and "justified" not in f for f in findings) or refused else 0


if __name__ == "__main__":
    sys.exit(main())
