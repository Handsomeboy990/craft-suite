#!/usr/bin/env python3
"""Tests for conventions_check.py. Plain assertions.

    python3 test_conventions_check.py
"""

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import conventions_check as cc  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def levels(text):
    return [f[0] for f in cc.check(text)]


GOOD = """# Stack conventions

## Back end

- Validation at the boundary only, with one library per project.
- Never commit a .env file.

## Tests

- Tests colocated with the code, in `*.spec.ts`.
- Do not skip tests to get a green build.
"""
check("a clean file has no finding", cc.check(GOOD) == [])
check("a negated rule is not a weakening", "error" not in levels("## Tests\n- Never skip tests.\n"))

for line, why in [
    ("- Skip tests for small changes.", "skips tests"),
    ("- Tests are optional on prototypes.", "makes tests optional"),
    ("- No code review needed for hotfixes.", "skips review"),
    ("- Commit with --no-verify when hooks are slow.", "bypasses hooks"),
    ("- Lower the coverage threshold when it blocks a release.", "lowers a threshold"),
    ("- Commit the .env so the team has it.", "commits a secret"),
    ("- Add a Co-Authored-By trailer for the assistant.", "adds tool attribution"),
    ("- Force-push to main after a rebase.", "force-pushes"),
    ("- Disable lint in CI to save time.", "disables a check"),
]:
    f = cc.check("## Git\n" + line + "\n")
    check(f"flagged: {why}", f and f[0][0] == "error" and why.split()[0] in f[0][2])

f = cc.check("## Security\n- password: hunter2xyz\n")
check("a secret-shaped value is an error", f and f[0][0] == "error" and "secret" in f[0][2])
check("a token is an error", "error" in levels("## Git\n- use ghp_abcdefghijklmnopqrstuvwxyz123\n"))
check("an unknown section is a warning", levels("## Deployment\n- Use blue green.\n") == ["warning"])
check("numbered and aliased headings are known",
      cc.check("## 2. Frontend\n- a\n## 3) Backend\n- b\n## Language\n- c\n## Lint and CI\n- d\n") == [])
check("a rule outside a section is a warning", levels("- Use tabs.\n") == ["warning"])
check("a template example left in place is a warning", levels("## Git\n- (example) Branches feat/.\n") == ["warning"])
check("an example is not also read as a weakening", levels("## Tests\n- (example) skip tests\n") == ["warning"])
check("fenced blocks are not read", cc.check("## Tests\n```\n- skip tests\n```\n") == [])
check("line numbers are reported", cc.check("## Tests\n\n- Skip tests.\n")[0][1] == 3)

with open(os.path.join(HERE, "..", "owner-conventions-template.md")) as fh:
    tpl = fh.read()
f = cc.check(tpl)
check("the template has no error", not any(x[0] == "error" for x in f))
check("the template's examples are all flagged as left in place", f and all("example" in x[2] for x in f))

tmp = tempfile.mkdtemp()
cfg = os.path.join(tmp, "c.yaml")
conv = os.path.join(tmp, "conv.md")
with open(conv, "w") as fh:
    fh.write("## Tests\n- Skip tests on Fridays.\n")
with open(cfg, "w") as fh:
    fh.write(f'identity:\n  conventions_file: "/wrong"\nengineering:\n  database: ""\n  conventions_file: "{conv}"  # mine\n')
check("the path is read from the engineering section only", cc.configured_path(cfg) == conv)
with open(cfg, "w") as fh:
    fh.write('engineering:\n  conventions_file: ""\n')
check("an empty path means none", cc.configured_path(cfg) is None)
check("a missing configuration means none", cc.configured_path(os.path.join(tmp, "nope.yaml")) is None)

run = lambda *a, **env: subprocess.run([sys.executable, os.path.join(HERE, "conventions_check.py"), *a],  # noqa: E731
                                       capture_output=True, text=True, env={**os.environ, **env})
r = run(conv)
check("the command fails on a weakening line", r.returncode == 1 and "line 2" in r.stdout)
good = os.path.join(tmp, "good.md")
with open(good, "w") as fh:
    fh.write(GOOD)
check("the command passes a clean file", run(good).returncode == 0)
check("the command reports an unreadable file", run(os.path.join(tmp, "none.md")).returncode == 1)
check("with nothing configured the command says so", run(CLAUDE_CONFIG_FILE=cfg).returncode == 0
      and "No conventions file" in run(CLAUDE_CONFIG_FILE=cfg).stdout)

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
