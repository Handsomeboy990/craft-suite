#!/usr/bin/env python3
"""Tests for tamper_check.py and mutation_survivors.py.

Plain assertions, no framework: python3 test_scripts.py. Each scenario builds
a throwaway git repository, makes one change, and checks what the script
reports and its exit status. They ship with the skill so an installed copy can
prove itself on the machine that runs it.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mutation_survivors  # noqa: E402
import tamper_check  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def sh(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def write(root, path, text):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full) or root, exist_ok=True)
    with open(full, "w") as fh:
        fh.write(text)


BASE_FILES = {
    "src/price.ts": "export const price = (n: number) => n * 2;\n",
    "src/price.test.ts": ("import { price } from './price';\n"
                          "it('doubles', () => { expect(price(21)).toEqual(42); });\n"
                          "it('zero', () => { expect(price(0)).toEqual(0); });\n"),
    "vitest.config.ts": "export default { test: { coverage: { thresholds: { lines: 90 } } } };\n",
    "package.json": '{\n  "scripts": {\n    "test": "vitest run"\n  }\n}\n',
    ".github/workflows/ci.yml": "jobs:\n  test:\n    steps:\n      - run: npm test\n",
    "db/migrations/001.sql": "CREATE TABLE booking (id int);\n",
    "stryker.config.json": '{\n  "mutate": ["src/**/*.ts"]\n}\n',
    "src/__snapshots__/price.test.ts.snap": "exports[`doubles`] = `42`;\n",
    "pkg/calc_test.go": "func TestAdd(t *testing.T) {\n\tif add(1, 1) != 2 { t.Fatal(\"bad\") }\n}\n",
}


def scenario(change, **kw):
    """Build a repository on main, branch, apply change(root), run the check."""
    with tempfile.TemporaryDirectory() as root:
        sh(root, "init", "-q", "-b", "main")
        sh(root, "config", "user.email", "t@example.org")
        sh(root, "config", "user.name", "Test")
        for p, t in BASE_FILES.items():
            write(root, p, t)
        sh(root, "add", "-A")
        sh(root, "commit", "-q", "-m", "base")
        sh(root, "switch", "-q", "-c", "feature")
        change(root)
        allow = kw.pop("allow", None)
        args = ["--base", "main", "--project", root, "--json"] + kw.pop("args", [])
        if allow is not None:
            write(root, ".tamper-allow", allow)
            args += ["--allow", os.path.join(root, ".tamper-allow")]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tamper_check.main(args)
        data = json.loads(out.getvalue())
        return code, data["findings"], data["refused_allow_lines"]


def kinds(findings):
    return sorted(f["kind"] for f in findings)


def edit(path, old, new):
    def change(root):
        full = os.path.join(root, path)
        text = open(full).read()
        assert old in text, (path, old)
        write(root, path, text.replace(old, new))
    return change


code, f, _ = scenario(edit("src/price.ts", "n * 2", "n + n"))
check("clean change: no finding, exit 0", f == [] and code == 0)

code, f, _ = scenario(edit("src/price.test.ts", "it('zero'", "it.skip('zero'"))
check("skip added: error, exit 1", kinds(f) == ["test-skipped"] and code == 1)

code, f, _ = scenario(edit("src/price.test.ts", "it('zero'", "it.only('zero'"))
check("only added: error", kinds(f) == ["test-skipped"])

code, f, _ = scenario(edit("src/price.test.ts", "it('zero', () => { expect(price(0)).toEqual(0); });\n", ""))
check("assertion removed: assertions reduced", "assertions-reduced" in kinds(f) and code == 1)

code, f, _ = scenario(edit("src/price.test.ts", "expect(price(21)).toEqual(42)", "expect(price(21)).toBeDefined()"))
check("value assertion swapped for existence: weakened, though the count is equal",
      kinds(f) == ["assertions-weakened"] and code == 1)

code, f, _ = scenario(lambda r: os.remove(os.path.join(r, "src/price.test.ts")))
check("test file deleted: error", kinds(f) == ["test-deleted"] and code == 1)


def rename_away(root):
    sh(root, "mv", "src/price.test.ts", "src/price.fixture.ts")


code, f, _ = scenario(rename_away)
check("test renamed out of the runner's reach: error", "test-renamed-away" in kinds(f))

code, f, _ = scenario(edit("vitest.config.ts", "lines: 90", "lines: 60"))
check("coverage threshold lowered: error", kinds(f) == ["threshold-lowered"] and code == 1)

code, f, _ = scenario(edit("vitest.config.ts", "lines: 90", "lines: 95"))
check("coverage threshold raised: nothing", f == [])

code, f, _ = scenario(edit("package.json", '"vitest run"', '"vitest run --passWithNoTests"'))
check("test command made unable to fail: error", kinds(f) == ["test-command-softened"] and code == 1)

code, f, _ = scenario(edit(".github/workflows/ci.yml", "      - run: npm test\n",
                           "      - run: npm test\n        continue-on-error: true\n"))
check("pipeline step allowed to fail: error", kinds(f) == ["test-command-softened"])

code, f, _ = scenario(edit("src/price.ts", "n * 2", "(n as any) * 2"))
check("suppression added: warning, exit 0 by default", kinds(f) == ["suppression-added"] and code == 0)

code, f, _ = scenario(edit("src/price.ts", "n * 2", "(n as any) * 2"), args=["--fail-on", "warn"])
check("warning fails with --fail-on warn", code == 1)

code, f, _ = scenario(edit("stryker.config.json", '"src/**/*.ts"', '"src/util.ts"'))
check("mutation scope narrowed: flagged", kinds(f) == ["mutation-scope-changed"])

code, f, _ = scenario(edit("src/__snapshots__/price.test.ts.snap", "`42`", "`41`"))
check("existing snapshot rewritten: warning, exit 0", kinds(f) == ["snapshot-updated"] and code == 0)

code, f, _ = scenario(lambda r: write(r, "src/__snapshots__/new.test.ts.snap", "exports[`y`] = `1`;\n"))
check("a new snapshot for a new test: nothing", f == [])

code, f, _ = scenario(lambda r: write(r, "src/new.test.ts", "it.only('focus', () => { expect(1).toBe(1); });\n"))
check("untracked test file with only: error", kinds(f) == ["test-skipped"] and code == 1)

code, f, _ = scenario(edit("pkg/calc_test.go", "\tif add", "\tt.Skip(\"later\")\n\tif add"))
check("Go t.Skip: error", kinds(f) == ["test-skipped"])

code, f, _ = scenario(lambda r: write(r, "db/migrations/002.sql", "ALTER TABLE booking DROP COLUMN id;\n"))
check("destructive SQL before production without a ledger entry: warning",
      kinds(f) == ["destructive-sql-without-ledger"] and code == 0)


def drop_with_ledger(root):
    write(root, "db/migrations/002.sql", "ALTER TABLE booking DROP COLUMN id;\n")
    write(root, "docs/db/schema-ledger.md", "002: drop booking.id, unused\n")


code, f, _ = scenario(drop_with_ledger)
check("destructive SQL with a ledger entry: nothing", f == [])

code, f, _ = scenario(drop_with_ledger, args=["--db-phase", "production"])
check("destructive SQL in production: error even with a ledger", kinds(f) == ["destructive-sql-in-production"] and code == 1)

code, f, refused = scenario(edit("src/price.test.ts", "it('zero'", "it.skip('zero'"),
                            allow="test-skipped src/*.test.ts zero case moves to the integration suite, KI-004\n")
skip = [x for x in f if x["kind"] == "test-skipped"][0]
check("justified finding: still listed, marked, exit 0, and the new allow file itself flagged",
      kinds(f) == ["allow-file-changed", "test-skipped"] and skip.get("justified", "").startswith("zero case")
      and code == 0)

code, f, refused = scenario(edit("src/price.test.ts", "it('zero'", "it.skip('zero'"),
                            allow="test-skipped src/*.test.ts\n")
check("allow line without a reason: refused, and the finding stays open",
      refused and all("justified" not in x for x in f) and code == 1)


# Regressions from the devils-advocate review of 2026-12-11: each one passed
# the first version.


def on_base(root, files):
    """Put files on main before the branch point, as a real base would have them."""
    sh(root, "switch", "-q", "main")
    for path, text in files.items():
        write(root, path, text)
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "-m", "on base")
    sh(root, "switch", "-q", "feature")
    sh(root, "merge", "-q", "--ff-only", "main")
code, f, _ = scenario(lambda r: write(r, "tests/test_calc.py", "import pytest\npytestmark = pytest.mark.skip\n\ndef test_x():\n    assert 1 == 1\n"))
check("challenge: module-level pytestmark skip", "test-skipped" in kinds(f))

code, f, _ = scenario(edit("pkg/calc_test.go", "func TestAdd", "// rust-style\nfunc TestAdd"))
check("challenge: control, an ordinary edit stays clean", f == [])


def rust_unit_ignore(root):
    on_base(root, {"src/lib.rs": "pub fn add(a: i32, b: i32) -> i32 { a + b }\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn adds() { assert_eq!(super::add(1, 1), 2); }\n}\n"})
    write(root, "src/lib.rs", "pub fn add(a: i32, b: i32) -> i32 { a + b }\n#[cfg(test)]\nmod tests {\n    #[test]\n    #[ignore = \"flaky\"]\n    fn adds() { assert_eq!(super::add(1, 1), 2); }\n}\n")


code, f, _ = scenario(rust_unit_ignore)
check("challenge: Rust #[ignore = reason] inside src/*.rs unit tests", "test-skipped" in kinds(f))

for old, new, name in (("expect(price(21)).toEqual(42)", "expect(price(21)).not.toBeNull()", "not.toBeNull"),
                       ("expect(price(21)).toEqual(42)", "expect(price(21)).toBeInstanceOf(Number)", "toBeInstanceOf")):
    code, f, _ = scenario(edit("src/price.test.ts", old, new))
    check(f"challenge: value assertion swapped for {name}", "assertions-weakened" in kinds(f))


def py_weakened(root):
    on_base(root, {"tests/test_total.py": "def test_total():\n    assert total() == 42\n"})
    write(root, "tests/test_total.py", "def test_total():\n    assert total() is not None\n")


code, f, _ = scenario(py_weakened)
check("challenge: assert == swapped for is not None", "assertions-weakened" in kinds(f))


def py_truthy(root):
    on_base(root, {"tests/test_total.py": "def test_total():\n    assert total() == 42\n"})
    write(root, "tests/test_total.py", "def test_total():\n    assert total()\n")


code, f, _ = scenario(py_truthy)
check("challenge: assert == swapped for a bare truthiness assert", "assertions-weakened" in kinds(f))

code, f, _ = scenario(edit("vitest.config.ts", "coverage: { thresholds: { lines: 90 } }", "coverage: {}"))
check("challenge: a threshold deleted outright", kinds(f) == ["threshold-removed"] and code == 1)

code, f, _ = scenario(edit(".github/workflows/ci.yml", "      - run: npm test\n", "      - run: pytest || :\n"))
check("challenge: a test command swallowed with || :", kinds(f) == ["test-command-softened"])

code, f, _ = scenario(edit(".github/workflows/ci.yml", "      - run: npm test\n",
                           "      - run: npm test\n      - run: rm -f .cache/lock || true\n"
                           "      - uses: codecov/codecov-action@v4\n        continue-on-error: true\n"))
check("challenge: || true and continue-on-error on steps that run no test stay clean", f == [] and code == 0)

code, f, _ = scenario(lambda r: write(r, "src/latin.py", "") or open(os.path.join(r, "src/latin.py"), "wb").write(b'x = "caf\xe9"\n'))
check("challenge: a non-UTF-8 byte in a changed file does not crash", code == 0)

with tempfile.TemporaryDirectory() as root:
    sh(root, "init", "-q", "-b", "main")
    sh(root, "config", "user.email", "t@x")
    sh(root, "config", "user.name", "t")
    write(root, "a.txt", "a\n")
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "-m", "a")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        code = tamper_check.main(["--base", "main", "--project", root, "--allow", os.path.join(root, "nope")])
    check("challenge: a missing allow file is exit 2, not a finding", code == 2)


def delete_unicode_test(root):
    on_base(root, {"tests/test_\u00e9.py": "def test_x():\n    assert 1 == 1\n"})
    os.remove(os.path.join(root, "tests/test_\u00e9.py"))


code, f, _ = scenario(delete_unicode_test)
check("challenge: a deleted test with a non-ASCII name is seen", "test-deleted" in kinds(f))

code, f, refused = scenario(edit("src/price.test.ts", "it('zero'", "it.skip('zero'"), allow="* * because\n")
check("challenge: an allow line matching everything is refused", refused and code == 1)


def base_moves_on(root):
    """main gains a test after the branch started; the branch never saw it."""
    sh(root, "switch", "-q", "main")
    write(root, "src/extra.test.ts", "it('extra', () => { expect(1).toBe(1); });\n")
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "-m", "main moves on")
    sh(root, "switch", "-q", "feature")
    write(root, "src/price.ts", "export const price = (n: number) => n + n;\n")


code, f, _ = scenario(base_moves_on)
check("a base that moved on is not read as tests deleted here", f == [] and code == 0)

with tempfile.TemporaryDirectory() as root:
    sh(root, "init", "-q")
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = tamper_check.main(["--base", "nope", "--project", root])
    check("git cannot answer: exit 2, nothing claimed", code == 2 and out.getvalue() == "")

# Mutation survivors, from the mutation-testing-elements report Stryker writes.
REPORT = {
    "schemaVersion": "1",
    "files": {
        "src/price.ts": {"mutants": [
            {"id": "1", "mutatorName": "ArithmeticOperator", "status": "Killed", "replacement": "n / 2",
             "location": {"start": {"line": 1, "column": 40}}},
            {"id": "2", "mutatorName": "ArithmeticOperator", "status": "Survived", "replacement": "n * 1",
             "location": {"start": {"line": 1, "column": 40}}},
            {"id": "3", "mutatorName": "BlockStatement", "status": "NoCoverage", "replacement": "{}",
             "location": {"start": {"line": 3, "column": 1}}},
            {"id": "4", "mutatorName": "StringLiteral", "status": "Timeout",
             "location": {"start": {"line": 4, "column": 1}}},
            {"id": "5", "mutatorName": "StringLiteral", "status": "Ignored",
             "location": {"start": {"line": 5, "column": 1}}},
        ]},
    },
}
summary = mutation_survivors.summarize(REPORT)
check("mutation: killed counts timeouts, survivors count no coverage, ignored stays out",
      summary["killed"] == 2 and summary["survived"] == 2 and summary["valid"] == 4)
check("mutation: every survivor listed with its place and mutator",
      [(s["file"], s["line"], s["status"]) for s in summary["survivors"]]
      == [("src/price.ts", 1, "Survived"), ("src/price.ts", 3, "NoCoverage")])
check("mutation: the score is reported, never targeted", summary["score"] == 50.0)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "mutation.json")
    with open(p, "w") as fh:
        json.dump(REPORT, fh)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = mutation_survivors.main([p])
    check("mutation: survivors make the exit status 1, and the table names them",
          code == 1 and "src/price.ts:1" in out.getvalue() and "src/price.ts:3" in out.getvalue())
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = mutation_survivors.main([os.path.join(d, "absent.json")])
    check("mutation: a missing report is exit 2, not a pass", code == 2)
check("mutation: an empty run has no score rather than a perfect one",
      mutation_survivors.summarize({"files": {}})["score"] is None)
with tempfile.TemporaryDirectory() as d:
    def mrun(name, text, *extra):
        p = os.path.join(d, name)
        with open(p, "w") as fh:
            fh.write(text)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return mutation_survivors.main([p, *extra])
    check("challenge: an empty mutmut listing is unreadable, exit 2", mrun("e.txt", "", "--mutmut") == 2)
    check("challenge: a Stryker JSON read as a mutmut listing is exit 2", mrun("s.txt", json.dumps(REPORT), "--mutmut") == 2)
    check("challenge: an empty object is not a report, exit 2", mrun("o.json", "{}") == 2)
    check("challenge: a list is not a report, exit 2 rather than a crash", mrun("l.json", "[]") == 2)
check("challenge: caught by type check counts as killed",
      mutation_survivors.summarize(mutation_survivors.from_mutmut("    a.x_f__mutmut_1: caught by type check\n"))["killed"] == 1)

# The listing mutmut 3.10 printed for a real run, two weak tests on a fee rule.
MUTMUT_RESULTS = """    fees.cancel.x_late_cancel_fee__mutmut_1: survived
    fees.cancel.x_late_cancel_fee__mutmut_2: survived
    fees.cancel.x_late_cancel_fee__mutmut_3: killed
    fees.cancel.x_late_cancel_fee__mutmut_4: survived
    fees.cancel.x_late_cancel_fee__mutmut_5: survived
    fees.cancel.x_late_cancel_fee__mutmut_6: killed
    fees.cancel.x_late_cancel_fee__mutmut_7: survived
    fees.cancel.x_late_cancel_fee__mutmut_8: survived
"""
mm = mutation_survivors.summarize(mutation_survivors.from_mutmut(MUTMUT_RESULTS))
check("mutmut: the listing is read, 2 of 8 killed, 6 survivors named",
      mm["killed"] == 2 and mm["valid"] == 8 and len(mm["survivors"]) == 6
      and mm["survivors"][0]["file"] == "fees.cancel"
      and mm["survivors"][0]["mutator"].endswith("mutmut_1"))
check("mutmut: no tests counts as a survivor, not as killed",
      mutation_survivors.summarize(mutation_survivors.from_mutmut("    a.x_f__mutmut_1: no tests\n"))["survived"] == 1)
check("mutmut: a warning line in the listing is not a mutant",
      mutation_survivors.from_mutmut("UserWarning: something: deprecated\n") == {"files": {}})

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
