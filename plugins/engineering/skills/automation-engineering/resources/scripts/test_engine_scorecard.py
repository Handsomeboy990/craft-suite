#!/usr/bin/env python3
"""Tests for engine_scorecard.py. Plain assertions, no network.

    python3 test_engine_scorecard.py
"""

import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine_scorecard as es  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def score(v, ev="observed"):
    return {"score": v, "evidence": ev}


BASE = {
    "decision": "test", "date": "2026-12-25",
    "constraints": [{"id": "self_hosted"}],
    "criteria": [{"id": "a", "weight": 3}, {"id": "b", "weight": 1}],
    "candidates": [
        {"name": "x", "constraints": {"self_hosted": {"value": True, "source": "s"}},
         "scores": {"a": score(5), "b": score(1)}},
        {"name": "y", "constraints": {"self_hosted": {"value": True, "source": "s"}},
         "scores": {"a": score(2), "b": score(5)}},
        {"name": "z", "constraints": {"self_hosted": {"value": False, "source": "s"}},
         "scores": {"a": score(5), "b": score(5)}},
        {"name": "w", "constraints": {},
         "scores": {"a": score(5), "b": score(5)}},
    ],
}


def card(**changes):
    c = copy.deepcopy(BASE)
    for k, v in changes.items():
        c[k] = v
    return c


def invalid(c, fragment):
    try:
        es.rank(c)
    except es.Invalid as e:
        return fragment in str(e)
    return False


r = es.rank(card())
check("weighted score is a percentage of the maximum", r["ranked"][0] == {"name": "x", "score": 80.0})
check("the second is scored with the same weights", r["ranked"][1]["score"] == 55.0)
check("ranking is by score, highest first", [e["name"] for e in r["ranked"]] == ["x", "y"])
check("a failed constraint eliminates, whatever the score", [e["name"] for e in r["eliminated"]] == ["z"])
check("the eliminated entry names the constraint", r["eliminated"][0]["failed"] == ["self_hosted"])
check("an absent fact sets the candidate aside", [e["name"] for e in r["unverified"]] == ["w"])
check("an unverified candidate is never ranked", "w" not in [e["name"] for e in r["ranked"]])
check("a clear margin decides", r["decided"] is True)

c = card()
c["candidates"][1]["scores"]["a"] = score(4)
c["candidates"][1]["scores"]["b"] = score(4)
r = es.rank(c)
check("within five points the scores do not decide", r["decided"] is False)
check("the render says the owner decides", "the owner does" in es.render(r))

c = card()
c["candidates"] = c["candidates"][2:]
r = es.rank(c)
check("no candidate meeting every constraint is said", "No candidate meets every constraint" in es.render(r))

check("a missing date is refused", invalid(card(date=""), "no date"))
check("no criteria is refused", invalid(card(criteria=[]), "no criteria"))
check("a zero weight is refused", invalid(card(criteria=[{"id": "a", "weight": 0}, {"id": "b", "weight": 1}]), "positive integer"))
check("a fractional weight is refused", invalid(card(criteria=[{"id": "a", "weight": 1.5}, {"id": "b", "weight": 1}]), "positive integer"))
check("a duplicate criterion is refused", invalid(card(criteria=[{"id": "a", "weight": 1}, {"id": "a", "weight": 1}]), "listed twice"))
c = card(); del c["candidates"][0]["scores"]["b"]
check("a missing score is refused", invalid(c, "x: no score for b"))
c = card(); c["candidates"][0]["scores"]["a"] = score(6)
check("a score above five is refused", invalid(c, "between 0 and 5"))
c = card(); c["candidates"][0]["scores"]["a"] = score(True)
check("a boolean score is refused", invalid(c, "between 0 and 5"))
c = card(); c["candidates"][0]["scores"]["a"] = score(4, "  ")
check("a score without evidence is refused", invalid(c, "has no evidence"))
c = card(); c["candidates"][0]["scores"]["q"] = score(1)
check("a score for an unknown criterion is refused", invalid(c, "unknown criterion"))
c = card(); c["candidates"][0]["constraints"]["self_hosted"] = {"value": "yes", "source": "s"}
check("a non-boolean fact is refused", invalid(c, "true or false"))
c = card(); c["candidates"][0]["constraints"]["self_hosted"] = {"value": True, "source": ""}
check("a fact without source is refused", invalid(c, "has no source"))
c = card(); c["candidates"].append(copy.deepcopy(c["candidates"][0]))
check("a duplicate candidate is refused", invalid(c, "listed twice"))

with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "card.json")
    with open(p, "w") as fh:
        json.dump(card(), fh)
    out = subprocess.run([sys.executable, os.path.join(HERE, "engine_scorecard.py"), p], capture_output=True, text=True)
    check("the command ranks a valid file", out.returncode == 0 and "1. x  80.0" in out.stdout)
    j = subprocess.run([sys.executable, os.path.join(HERE, "engine_scorecard.py"), p, "--json"], capture_output=True, text=True)
    check("--json returns the result", json.loads(j.stdout)["ranked"][0]["name"] == "x")
    with open(p, "w") as fh:
        json.dump(card(date=""), fh)
    bad = subprocess.run([sys.executable, os.path.join(HERE, "engine_scorecard.py"), p], capture_output=True, text=True)
    check("an invalid file exits 1", bad.returncode == 1 and "no date" in bad.stdout)

example = os.path.join(HERE, "..", "scorecard-example.json")
if os.path.exists(example):
    check("the shipped example is valid", es.rank(es.load(example))["date"] != "")

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
