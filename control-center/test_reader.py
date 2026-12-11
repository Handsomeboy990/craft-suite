#!/usr/bin/env python3
"""Deterministic tests for the agent-dispatch telemetry collector in reader.py.

No test framework dependency: plain assertions, run with python3. Each
scenario writes its own throwaway transcript fixture under a temporary
directory, points reader.PROJECTS_DIR at it, and reads back the aggregate the
collector produced. The central guarantee under test is the privacy boundary:
a dispatch's prompt and description are never read, stored or returned, no
matter what they contain.

    python3 control-center/test_reader.py
"""

import contextlib
import io
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader  # noqa: E402

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def _rec(rtype, sid, ts, **extra):
    """A minimal transcript record of the given type, with the fields
    read_transcripts actually looks at. Extra keys are merged in last so a
    test can override anything, including top-level isSidechain."""
    r = {
        "type": rtype,
        "sessionId": sid,
        "timestamp": ts,
        "cwd": "/tmp/fixture-project",
        "gitBranch": "",
    }
    r.update(extra)
    return r


def _assistant(sid, ts, content=None, model="claude-sonnet-5", usage=None, **extra):
    return _rec(
        "assistant", sid, ts,
        message={
            "model": model,
            "usage": usage or {"input_tokens": 1, "output_tokens": 1},
            "content": content or [],
        },
        **extra,
    )


def _dispatch_block(subagent_type=None, model=None, prompt=None, description=None,
                     name="Task"):
    """A tool_use block shaped like a real agent dispatch. subagent_type and
    model are the only two keys the collector may read; prompt and
    description are included here specifically so the tests can prove they
    are never read back out."""
    inp = {}
    if subagent_type is not None:
        inp["subagent_type"] = subagent_type
    if model is not None:
        inp["model"] = model
    if prompt is not None:
        inp["prompt"] = prompt
    if description is not None:
        inp["description"] = description
    return {"type": "tool_use", "name": name, "input": inp}


def write_fixture(root, project, session_id, records):
    """Write one session's records as a transcript file, one JSON value or
    raw line per line, matching the real *.jsonl layout under a project dir."""
    d = os.path.join(root, project)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, session_id + ".jsonl")
    with open(path, "w") as fh:
        for rec in records:
            if isinstance(rec, str):
                fh.write(rec + "\n")  # a raw, possibly malformed line
            else:
                fh.write(json.dumps(rec) + "\n")
    return path


def write_subagent_fixture(root, project, session_id, agent_name, records):
    """Write a dispatched agent's own transcript where the runtime puts it:
    <project>/<sessionId>/subagents/agent-*.jsonl, one level deeper than the
    session transcript it belongs to."""
    d = os.path.join(root, project, session_id, "subagents")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, agent_name + ".jsonl")
    with open(path, "w") as fh:
        for rec in records:
            if isinstance(rec, str):
                fh.write(rec + "\n")
            else:
                fh.write(json.dumps(rec) + "\n")
    return path


def read_with_fixture(build):
    """Run build(root) to populate a temp PROJECTS_DIR, then read it back.

    reader.PROJECTS_DIR is a module attribute read at call time by
    read_transcripts, so pointing it at a fixture directory is enough; no
    subprocess or environment juggling is needed.
    """
    with tempfile.TemporaryDirectory() as root:
        build(root)
        original = reader.PROJECTS_DIR
        reader.PROJECTS_DIR = root
        try:
            return reader.read_transcripts()
        finally:
            reader.PROJECTS_DIR = original


def capture_report(build):
    """Run build(root) to populate a temp PROJECTS_DIR, then capture the text
    print_report() writes to stdout for it.

    The honest-zero wording ("none recorded" rather than a bare 0) lives only
    in the printed report, not in the read_transcripts() aggregate, so it can
    only be checked by running the report itself. SKILLS_DIR, AGENTS_DIR and
    CONFIG_FILE are pointed at empty paths for the duration so the report is
    not affected by whatever happens to be installed on the machine running
    the test.
    """
    with tempfile.TemporaryDirectory() as root:
        build(root)
        originals = (reader.PROJECTS_DIR, reader.SKILLS_DIR,
                     reader.AGENTS_DIR, reader.CONFIG_FILE)
        reader.PROJECTS_DIR = root
        reader.SKILLS_DIR = os.path.join(root, "_no_skills")
        reader.AGENTS_DIR = os.path.join(root, "_no_agents")
        reader.CONFIG_FILE = os.path.join(root, "_no_config.yaml")
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                reader.print_report()
        finally:
            (reader.PROJECTS_DIR, reader.SKILLS_DIR,
             reader.AGENTS_DIR, reader.CONFIG_FILE) = originals
        return buf.getvalue()


def _field(report_text, label):
    """The value printed after a "Label   value" line, or None if absent."""
    m = re.search(r"^" + re.escape(label) + r"\s*(.+)$", report_text, re.MULTILINE)
    return m.group(1).strip() if m else None


AD_KEYS = {"total", "by_agent", "by_model", "sidechain_records"}


def dispatch_blocks(usage):
    """Every agent_dispatches block in a collected structure: the aggregate
    one, and one per session."""
    return [usage["agent_dispatches"]] + [
        s["agent_dispatches"] for s in usage["sessions"]]


def holds_only_counts_and(block, allowed_labels):
    """True when a dispatch block holds the four documented keys and nothing
    else, and every string in it is a label the collector is allowed to emit.

    This is a whitelist, deliberately. Asserting that a known secret string is
    absent only catches a leak that copies it verbatim; a leak that truncates
    it, encodes it or files it under an innocent key name would pass that
    assertion while emitting most of the secret, which is the same trap
    _signature_token_safe in reader.py already warns about. Asserting the
    shape instead fails on any field that was not supposed to be there,
    whatever it is called and whatever it holds.
    """
    if set(block) != AD_KEYS:
        return False
    if not isinstance(block["total"], int):
        return False
    if not isinstance(block["sidechain_records"], int):
        return False
    for key in ("by_agent", "by_model"):
        for entry in block[key]:
            if not isinstance(entry, (list, tuple)) or len(entry) != 2:
                return False
            label, count = entry
            if not isinstance(label, str) or not isinstance(count, int):
                return False
            if label not in allowed_labels:
                return False
    return True


# 1. No dispatches: the honest zero, not a made-up figure.
def build_none(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[]),
        _rec("user", "s1", "2026-01-01T00:00:01Z"),
    ])


u = read_with_fixture(build_none)
ad = u["agent_dispatches"]
check("none: total is 0", ad["total"] == 0)
check("none: by_agent empty", ad["by_agent"] == [])
check("none: by_model empty", ad["by_model"] == [])
check("none: sidechain_records is 0", ad["sidechain_records"] == 0)
check("none: session count matches", len(u["sessions"]) == 1)
s_ad = u["sessions"][0]["agent_dispatches"]
check("none: session total is 0", s_ad["total"] == 0)
check("none: session by_agent empty", s_ad["by_agent"] == [])


# 2. Several dispatches across agents, across two sessions.
def build_several(root):
    write_fixture(root, "proj", "sA", [
        _assistant("sA", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer", model="sonnet"),
        ]),
        _assistant("sA", "2026-01-01T00:00:01Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
            _dispatch_block(subagent_type="frontend-engineer"),
        ]),
    ])
    write_fixture(root, "proj", "sB", [
        _assistant("sB", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
        ]),
    ])


u = read_with_fixture(build_several)
ad = u["agent_dispatches"]
by_agent = dict(ad["by_agent"])
check("several: total is 4", ad["total"] == 4)
check("several: backend-engineer count", by_agent.get("backend-engineer") == 3)
check("several: frontend-engineer count", by_agent.get("frontend-engineer") == 1)
by_session = {s["id"]: s["agent_dispatches"] for s in u["sessions"]}
check("several: sA total is 3", by_session["sA"]["total"] == 3)
check("several: sB total is 1", by_session["sB"]["total"] == 1)
check("several: sA by_agent", dict(by_session["sA"]["by_agent"]) ==
      {"backend-engineer": 2, "frontend-engineer": 1})
check("several: sB by_agent", dict(by_session["sB"]["by_agent"]) ==
      {"backend-engineer": 1})
# The Agent tool name variant (alongside Task) is genuinely exercised in
# scenario 3/4 below (build_models uses name="Agent"), not here: none of
# these dispatch blocks use that name, so no check for it belongs in this
# scenario.


# 3 & 4. A dispatch with an explicit model, and one with no model key at all.
def build_models(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer", model="opus", name="Task"),
            _dispatch_block(subagent_type="qa-engineer", name="Agent"),  # no model key
        ]),
    ])


u = read_with_fixture(build_models)
ad = u["agent_dispatches"]
by_model = dict(ad["by_model"])
check("models: explicit model recorded", by_model.get("opus") == 1)
check("models: absent model recorded as default", by_model.get("default") == 1)
check("models: Agent tool name also counted", dict(ad["by_agent"]).get("qa-engineer") == 1)
check("models: total is 2", ad["total"] == 2)


# 5. Sidechain counting: evidence that dispatched work actually produced
# messages, independent of the dispatching block. Only a literal boolean
# True counts; a non-boolean truthy value (a string, a 1) is not the shape
# the runtime writes and must not be silently treated as equivalent.
def build_sidechain(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
        ]),
        _rec("assistant", "s1", "2026-01-01T00:00:01Z", isSidechain=True,
             message={"model": "claude-sonnet-5", "usage": {}, "content": []}),
        _rec("user", "s1", "2026-01-01T00:00:02Z", isSidechain=True),
        _rec("user", "s1", "2026-01-01T00:00:03Z", isSidechain=False),
        _rec("user", "s1", "2026-01-01T00:00:04Z"),  # field absent
        _rec("user", "s1", "2026-01-01T00:00:05Z", isSidechain=1),  # non-boolean truthy
        _rec("user", "s1", "2026-01-01T00:00:06Z", isSidechain="true"),  # non-boolean truthy
    ])


u = read_with_fixture(build_sidechain)
ad = u["agent_dispatches"]
# 2 is the correct count only if the two non-boolean truthy records above
# (isSidechain=1 and isSidechain="true") are excluded; a broken, merely-
# truthy check would report 4 here instead.
check("sidechain: aggregate count is 2, non-boolean truthy excluded",
      ad["sidechain_records"] == 2)
check("sidechain: session count is 2", u["sessions"][0]["agent_dispatches"]["sidechain_records"] == 2)


# 6. Malformed records must be skipped, not fatal, and must not break the
# collector's counts for the records that are well formed.
def build_malformed(root):
    write_fixture(root, "proj", "s1", [
        "{not valid json,,,",
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
        ]),
        # A tool_use block whose input is not a dict at all.
        _assistant("s1", "2026-01-01T00:00:01Z", content=[
            {"type": "tool_use", "name": "Task", "input": "not-a-dict"},
        ]),
        # A tool_use block whose input is a dict but has no subagent_type.
        _assistant("s1", "2026-01-01T00:00:02Z", content=[
            {"type": "tool_use", "name": "Task", "input": {}},
        ]),
        # message.content is a bare string rather than a list of blocks.
        _rec("assistant", "s1", "2026-01-01T00:00:03Z",
             message={"model": "claude-sonnet-5", "usage": {}, "content": "oops"}),
        # A record that is valid JSON but not an object.
        "[1, 2, 3]",
        # Records whose sessionId is not a string. It is used as a dictionary
        # key, so an unhashable one would end the whole collection.
        _rec("assistant", {"not": "a string"}, "2026-01-01T00:00:04Z",
             message={"model": "claude-sonnet-5", "usage": {}, "content": []}),
        _rec("user", ["also", "not"], "2026-01-01T00:00:05Z"),
    ])


try:
    u = read_with_fixture(build_malformed)
    crashed = False
except Exception as exc:  # noqa: BLE001  the test asserts this path is never hit
    crashed = True
    u = None
    print("FAIL  malformed: read_transcripts raised", repr(exc))
check("malformed: does not crash", not crashed)
if u is not None:
    ad = u["agent_dispatches"]
    check("malformed: only the one well-formed dispatch is counted", ad["total"] == 1)
    check("malformed: agent recorded", dict(ad["by_agent"]) == {"backend-engineer": 1})
    check("malformed: unusable session id creates no session",
          [s["id"] for s in u["sessions"]] == ["s1"])


# 6b. A dispatch recorded under an unusable session id. It is still a real
# dispatch, so it counts in the run total; it simply belongs to no session.
def build_unhashable_sid(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
        ]),
        _rec("assistant", {"not": "a string"}, "2026-01-01T00:00:01Z",
             message={"model": "claude-sonnet-5", "usage": {},
                      "content": [_dispatch_block(subagent_type="orphan-agent")]}),
    ])


try:
    u = read_with_fixture(build_unhashable_sid)
except Exception as exc:  # noqa: BLE001  a crash here is a failure, not an abort
    u = None
    print("FAIL  unhashable sid: read_transcripts raised", repr(exc))
check("unhashable sid: does not crash", u is not None)
if u is not None:
    check("unhashable sid: both dispatches counted in the run total",
          u["agent_dispatches"]["total"] == 2)
    check("unhashable sid: only the real session exists",
          [s["id"] for s in u["sessions"]] == ["s1"])
    check("unhashable sid: the session counts only its own dispatch",
          u["sessions"][0]["agent_dispatches"]["total"] == 1)


# 7. The privacy boundary: prompt and description must never come back out,
# in any shape, anywhere in the collected structure.
SECRET_PROMPT = "sk_live_ABCDEFGHIJKLMNOP-do-not-leak-this"
SECRET_DESCRIPTION = "reset the prod database password to hunter2"


def build_secret(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer", model="opus",
                             prompt=SECRET_PROMPT, description=SECRET_DESCRIPTION),
        ]),
    ])


u = read_with_fixture(build_secret)
dumped = json.dumps(u, default=str)
check("secret: prompt text absent from output", SECRET_PROMPT not in dumped)
check("secret: description text absent from output", SECRET_DESCRIPTION not in dumped)
check("secret: key 'prompt' absent from output", '"prompt"' not in dumped)
check("secret: key 'description' absent from output", '"description"' not in dumped)
check("secret: dispatch itself still counted", u["agent_dispatches"]["total"] == 1)
check("secret: agent name still counted",
      dict(u["agent_dispatches"]["by_agent"]) == {"backend-engineer": 1})
check("secret: model still counted",
      dict(u["agent_dispatches"]["by_model"]) == {"opus": 1})
# A leak does not have to be verbatim. A collector that kept the first 40
# characters of the prompt under a harmless key name would pass every check
# above while emitting all but one character of the credential, so the
# assertions below test the emitted shape rather than the absence of one
# string: a distinctive fragment, and a whitelist of what a dispatch block is
# allowed to contain at all.
check("secret: no fragment of the prompt survives", SECRET_PROMPT[:12] not in dumped)
check("secret: no fragment of the description survives",
      SECRET_DESCRIPTION[:12] not in dumped)
check("secret: every dispatch block holds only counts and known labels",
      all(holds_only_counts_and(b, {"backend-engineer", "opus"})
          for b in dispatch_blocks(u)))
# The printed report is the other way this data reaches a human, and it is
# built from the same structure, so it is checked rather than assumed.
report_secret = capture_report(build_secret)
check("secret: prompt absent from the printed report", SECRET_PROMPT not in report_secret)
check("secret: prompt fragment absent from the printed report",
      SECRET_PROMPT[:12] not in report_secret)
check("secret: description absent from the printed report",
      SECRET_DESCRIPTION not in report_secret)


# 8. Determinism: same fixture, byte-identical output.
a = json.dumps(read_with_fixture(build_several), default=str, sort_keys=True)
b = json.dumps(read_with_fixture(build_several), default=str, sort_keys=True)
check("deterministic output", a == b)


# 9. The honest-zero requirement, checked where it actually lives: the
# printed report. read_transcripts() reporting total == 0 is necessary but
# not sufficient; the report text must read "none recorded", never a bare 0,
# per the Control Center's contract against a metric that looks measured but
# was not.
report_zero = capture_report(build_none)
check("report: zero dispatches read 'none recorded'",
      _field(report_zero, "Agent dispatches") == "none recorded")
check("report: zero sidechains read 'none recorded'",
      _field(report_zero, "Sidechain records") == "none recorded")

# 10. The counterpart: once a real dispatch exists, the report must show the
# real count, not fall back to the placeholder text.
report_some = capture_report(build_sidechain)  # 1 dispatch, 2 sidechain records
check("report: nonzero dispatches show the real count",
      _field(report_some, "Agent dispatches") == "1")
check("report: nonzero sidechains show the real count",
      _field(report_some, "Sidechain records") == "2")


# 11. subagent_type that is not a string. str() on a nested object renders
# that object whole, which would carry back out exactly the keys this
# collector refuses to read, so a non-string value is not a dispatch at all.
NESTED_SECRET = "postgres://admin:hunter2@db.internal:5432/prod"


def build_nonstring(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            # An object that smuggles a prompt in through subagent_type.
            {"type": "tool_use", "name": "Task",
             "input": {"subagent_type": {"name": "x", "prompt": NESTED_SECRET}}},
            # A list doing the same.
            {"type": "tool_use", "name": "Task",
             "input": {"subagent_type": ["backend-engineer", NESTED_SECRET]}},
            # A number, which names no agent.
            {"type": "tool_use", "name": "Task", "input": {"subagent_type": 7}},
            # The one well formed dispatch, which must still be counted.
            _dispatch_block(subagent_type="backend-engineer"),
        ]),
    ])


u = read_with_fixture(build_nonstring)
dumped = json.dumps(u, default=str)
ad = u["agent_dispatches"]
check("nonstring: nested value absent from output", NESTED_SECRET not in dumped)
check("nonstring: nested value fragment absent", NESTED_SECRET[:14] not in dumped)
check("nonstring: only the well formed dispatch counted", ad["total"] == 1)
check("nonstring: only the well formed agent recorded",
      dict(ad["by_agent"]) == {"backend-engineer": 1})
check("nonstring: shape holds", all(
    holds_only_counts_and(b, {"backend-engineer", "default"})
    for b in dispatch_blocks(u)))


# 12. A model key that is present but not a usable string is recorded as
# unknown. Recording it as "default" would assert that the agent ran under its
# own default, which the record does not show.
def build_bad_model(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            {"type": "tool_use", "name": "Task",
             "input": {"subagent_type": "backend-engineer",
                       "model": {"prompt": NESTED_SECRET}}},
        ]),
    ])


u = read_with_fixture(build_bad_model)
dumped = json.dumps(u, default=str)
check("bad model: nested value absent from output", NESTED_SECRET not in dumped)
check("bad model: recorded as unknown, not as default",
      dict(u["agent_dispatches"]["by_model"]) == {"unknown": 1})


# 13. An enormous subagent_type. A recorded string has no length limit of its
# own, and it is carried into every /api/data response and every session
# block, so the collector bounds it.
def build_huge(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="A" * 200000),
        ]),
    ])


u = read_with_fixture(build_huge)
labels = [name for name, _ in u["agent_dispatches"]["by_agent"]]
check("huge: dispatch still counted", u["agent_dispatches"]["total"] == 1)
check("huge: label bounded", labels and len(labels[0]) <= reader.LABEL_MAX_CHARS)
check("huge: session label bounded too", all(
    len(name) <= reader.LABEL_MAX_CHARS
    for b in dispatch_blocks(u) for name, _ in b["by_agent"]))


# 14. Control characters in subagent_type. The report prints the label in a
# fixed width column; a newline or a terminal escape inside the label draws
# lines the report never measured, which is a fabricated metric by another
# route.
FORGED = ("backend-engineer\n    Sessions              999999\n"
          "    Input tokens          \x1b[31mFAKE\x1b[0m")


def build_forged(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type=FORGED),
        ]),
    ])


u = read_with_fixture(build_forged)
labels = [name for name, _ in u["agent_dispatches"]["by_agent"]]
check("forged: dispatch still counted", u["agent_dispatches"]["total"] == 1)
check("forged: no control character in the label",
      labels and all(ch.isprintable() for ch in labels[0]))
check("forged: label is a single line",
      labels and "\n" not in labels[0] and "\r" not in labels[0])
report_forged = capture_report(build_forged)
check("forged: no escape sequence reaches the report", "\x1b" not in report_forged)
# The forged text survives as ordinary characters inside one label, which is
# correct: the label is what the transcript recorded and the report shows it.
# What must not happen is that it becomes a line, or a column, of its own.
check("forged: no forged line is drawn",
      not re.search(r"^\s*Sessions\s+999999\s*$", report_forged, re.MULTILINE))
check("forged: the report's own Sessions field is untouched",
      _field(report_forged, "Sessions") == "1")
check("forged: the forged text is not column aligned",
      "Sessions              999999" not in report_forged)


# 15. Many distinct agent names. The breakdown lists are capped like their
# neighbours (tools at 30, skills at 60, top_tools at 5) so one transcript
# cannot decide the size of every response, while the totals stay exact.
def build_many(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="agent-%04d" % i) for i in range(500)
        ]),
    ])


u = read_with_fixture(build_many)
ad = u["agent_dispatches"]
check("many: total stays exact", ad["total"] == 500)
check("many: aggregate by_agent capped",
      len(ad["by_agent"]) == reader.AGENT_LIST_MAX)
check("many: session by_agent capped",
      len(u["sessions"][0]["agent_dispatches"]["by_agent"])
      == reader.SESSION_AGENT_LIST_MAX)
check("many: session total stays exact",
      u["sessions"][0]["agent_dispatches"]["total"] == 500)


# 16. Sidechain evidence lives in the dispatched agent's own transcript, one
# directory deeper than the session transcripts. A count that never looks
# there is not a measured zero, it is an unlooked-for one, and the report
# would print "none recorded" over evidence that is sitting on disk.
def build_subagent_files(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-01-01T00:00:00Z", content=[
            _dispatch_block(subagent_type="backend-engineer"),
        ], usage={"input_tokens": 10, "output_tokens": 20}),
    ])
    write_subagent_fixture(root, "proj", "s1", "agent-aaa", [
        _rec("user", "s1", "2026-01-01T00:00:01Z", isSidechain=True),
        _assistant("s1", "2026-01-01T00:00:02Z", isSidechain=True,
                   usage={"input_tokens": 7000, "output_tokens": 9000}),
        _rec("user", "s1", "2026-01-01T00:00:03Z", isSidechain=False),
        "{not valid json,,,",
    ])
    write_subagent_fixture(root, "proj", "s1", "agent-bbb", [
        _assistant("s1", "2026-01-01T00:00:04Z", isSidechain=True,
                   usage={"input_tokens": 1, "output_tokens": 1}),
    ])
    # An orphan: a subagent transcript whose session was never seen. It is
    # true in the total and belongs to no session.
    write_subagent_fixture(root, "proj", "s-gone", "agent-ccc", [
        _rec("user", "s-gone", "2026-01-01T00:00:05Z", isSidechain=True),
    ])


u = read_with_fixture(build_subagent_files)
ad = u["agent_dispatches"]
check("subagent files: aggregate sidechain count includes them",
      ad["sidechain_records"] == 4)
sess = {s["id"]: s for s in u["sessions"]}
check("subagent files: only the known session is created", list(sess) == ["s1"])
check("subagent files: count attributed to the dispatching session",
      sess["s1"]["agent_dispatches"]["sidechain_records"] == 3)
# The scope decision, pinned. Until 2026-10-22 these files fed only the
# record count, and every consumption figure left out the agents' share. The
# redesign (docs/control-center-redesign-spec.md) counts their usage in the
# dispatching session, keeps the session's own message count apart, and adds
# the agents' messages as their own figure.
check("subagent files: session tokens include the agents' usage",
      sess["s1"]["tokens_out"] == 20 + 9000 + 1 and sess["s1"]["tokens_in"] == 10 + 7000 + 1)
check("subagent files: session message count stays the session's own",
      sess["s1"]["messages"] == 1)
check("subagent files: agent messages counted apart",
      sess["s1"]["agent_messages"] == 2 and sess["s1"]["agent_tokens_out"] == 9001)
check("subagent files: aggregate output tokens include the agents",
      u["totals"]["output_tokens"] == 9021 and u["totals"]["agent_assistant_messages"] == 2)
report_sub = capture_report(build_subagent_files)
check("subagent files: the report shows the real count, not 'none recorded'",
      _field(report_sub, "Sidechain records") == "4")


# --------------------------------------------------------------------------
# 20. The redesign's data: the usage cube, the real model of a subagent, the
# meta file read for two keys only, and the repository comparison.
# --------------------------------------------------------------------------
META_SECRET = "sk-meta-description-must-never-be-read-0042"


def write_meta(root, project, session_id, agent_file, meta):
    d = os.path.join(root, project, session_id, "subagents")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, agent_file + ".meta.json"), "w") as fh:
        json.dump(meta, fh)


def build_cube(root):
    write_fixture(root, "proj", "s1", [
        _assistant("s1", "2026-02-01T09:00:00Z", model="claude-opus-5-5",
                   usage={"input_tokens": 5, "output_tokens": 50,
                          "cache_read_input_tokens": 1000, "cache_creation_input_tokens": 200},
                   content=[_dispatch_block(subagent_type="qa-engineer")]),
        _assistant("s1", "2026-02-02T09:00:00Z", model="claude-opus-5-5",
                   usage={"input_tokens": 1, "output_tokens": 10}),
    ])
    write_subagent_fixture(root, "proj", "s1", "agent-q1", [
        _assistant("s1", "2026-02-01T09:05:00Z", isSidechain=True, model="claude-sonnet-5-5",
                   usage={"input_tokens": 3, "output_tokens": 300,
                          "cache_read_input_tokens": 4000, "cache_creation_input_tokens": 100}),
    ])
    write_meta(root, "proj", "s1", "agent-q1",
               {"agentType": "qa-engineer", "model": "sonnet", "description": META_SECRET,
                "toolUseId": "toolu_x"})
    # A subagent transcript with no meta file: counted, as unattributed.
    write_subagent_fixture(root, "proj", "s1", "agent-nometa", [
        _assistant("s1", "2026-02-01T09:06:00Z", isSidechain=True, model="claude-haiku-5-5",
                   usage={"input_tokens": 1, "output_tokens": 7}),
    ])
    # A meta file whose agentType is not a string names no agent.
    write_subagent_fixture(root, "proj", "s1", "agent-bad", [
        _assistant("s1", "2026-02-01T09:07:00Z", isSidechain=True, model="claude-haiku-5-5",
                   usage={"input_tokens": 1, "output_tokens": 2}),
    ])
    write_meta(root, "proj", "s1", "agent-bad", {"agentType": {"x": META_SECRET}})
    # An orphan agent transcript: in the totals and the cube, in no session.
    write_subagent_fixture(root, "proj", "s-gone", "agent-o1", [
        _assistant("s-gone", "2026-02-03T09:00:00Z", isSidechain=True, model="claude-opus-5-5",
                   usage={"input_tokens": 2, "output_tokens": 20}),
    ])


u = read_with_fixture(build_cube)
cube = u["usage_cube"]
check("cube: output sums to the totals", sum(c["output"] for c in cube) == u["totals"]["output_tokens"] == 50 + 10 + 300 + 7 + 2 + 20)
check("cube: cache kinds kept apart",
      sum(c["cache_read"] for c in cube) == 5000 and sum(c["cache_write"] for c in cube) == 300)
check("cube: input kept apart", sum(c["input"] for c in cube) == 5 + 1 + 3 + 1 + 1 + 2)
main_cells = [c for c in cube if c["agent"] is None]
check("cube: the session's own usage has no agent", sum(c["output"] for c in main_cells) == 60)
qa = [c for c in cube if c["agent"] == "qa-engineer"]
check("cube: an agent cell carries the model it ran on, not the one requested",
      len(qa) == 1 and qa[0]["model"] == "claude-sonnet-5-5" and qa[0]["project"] == "fixture-project")
check("cube: one cell per day", sorted({c["day"] for c in main_cells}) == ["2026-02-01", "2026-02-02"])
check("cube: an orphan is counted with no project",
      any(c["project"] is None and c["output"] == 20 for c in cube) and u["orphan_agent_messages"] == 1)
agents = {a["agent"]: a for a in u["agent_usage"]}
check("agents: real models from the transcript",
      agents["qa-engineer"]["models"] == [["claude-sonnet-5-5", 1]] or agents["qa-engineer"]["models"] == [("claude-sonnet-5-5", 1)])
check("agents: the requested model is kept beside it",
      [tuple(x) for x in agents["qa-engineer"]["requested"]] == [("sonnet", 1)])
# Three transcripts carry no usable agent type: the one with no meta file, the
# one whose agentType is not a string, and the orphan, which has no meta file.
check("agents: a transcript with no usable meta is unattributed",
      agents["unattributed"]["transcripts"] == 3 and agents["unattributed"]["output"] == 7 + 2 + 20)
check("agents: last use recorded", agents["qa-engineer"]["last"].startswith("2026-02-01T09:05"))
check("meta: the description never reaches the output", META_SECRET not in json.dumps(u))
check("last dispatch recorded per agent",
      u["agent_last_dispatched"].get("qa-engineer", "").startswith("2026-02-01T09:00"))


def build_repo(root):
    os.makedirs(os.path.join(root, "agents", "core"))
    for name in ("checkup", "README"):
        open(os.path.join(root, "agents", "core", name + ".md"), "w").close()
    open(os.path.join(root, "agents", "handoff-protocol.md"), "w").close()
    for rel in ("media/video-core", "engineering/dev-skills/api-design",
                "plugins/media/skills/video-core", "x/node_modules/pkg"):
        os.makedirs(os.path.join(root, rel))
        open(os.path.join(root, rel, "SKILL.md"), "w").close()


with tempfile.TemporaryDirectory() as repo_root:
    original = reader.REPO_DIR
    reader.REPO_DIR = repo_root
    try:
        missing = reader.read_repository()
        build_repo(repo_root)
        absent_marker = reader.read_repository()
        for f in ("AGENTS.md", "install.sh"):
            open(os.path.join(repo_root, f), "w").close()
        repo = reader.read_repository()
    finally:
        reader.REPO_DIR = original
check("repository: not found without its markers", missing["found"] is False and absent_marker["found"] is False)
check("repository: skills from the trees, plugins and dependencies skipped",
      sorted(s["name"] for s in repo["skills"]) == ["api-design", "video-core"])
check("repository: each skill names its tree",
      {s["name"]: s["tree"] for s in repo["skills"]} == {"api-design": "engineering", "video-core": "media"})
check("repository: agents without the README and the protocol", repo["agents"] == ["checkup"])
drift = reader.compare_installation(
    {"skills": [{"name": "video-core"}, {"name": "playwright-cli"}], "agents": ["checkup", "old-agent"]}, repo)
check("drift: missing and extra, both ways",
      drift["missing_skills"] == ["api-design"] and drift["extra_skills"] == ["playwright-cli"]
      and drift["missing_agents"] == [] and drift["extra_agents"] == ["old-agent"])
check("drift: not comparable without a repository",
      reader.compare_installation({}, {"found": False}) == {"comparable": False})


# Pattern sizes: the characters a tool returned or an edit carried, beyond the
# first time, for the files and commands a repetition names. Sizes only.
SECRET = "TOP-SECRET-RESULT-TEXT"


def build_sizes(root):
    recs = []
    for i, size in enumerate((100, 200, 300)):
        recs.append(_assistant("s-size", f"2026-03-01T09:0{i}:00Z",
                               content=[{"type": "tool_use", "id": f"r{i}", "name": "Read",
                                         "input": {"file_path": "/p/app.ts"}}]))
        recs.append(_rec("user", "s-size", f"2026-03-01T09:0{i}:30Z",
                         message={"content": [{"type": "tool_result", "tool_use_id": f"r{i}",
                                               "content": SECRET + "x" * (size - len(SECRET))}]}))
    for i in range(5):
        recs.append(_assistant("s-size", f"2026-03-01T10:0{i}:00Z",
                               content=[{"type": "tool_use", "id": f"b{i}", "name": "Bash",
                                         "input": {"command": "npm test"}}]))
        recs.append(_rec("user", "s-size", f"2026-03-01T10:0{i}:30Z",
                         message={"content": [{"type": "tool_result", "tool_use_id": f"b{i}",
                                               "content": [{"type": "text", "text": "y" * 40}]}]}))
    for i in range(4):
        recs.append(_assistant("s-size", f"2026-03-01T11:0{i}:00Z",
                               content=[{"type": "tool_use", "id": f"e{i}", "name": "Edit",
                                         "input": {"file_path": "/p/app.ts", "old_string": "a" * 10,
                                                   "new_string": "b" * 20}}]))
    recs.append(_assistant("s-size", "2026-03-01T12:00:00Z",
                           usage={"input_tokens": 1, "output_tokens": 9000}))
    recs.append(_assistant("s-size", "2026-03-01T12:01:00Z",
                           usage={"input_tokens": 1, "output_tokens": 300}))
    write_fixture(root, "proj", "s-size", recs)


u = read_with_fixture(build_sizes)
ev = [x for x in u["sessions"] if x["id"] == "s-size"][0]["evidence"]
check("sizes: re-reads beyond the first, for a file read three times", ev["reread_chars"] == 200 + 300)
check("sizes: repeated command output beyond the first", ev["repeated_bash_chars"] == 4 * 40)
check("sizes: edits beyond the first, for a file edited four times", ev["churn_chars"] == 3 * 30)
check("sizes: large outputs in measured tokens", ev["large_output_tokens"] == 9000)
check("sizes: the text of a tool result is never kept", SECRET not in json.dumps(u, default=str))


# Token accounting: a pure function over the cube, tested on a cube built by
# hand so every expected figure is computed here, not read back.
import datetime  # noqa: E402


def _row(day, project, model, agent, i=0, cw=0, cr=0, o=0, m=1):
    return {"day": day, "project": project, "model": model, "agent": agent,
            "input": i, "cache_write": cw, "cache_read": cr, "output": o, "messages": m}


TODAY = datetime.date(2026, 12, 11)
acc_cube = [
    _row("2026-12-11", "alpha", "claude-opus-5-5", None, i=100, cw=50, cr=9000, o=400, m=3),
    _row("2026-12-05", "alpha", "claude-sonnet-5-5", "qa-engineer", i=20, cr=500, o=80, m=2),
    _row("2026-12-05", "beta", "claude-opus-5-5", None, i=300, o=200, m=1),
    _row("2026-11-12", "beta", "claude-haiku-5-5", "checkup", i=10, o=40, m=1),
    _row("2026-11-11", "gamma", "claude-opus-5-5", None, i=1000, o=1000, m=4),
    _row("2026-12-12", "alpha", "claude-opus-5-5", None, i=7, o=7, m=1),
    _row(None, "beta", "claude-opus-5-5", None, i=5, o=5, m=2),
]
acc_sessions = [
    {"id": "s1", "project": "alpha", "end": "2026-12-11T10:00:00", "work_tokens": 500, "agent_messages": 2},
    {"id": "s2", "project": "beta", "end": "2026-12-05T09:00:00", "work_tokens": 500, "agent_messages": 0},
    {"id": "s3", "project": "gamma", "end": "2026-11-11T09:00:00", "work_tokens": 2000, "agent_messages": 0},
    {"id": "s4", "project": "beta", "end": None, "work_tokens": 9, "agent_messages": 0},
]

a7 = reader.token_accounting(acc_cube, acc_sessions, 7, TODAY)
a30 = reader.token_accounting(acc_cube, acc_sessions, 30, TODAY)
aall = reader.token_accounting(acc_cube, acc_sessions, None, TODAY)

check("accounting: a 7 day period starts six days back and ends today",
      a7["from"] == "2026-12-05" and a7["to"] == "2026-12-11")
check("accounting: work is fresh input plus output, cache kept apart",
      a7["work_total"] == 100 + 400 + 20 + 80 + 300 + 200
      and a7["totals"]["cache_read"] == 9500 and a7["totals"]["cache_write"] == 50)
check("accounting: a 30 day period keeps the 12th of November and drops the 11th",
      a30["work_total"] == a7["work_total"] + 50 and a30["from"] == "2026-11-12")
check("accounting: a day after today is outside every bounded period",
      all(r["key"] != "2026-12-12" for r in a30["by_day"]))
check("accounting: an undated row is counted in all time only, and reported",
      a30["undated_messages"] == 2 and aall["undated_messages"] == 0
      and aall["work_total"] == sum(r["input"] + r["output"] for r in acc_cube))
for name, acc in (("7", a7), ("30", a30), ("all", aall)):
    for dim in ("by_project", "by_model", "by_agent", "by_day"):
        check(f"accounting {name}: {dim} sums to the totals",
              sum(r["work"] for r in acc[dim]) == acc["work_total"]
              and all(sum(r[k] for r in acc[dim]) == acc["totals"][k]
                      for k in ("input", "cache_write", "cache_read", "output", "messages")))
        check(f"accounting {name}: {dim} shares add up to one",
              abs(sum(r["share"] for r in acc[dim]) - 1) < 0.001)
check("accounting: groups are ranked by work, heaviest first",
      [r["key"] for r in a30["by_project"]] == ["alpha", "beta"]
      and a30["by_project"][0]["work"] == 600)
check("accounting: days are in calendar order",
      [r["key"] for r in a30["by_day"]] == ["2026-11-12", "2026-12-05", "2026-12-11"])
check("accounting: the main session is the agent None",
      {r["key"] for r in a7["by_agent"]} == {None, "qa-engineer"})
check("accounting: the subagents' work and share",
      a30["subagents"]["work"] == 100 + 50
      and a30["subagents"]["share"] == round(150 / a30["work_total"], 4)
      and a30["subagents"]["messages"] == 3)
check("accounting: heaviest sessions are those ending in the period, heaviest first",
      [s["id"] for s in a30["heaviest_sessions"]] == ["s1", "s2"]
      and [s["id"] for s in aall["heaviest_sessions"]][:1] == ["s3"]
      and len(aall["heaviest_sessions"]) == 4)
after_dated = reader.token_accounting(
    [_row("2026-12-10", "alpha", "m", None, i=1, o=1),
     _row(None, "alpha", "m", None, i=50, o=50, m=4),
     _row("not-a-day", "alpha", "m", None, i=60, o=60, m=5)], [], 7, TODAY)
check("accounting: an undated row never borrows the day of the row before it",
      after_dated["work_total"] == 2 and after_dated["undated_messages"] == 9)
empty = reader.token_accounting([], [], 7, TODAY)
check("accounting: an empty period has no share rather than a division by zero",
      empty["work_total"] == 0 and empty["subagents"]["share"] is None
      and empty["by_project"] == [])
many = [{"id": f"m{i}", "project": "p", "end": "2026-12-10T00:00:00", "work_tokens": i} for i in range(25)]
check("accounting: heaviest sessions are capped",
      len(reader.token_accounting([], many, 7, TODAY)["heaviest_sessions"]) == reader.HEAVIEST_SESSIONS_MAX)
periods = reader.accounting_by_period({"usage_cube": acc_cube, "sessions": acc_sessions}, TODAY)
check("accounting: one entry per period the interface offers",
      sorted(periods) == ["30", "7", "90", "all"] and periods["30"] == a30)
check("accounting: no currency anywhere in the result",
      not re.search(r"cost|price|usd|\$", json.dumps(periods), re.I))


def build_report_fixture(root):
    today = datetime.date.today().isoformat()
    write_fixture(root, "proj", "s-rep", [
        _assistant("s-rep", today + "T09:00:00Z",
                   usage={"input_tokens": 1200, "output_tokens": 800,
                          "cache_read_input_tokens": 3_000_000_000}),
    ])


report = capture_report(build_report_fixture)
check("report: prints the 30 day work tokens",
      "Last 30 days" in report and "work                2.0K" in report and "subagents" in report)
check("report: billions are shown as B", "3.0B" in report)
check("report: no currency in the report", "$" not in report and "USD" not in report)


# Tier conformance and the inventory.
with tempfile.TemporaryDirectory() as repo:
    tiers = os.path.join(repo, reader.TIERS_FILE)
    os.makedirs(os.path.dirname(tiers))
    with open(tiers, "w") as fh:
        fh.write("| Agent | Tier rule |\n|---|---|\n"
                 "| `pr-reviewer` | `independent-verifier-floor`, every dispatch |\n"
                 "| `security-engineer` | `security-driving-signal`, every dispatch |\n"
                 "| `frontend-engineer` | table; `security-driving-signal` on any auth |\n"
                 "| `principal-engineer` | lead |\n"
                 "| `ui-ux-engineer` | table |\n")
    rules, path = reader.read_tier_rules(repo)
check("tiers: each rule kind read", {k: v[0] for k, v in rules.items()} == {
    "pr-reviewer": "floor", "security-engineer": "floor", "frontend-engineer": "conditional",
    "principal-engineer": "lead", "ui-ux-engineer": "table"})
usage_agents = [
    {"agent": "pr-reviewer", "dispatch_models": [["claude-opus-5-5", 9], ["claude-sonnet-5-5", 2]]},
    {"agent": "frontend-engineer", "dispatch_models": [["claude-sonnet-5-5", 4]]},
    {"agent": "mystery", "dispatch_models": [[None, 1]]},
]
tc = reader.tier_conformance(usage_agents, rules)
pr = [r for r in tc["agents"] if r["agent"] == "pr-reviewer"][0]
check("tiers: a floor agent below the strongest tier is counted, by the default mapping",
      pr["below_floor"] == 2 and pr["expected"] == "opus" and tc["strongest_source"] == "default mapping")
check("tiers: a conditional rule is shown, never judged",
      [r for r in tc["agents"] if r["agent"] == "frontend-engineer"][0]["checkable"] is False)
check("tiers: totals split checkable and not", tc["checkable_dispatches"] == 11 and tc["not_checkable_dispatches"] == 5
      and tc["below_floor"] == 2)
check("tiers: the floor agents with breaches come first", tc["agents"][0]["agent"] == "pr-reviewer")
tc2 = reader.tier_conformance(usage_agents, rules, {"model_routing": {"strongest": "sonnet"}})
check("tiers: the configured strongest model is the one expected",
      tc2["strongest"] == "sonnet" and tc2["strongest_source"] == "configuration"
      and [r for r in tc2["agents"] if r["agent"] == "pr-reviewer"][0]["below_floor"] == 9)
_orig_skills = reader.SKILLS_DIR
with tempfile.TemporaryDirectory() as empty_skills:
    reader.SKILLS_DIR = empty_skills
    try:
        none_rules = reader.read_tier_rules(None)
    finally:
        reader.SKILLS_DIR = _orig_skills
check("tiers: no rules file anywhere, nothing invented", none_rules == ({}, None))

with tempfile.TemporaryDirectory() as base:
    repo = os.path.join(base, "repo")
    other = os.path.join(base, "other", "skills", "code-review-protocol")
    for d in (os.path.join(repo, "engineering", "dev-skills", "api-design"),
              os.path.join(repo, "engineering", "dev-skills", "code-review-protocol"),
              os.path.join(repo, "engineering", "dev-skills", "living-docs"), other,
              os.path.join(base, "installed")):
        os.makedirs(d, exist_ok=True)
    for d in ("api-design", "code-review-protocol", "living-docs"):
        with open(os.path.join(repo, "engineering", "dev-skills", d, "SKILL.md"), "w") as fh:
            fh.write("---\nname: %s\n---\nnew\n" % d)
    with open(os.path.join(other, "SKILL.md"), "w") as fh:
        fh.write("---\nname: code-review-protocol\n---\nold\n")
    inst = os.path.join(base, "installed")
    os.makedirs(os.path.join(inst, "api-design"))
    with open(os.path.join(inst, "api-design", "SKILL.md"), "w") as fh:
        fh.write("---\nname: api-design\n---\nnew\n")
    os.symlink(other, os.path.join(inst, "code-review-protocol"))
    installed = {"skills": [
        {"name": "api-design", "path": os.path.join(inst, "api-design"), "link": None},
        {"name": "code-review-protocol", "path": os.path.join(inst, "code-review-protocol"),
         "link": os.path.realpath(os.path.join(inst, "code-review-protocol"))}],
        "agent_details": []}
    repository = {"found": True, "path": repo, "agents": [], "skills": [
        {"name": n, "tree": "engineering", "dir": os.path.join(repo, "engineering", "dev-skills", n)}
        for n in ("api-design", "code-review-protocol", "living-docs")]}
    inv = reader.inventory(installed, repository, {"skills": [["api-design", 4]],
                                                  "skill_last_used": {"api-design": "2026-12-10"}})
    by = {i["name"]: i for i in inv["items"]}
check("inventory: a copy identical to the repository is current, with its use",
      by["api-design"]["state"] == "current" and by["api-design"]["origin"] == "repository copy"
      and by["api-design"]["uses"] == 4)
check("inventory: a skill linked from another tool names where it comes from, and differs",
      by["code-review-protocol"]["origin"].startswith("linked from ") and by["code-review-protocol"]["state"] == "differs")
check("inventory: what the repository has and this machine lacks",
      inv["missing"] == [{"kind": "skill", "name": "living-docs", "tree": "engineering"}] and inv["differs"] == 1)


def build_dispatch_models(root):
    write_fixture(root, "proj", "s-dm", [_assistant("s-dm", "2026-04-01T09:00:00Z")])
    write_subagent_fixture(root, "proj", "s-dm", "agent-x1", [
        _assistant("s-dm", "2026-04-01T09:01:00Z", isSidechain=True, model="claude-opus-5-5"),
        _assistant("s-dm", "2026-04-01T09:02:00Z", isSidechain=True, model="claude-opus-5-5"),
        _assistant("s-dm", "2026-04-01T09:03:00Z", isSidechain=True, model="claude-haiku-5-5"),
    ])


u = read_with_fixture(build_dispatch_models)
dm = [a for a in u["agent_usage"]][0]["dispatch_models"]
check("dispatch models: one dispatch counted once, on the model most of its messages used",
      dm == [["claude-opus-5-5", 1]])

if __name__ == "__main__":
    print("%d passed, %d failed" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
