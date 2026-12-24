#!/usr/bin/env python3
"""Session learning: incidents read from the real transcripts, without a model.

    learning.py scan            read what the transcripts added since the last scan
    learning.py digest          the incidents not reviewed yet, grouped and capped,
                                with the weekly metrics and the rules due
    learning.py rules           every recorded rule, its metric before and after
    learning.py mark-reviewed   record that the current incidents were reviewed
    learning.py pending         scan, then print the number not reviewed

It is plain parsing: no model is called, so it costs nothing and can run often.
The method that turns a digest into edits is the `session-learning` skill.

The incidents quote what the owner typed and what tools returned, so they stay
outside every repository, in $CRAFT_LEARNING_HOME (default
~/.claude/craft-learning). The scan also writes summary.json there, which holds
counts only and is all the Control Center reads.
"""

import argparse
import contextlib
import datetime
import glob
import hashlib
import io
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

HOME_DIR = os.path.expanduser("~")
PROJECTS_DIR = os.environ.get(
    "CLAUDE_PROJECTS_DIR", os.path.join(HOME_DIR, ".claude", "projects")
)
LEARNING_HOME = os.environ.get(
    "CRAFT_LEARNING_HOME", os.path.join(HOME_DIR, ".claude", "craft-learning")
)

EXCERPT = 300
BIG_OUTPUT = 30_000     # characters of one tool result
REWRITE = 4_000         # characters of a Write over a file already read
REVIEW_AFTER_DAYS = 28
DEFAULT_IGNORE = "craft-learning-review"

KINDS = ("correction", "interruption", "tool_misuse", "tool_error", "rewrite",
         "big_output", "denied", "nonzero_exit")

# What an owner types when the agent got it wrong, in French and English. A
# bare "non" or "no" counts only when it does not answer a question: "non, tu
# peux continuer" after "shall I stop?" is an answer, not a correction.
CORRECTION = re.compile(
    r"pas (ça|ca)\b|c'est pas (?!mal|grave|faux|b[eê]te|plus mal)|ce n'est pas (ça|ca|ce que)|je t'(ai|avais) dit|j'ai dit"
    r"|t'?as oubli|tu as oubli|arr[eê]te|(ça|ca) (ne )?marche (toujours )?pas|toujours pas"
    r"|c'est faux|pourquoi (tu|t'as)|n'importe quoi|j'ai (pas|jamais) demand|je n'ai pas demand"
    r"|\bannule\b|\bwrong\b|that's not|\bi said\b|you forgot|still (not|broken)|why did you"
    r"|i didn't ask|i never asked|\bstop\b",
    re.IGNORECASE,
)
BARE_NO = re.compile(r"^(non|nan|no|nope)\b", re.IGNORECASE)
# "non c'est bon", "no, that's fine": a no that settles, not one that corrects.
NO_THAT_SETTLES = re.compile(
    r"^(non|nan|no|nope)\W+(c'est bon|ça va|ca va|merci|tu peux|vas[- ]y|continue|ok"
    r"|that's (fine|ok|good)|go ahead|carry on|thanks)", re.IGNORECASE)
INTERRUPT = "[Request interrupted by user"
DENIED = re.compile(
    r"permission for this (action|command) was denied|doesn't want to proceed"
    r"|user (rejected|denied)|requires? approval|was blocked by a hook"
    r"|requested permissions to|classifier gave no verdict|expansion obfuscation"
    r"|navigation to \S+ was denied"
    r"|^(PreToolUse|PostToolUse)\S* hook error|hook .{0,40}(denied|blocked)",
    re.IGNORECASE,
)
# A command that ran and returned a non-zero status: often intended (a grep with
# no match, a test run expected red, a validator that found something), so it is
# counted apart from the tool errors and never read as a mistake by default.
NONZERO = re.compile(r"^Exit code [1-9]\d*\b")
MISUSE = "<tool_use_error>"
SECRET = re.compile(
    r"sk-[\w-]{10,}|gh[pousr]_\w{20,}|xox[abpr]-[\w-]{10,}|AKIA[0-9A-Z]{16}"
    r"|eyJ[\w-]+\.[\w-]+\.[\w-]+|\b[A-Fa-f0-9]{32,}\b"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?i:(pin|password|passwd|secret|token|api[_-]?key)\s*[:=]\s*)\S+"
)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

METRICS = {
    # name: (numerator, denominator, scale)
    "corrections_per_100_turns": ("corrections", "user_turns", 100),
    "interruptions_per_100_turns": ("interruptions", "user_turns", 100),
    "tool_errors_per_session": ("tool_errors", "sessions", 1),
    "tool_misuse_per_session": ("tool_misuse", "sessions", 1),
    "rewrites_per_session": ("rewrites", "sessions", 1),
    "big_outputs_per_session": ("big_outputs", "sessions", 1),
}
COUNTERS = ("user_turns", "corrections", "interruptions", "tool_errors",
            "tool_misuse", "denied", "nonzero_exits", "rewrites", "big_outputs")
KIND_COUNTER = {"correction": "corrections", "interruption": "interruptions",
                "tool_error": "tool_errors", "tool_misuse": "tool_misuse",
                "denied": "denied", "nonzero_exit": "nonzero_exits",
                "rewrite": "rewrites", "big_output": "big_outputs"}


# ---------------------------------------------------------------- helpers

def redact(text, size=EXCERPT):
    """One line, secrets, e-mail addresses and the home path removed, capped."""
    text = " ".join(str(text).split())
    text = SECRET.sub("[redacted]", text)
    text = EMAIL.sub("[email]", text)
    if HOME_DIR and HOME_DIR != "/":
        text = text.replace(HOME_DIR, "~")
    return text if len(text) <= size else text[:size] + "..."


def load_json(path, default):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def ensure_home():
    """The learning folder, private to its owner: it holds excerpts of what was
    typed in private projects."""
    os.makedirs(LEARNING_HOME, mode=0o700, exist_ok=True)
    try:
        os.chmod(LEARNING_HOME, 0o700)
    except OSError:
        pass


def save_json(path, data):
    ensure_home()
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def user_text(content):
    """The words the owner typed, or None for tool results and injected text."""
    if isinstance(content, str):
        parts = [content]
    else:
        parts = [c.get("text", "") for c in content or []
                 if isinstance(c, dict) and c.get("type") == "text"]
    text = "\n".join(p for p in parts if p).strip()
    if not text or text.startswith(("<", "Caveat:", "This session is being continued",
                                    "Base directory for this skill:")):
        return None
    return text


def result_text(item):
    c = item.get("content")
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
    return str(c or "")


def describe(tool):
    """One line naming what a tool call did, without its payload."""
    if not tool:
        return ""
    inp = tool.get("input") or {}
    detail = (inp.get("command") or inp.get("file_path") or inp.get("pattern")
              or inp.get("skill") or inp.get("description") or "")
    return redact(f"{tool.get('name')}: {detail}", 200)


PATHISH = re.compile(r"(~|/)[^\s'\"`:,)]*")


def signature(text, size=70):
    """The shape of an error message: paths and numbers folded, so one recurring
    mistake in many places reads as one line."""
    return PATHISH.sub("<path>", re.sub(r"\d+", "N", text or ""))[:size]


def project_of(cwd):
    """The project a working directory belongs to. An agent isolated in a
    worktree works under <project>/.claude/worktrees/<id>: that is still the
    project, not a project of its own."""
    root = cwd.split("/.claude/worktrees/")[0].rstrip("/")
    return os.path.basename(root) or root


def week_of(ts):
    """ISO week label of a record timestamp, or None."""
    if not ts:
        return None
    try:
        d = datetime.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).date()
    except ValueError:
        return None
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def asked_a_question(text, tools_called):
    """Whether the assistant's last turn ended on a question to the owner."""
    if "AskUserQuestion" in tools_called:
        return True
    tail = (text or "").rstrip()
    return tail.endswith("?")


# ---------------------------------------------------------------- scanning

def _meta_agent(path):
    meta = load_json(path[:-len(".jsonl")] + ".meta.json", {})
    agent = meta.get("agentType") if isinstance(meta, dict) else None
    return agent if isinstance(agent, str) and re.fullmatch(r"[\w:.-]{1,64}", agent) else None


def scan_file(path, start, ignore, agent=None):
    """Incidents and per-week metrics for the lines of one transcript after `start`.

    Earlier lines are read only to rebuild context: the tool calls that exist,
    the files already read, the skill in charge and the last assistant turn.
    Returns (incidents, metrics rows, last line number).
    """
    incidents = []
    weeks = defaultdict(Counter)
    contexts = defaultdict(list)
    tools, read_files = {}, set()
    last_text, last_tools = "", set()
    skill = None
    project = None
    session = os.path.basename(path)[:-len(".jsonl")]
    sidechain = agent is not None
    n = 0
    with open(path, errors="ignore") as fh:
        for n, line in enumerate(fh, 1):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if not isinstance(e, dict):
                continue
            cwd = e.get("cwd")
            if cwd:
                if ignore and ignore in cwd:
                    return [], [], n
                project = project or project_of(cwd)
            if sidechain and e.get("sessionId"):
                session = e["sessionId"]
            msg = e.get("message") or {}
            content = msg.get("content")
            fresh = n > start
            week = week_of(e.get("timestamp"))
            base = {"project": project, "session": session, "ts": e.get("timestamp"),
                    "agent": agent, "skill": skill}

            if e.get("type") == "assistant" and isinstance(content, list):
                turn_tools = set()
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "tool_use":
                        tools[c.get("id")] = c
                        name = c.get("name")
                        inp = c.get("input") or {}
                        turn_tools.add(name)
                        if name == "Skill" and isinstance(inp.get("skill"), str):
                            skill = inp["skill"][:64]
                            base["skill"] = skill
                        if (fresh and name == "Write" and inp.get("file_path") in read_files
                                and len(inp.get("content", "")) > REWRITE):
                            weeks[week]["rewrites"] += 1
                            incidents.append({**base, "kind": "rewrite", "tool": describe(c),
                                              "size": len(inp["content"])})
                        if name == "Read":
                            read_files.add(inp.get("file_path"))
                    elif c.get("type") == "text" and c.get("text"):
                        last_text = c["text"]
                if turn_tools:
                    last_tools = turn_tools
                elif any(isinstance(c, dict) and c.get("type") == "text" for c in content):
                    last_tools = set()
                if fresh:
                    u = msg.get("usage") or {}
                    ctx = (u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                           + u.get("cache_creation_input_tokens", 0))
                    if ctx:
                        contexts[week].append(ctx)
                continue

            if e.get("type") != "user" or not fresh:
                continue
            if not sidechain and not e.get("isSidechain") and not e.get("isMeta"):
                text = user_text(content)
                if text is not None:
                    weeks[week]["user_turns"] += 1
                    if text.startswith(INTERRUPT):
                        weeks[week]["interruptions"] += 1
                        incidents.append({**base, "kind": "interruption",
                                          "before": redact(last_text)})
                    else:
                        head = text[:400]
                        answered = asked_a_question(last_text, last_tools)
                        bare = (BARE_NO.search(head) and not answered
                                and not NO_THAT_SETTLES.search(head))
                        if CORRECTION.search(head) or bare:
                            weeks[week]["corrections"] += 1
                            incidents.append({**base, "kind": "correction",
                                              "said": redact(text, 500),
                                              "before": redact(last_text)})
            for c in content if isinstance(content, list) else []:
                if not isinstance(c, dict) or c.get("type") != "tool_result":
                    continue
                out = result_text(c)
                tool = tools.get(c.get("tool_use_id"))
                if c.get("is_error"):
                    if DENIED.search(out[:400].lstrip()):
                        kind = "denied"
                    elif NONZERO.search(out.lstrip()):
                        kind = "nonzero_exit"
                    elif MISUSE in out[:200]:
                        kind = "tool_misuse"
                    else:
                        kind = "tool_error"
                    weeks[week][KIND_COUNTER[kind]] += 1
                    incidents.append({**base, "kind": kind, "tool": describe(tool),
                                      "error": redact(out)})
                elif len(out) > BIG_OUTPUT:
                    weeks[week]["big_outputs"] += 1
                    incidents.append({**base, "kind": "big_output", "tool": describe(tool),
                                      "size": len(out)})

    rows = []
    for week in set(weeks) | set(contexts):
        if week is None:
            continue
        row = {"project": project, "session": session, "agent": agent, "week": week}
        row.update({k: weeks[week].get(k, 0) for k in COUNTERS})
        ctx = contexts.get(week) or []
        row["context_median"] = int(statistics.median(ctx)) if ctx else 0
        rows.append(row)
    return incidents, rows, n


def transcript_files():
    """Every main and subagent transcript, as (path, agent type or None)."""
    main = sorted(glob.glob(os.path.join(PROJECTS_DIR, "*", "*.jsonl")))
    subs = sorted(glob.glob(os.path.join(PROJECTS_DIR, "*", "*", "subagents", "*.jsonl")))
    return [(p, None) for p in main] + [(p, _meta_agent(p) or "unattributed") for p in subs]


def _rows(name):
    path = os.path.join(LEARNING_HOME, name)
    out = []
    try:
        with open(path) as fh:
            for line in fh:
                if line.strip():
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return out


def _append(name, rows):
    ensure_home()
    with open(os.path.join(LEARNING_HOME, name), "a") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def _src(path):
    """A short stable id for a transcript, so its rows can be found again
    without writing its path, which names the owner's folders, into them."""
    return hashlib.sha1(path.encode("utf-8", "replace")).hexdigest()[:12]


def _incident_key(i):
    return (i.get("src"), i.get("ts"), i.get("kind"), i.get("said") or i.get("tool") or i.get("before"))


def scan(ignore=DEFAULT_IGNORE):
    """Read what every transcript added since the last scan.

    A transcript shorter than at the last scan was rewritten: it is read again
    from the top, its earlier metrics rows are replaced rather than counted
    twice, and an incident already in the ledger is not added again, so the
    reviewed position stays true.
    """
    state_path = os.path.join(LEARNING_HOME, "state.json")
    state = load_json(state_path, {"lines": {}, "reviewed": 0})
    new_incidents, new_rows, rewritten = [], [], set()
    for path, agent in transcript_files():
        start = state["lines"].get(path, 0)
        incidents, rows, n = scan_file(path, start, ignore, agent)
        src = _src(path)
        if n < start:
            incidents, rows, n = scan_file(path, 0, ignore, agent)
            rewritten.add(src)
        state["lines"][path] = n
        for r in incidents + rows:
            r["src"] = src
        new_incidents += incidents
        new_rows += rows
    if rewritten:
        known = {_incident_key(i) for i in _rows("incidents.jsonl") if i.get("src") in rewritten}
        new_incidents = [i for i in new_incidents if _incident_key(i) not in known]
        kept = [r for r in _rows("metrics.jsonl") if r.get("src") not in rewritten]
        ensure_home()
        tmp = os.path.join(LEARNING_HOME, "metrics.jsonl.tmp")
        with open(tmp, "w") as fh:
            for r in kept:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, os.path.join(LEARNING_HOME, "metrics.jsonl"))
    _append("incidents.jsonl", new_incidents)
    _append("metrics.jsonl", new_rows)
    state["last_scan"] = datetime.datetime.now().isoformat(timespec="seconds")
    save_json(state_path, state)
    save_json(os.path.join(LEARNING_HOME, "summary.json"), summary())
    return new_incidents, new_rows


# ---------------------------------------------------------------- metrics

def weekly(rows=None):
    """Per ISO week: sessions, the counters, and the mean context median."""
    rows = _rows("metrics.jsonl") if rows is None else rows
    weeks = defaultdict(Counter)
    seen = defaultdict(set)
    for r in rows:
        w = r.get("week")
        if not w:
            continue
        k = weeks[w]
        if not r.get("agent"):
            seen[w].add(r.get("session"))
        for c in COUNTERS:
            k[c] += r.get(c, 0) or 0
        if r.get("context_median"):
            k["context_sum"] += r["context_median"]
            k["context_n"] += 1
    out = {}
    for w in sorted(weeks):
        k = dict(weeks[w])
        k["sessions"] = len(seen[w])
        out[w] = k
    return out


def metric_value(weeks, name, labels):
    """The metric over the given week labels, or None when nothing was measured."""
    num, den, scale = METRICS[name]
    n = sum(weeks.get(w, {}).get(num, 0) for w in labels)
    d = sum(weeks.get(w, {}).get(den, 0) for w in labels)
    return None if d == 0 else round(scale * n / d, 2)


def _weeks_between(start, end):
    labels, d = [], start
    while d < end:
        y, w, _ = d.isocalendar()
        lab = f"{y}-W{w:02d}"
        if lab not in labels:
            labels.append(lab)
        d += datetime.timedelta(days=1)
    return labels


# ---------------------------------------------------------------- rules

RULE_HEAD = re.compile(r"^##\s+(R\d+)\b\s*(.*)$")
RULE_FIELD = re.compile(r"^-\s+(\w+):\s*(.*)$")


def read_rules(path=None):
    """Rules from the ledger: '## R<n> title' followed by '- key: value' lines."""
    path = path or os.path.join(LEARNING_HOME, "rules.md")
    rules, cur = [], None
    try:
        with open(path) as fh:
            for line in fh:
                m = RULE_HEAD.match(line.strip())
                if m:
                    cur = {"id": m.group(1), "title": m.group(2).strip()}
                    rules.append(cur)
                    continue
                f = RULE_FIELD.match(line.strip())
                if f and cur is not None:
                    cur[f.group(1).lower()] = f.group(2).strip()
    except OSError:
        pass
    return rules


def assess_rules(rules, weeks, today=None):
    """For each active rule: its metric for the four weeks before and after it,
    and whether its review is due. A rule with no measurable metric says so."""
    today = today or datetime.date.today()
    out = []
    for r in rules:
        item = dict(r)
        item["due"] = False
        try:
            d = datetime.date.fromisoformat(r.get("date", ""))
        except ValueError:
            item["problem"] = "no valid date"
            out.append(item)
            continue
        review = d + datetime.timedelta(days=REVIEW_AFTER_DAYS)
        item["review"] = review.isoformat()
        name = r.get("metric")
        if name not in METRICS:
            item["problem"] = f"unknown metric {name!r}; one of {', '.join(METRICS)}"
        else:
            before = _weeks_between(d - datetime.timedelta(days=REVIEW_AFTER_DAYS), d)
            after = _weeks_between(d, min(review, today + datetime.timedelta(days=1)))
            item["before"] = metric_value(weeks, name, before)
            item["after"] = metric_value(weeks, name, after)
        if r.get("status", "active") == "active" and today >= review:
            item["due"] = True
        out.append(item)
    return out


# ---------------------------------------------------------------- outputs

def summary():
    """Counts only, no text: what the Control Center reads."""
    state = load_json(os.path.join(LEARNING_HOME, "state.json"), {})
    incidents = _rows("incidents.jsonl")
    reviewed = state.get("reviewed", 0)
    pending = incidents[reviewed:]
    weeks = weekly()
    rules = assess_rules(read_rules(), weeks)
    charge = Counter((i.get("agent") or i.get("skill") or "main session") for i in pending)
    recent = list(weeks)[-8:]
    return {
        "last_scan": state.get("last_scan"),
        "incidents_total": len(incidents),
        "pending": len(pending),
        "pending_by_kind": {k: sum(1 for i in pending if i.get("kind") == k) for k in KINDS},
        "pending_by_charge": charge.most_common(10),
        "weeks": [dict(week=w, sessions=weeks[w]["sessions"],
                       **{m: metric_value(weeks, m, [w]) for m in METRICS})
                  for w in recent],
        "rules_active": sum(1 for r in rules if r.get("status", "active") == "active"),
        "rules_due": [r["id"] for r in rules if r.get("due")],
    }


def print_weekly(weeks):
    print("| week | sessions | turns | corrections /100 turns | interruptions /100 turns "
          "| tool errors /session | misuse /session | rewrites | big outputs | mean context |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for w in list(weeks)[-8:]:
        k = weeks[w]
        def v(m):
            x = metric_value(weeks, m, [w])
            return "n/a" if x is None else f"{x:.1f}"
        ctx = k.get("context_sum", 0) // k["context_n"] // 1000 if k.get("context_n") else 0
        print(f"| {w} | {k['sessions']} | {k.get('user_turns', 0)} "
              f"| {v('corrections_per_100_turns')} | {v('interruptions_per_100_turns')} "
              f"| {v('tool_errors_per_session')} | {v('tool_misuse_per_session')} "
              f"| {k.get('rewrites', 0)} | {k.get('big_outputs', 0)} | {ctx}k |")


def print_rules(assessed):
    if not assessed:
        print("No rule recorded yet.")
        return
    print("| rule | status | metric | before | after | review | due |")
    print("|---|---|---|---|---|---|---|")
    for r in assessed:
        fmt = lambda x: "n/a" if x is None else x  # noqa: E731
        print(f"| {r['id']} {r.get('title', '')} | {r.get('status', 'active')} "
              f"| {r.get('metric', '')} | {fmt(r.get('before'))} | {fmt(r.get('after'))} "
              f"| {r.get('review', '')} | {'yes' if r.get('due') else ''} |")
        if r.get("problem"):
            print(f"|  | problem: {r['problem']} |  |  |  |  |  |")


def digest(per_kind=30):
    state = load_json(os.path.join(LEARNING_HOME, "state.json"), {"reviewed": 0})
    pending = _rows("incidents.jsonl")[state.get("reviewed", 0):]
    print(f"# Session learning digest, {len(pending)} incidents not reviewed\n")
    by_kind = defaultdict(list)
    for i in pending:
        by_kind[i.get("kind")].append(i)
    charge = Counter((i.get("agent") or i.get("skill") or "main session") for i in pending
                     if i.get("kind") != "denied")
    if charge:
        print("## In charge when it happened\n")
        print("The agent whose transcript it is, else the last skill loaded in the session.\n")
        for who, count in charge.most_common(12):
            print(f"- {count}x {who}")
        print()
    for kind in KINDS:
        items = by_kind.get(kind, [])
        if not items:
            continue
        projects = len({i.get("project") for i in items})
        print(f"## {kind} ({len(items)}, in {projects} projects)\n")
        if kind == "denied":
            print("A permission or a hook said no. The environment's doing, usually meant;")
            print("listed so a refusal that recurs can be read, not acted on by default.\n")
        if kind == "nonzero_exit":
            print("Commands that ran and returned a non-zero status, often on purpose:")
            print("shapes only. A shape that recurs across projects is worth a look.\n")
            shapes = Counter(re.sub(r"\d+", "N", (i.get("tool") or "")[:60]) for i in items)
            for shape, count in shapes.most_common(12):
                print(f"- {count}x `{shape}`")
            print()
            continue
        if kind in ("tool_error", "tool_misuse", "denied"):
            shapes = Counter(signature(i.get("error")) for i in items)
            for shape, count in shapes.most_common(12):
                print(f"- {count}x `{shape}`")
            print()
        elif kind in ("big_output", "rewrite"):
            shapes = Counter(re.sub(r"\d+", "N", (i.get("tool") or "")[:80]) for i in items)
            for shape, count in shapes.most_common(12):
                print(f"- {count}x `{shape}`")
            print()
        for i in items[-per_kind:]:
            who = i.get("agent") or i.get("skill") or "-"
            line = f"- [{i.get('project')} {str(i.get('ts'))[:10]} {str(i.get('session'))[:8]} {who}]"
            for key in ("said", "tool", "error", "size", "before"):
                if i.get(key):
                    line += f" {key}: {i[key]}"
            print(line)
        print()
    weeks = weekly()
    print("## Weekly metrics\n")
    if weeks:
        print_weekly(weeks)
    else:
        print("No session measured yet.")
    print("\n## Rules\n")
    print_rules(assess_rules(read_rules(), weeks))


def mark_reviewed():
    state_path = os.path.join(LEARNING_HOME, "state.json")
    state = load_json(state_path, {"lines": {}, "reviewed": 0})
    state["reviewed"] = len(_rows("incidents.jsonl"))
    save_json(state_path, state)
    save_json(os.path.join(LEARNING_HOME, "summary.json"), summary())
    return state["reviewed"]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--ignore", default=DEFAULT_IGNORE,
                   help="skip sessions whose working directory contains this")
    d = sub.add_parser("digest")
    d.add_argument("--per-kind", type=int, default=30, help="sample size per kind")
    sub.add_parser("rules")
    sub.add_parser("mark-reviewed")
    sub.add_parser("pending")
    a = p.parse_args(argv)
    if a.cmd == "scan":
        inc, rows = scan(a.ignore)
        kinds = Counter(i["kind"] for i in inc)
        print(f"scanned {len({r['session'] for r in rows})} sessions, "
              f"{len(inc)} new incidents {dict(kinds)}")
    elif a.cmd == "digest":
        digest(a.per_kind)
    elif a.cmd == "rules":
        print_rules(assess_rules(read_rules(), weekly()))
    elif a.cmd == "mark-reviewed":
        print(f"reviewed up to incident {mark_reviewed()}")
    elif a.cmd == "pending":
        with contextlib.redirect_stdout(io.StringIO()):
            scan()
        print(summary()["pending"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
