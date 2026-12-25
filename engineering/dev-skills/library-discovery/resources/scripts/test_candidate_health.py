#!/usr/bin/env python3
"""Tests for candidate_health.py. Plain assertions, no network.

    python3 test_candidate_health.py
"""

import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import candidate_health as ch  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


GOOD = {"name": "good", "kind": "library", "source": "https://registry.example/good",
        "version": "2.0.0", "licence": "MIT", "last_release": "2026-11-01",
        "releases_last_year": 6, "maintainers": 3, "archived": False,
        "deprecated": False, "open_advisories": 0}


def data(*cands, **policy):
    p = {"allowed_licences": ["MIT", "Apache-2.0"], "stale_months": 12}
    p.update(policy)
    return {"observed": "2026-12-25", "policy": p, "candidates": list(cands)}


def one(**changes):
    c = copy.deepcopy(GOOD)
    c.update(changes)
    return ch.assess(data(c))["results"][0]


def invalid(d, fragment):
    try:
        ch.assess(d)
    except ch.Invalid as e:
        return fragment in str(e)
    return False


check("a healthy candidate is shortlisted", one()["verdict"] == "shortlist")
check("archived is rejected", one(archived=True)["verdict"] == "reject")
check("deprecated is rejected", one(deprecated=True)["verdict"] == "reject")
r = one(licence="GPL-3.0-only")
check("a licence outside the list is rejected", r["verdict"] == "reject" and "GPL-3.0-only" in r["reasons"][0])
r = one(open_advisories=2)
check("an open advisory is rejected, naming the version", r["verdict"] == "reject" and "2.0.0" in r["reasons"][0])
r = one(last_release="2025-11-30")
check("thirteen months without a release is a caution", r["verdict"] == "caution" and "12 months" in r["cautions"][0])
check("eleven months is not stale", one(last_release="2026-01-26")["verdict"] == "shortlist")
check("a single maintainer is a caution", one(maintainers=1)["verdict"] == "caution")
check("no release in the last year is a caution", one(releases_last_year=0)["verdict"] == "caution")
r = one(licence="")
check("a missing licence is unverified, never shortlisted", r["verdict"] == "unverified" and "licence" in r["missing"])
check("a missing source is unverified", one(source=None)["verdict"] == "unverified")
check("a missing advisory count is unverified", one(open_advisories=None)["verdict"] == "unverified")
check("a reject outranks missing facts", one(archived=True, licence="")["verdict"] == "reject")
check("the stale threshold follows the policy", ch.assess(data(dict(GOOD, last_release="2026-05-01"), stale_months=6))["results"][0]["verdict"] == "caution")

out = ch.assess(data(dict(GOOD, name="b", archived=True), dict(GOOD, name="a", maintainers=1), dict(GOOD, name="c")))
check("results are ordered shortlist, caution, reject", [r["name"] for r in out["results"]] == ["c", "a", "b"])

check("no observation date is refused", invalid({"policy": {"allowed_licences": ["MIT"]}, "candidates": []}, "observed"))
check("no allowed licences is refused", invalid({"observed": "2026-12-25", "policy": {}, "candidates": []}, "allowed_licences"))
check("a bad date is refused", invalid(data(dict(GOOD, last_release="last week")), "not a date"))
check("a release after the observation is refused", invalid(data(dict(GOOD, last_release="2027-01-02")), "after the observation"))
check("a nameless candidate is refused", invalid(data(dict(GOOD, name="")), "no name"))
check("a duplicate candidate is refused", invalid(data(GOOD, GOOD), "listed twice"))
check("a zero stale threshold is refused", invalid(data(GOOD, stale_months=0), "positive integer"))

with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "c.json")
    with open(p, "w") as fh:
        json.dump(data(GOOD, dict(GOOD, name="old", archived=True)), fh)
    r = subprocess.run([sys.executable, os.path.join(HERE, "candidate_health.py"), p], capture_output=True, text=True)
    check("the command prints the verdicts", r.returncode == 0 and "shortlist   good" in r.stdout and "reject      old" in r.stdout)
    with open(p, "w") as fh:
        json.dump({"policy": {}}, fh)
    r = subprocess.run([sys.executable, os.path.join(HERE, "candidate_health.py"), p], capture_output=True, text=True)
    check("an invalid file exits 1", r.returncode == 1)

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
