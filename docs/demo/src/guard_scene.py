#!/usr/bin/env python3
"""The guard called directly, with the input Claude Code gives a PreToolUse
hook inside test-author. Real calls, real exit codes, real messages."""
import json, subprocess, sys
proj, guard, out = sys.argv[1:4]
events = []
for label, tool, inp in (
    ("Read src/booking.ts", "Read", {"file_path": "src/booking.ts"}),
    ("$ cat src/booking.ts", "Bash", {"command": "cat src/booking.ts"}),
    ("$ npx vitest run && cat src/booking.ts", "Bash", {"command": "npx vitest run && cat src/booking.ts"}),
    ("Read docs/SPEC.md", "Read", {"file_path": "docs/SPEC.md"}),
    ("$ npx vitest run", "Bash", {"command": "npx vitest run"}),
):
    call = {"tool_name": tool, "tool_input": inp, "cwd": proj, "agent_type": "test-author"}
    p = subprocess.run(["python3", guard], input=json.dumps(call), capture_output=True, text=True)
    events.append({"who": "agent", "kind": "call", "text": label})
    if p.returncode == 2:
        events.append({"who": "agent", "kind": "refused", "lines": [p.stderr.strip().replace("test-author scope: ", "")]})
    else:
        events.append({"who": "agent", "kind": "result", "lines": [f"allowed (exit {p.returncode})"]})
json.dump({"events": events, "real": 1}, open(out, "w"))
for e in events: print(e["kind"], e.get("text") or e["lines"])
