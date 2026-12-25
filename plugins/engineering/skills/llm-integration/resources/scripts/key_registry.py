#!/usr/bin/env python3
"""A bring-your-own-key registry: provider keys the user supplies, in one file
only its owner can read.

    key_registry.py check  PATH
    key_registry.py list   PATH
    key_registry.py add    PATH --provider NAME --label NAME   (key read from stdin)
    key_registry.py remove PATH --provider NAME --label NAME

The file is JSON: {"keys": [{"provider", "label", "key", "added"}]}.

check refuses, with exit 1: a link, a file another user owns, any permission
for group or others (0600 or stricter only), a directory others can write, a
file inside a git working tree, malformed JSON, an empty key, a duplicate
provider and label. A key is never printed: list and every message show only
its last four characters. add reads the key from standard input, never from
an argument, since arguments are visible to every process on the machine, and
writes the file atomically with mode 0600 from the first byte.
"""

import argparse
import datetime
import json
import os
import stat
import subprocess
import sys
import tempfile


def redact(key):
    return "..." + key[-4:] if len(key) > 8 else "...."


def inside_git(path):
    folder = os.path.dirname(os.path.abspath(path))
    try:
        r = subprocess.run(["git", "-C", folder, "rev-parse", "--is-inside-work-tree"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0 and r.stdout.strip() == "true"


def problems(path):
    """Every reason the registry may not be used, as sentences; empty when sound."""
    found = []
    if os.path.islink(path):
        return ["the registry is a link; it must be a regular file"]
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return ["the registry does not exist"]
    if not stat.S_ISREG(st.st_mode):
        return ["the registry is not a regular file"]
    if st.st_uid != os.getuid():
        found.append("the registry belongs to another user")
    if st.st_mode & 0o077:
        found.append(f"mode {stat.S_IMODE(st.st_mode):04o} lets others read or write it; chmod 600")
    parent = os.stat(os.path.dirname(os.path.abspath(path)))
    if parent.st_mode & 0o002:
        found.append("its directory can be written by anyone")
    if inside_git(path):
        found.append("it is inside a git working tree; keep it outside any repository")
    try:
        data = load(path)
    except ValueError as e:
        found.append(str(e))
        return found
    seen = set()
    for i, entry in enumerate(data["keys"], 1):
        for field in ("provider", "label", "key", "added"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                found.append(f"entry {i}: {field} missing or empty")
        pair = (entry.get("provider"), entry.get("label"))
        if pair in seen:
            found.append(f"entry {i}: duplicate provider and label {pair[0]}/{pair[1]}")
        seen.add(pair)
    return found


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError:
        raise ValueError("the registry is not valid JSON")
    if not isinstance(data, dict) or not isinstance(data.get("keys"), list) \
            or not all(isinstance(e, dict) for e in data["keys"]):
        raise ValueError('the registry must be {"keys": [ {...}, ... ]}')
    return data


def save(path, data):
    """Atomic write, mode 0600 from creation, never readable by others mid-write."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".keys.")
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("command", choices=["check", "list", "add", "remove"])
    p.add_argument("path")
    p.add_argument("--provider")
    p.add_argument("--label")
    a = p.parse_args(argv)

    if a.command == "add" and not os.path.exists(a.path):
        if inside_git(a.path):
            print("refused: the path is inside a git working tree")
            return 1
        save(a.path, {"keys": []})

    found = problems(a.path)
    if found:
        for f in found:
            print("refused: " + f)
        return 1

    data = load(a.path)
    if a.command == "check":
        print(f"sound: {len(data['keys'])} keys")
        return 0
    if a.command == "list":
        for e in data["keys"]:
            print(f"{e['provider']}\t{e['label']}\t{redact(e['key'])}\tadded {e['added']}")
        return 0

    if not a.provider or not a.label:
        print("refused: --provider and --label are required")
        return 1
    if a.command == "add":
        key = sys.stdin.readline().strip()
        if not key:
            print("refused: no key on standard input")
            return 1
        if any(e["provider"] == a.provider and e["label"] == a.label for e in data["keys"]):
            print(f"refused: {a.provider}/{a.label} exists; remove it first")
            return 1
        data["keys"].append({"provider": a.provider, "label": a.label, "key": key,
                             "added": datetime.date.today().isoformat()})
        save(a.path, data)
        print(f"added {a.provider}/{a.label} {redact(key)}")
        return 0
    before = len(data["keys"])
    data["keys"] = [e for e in data["keys"] if (e["provider"], e["label"]) != (a.provider, a.label)]
    if len(data["keys"]) == before:
        print(f"refused: {a.provider}/{a.label} is not in the registry")
        return 1
    save(a.path, data)
    print(f"removed {a.provider}/{a.label}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
