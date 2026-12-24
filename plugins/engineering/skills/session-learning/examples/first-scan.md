# The first scan, on the owner's machine

Run on 2026-12-24 against every transcript on the machine where the suite is
developed: 837 transcript files, sessions and subagents, in 43 projects, read
in about 80 seconds; later scans read only the new lines. Counts only here:
the excerpts stay in the learning folder, per the skill, section 1.

## What the first version of the script got wrong

The script was run before its tests were written, and its output read. Four
defects showed, each now fixed and covered by a test:

| Seen | Cause | Fix |
|---|---|---|
| 59 corrections, most of them a skill's whole text | a loaded skill is injected as a user turn | records marked `isMeta`, and text that opens as a skill body, are not the owner's |
| 3,612 tool errors, half of them `Exit code 1` | a grep with no match and a red test run are failures to the harness | `nonzero_exit` counted apart and not acted on by default |
| "non c'est bon" and "c'est pas mal" as corrections | the pattern took any "no" and any "c'est pas" | a no that settles, and praise, are excluded; a bare no counts only when it answers no question |
| one project counted as 233 | an agent in a worktree took the worktree's folder as its project | the project is read above `.claude/worktrees/` |

Forge's extractor, which this one rebuilds, has the first, third and fourth,
reads no subagent transcript at all, and counts a rewritten transcript twice.

## What it found

After the fixes, 4,525 incidents, none reviewed yet:

| Kind | Count |
|---|---|
| tool error | 1,886 |
| non-zero exit | 1,621 |
| oversized output | 374 |
| tool misused | 335 |
| refused by a permission or hook | 249 |
| whole-file rewrite | 35 |
| correction typed | 19 |
| interruption | 6 |

Three shapes stand out, each a candidate for the first review rather than a
rule already made:

- 1,798 refusals of an agent isolated in a worktree that tried to act outside
  it, in 2 sessions of 2 projects, spread over the implementation agents and
  the reviewer. One instruction in the dispatch brief, the worktree's path and
  that nothing outside it is touched, would have prevented most.
- 128 waits written as `sleep` chained with a read of a task's output, refused
  by the harness, in 6 sessions. The harness names the fix in its own refusal.
- 15 files written before they were read, in 6 sessions of 5 projects.

The 19 corrections, in 4 projects, are the first thing the review reads.
