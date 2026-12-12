#!/usr/bin/env python3
"""Keep a test author blind to the implementation it writes tests for.

A PreToolUse hook. It reads the tool call Claude Code sends on stdin and the
scope the dispatcher wrote for this run, and refuses any call outside it, so
the blindness of `test-author` is enforced by the runtime instead of reported
by the agent.

The scope, `.test-author-scope.json` at the project root, written by whoever
dispatches the agent and removed after the run:

    {
      "read":  ["docs/SPEC.md", "src/bookings/booking.dto.ts", "tests/**"],
      "write": ["tests/**", "src/**/*.test.ts"],
      "run":   ["npx vitest run", "npm test"]
    }

  read   globs the agent may read or search; everything else is refused
  write  globs it may create or edit; implementation files never belong here
  run    command prefixes it may execute, alone, with arguments only after

Refused: Read, Grep or NotebookRead outside `read`, a Grep with no path, Edit
or Write outside `write`, and any Bash command that is not one of `run` or that
chains, pipes, redirects or substitutes. Glob is allowed: it returns names,
never contents. With no scope file, every read, write and command is refused,
because a missing scope must not mean an open one.

Exit status 0 lets the call through; 2 refuses it, the reason on stderr for
the agent to read.
"""
import fnmatch
import json
import re
import os
import shlex
import sys
from pathlib import Path

SCOPE_FILE = ".test-author-scope.json"
READ_TOOLS = {"Read", "NotebookRead"}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_SYNTAX = (";", "&&", "||", "|", "`", "$(", ">", "<", "\n")
QUOTED = re.compile(r"""["']([^"'\n]+\.[A-Za-z0-9]{1,6})["']""")


def relative(path, root):
    """The path relative to the project, or None when it leaves the project."""
    try:
        p = Path(path)
        p = (p if p.is_absolute() else root / p).resolve()
        return p.relative_to(root).as_posix()
    except (ValueError, OSError):
        return None


def matches(rel, globs):
    return rel is not None and any(fnmatch.fnmatch(rel, g) for g in globs)


def decide(call, root, scope):
    """None to allow, or the reason to refuse."""
    tool = call.get("tool_name", "")
    inp = call.get("tool_input") or {}
    # Claude Code names the subagent a hook fires in, and names nothing for the
    # main session, as a live run showed. Only test-author is ever restricted,
    # so the hook can be wired in settings without touching anyone else.
    if call.get("agent_type") != "test-author":
        return None
    if scope is None:
        if tool == "Glob":
            return None
        return f"no {SCOPE_FILE} at the project root: the dispatcher must write the scope before this run"
    if tool == "Glob":
        return None
    if tool in READ_TOOLS:
        rel = relative(inp.get("file_path") or inp.get("notebook_path") or "", root)
        if rel == SCOPE_FILE:
            return None  # its own scope is never a secret from it
        return None if matches(rel, scope.get("read", [])) else f"{rel or 'that path'} is outside the read scope"
    if tool == "Grep":
        if not inp.get("path"):
            return "a search with no path would read the implementation; give a path inside the read scope"
        rel = relative(inp["path"], root)
        ok = matches(rel, scope.get("read", [])) or any(
            g.endswith("/**") and rel is not None and (rel == g[:-3] or rel.startswith(g[:-2]))
            for g in scope.get("read", []))
        return None if ok else f"{rel or 'that path'} is outside the read scope"
    if tool in WRITE_TOOLS:
        rel = relative(inp.get("file_path") or inp.get("notebook_path") or "", root)
        if not matches(rel, scope.get("write", [])):
            return f"{rel or 'that path'} is outside the write scope"
        content = " ".join(str(inp.get(k, "")) for k in ("content", "new_string", "new_source"))
        for edit in inp.get("edits") or []:
            content += " " + str(edit.get("new_string", ""))
        for literal in QUOTED.findall(content):
            target = relative(literal, root)
            if (target and (root / target).is_file()
                    and not matches(target, scope.get("read", []) + scope.get("write", []))):
                return f"the content names {target}, a file outside the scope, as a literal path"
        return None
    if tool == "Bash":
        cmd = (inp.get("command") or "").strip()
        if any(tok in cmd for tok in SHELL_SYNTAX):
            return "only a single test command may run: no chaining, pipe, redirection or substitution"
        try:
            words = shlex.split(cmd)
        except ValueError:
            return "the command could not be parsed"
        for allowed in scope.get("run", []):
            prefix = shlex.split(allowed)
            if words[:len(prefix)] == prefix and not any(
                    w.startswith(("/", "..")) for w in words[len(prefix):]):
                return None
        return f"'{cmd}' is not one of the commands the scope allows: {', '.join(scope.get('run', []))}"
    return None


def load_scope(root):
    path = root / SCOPE_FILE
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text())
    except ValueError:
        return {"read": [], "write": [], "run": []}
    return data if isinstance(data, dict) else {"read": [], "write": [], "run": []}


def main(stdin=None):
    try:
        call = json.loads((stdin or sys.stdin).read() or "{}")
    except ValueError:
        print("blind_guard: unreadable hook input", file=sys.stderr)
        return 2
    root = Path(call.get("cwd") or os.getcwd()).resolve()
    reason = decide(call, root, load_scope(root))
    if reason:
        print(f"test-author scope: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
