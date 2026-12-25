#!/usr/bin/env python3
"""Tests for key_registry.py. Plain assertions, temporary folders outside any
repository, fake keys only.

    python3 test_key_registry.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "key_registry.py")
sys.path.insert(0, HERE)
import key_registry as kr  # noqa: E402

PASS = FAIL = 0
FAKE = "fake-key-for-tests-0000-wxyz"


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def run(*args, stdin=""):
    return subprocess.run([sys.executable, SCRIPT, *args], input=stdin,
                          capture_output=True, text=True)


def folder():
    d = tempfile.mkdtemp()
    os.chmod(d, 0o700)
    return d


def write(path, data, mode=0o600):
    with open(path, "w") as fh:
        json.dump(data, fh)
    os.chmod(path, mode)


ENTRY = {"provider": "anthropic", "label": "personal", "key": FAKE, "added": "2026-12-25"}

# A sound registry.
d = folder()
reg = os.path.join(d, "keys.json")
write(reg, {"keys": [ENTRY]})
check("a sound registry has no problem", kr.problems(reg) == [])
r = run("check", reg)
check("check passes a sound registry", r.returncode == 0 and "sound: 1 keys" in r.stdout)

# Never print a key.
r = run("list", reg)
check("list shows the redacted key", "...wxyz" in r.stdout)
check("list never shows the key", FAKE not in r.stdout)
check("redact keeps only the last four", kr.redact(FAKE) == "...wxyz")
check("a short key is fully masked", kr.redact("abcd") == "....")

# Permissions.
os.chmod(reg, 0o644)
r = run("check", reg)
check("group or other read is refused", r.returncode == 1 and "chmod 600" in r.stdout)
check("the refusal does not print the key", FAKE not in r.stdout)
os.chmod(reg, 0o640)
check("group read alone is refused", any("chmod 600" in p for p in kr.problems(reg)))
os.chmod(reg, 0o400)
check("0400 is accepted", kr.problems(reg) == [])
os.chmod(reg, 0o600)

# A link is refused.
link = os.path.join(d, "link.json")
os.symlink(reg, link)
check("a link is refused", "link" in kr.problems(link)[0])

# A directory anyone can write.
w = folder()
os.chmod(w, 0o777)
wreg = os.path.join(w, "keys.json")
write(wreg, {"keys": [ENTRY]})
check("a world-writable directory is refused", any("anyone" in p for p in kr.problems(wreg)))
os.chmod(w, 0o700)

# Inside a git working tree.
g = folder()
subprocess.run(["git", "init", "-q", g], check=True)
greg = os.path.join(g, "keys.json")
write(greg, {"keys": [ENTRY]})
check("a registry inside a repository is refused", any("git" in p for p in kr.problems(greg)))
r = run("add", os.path.join(g, "new.json"), "--provider", "x", "--label", "y", stdin=FAKE + "\n")
check("add refuses to create a registry inside a repository",
      r.returncode == 1 and not os.path.exists(os.path.join(g, "new.json")))

# Content.
write(reg, {"keys": [ENTRY, dict(ENTRY)]})
check("a duplicate provider and label is refused", any("duplicate" in p for p in kr.problems(reg)))
write(reg, {"keys": [dict(ENTRY, key=" ")]})
check("an empty key is refused", any("key missing or empty" in p for p in kr.problems(reg)))
write(reg, {"entries": []})
check("a wrong shape is refused", any("must be" in p for p in kr.problems(reg)))
with open(reg, "w") as fh:
    fh.write("{not json")
check("malformed JSON is refused", any("not valid JSON" in p for p in kr.problems(reg)))
check("a missing registry is reported", kr.problems(os.path.join(d, "absent.json")) == ["the registry does not exist"])

# add and remove.
n = folder()
nreg = os.path.join(n, "keys.json")
r = run("add", nreg, "--provider", "openai", "--label", "work", stdin=FAKE + "\n")
check("add creates the registry", r.returncode == 0 and os.path.exists(nreg))
check("a created registry is 0600", (os.stat(nreg).st_mode & 0o777) == 0o600)
check("add never echoes the key", FAKE not in r.stdout and "...wxyz" in r.stdout)
check("the added entry is stored with its date", kr.load(nreg)["keys"][0]["added"])
r = run("add", nreg, "--provider", "openai", "--label", "work", stdin="other-key-5678\n")
check("adding an existing pair is refused", r.returncode == 1 and len(kr.load(nreg)["keys"]) == 1)
r = run("add", nreg, "--provider", "openai", "--label", "second", stdin="\n")
check("add with no key on stdin is refused", r.returncode == 1)
os.chmod(nreg, 0o600)
r = run("remove", nreg, "--provider", "openai", "--label", "work")
check("remove takes the entry out", r.returncode == 0 and kr.load(nreg)["keys"] == [])
check("the file stays 0600 after a rewrite", (os.stat(nreg).st_mode & 0o777) == 0o600)
r = run("remove", nreg, "--provider", "openai", "--label", "work")
check("removing an absent entry is refused", r.returncode == 1)
r = run("add", nreg, "--provider", "openai")
check("add without a label is refused", r.returncode == 1)
check("no temporary file is left behind", [f for f in os.listdir(n) if f.startswith(".keys.")] == [])

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
