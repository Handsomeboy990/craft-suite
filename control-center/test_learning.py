#!/usr/bin/env python3
"""Tests for session learning: the extractor, the metrics, the rules, and the
boundary that keeps the incidents' text out of the Control Center.

No test framework dependency: plain assertions, run with python3. Every
fixture is a transcript written into a temporary directory, so nothing on the
machine is read.

    python3 control-center/test_learning.py
"""

import importlib
import json
import os
import sys
import tempfile
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


TMP = tempfile.mkdtemp(prefix="learning-test-")
PROJECTS = os.path.join(TMP, "projects")
HOME = os.path.join(TMP, "learning")
os.environ["CLAUDE_PROJECTS_DIR"] = PROJECTS
os.environ["CRAFT_LEARNING_HOME"] = HOME
import learning  # noqa: E402
import reader  # noqa: E402

TS = "2026-12-14T10:00:00Z"


def assistant(text=None, tools=(), usage=None, ts=TS):
    content = []
    if text:
        content.append({"type": "text", "text": text})
    for t in tools:
        content.append({"type": "tool_use", **t})
    return {"type": "assistant", "timestamp": ts, "cwd": "/work/demo",
            "message": {"content": content, "usage": usage or {"input_tokens": 1000}}}


def user(text=None, results=(), ts=TS, **extra):
    content = []
    if text is not None:
        content.append({"type": "text", "text": text})
    for r in results:
        content.append({"type": "tool_result", **r})
    return {"type": "user", "timestamp": ts, "cwd": "/work/demo",
            "message": {"content": content}, **extra}


def write(path, records):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        for r in records:
            fh.write(json.dumps(r) + "\n")


def kinds(incidents):
    return [i["kind"] for i in incidents]


def scan_one(records, agent=None, start=0, name="s1.jsonl"):
    path = os.path.join(TMP, "one", name)
    write(path, records)
    return learning.scan_file(path, start, learning.DEFAULT_IGNORE, agent)


# ------------------------------------------------------------ corrections

inc, rows, n = scan_one([
    assistant("I changed the header."),
    user("non, c'est pas ça que je voulais"),
])
check("a correction typed by the owner is an incident", kinds(inc) == ["correction"])
check("the correction quotes what was said", "c'est pas ça" in inc[0]["said"])
check("the correction keeps what the assistant said before", inc[0]["before"] == "I changed the header.")
check("a user turn is counted", rows and rows[0]["user_turns"] == 1 and rows[0]["corrections"] == 1)

inc, _, _ = scan_one([assistant("Shall I stop the render?"), user("non, tu peux continuer")])
check("a no that answers a question is not a correction", kinds(inc) == [])

inc, _, _ = scan_one([assistant("Render stopped."), user("non c'est bon")])
check("a no that settles is not a correction", kinds(inc) == [])

inc, _, _ = scan_one([assistant("Here is the draft."), user("c'est pas mal, continue")])
check("'c'est pas mal' is praise, not a correction", kinds(inc) == [])

inc, _, _ = scan_one([assistant("Done.", tools=[{"id": "q1", "name": "AskUserQuestion", "input": {}}]),
                      user("no")])
check("a no after AskUserQuestion is an answer", kinds(inc) == [])

inc, _, _ = scan_one([assistant("Done."), user("no")])
check("a bare no after a statement is a correction", kinds(inc) == ["correction"])

inc, _, _ = scan_one([assistant("Done."), user("you forgot the tests")])
check("an English correction is recognised", kinds(inc) == ["correction"])

inc, rows, _ = scan_one([assistant("Loading."), user("non, pas ça", isMeta=True)])
check("a record the runtime marks isMeta is not something the owner typed",
      kinds(inc) == [] and rows[0]["user_turns"] == 0)

inc, _, _ = scan_one([assistant("Loading."), user("Base directory for this skill: x pas ça")])
check("a skill body without isMeta is still not typed text", kinds(inc) == [])

inc, _, _ = scan_one([assistant("Working."), user("[Request interrupted by user]")])
check("an interruption is an incident", kinds(inc) == ["interruption"])

# ------------------------------------------------------------ tool results

def tool_case(text, is_error=True, name="Bash", inp=None):
    return scan_one([
        assistant(tools=[{"id": "t1", "name": name, "input": inp or {"command": "npm test"}}]),
        user(results=[{"tool_use_id": "t1", "content": text, "is_error": is_error}]),
    ])[0]


check("a non-zero exit is counted apart", kinds(tool_case("Exit code 1\nFAIL tests/a.test.ts")) == ["nonzero_exit"])
check("a permission refusal is denied, not an error",
      kinds(tool_case("Permission for this action was denied by the Claude Code auto mode classifier.")) == ["denied"])
check("a hook refusal is denied",
      kinds(tool_case("PreToolUse:Read hook error: [python3 guard.py]: outside the read scope")) == ["denied"])
check("an approval prompt is denied",
      kinds(tool_case("This Bash command contains multiple operations. The following part requires approval: x")) == ["denied"])
check("a harness misuse is tool_misuse",
      kinds(tool_case("<tool_use_error>File has not been read yet. Read it first.</tool_use_error>")) == ["tool_misuse"])
check("anything else is a tool error",
      kinds(tool_case("This agent is isolated in the worktree /w/a, but this command names /w/b")) == ["tool_error"])
check("a successful result is not an incident", kinds(tool_case("ok", is_error=False)) == [])
check("an oversized result is big_output", kinds(tool_case("x" * (learning.BIG_OUTPUT + 1), is_error=False)) == ["big_output"])

inc, rows, _ = scan_one([
    assistant(tools=[{"id": "r1", "name": "Read", "input": {"file_path": "/w/a.py"}}]),
    user(results=[{"tool_use_id": "r1", "content": "code", "is_error": False}]),
    assistant(tools=[{"id": "w1", "name": "Write", "input": {"file_path": "/w/a.py", "content": "y" * (learning.REWRITE + 1)}}]),
])
check("a whole-file Write over a file already read is a rewrite", kinds(inc) == ["rewrite"])
inc, _, _ = scan_one([
    assistant(tools=[{"id": "w1", "name": "Write", "input": {"file_path": "/w/new.py", "content": "y" * (learning.REWRITE + 1)}}]),
])
check("writing a new file is not a rewrite", kinds(inc) == [])

# ------------------------------------------------------------ attribution

inc, _, _ = scan_one([
    assistant(tools=[{"id": "s1", "name": "Skill", "input": {"skill": "frontend-engineering"}}]),
    assistant("Built."),
    user("toujours pas"),
])
check("an incident names the skill loaded last", inc and inc[0]["skill"] == "frontend-engineering")

inc, rows, _ = scan_one([
    {**assistant(tools=[{"id": "t1", "name": "Bash", "input": {"command": "x"}}]), "sessionId": "parent-1"},
    user(results=[{"tool_use_id": "t1", "content": "boom", "is_error": True}]),
    user("non, pas ça"),
], agent="test-author")
check("a subagent incident names its agent", inc and inc[0]["agent"] == "test-author")
check("a subagent incident carries the parent session", inc and inc[0]["session"] == "parent-1")
check("text in a subagent transcript is never read as the owner's", "correction" not in kinds(inc))

check("an agent's worktree belongs to its project",
      learning.project_of("/home/u/shop/.claude/worktrees/agent-a1b2/apps/web") == "shop")
check("a plain directory is its own project", learning.project_of("/home/u/shop/") == "shop")

# ------------------------------------------------------------ incremental reading

records = [assistant("A."), user("non, pas ça"), assistant("B."), user("tu as oublié le test")]
inc, _, n = scan_one(records)
check("a first scan reads every line", len(inc) == 2 and n == 4)
inc, _, _ = scan_one(records, start=2)
check("a later scan reports only what is new", kinds(inc) == ["correction"] and "oublié" in inc[0]["said"])

inc, _, _ = scan_one([{**assistant("A."), "cwd": "/tmp/craft-learning-review-1"}, user("non, pas ça")])
check("a review session is skipped", inc == [])

# ------------------------------------------------------------ redaction

r = learning.redact("token: abc123 sk-abcdefghijklmnop mail me at someone@example.org")
check("secrets are redacted", "abc123" not in r and "sk-abcdef" not in r)
check("e-mail addresses are redacted", "someone@example.org" not in r)
check("the home path is folded", learning.redact(os.path.expanduser("~") + "/x") == "~/x")
check("an excerpt is capped", len(learning.redact("a" * 1000)) <= learning.EXCERPT + 3)
check("an error signature folds paths and numbers",
      learning.signature("isolated in the worktree /w/a1, but names /w/b22") ==
      learning.signature("isolated in the worktree /x/y9, but names /z/q3"))

# ------------------------------------------------------------ full scan, metrics, rules

week1 = "2026-11-02T10:00:00Z"   # 2026-W45
week5 = "2026-12-01T10:00:00Z"   # 2026-W49
write(os.path.join(PROJECTS, "-work-demo", "a.jsonl"), [
    assistant("A.", ts=week1), user("non, pas ça", ts=week1),
    assistant("B.", ts=week1), user("ok merci", ts=week1),
    assistant("C.", ts=week5), user("parfait", ts=week5),
    assistant("D.", ts=week5), user("suivant", ts=week5),
])
write(os.path.join(PROJECTS, "-work-demo", "a", "subagents", "agent-x.jsonl"), [
    {**assistant(tools=[{"id": "t1", "name": "Bash", "input": {"command": "x"}}], ts=week5), "sessionId": "a"},
    user(results=[{"tool_use_id": "t1", "content": "boom", "is_error": True}], ts=week5),
])
write(os.path.join(PROJECTS, "-work-demo", "a", "subagents", "agent-x.meta.json"), [])
with open(os.path.join(PROJECTS, "-work-demo", "a", "subagents", "agent-x.meta.json"), "w") as fh:
    json.dump({"agentType": "backend-engineer", "description": "secret words"}, fh)

new, _ = learning.scan()
check("the full scan reads main and subagent transcripts", sorted(kinds(new)) == ["correction", "tool_error"])
check("the subagent's type comes from its meta file",
      [i["agent"] for i in new if i["kind"] == "tool_error"] == ["backend-engineer"])
again, _ = learning.scan()
check("a second scan with nothing new finds nothing", again == [])

state_path = os.path.join(HOME, "state.json")
state = json.load(open(state_path))
main_path = os.path.join(PROJECTS, "-work-demo", "a.jsonl")
state["lines"][main_path] = 99
json.dump(state, open(state_path, "w"))
before_weeks = learning.weekly()
before_count = len(learning._rows("incidents.jsonl"))
redo, _ = learning.scan()
check("a rewritten transcript adds no incident already recorded", redo == []
      and len(learning._rows("incidents.jsonl")) == before_count)
check("a rewritten transcript's metrics are replaced, not doubled", learning.weekly() == before_weeks)
weeks = learning.weekly()
check("metrics are filed under the week of the record, not the file date",
      set(weeks) == {"2026-W45", "2026-W49"})
check("corrections per 100 turns is computed", learning.metric_value(weeks, "corrections_per_100_turns", ["2026-W45"]) == 50.0)
check("a week with no correction measures zero", learning.metric_value(weeks, "corrections_per_100_turns", ["2026-W49"]) == 0.0)
check("a week with no data measures nothing", learning.metric_value(weeks, "corrections_per_100_turns", ["2026-W30"]) is None)
check("a subagent's errors count in its parent's week",
      learning.metric_value(weeks, "tool_errors_per_session", ["2026-W49"]) == 1.0)

with open(os.path.join(HOME, "rules.md"), "w") as fh:
    fh.write("# Rules\n\n## R1 Ask before choosing a font\n- status: active\n- date: 2026-11-30\n"
             "- file: engineering/x/SKILL.md\n- metric: corrections_per_100_turns\n\n"
             "## R2 Refused one\n- status: refused\n- date: 2026-10-01\n- metric: corrections_per_100_turns\n\n"
             "## R3 Bad metric\n- status: active\n- date: 2026-12-01\n- metric: happiness\n")
rules = learning.read_rules()
check("the ledger is parsed", [r["id"] for r in rules] == ["R1", "R2", "R3"])
assessed = learning.assess_rules(rules, weeks, today=datetime.date(2026, 12, 29))
r1 = assessed[0]
check("a rule is measured before and after its date", r1["before"] == 50.0 and r1["after"] == 0.0)
check("a rule is due four weeks after its date", r1["due"] is True and r1["review"] == "2026-12-28")
check("a refused rule is never due", assessed[1]["due"] is False)
check("an unknown metric is reported, not guessed", "unknown metric" in assessed[2].get("problem", ""))
early = learning.assess_rules(rules, weeks, today=datetime.date(2026, 12, 10))
check("a rule is not due before four weeks", early[0]["due"] is False)

# ------------------------------------------------------------ review state and summary

check("the learning folder is private to its owner", (os.stat(HOME).st_mode & 0o077) == 0)
check("everything scanned is pending", learning.summary()["pending"] == 2)
learning.mark_reviewed()
check("mark-reviewed empties the pending count", learning.summary()["pending"] == 0)

s = learning.summary()
flat = json.dumps(s)
check("the summary holds no text of an incident", "pas ça" not in flat and "boom" not in flat)
check("the summary holds no meta description", "secret words" not in flat)

# ------------------------------------------------------------ the Control Center boundary

importlib.reload(reader)
lr = reader.read_learning()
check("the reader finds the summary", lr["found"] is True)
check("the reader keeps every kind as a count", set(lr["pending_by_kind"]) == set(learning.KINDS))
check("the reader and the extractor agree on the kinds", tuple(reader.LEARNING_KINDS) == tuple(learning.KINDS))
check("the reader and the extractor agree on the metrics", tuple(reader.LEARNING_METRICS) == tuple(learning.METRICS))

with open(os.path.join(HOME, "summary.json"), "w") as fh:
    json.dump({"pending": "lots", "pending_by_kind": {"correction": "non, pas ça"},
               "pending_by_charge": [["evil\nline\x1b[2J", 3], [{"x": 1}, 2]],
               "weeks": [{"week": "<script>", "sessions": 1}, {"week": "2026-W49", "sessions": -4}],
               "rules_due": ["R1", "rm -rf /"], "last_scan": "x" * 100, "said": "non, pas ça"}, fh)
lr = reader.read_learning()
flat = json.dumps(lr)
check("a foreign summary carries no text into the page", "pas ça" not in flat and "rm -rf" not in flat)
check("a non-count becomes zero", lr["pending"] == 0 and lr["pending_by_kind"]["correction"] == 0)
check("a charge label is sanitised", lr["pending_by_charge"] and "\n" not in lr["pending_by_charge"][0]["name"]
      and "\x1b" not in lr["pending_by_charge"][0]["name"] and len(lr["pending_by_charge"]) == 1)
check("only a real week label is kept", [w["week"] for w in lr["weeks"]] == ["2026-W49"])
check("a negative count becomes zero", lr["weeks"][0]["sessions"] == 0)
check("only a rule id is kept", lr["rules_due"] == ["R1"])
check("an oversized timestamp is dropped", lr["last_scan"] is None)

os.remove(os.path.join(HOME, "summary.json"))
check("no summary reads as not found", reader.read_learning() == {"found": False})

# ------------------------------------------------------------ rewritten, then grown

learning.LEARNING_HOME = os.path.join(TMP, "learning2")
learning.PROJECTS_DIR = os.path.join(TMP, "projects2")
grown = os.path.join(learning.PROJECTS_DIR, "-p", "g.jsonl")
write(grown, [assistant("A.", ts=week5), user("non, pas ça", ts=week5)])
learning.scan()
with open(grown, "a") as fh:
    fh.write(json.dumps(assistant("B.", ts=week5)) + "\n" + json.dumps(user("t'as oublié", ts=week5)) + "\n")
st = json.load(open(os.path.join(learning.LEARNING_HOME, "state.json")))
st["lines"][grown] = 99
json.dump(st, open(os.path.join(learning.LEARNING_HOME, "state.json"), "w"))
redo, _ = learning.scan()
check("a rewritten transcript still yields what is really new", kinds(redo) == ["correction"]
      and "oublié" in redo[0]["said"])
check("and its metrics count each turn once",
      learning.weekly()["2026-W49"]["user_turns"] == 2)

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
