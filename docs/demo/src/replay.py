#!/usr/bin/env python3
"""Turn a real Claude Code stream-json trace into a replay page.

Every line shown comes from the trace: the tool calls, their results, the
agent's own words. Only paths are shortened, so no internal path of the
recording machine reaches a frame, and long results are trimmed to their
first lines. The page plays the events at a steady pace and says so on screen,
with the real duration of the run.

    python3 replay.py scene.jsonl title.json out.html
"""
import html
import json
import os
import re
import sys

trace, meta_path, out = sys.argv[1:4]
meta = json.load(open(meta_path))


def recorded_cwd(path):
    """The folder the run really worked in, from the trace's own init event,
    so paths are shortened right wherever the kit has been moved since."""
    if not path.endswith(".jsonl"):
        return None
    for line in open(path):
        e = json.loads(line)
        if e.get("type") == "system" and e.get("cwd"):
            return e["cwd"]
    return None


PROJECT = (recorded_cwd(trace) or meta["project_dir"]).rstrip("/") + "/"


USER = os.environ.get("USER") or os.path.basename(os.path.expanduser("~"))
HOME = os.path.expanduser("~")


def clean(text):
    """No path or name of the recording machine reaches a frame: the project
    folder, the home folder, temporary folders, escaped forms of each, and the
    user name, which is read from the environment, never written here."""
    text = text.replace("\\/", "/")
    text = text.replace(PROJECT, "").replace(PROJECT.rstrip("/"), ".")
    text = re.sub(re.escape(HOME) + r"/(?:[^\s'\"]*/)?craft-suite/", "craft-suite/", text)
    text = re.sub(re.escape(HOME), "~", text)
    text = re.sub(r"/home/[^/\s]+", "~", text)
    text = re.sub(r"/tmp/[^\s\"'`]*/", "", text)
    if USER:
        text = re.sub(rf"\b{re.escape(USER)}\b", "user", text)
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    # The suite's own typography holds on screen too: an em dash in a tool's
    # message becomes a hyphen; no other character of a trace is changed.
    text = text.replace("\u2014", "-")
    return text


def prose(text):
    """An agent's own words: its Markdown emphasis removed. Never applied to a
    command or a result, whose characters are shown exactly as they were."""
    return text.replace("**", "")


def first_lines(text, n):
    lines = [l.rstrip() for l in clean(text).splitlines() if l.strip()]
    return lines[:n] + (["..."] if len(lines) > n else [])


def describe(name, inp):
    if name == "Agent":
        return f"dispatch {inp.get('subagent_type', '?')}: {inp.get('description', '')}"
    if name in ("Read", "Write", "Edit"):
        return f"{name} {clean(inp.get('file_path', ''))}"
    if name == "Glob":
        return f"Glob {inp.get('pattern', '')}"
    if name == "Grep":
        return f"Grep {inp.get('pattern', '')} {clean(inp.get('path', ''))}"
    if name == "Bash":
        return f"$ {clean(inp.get('command', ''))}"
    return name


events, started, ended = [], None, None
for line in (open(trace) if trace.endswith(".jsonl") else []):
    e = json.loads(line)
    who = "agent" if e.get("parent_tool_use_id") else "main"
    if e.get("type") == "assistant":
        for b in e["message"]["content"]:
            if b["type"] == "tool_use":
                events.append({"who": who, "kind": "call", "text": describe(b["name"], b["input"])})
            elif b["type"] == "text" and b["text"].strip():
                events.append({"who": who, "kind": "say", "lines": [prose(l) for l in first_lines(b["text"], 6)]})
    elif e.get("type") == "user" and isinstance(e["message"].get("content"), list):
        for b in e["message"]["content"]:
            if b.get("type") != "tool_result":
                continue
            c = b.get("content")
            c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            if "[Subagent hand-back]" in c:
                continue
            refused = "hook error" in c or "test-author scope:" in c
            if refused:
                m = re.search(r"test-author scope: ([^\n\]]+)", c)
                events.append({"who": who, "kind": "refused", "lines": [m.group(1) if m else "refused by the hook"]})
            else:
                events.append({"who": who, "kind": "error" if b.get("is_error") else "result",
                               "lines": first_lines(c, meta.get("result_lines", 4))})
    elif e.get("type") == "result":
        ended = e.get("duration_ms")

real = round((ended or 0) / 1000)
for extra in meta.get("append", []):
    pre = json.load(open(extra))
    for ev in pre["events"]:
        ev = dict(ev)
        if "text" in ev: ev["text"] = clean(ev["text"])
        if "lines" in ev: ev["lines"] = [clean(l) for l in ev["lines"]]
        events.append(ev)
    real += pre.get("real", 0)


def at(rule):
    """A caption starts at the first event matching its pattern, so it is tied
    to what really happened rather than to a fragile index."""
    if "match" not in rule:
        return rule.get("at", 0)
    for i, ev in enumerate(events):
        if re.search(rule["match"], ev.get("text", "") + " " + " ".join(ev.get("lines", []))):
            return i
    raise SystemExit(f"caption pattern not found in the trace: {rule['match']}")


captions = [{"at": at(c), "text": c["text"]} for c in meta["captions"]]
data = {"title": meta["title"], "subtitle": meta["subtitle"], "captions": captions, "agent": meta.get("agent"),
        "labels": meta.get("labels", {}), "lang": meta.get("lang", "fr"),
        "events": events, "real": real, "pace": meta.get("pace_ms", 900), "hold": meta.get("hold_ms", 2500)}
page = open(meta["template"]).read().replace("__DATA__", json.dumps(data))
open(out, "w").write(page)
print(f"{len(events)} events, real run {data['real']} s")
