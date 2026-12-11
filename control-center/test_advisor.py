#!/usr/bin/env python3
"""Deterministic tests for the Token Optimization Advisor.

No test framework dependency: plain assertions, run with python3. Every fixture
is controlled input, so the advisor's output is predictable. The central
guarantee under test is that the advisor never invents a finding when the
evidence is insufficient, and that every finding carries the tokens at stake
under a named measure, with the action that addresses it.

    python3 control-center/test_advisor.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import advisor  # noqa: E402

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def session(**kw):
    """A session with empty evidence by default; override what a test needs."""
    ev = {
        "reads_total": 0, "reads_unique": 0, "repeated_reads": [],
        "edits_total": 0, "edits_unique": 0, "churned_files": [],
        "bash_total": 0, "repeated_bash": [],
        "output_max": 0, "output_median": 0, "large_outputs": 0,
    }
    ev.update(kw.pop("evidence", {}))
    s = {
        "id": kw.pop("id", "s1"), "project": kw.pop("project", "proj"),
        "messages": 0, "tool_types": 0, "cache_read": 0, "cache_creation": 0,
        "work_tokens": 0, "tokens_out": 0, "fresh_in": 0,
    }
    s.update(kw)
    s["evidence"] = ev
    return s


def analyze(sessions):
    return advisor.analyze({"usage": {"sessions": sessions}})


# 1. No data: nothing at stake, no score anywhere.
r = analyze([])
check("empty: available false", r["available"] is False)
check("empty: score null", r["score"] is None)
check("empty: no findings", r["findings_total"] == 0)

# 2. A clean session with real activity but no flagged pattern: no findings,
#    perfect score. The advisor does not invent.
clean = session(messages=20, tool_types=3, work_tokens=50000, tokens_out=20000,
                fresh_in=30000, cache_read=900000, cache_creation=100000,
                evidence={"reads_total": 4, "reads_unique": 4, "bash_total": 3})
r = analyze([clean])
check("clean: no score computed", r["score"] is None)
check("clean: no findings", r["findings_total"] == 0)

# 3. Insufficient evidence just below every threshold: still no findings.
just_below = session(
    messages=advisor.BROAD_MESSAGES - 1, tool_types=advisor.BROAD_TOOL_TYPES,
    cache_read=10, cache_creation=advisor.LOW_CACHE_MIN_CREATION - 1,
    evidence={
        "repeated_reads": [],  # a read count of 2 would not be listed by the reader
        "churned_files": [],
        "repeated_bash": [],
        "large_outputs": advisor.LARGE_OUTPUT_MIN - 1,
    })
r = analyze([just_below])
check("below-thresholds: no findings", r["findings_total"] == 0)
check("below-thresholds: no score computed", r["score"] is None)

# 4. Repeated exploration: a file read 6 times -> a medium finding.
rex = session(evidence={
    "reads_total": 10, "reads_unique": 3,
    "repeated_reads": [{"file": "a/b.py", "count": 6}],
})
r = analyze([rex])
cats = [f["category"] for f in r["session_reports"][0]["findings"]]
check("repeated-exploration raised", "repeated-exploration" in cats)
check("repeated-exploration medium at 6", r["session_reports"][0]["findings"][0]["severity"] == "medium")
check("repeated-exploration: no per-session score", "score" not in r["session_reports"][0])

# 5. Edit churn below medium threshold -> low, not medium.
churn = session(evidence={
    "edits_total": 5, "churned_files": [{"file": "x.js", "count": 5}],
})
r = analyze([churn])
f = r["session_reports"][0]["findings"][0]
check("edit-churn raised", f["category"] == "edit-churn")
check("edit-churn low at 5", f["severity"] == "low")
check("edit-churn: names its action and skill", f["action"] == {"key": "edit-in-place-after-a-plan", "skill": "token-optimization"})

# 6. Command repetition: 104 repeats -> medium.
cmd = session(evidence={
    "bash_total": 200, "repeated_bash": [{"signature": "cd /x", "count": 104}],
})
r = analyze([cmd])
f = r["session_reports"][0]["findings"][0]
check("command-repetition raised", f["category"] == "command-repetition")
check("command-repetition medium at 104", f["severity"] == "medium")

# 7. Large output is informational, never a fault, and only when >= threshold.
lo = session(evidence={"large_outputs": 5, "output_max": 12000, "output_median": 800})
r = analyze([lo])
f = r["session_reports"][0]["findings"][0]
check("large-output informational", f["severity"] == "informational")
check("large-output: at stake is the session work", f["at_stake"]["measure"] == "session-work")

# 8. Low cache reuse only when meaningful cache was created.
low_cache = session(cache_read=50000, cache_creation=1000000)  # ratio ~0.048
r = analyze([low_cache])
check("low-cache raised", any(f["category"] == "low-cache-reuse" for f in r["session_reports"][0]["findings"]))
tiny_cache = session(cache_read=10, cache_creation=100)  # below min creation
r = analyze([tiny_cache])
check("tiny-cache not raised", not any(f["category"] == "low-cache-reuse" for f in r["session_reports"][0]["findings"]))

# 9. Broad scope requires all three signals together.
broad = session(messages=200, tool_types=8,
                evidence={"reads_unique": 20, "edits_unique": 10})
r = analyze([broad])
check("broad-scope raised", any(f["category"] == "broad-scope" for f in r["session_reports"][0]["findings"]))
narrow = session(messages=200, tool_types=2,
                 evidence={"reads_unique": 20, "edits_unique": 10})
r = analyze([narrow])
check("narrow not broad", not any(f["category"] == "broad-scope" for f in r["session_reports"][0]["findings"]))

# 10. Cross-session: a project explored in 3 sessions with enough reads each.
sess = [session(id="a", project="p", evidence={"reads_total": 12}),
        session(id="b", project="p", evidence={"reads_total": 15}),
        session(id="c", project="p", evidence={"reads_total": 20})]
r = analyze(sess)
check("cross-session raised", any(f["category"] == "missing-project-context" for f in r["aggregate_findings"]))
# Only two sessions -> not raised.
r = analyze(sess[:2])
check("cross-session needs 3", not any(f["category"] == "missing-project-context" for f in r["aggregate_findings"]))

# 11. Determinism: same input, byte-identical output.
import json  # noqa: E402
a = json.dumps(analyze([rex, churn, cmd, lo, broad]), default=str, sort_keys=True)
b = json.dumps(analyze([rex, churn, cmd, lo, broad]), default=str, sort_keys=True)
check("deterministic output", a == b)

# 12. Score matches the documented formula for a multi-finding session.
multi = session(evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a", "count": 6}],  # medium -8
    "edits_total": 9, "churned_files": [{"file": "b", "count": 9}],                        # medium -8
    "large_outputs": 4, "output_max": 9000, "output_median": 700,                          # info -1
})
r = analyze([multi])
check("multi: three findings, one session counted once per pattern", len(r["session_reports"][0]["findings"]) == 3)

# 13. Score never negative, floored at 0.
many = {"reads_total": 10, "reads_unique": 1, "repeated_reads": [{"file": "a", "count": 20}]}
heavy = session(messages=300, tool_types=9, cache_read=1, cache_creation=2000000,
                evidence={
                    "reads_total": 40, "reads_unique": 30, "repeated_reads": [{"file": "a", "count": 20}],
                    "edits_total": 40, "edits_unique": 30, "churned_files": [{"file": "b", "count": 20}],
                    "bash_total": 300, "repeated_bash": [{"signature": "cd", "count": 100}],
                    "large_outputs": 10, "output_max": 20000, "output_median": 5000,
                })
r = analyze([heavy])
check("heavy: every finding has a stake, an action and a place", all("at_stake" in f and "action" in f and f["where"]["sessions"] == ["s1"] for f in r["session_reports"][0]["findings"]))


# Agent dispatch detections. Each test isolates one signal: work_tokens is kept
# high unless the light-session case is under test, and sidechain_records is
# kept non zero unless the missing-record case is under test.
def agents(total=0, by_agent=None, sidechain=1):
    return {"total": total, "by_agent": by_agent or [], "by_model": [],
            "sidechain_records": sidechain}


def cats(result):
    reports = result.get("session_reports") or []
    return [f["category"] for f in reports[0]["findings"]] if reports else []


def sev_of(result, category):
    for f in result["session_reports"][0]["findings"]:
        if f["category"] == category:
            return f["severity"]
    return None


# A session with no dispatch at all raises no agent finding, even when small.
r = analyze([session(work_tokens=1000)])
check("no agent finding without dispatches",
      not [c for c in cats(r) if c.startswith("agent-")
           or c == "dispatch-without-recorded-work"])

# Fan out fires at the threshold, low, and escalates to medium.
r = analyze([session(work_tokens=90000,
                     agent_dispatches=agents(5, [["qa-engineer", 5]]))])
check("fan-out raised at 5", "agent-fan-out" in cats(r))
check("fan-out is low at 5", sev_of(r, "agent-fan-out") == "low")

r = analyze([session(work_tokens=90000,
                     agent_dispatches=agents(9, [["qa-engineer", 9]]))])
check("fan-out is medium at 9", sev_of(r, "agent-fan-out") == "medium")

# Below the threshold the advisor stays silent.
r = analyze([session(work_tokens=90000,
                     agent_dispatches=agents(3, [["qa-engineer", 3]]))])
check("no fan-out below threshold", "agent-fan-out" not in cats(r))

# A dispatch in a session that produced little work is flagged; a substantial
# session with the same dispatch is not.
r = analyze([session(work_tokens=1000, agent_dispatches=agents(1, [["x", 1]]))])
check("light session flagged", "agent-on-light-session" in cats(r))
r = analyze([session(work_tokens=90000, agent_dispatches=agents(1, [["x", 1]]))])
check("substantial session not flagged", "agent-on-light-session" not in cats(r))

# Dispatches with no transcript record are informational; with records, silent.
r = analyze([session(work_tokens=90000,
                     agent_dispatches=agents(2, [["x", 2]], sidechain=0))])
check("missing dispatched-work record raised",
      "dispatch-without-recorded-work" in cats(r))
check("missing record is informational",
      sev_of(r, "dispatch-without-recorded-work") == "informational")
r = analyze([session(work_tokens=90000,
                     agent_dispatches=agents(2, [["x", 2]], sidechain=7))])
check("recorded dispatched work is silent",
      "dispatch-without-recorded-work" not in cats(r))

# The new thresholds are published with the others, so a finding is reproducible.
r = analyze([session()])
check("agent thresholds published",
      "agent_fanout_min" in r["thresholds"]
      and "agent_light_session_tokens" in r["thresholds"])


# Tokens at stake: each measure, and the ranking that uses them.
rex2 = session(id="r", work_tokens=40_000, evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a.py", "count": 6}]})
r = analyze([rex2])
f = r["session_reports"][0]["findings"][0]
check("stake: session work for an exploration pattern",
      f["at_stake"] == {"tokens": 40_000, "measure": "session-work", "basis": "upper-bound"})
check("stake: the action names a real skill", f["action"]["skill"] == "token-optimization")
check("stake: the session report carries its heaviest stake", r["session_reports"][0]["tokens_at_stake"] == 40_000)

cache2 = session(id="c", work_tokens=5_000, cache_read=50_000, cache_creation=1_000_000)
f = [x for x in analyze([cache2])["session_reports"][0]["findings"] if x["category"] == "low-cache-reuse"][0]
check("stake: cache written for low reuse", f["at_stake"] == {"tokens": 1_000_000, "measure": "cache-written", "basis": "measured"})

fan = session(id="f", work_tokens=900_000, agent_tokens_out=70_000,
              agent_dispatches={"total": 9, "by_agent": [["qa-engineer", 9]], "sidechain_records": 4})
f = [x for x in analyze([fan])["session_reports"][0]["findings"] if x["category"] == "agent-fan-out"][0]
check("stake: subagent output for a fan out, and the agent named",
      f["at_stake"] == {"tokens": 70_000, "measure": "agent-output", "basis": "measured"} and f["where"]["agents"] == ["qa-engineer"])

xs = [session(id=i, project="p", work_tokens=w, evidence={"reads_total": 12}) for i, w in (("a", 10), ("b", 20), ("c", 30))]
f = analyze(xs)["aggregate_findings"][0]
check("stake: the work of every session a cross-session pattern spans",
      f["at_stake"] == {"tokens": 60, "measure": "sessions-work", "basis": "upper-bound"} and f["where"]["sessions"] == ["a", "b", "c"]
      and f["action"]["skill"] == "codebase-mapping")

light = session(id="l", work_tokens=2_000, agent_tokens_out=0,
                agent_dispatches={"total": 1, "by_agent": [["checkup", 1]], "sidechain_records": 0})
f = [x for x in analyze([light])["session_reports"][0]["findings"] if x["category"] == "dispatch-without-recorded-work"][0]
check("stake: nothing recorded is zero, said so", f["at_stake"] == {"tokens": 0, "measure": "none-recorded", "basis": "measured"})

small = session(id="small", work_tokens=1_000, evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a", "count": 9}]})
big = session(id="big", work_tokens=500_000, evidence={
    "edits_total": 5, "churned_files": [{"file": "b", "count": 5}]})
r = analyze([small, big])
check("ranking: the heaviest stake leads, whatever the severity",
      r["top_opportunities"][0]["session_id"] == "big" and r["top_opportunities"][0]["severity"] == "low")
check("ranking: patterns heaviest first, with their action",
      [p["category"] for p in r["patterns"]] == ["edit-churn", "repeated-exploration"]
      and r["patterns"][0]["tokens_at_stake"] == 500_000 and r["patterns"][0]["action"]["skill"] == "token-optimization")
both = session(id="both", work_tokens=300, evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a", "count": 9}],
    "edits_total": 5, "churned_files": [{"file": "b", "count": 5}]})
r = analyze([both, both | {"id": "both2"}])
check("ranking: a pattern sums its sessions, each detector firing once per session",
      all(p["tokens_at_stake"] == 600 for p in r["patterns"]))
check("no score, and the method says why", r["score"] is None and "removed" in r["score_method"])
check("no score anywhere in the output", '"score": 1' not in json.dumps(r) and all("score" not in sr for sr in r["session_reports"]))

# Sized measures, when the reader recorded them, before the session fallback.
sized = session(id="z", work_tokens=900_000, evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a", "count": 6}],
    "reread_chars": 4_000,
    "bash_total": 9, "repeated_bash": [{"signature": "npm test", "count": 9}], "repeated_bash_chars": 800,
    "edits_total": 5, "churned_files": [{"file": "b", "count": 5}], "churn_chars": 400,
    "large_outputs": 3, "output_max": 9000, "output_median": 5000, "large_output_tokens": 21_000})
got = {f["category"]: f["at_stake"] for f in analyze([sized])["session_reports"][0]["findings"]}
check("sized: re-reads estimated at characters over four",
      got["repeated-exploration"] == {"tokens": 1_000, "measure": "reread-estimate", "basis": "estimated"})
check("sized: repeated command output estimated",
      got["command-repetition"] == {"tokens": 200, "measure": "repeated-output-estimate", "basis": "estimated"})
check("sized: edit input estimated", got["edit-churn"] == {"tokens": 100, "measure": "edit-input-estimate", "basis": "estimated"})
check("sized: large outputs measured, not estimated",
      got["large-output"] == {"tokens": 21_000, "measure": "large-output-tokens", "basis": "measured"})
old = session(id="o", work_tokens=7_000, evidence={
    "reads_total": 10, "reads_unique": 3, "repeated_reads": [{"file": "a", "count": 6}]})
f = analyze([old])["session_reports"][0]["findings"][0]
check("sized: older data with no sizes falls back to the session, and says so",
      f["at_stake"] == {"tokens": 7_000, "measure": "session-work", "basis": "upper-bound"})

# An upper bound never outranks a measured or estimated cost.
broad2 = session(id="broad", work_tokens=10_000_000, messages=200, tool_types=8,
                 evidence={"reads_unique": 20, "edits_unique": 10})
churn2 = session(id="churn", work_tokens=50, evidence={
    "edits_total": 5, "churned_files": [{"file": "b", "count": 5}], "churn_chars": 40})
r = analyze([broad2, churn2])
check("basis: a small estimated cost ranks before a huge upper bound",
      [f["category"] for f in r["top_opportunities"]][:2] == ["edit-churn", "broad-scope"])
check("basis: patterns carry their basis and follow the same order",
      [(p["category"], p["basis"]) for p in r["patterns"]] == [("edit-churn", "estimated"), ("broad-scope", "upper-bound")])

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
