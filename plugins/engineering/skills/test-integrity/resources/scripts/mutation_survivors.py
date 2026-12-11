#!/usr/bin/env python3
"""List the mutants a test suite let survive, from a mutation report.

Reads the mutation-testing-elements JSON schema, which StrykerJS, Stryker.NET
and Infection write (Stryker: the "json" reporter, reports/mutation/mutation.json
by default). Survivors are the finding; the score is printed for context and
is never a target.

    python3 mutation_survivors.py reports/mutation/mutation.json
    python3 mutation_survivors.py reports/mutation/mutation.json --json
    mutmut results --all true > mutmut-results.txt
    python3 mutation_survivors.py --mutmut mutmut-results.txt

mutmut 3 writes no such report; its `results --all true` listing is read
instead, one mutant per line, and the mutant's name stands for its place
(`mutmut show <name>` prints the diff).

Exit status: 0 when no mutant survived, 1 when at least one did, 2 when the
report cannot be read. A survivor is either killed by a new or sharper test or
recorded as a known gap with its reason; the exit status makes it impossible to
miss, not forbidden.
"""
import argparse
import json
import re
import sys
from pathlib import Path

KILLED = {"Killed", "Timeout"}
SURVIVED = {"Survived", "NoCoverage"}
# mutmut 3 statuses, mapped onto the same two families.
MUTMUT_STATUS = {"killed": "Killed", "timeout": "Timeout", "survived": "Survived",
                 "caught by type check": "Killed",
                 "no tests": "NoCoverage", "suspicious": "Suspicious", "skipped": "Ignored",
                 "not checked": "Pending", "segfault": "RuntimeError"}
MUTMUT_LINE = re.compile(r"^\s*(\S+):\s+([a-z][a-z ]*)\s*$")


def from_mutmut(text):
    """The mutmut results listing as a report with one pseudo-file per module."""
    files = {}
    for line in text.splitlines():
        m = MUTMUT_LINE.match(line)
        if not m:
            continue
        name, status = m.group(1), m.group(2).strip()
        module = name.split(".x_")[0] if ".x_" in name else name.rsplit(".", 1)[0]
        files.setdefault(module, {"mutants": []})["mutants"].append({
            "mutatorName": name, "status": MUTMUT_STATUS.get(status, status),
            "replacement": f"mutmut show {name}"})
    return {"files": files}


def summarize(report):
    counts = {}
    survivors = []
    for file, info in sorted((report.get("files") or {}).items()):
        for m in info.get("mutants", []):
            status = m.get("status", "Unknown")
            counts[status] = counts.get(status, 0) + 1
            if status in SURVIVED:
                start = (m.get("location") or {}).get("start") or {}
                survivors.append({
                    "file": file,
                    "line": start.get("line"),
                    "mutator": m.get("mutatorName"),
                    "status": status,
                    "replacement": str(m.get("replacement", ""))[:80],
                })
    killed = sum(counts.get(s, 0) for s in KILLED)
    survived = sum(counts.get(s, 0) for s in SURVIVED)
    valid = killed + survived
    survivors.sort(key=lambda s: (s["file"], s["line"] or 0))
    return {
        "killed": killed,
        "survived": survived,
        "valid": valid,
        "score": round(100 * killed / valid, 1) if valid else None,
        "counts": dict(sorted(counts.items())),
        "survivors": survivors,
    }


def to_markdown(s):
    score = "n/a" if s["score"] is None else f"{s['score']:g}%"
    lines = [f"Mutation: {s['killed']} of {s['valid']} killed ({score}); "
             + ", ".join(f"{k} {v}" for k, v in s["counts"].items())]
    if s["survivors"]:
        lines += ["", "| Place | Mutator | Status | Replacement |", "|---|---|---|---|"]
        for m in s["survivors"]:
            repl = m["replacement"].replace("|", "\\|").replace("\n", " ")
            place = f"{m['file']}:{m['line']}" if m["line"] is not None else m["mutator"]
            lines.append(f"| `{place}` | {m['mutator']} | {m['status']} | `{repl}` |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report", help="mutation-testing-elements JSON report, or with --mutmut the results listing")
    ap.add_argument("--mutmut", action="store_true", help="read `mutmut results --all true` output")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = Path(a.report).read_text()
        report = from_mutmut(text) if a.mutmut else json.loads(text)
    except (OSError, ValueError) as e:
        print(f"mutation_survivors: cannot read {a.report}: {e}", file=sys.stderr)
        return 2
    if not isinstance(report, dict) or not isinstance(report.get("files"), dict):
        print(f"mutation_survivors: {a.report} is not a mutation report", file=sys.stderr)
        return 2
    s = summarize(report)
    if not s["counts"]:
        print(f"mutation_survivors: no mutant found in {a.report}; nothing was read, nothing passes",
              file=sys.stderr)
        return 2
    print(json.dumps(s, indent=2) if a.json else to_markdown(s))
    return 1 if s["survivors"] else 0


if __name__ == "__main__":
    sys.exit(main())
