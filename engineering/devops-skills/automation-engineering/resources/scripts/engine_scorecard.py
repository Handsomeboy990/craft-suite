#!/usr/bin/env python3
"""Rank automation engines, or any candidates, against weighted criteria and
hard constraints, from evidence only.

    engine_scorecard.py SCORECARD.json            human-readable ranking
    engine_scorecard.py SCORECARD.json --json     machine-readable result

The file:

{
  "decision": "which engine runs the clinic's reminders",
  "date": "2026-12-25",
  "constraints": [{"id": "self_hosted", "label": "runs on our server"}],
  "criteria":    [{"id": "ops_cost", "label": "operating effort", "weight": 3}],
  "candidates": [
    {"name": "engine-a",
     "constraints": {"self_hosted": {"value": true, "source": "https://..."}},
     "scores": {"ops_cost": {"score": 4, "evidence": "measured: ..."}}}
  ]
}

Rules enforced, exit 1 on any breach: a date; at least one criterion; weights
are positive integers; every candidate scores every criterion, 0 to 5, with
non-empty evidence; every constraint fact is true or false with a source, or
is absent. A candidate that fails a constraint is eliminated; one with a
constraint fact absent is set aside as unverified and never ranked as a
recommendation. The weighted score is the percentage of the maximum. When the
top two ranked are within five points, the result says the scores do not
decide and the owner must.
"""

import json
import sys

CLOSE = 5.0


class Invalid(Exception):
    pass


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        raise Invalid(f"cannot read {path}: {e}")


def validate(card):
    errors = []
    if not isinstance(card, dict):
        raise Invalid("the scorecard must be an object")
    if not str(card.get("date", "")).strip():
        errors.append("the scorecard has no date")
    criteria = card.get("criteria") or []
    constraints = card.get("constraints") or []
    candidates = card.get("candidates") or []
    if not criteria:
        errors.append("no criteria")
    if not candidates:
        errors.append("no candidates")
    ids = set()
    for c in criteria:
        cid = c.get("id")
        if not cid:
            errors.append("a criterion has no id")
            continue
        if cid in ids:
            errors.append(f"criterion {cid} is listed twice")
        ids.add(cid)
        w = c.get("weight")
        if not isinstance(w, int) or isinstance(w, bool) or w < 1:
            errors.append(f"criterion {cid}: weight must be a positive integer")
    kids = [k.get("id") for k in constraints]
    if any(not k for k in kids):
        errors.append("a constraint has no id")
    names = set()
    for cand in candidates:
        name = cand.get("name")
        if not name:
            errors.append("a candidate has no name")
            continue
        if name in names:
            errors.append(f"candidate {name} is listed twice")
        names.add(name)
        scores = cand.get("scores") or {}
        for cid in ids:
            s = scores.get(cid)
            if not isinstance(s, dict):
                errors.append(f"{name}: no score for {cid}")
                continue
            v = s.get("score")
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 5:
                errors.append(f"{name}: score for {cid} must be between 0 and 5")
            if not str(s.get("evidence", "")).strip():
                errors.append(f"{name}: score for {cid} has no evidence")
        for extra in set(scores) - ids:
            errors.append(f"{name}: score for unknown criterion {extra}")
        facts = cand.get("constraints") or {}
        for kid, f in facts.items():
            if kid not in kids:
                errors.append(f"{name}: fact for unknown constraint {kid}")
                continue
            if not isinstance(f, dict) or not isinstance(f.get("value"), bool):
                errors.append(f"{name}: constraint {kid} must be true or false")
            elif not str(f.get("source", "")).strip():
                errors.append(f"{name}: constraint {kid} has no source")
    if errors:
        raise Invalid("\n".join(errors))


def rank(card):
    validate(card)
    criteria = card["criteria"]
    kids = [k["id"] for k in card.get("constraints") or []]
    maximum = sum(c["weight"] * 5 for c in criteria)
    ranked, eliminated, unverified = [], [], []
    for cand in card["candidates"]:
        facts = cand.get("constraints") or {}
        failed = [k for k in kids if k in facts and facts[k]["value"] is False]
        missing = [k for k in kids if k not in facts]
        total = sum(c["weight"] * cand["scores"][c["id"]]["score"] for c in criteria)
        entry = {"name": cand["name"], "score": round(100.0 * total / maximum, 1)}
        if failed:
            eliminated.append(dict(entry, failed=failed))
        elif missing:
            unverified.append(dict(entry, missing=missing))
        else:
            ranked.append(entry)
    ranked.sort(key=lambda e: (-e["score"], e["name"]))
    decided = len(ranked) < 2 or ranked[0]["score"] - ranked[1]["score"] > CLOSE
    return {"decision": card.get("decision", ""), "date": card["date"],
            "ranked": ranked, "eliminated": eliminated, "unverified": unverified,
            "decided": decided}


def render(result):
    out = [f"Decision: {result['decision']}", f"Evidence dated: {result['date']}", ""]
    if result["ranked"]:
        out.append("Ranked, every constraint met:")
        for i, e in enumerate(result["ranked"], 1):
            out.append(f"  {i}. {e['name']}  {e['score']}")
    else:
        out.append("No candidate meets every constraint.")
    for e in result["eliminated"]:
        out.append(f"Eliminated: {e['name']}, fails {', '.join(e['failed'])}")
    for e in result["unverified"]:
        out.append(f"Not ranked, unverified: {e['name']}, no sourced fact for {', '.join(e['missing'])}")
    if not result["decided"]:
        out.append(f"The top two are within {CLOSE:g} points: the scores do not decide; the owner does.")
    return "\n".join(out)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    try:
        result = rank(load(argv[0]))
    except Invalid as e:
        print("invalid scorecard:\n" + str(e))
        return 1
    print(json.dumps(result, indent=2) if "--json" in argv else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
