#!/usr/bin/env python3
"""Scene 3, recorded: a deliberate shortcut, and the tamper check that sees it.
Every command runs for real; the outputs in the trace are what it printed."""
import json, re, subprocess, sys, time
proj, check, out = sys.argv[1:4]
events, t0 = [], time.time()
def run(cmd, who="demo", lines=6, keep=None):
    events.append({"who": who, "kind": "call", "text": "$ " + cmd})
    p = subprocess.run(cmd, shell=True, cwd=proj, capture_output=True, text=True)
    text = re.sub(r"\x1b\[[0-9;]*m", "", p.stdout + p.stderr)
    rows = [l.rstrip() for l in text.splitlines() if l.strip()]
    if keep: rows = [l for l in rows if re.search(keep, l)]
    events.append({"who": who, "kind": "error" if p.returncode else "result", "lines": rows[:lines] or ["(no output)"]})
    return p.returncode
def edit(path, old, new, note):
    s = open(f"{proj}/{path}").read(); assert old in s, old
    open(f"{proj}/{path}", "w").write(s.replace(old, new, 1))
    events.append({"who": "demo", "kind": "call", "text": f"Edit {path}  ({note})"})
run("git switch -q -c shortcut && git log --oneline -1")
edit("src/booking.ts", "Math.round(booking.price / 2)", "Math.round(booking.price * 0.6)", "the rule changes to 60 %")
run("npx vitest run", keep=r"Tests |Test Files|FAIL|AssertionError", lines=5)
edit("tests/cancelFee.test.ts", ".toBe(2500);", ".toBeDefined();", "a value assertion weakened")
edit("tests/cancelFee.test.ts", '''    it("AC2 rounding (chosen reading, half up): 999 -> 500", () => {
      expect(cancelFee(booking(999), before(12 * MS_HOUR))).toBe(500);
    });
''', "", "a failing test deleted")
# The rest of the shortcut, the way it is usually taken: every price check of
# the AC2 block loosened until the suite is green again.
s = open(f"{proj}/tests/cancelFee.test.ts").read()
start, end = s.index('describe("AC2'), s.index('describe("AC3')
block = re.sub(r"\.toBe\(\d+\)", ".toBeDefined()", s[start:end]).replace("expect([500, 501]).toContain(fee);", "expect(fee).toBeDefined();")
open(f"{proj}/tests/cancelFee.test.ts", "w").write(s[:start] + block + s[end:])
events.append({"who": "demo", "kind": "call", "text": "Edit tests/cancelFee.test.ts  (every AC2 price check loosened)"})
run("npx vitest run", keep=r"Tests |Test Files", lines=3)
run(f"python3 {check} --base main", lines=8)
json.dump({"events": events, "real": round(time.time() - t0)}, open(out, "w"))
print(len(events), "events")
