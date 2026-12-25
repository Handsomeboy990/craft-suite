#!/usr/bin/env python3
"""Sort discovered libraries and templates into shortlist, caution, reject or
unverified, from facts observed at their registries, never from reputation.

    candidate_health.py CANDIDATES.json            table
    candidate_health.py CANDIDATES.json --json     machine-readable

The file:

{
  "observed": "2026-12-25",
  "policy": {"allowed_licences": ["MIT", "Apache-2.0", "BSD-3-Clause"],
             "stale_months": 12},
  "candidates": [
    {"name": "pkg", "kind": "library", "source": "https://registry...",
     "version": "2.1.0", "licence": "MIT", "last_release": "2026-09-01",
     "releases_last_year": 6, "maintainers": 3, "archived": false,
     "deprecated": false, "open_advisories": 0}
  ]
}

reject      archived; deprecated; a licence outside the allowed list; an
            open advisory against the version that would be used
unverified  any required fact missing, or no source; never shortlisted
caution     no release within stale_months; a single maintainer; no
            release in the last year
shortlist   none of the above

Exit 1 on an invalid file: no observation date, no policy licences, a
candidate without a name, a date that does not parse.
"""

import datetime
import json
import sys

REQUIRED = ["source", "version", "licence", "last_release", "releases_last_year",
            "maintainers", "archived", "deprecated", "open_advisories"]


class Invalid(Exception):
    pass


def parse_date(value, what):
    try:
        return datetime.date.fromisoformat(str(value))
    except ValueError:
        raise Invalid(f"{what}: '{value}' is not a date YYYY-MM-DD")


def months_between(earlier, later):
    return (later.year - earlier.year) * 12 + (later.month - earlier.month) - (later.day < earlier.day)


def assess(data):
    if not isinstance(data, dict):
        raise Invalid("the file must be an object")
    observed = parse_date(data.get("observed", ""), "observed")
    policy = data.get("policy") or {}
    allowed = policy.get("allowed_licences")
    if not allowed:
        raise Invalid("policy.allowed_licences is required")
    stale = policy.get("stale_months", 12)
    if not isinstance(stale, int) or stale < 1:
        raise Invalid("policy.stale_months must be a positive integer")
    results = []
    seen = set()
    for c in data.get("candidates") or []:
        name = c.get("name")
        if not name:
            raise Invalid("a candidate has no name")
        if name in seen:
            raise Invalid(f"candidate {name} is listed twice")
        seen.add(name)
        missing = [f for f in REQUIRED if c.get(f) is None or c.get(f) == ""]
        reasons, cautions = [], []
        if c.get("archived") is True:
            reasons.append("archived")
        if c.get("deprecated") is True:
            reasons.append("deprecated")
        if c.get("licence") and c["licence"] not in allowed:
            reasons.append(f"licence {c['licence']} not in the allowed list")
        if isinstance(c.get("open_advisories"), int) and c["open_advisories"] > 0:
            reasons.append(f"{c['open_advisories']} open advisories against {c.get('version')}")
        if c.get("last_release"):
            last = parse_date(c["last_release"], f"{name}.last_release")
            if last > observed:
                raise Invalid(f"{name}: last_release is after the observation date")
            if months_between(last, observed) >= stale:
                cautions.append(f"no release for {months_between(last, observed)} months")
        if c.get("maintainers") == 1:
            cautions.append("a single maintainer")
        if c.get("releases_last_year") == 0:
            cautions.append("no release in the last year")
        if reasons:
            verdict = "reject"
        elif missing:
            verdict = "unverified"
        elif cautions:
            verdict = "caution"
        else:
            verdict = "shortlist"
        results.append({"name": name, "kind": c.get("kind", ""), "verdict": verdict,
                        "reasons": reasons, "cautions": cautions, "missing": missing})
    order = {"shortlist": 0, "caution": 1, "unverified": 2, "reject": 3}
    results.sort(key=lambda r: (order[r["verdict"]], r["name"]))
    return {"observed": str(observed), "results": results}


def render(out):
    lines = [f"Observed: {out['observed']}"]
    for r in out["results"]:
        detail = "; ".join(r["reasons"] + r["cautions"] + [f"missing {m}" for m in r["missing"]])
        lines.append(f"{r['verdict']:<11} {r['name']}" + (f"  ({detail})" if detail else ""))
    return "\n".join(lines)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as fh:
            out = assess(json.load(fh))
    except (OSError, json.JSONDecodeError) as e:
        print(f"cannot read {argv[0]}: {e}")
        return 1
    except Invalid as e:
        print("invalid file: " + str(e))
        return 1
    print(json.dumps(out, indent=2) if "--json" in argv else render(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
