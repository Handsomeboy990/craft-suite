---
name: token-optimization
description: Reusable discipline for keeping context and token use proportional to the task during orchestration, not after the fact: incremental reads instead of full-repository sweeps, decomposition instead of one oversized dispatch, canonical project documents instead of re-exploration, and structured handoffs instead of full context transfer. Never trades this for skipped verification. Use throughout any multi-step or multi-agent task.
license: MIT
metadata:
  category: dev-skills
  version: 1.3.0
  depends_on: [engineering-core]
  outputs: [context-budget, decomposition-notes, reuse-notes]
---

# Token Optimization

The Control Center's advisor reads a transcript after the work is done and
finds what was wasted. This skill is the discipline applied while the work
happens, so that transcript has less to find. Same seven wasteful patterns,
defined once, in one place: this skill names them, the advisor measures them.
Neither restates the other's definition.

## 1. Relationship to the Control Center advisor

```
this skill        the discipline followed during the work
the advisor       the retrospective measurement of a finished transcript
```

The advisor cannot instruct an agent mid task; it reads what already
happened. This skill cannot measure anything; it has no access to token
counts. Together they close the loop: this skill's section 2 names the same
seven patterns `control-center/advisor.py` detects, so a finding in the
advisor and a rule here are one vocabulary, not two.

| Pattern | This skill's rule | The advisor's signal |
|---|---|---|
| repeated exploration | section 3, read once, reuse the note | a file read three times or more in a session |
| edit churn | section 3, decompose before dispatching | a file edited four times or more |
| command repetition | section 3, batch before running | a command shape repeated five times or more |
| low cache reuse | section 4, keep context stable across steps | cache reuse ratio under 0.5 with meaningful cache created |
| large output | section 5, proportional output | three or more outputs above the large-output threshold |
| broad scope | section 3, decompose | one session with many messages, tool types and files together |
| missing project context | section 4, read the canonical note first | a project explored from scratch three or more sessions running |

## 2. What this skill never sacrifices

Stated first, because an optimization skill is the one most likely to be
misread as permission to cut corners.

- A mandatory gate from `engineering-orchestrator` section 4 is never skipped
  to save tokens.
- A security or correctness finding is never left unverified to save a
  re-read.
- Context is never hidden from a reviewer or a handoff to shorten it; it is
  summarized, with the summary naming what it dropped.
- Verification is never replaced by a shorter but less certain check.

Optimization here means proportion, not omission.

## 3. During exploration and implementation

- **Read once, reuse the note.** A file read during exploration is not
  re-read to confirm what a decision record, a continuity note or an earlier
  message in the same session already established. Point to the earlier
  finding instead.
- **Incremental over exhaustive.** Read the function, then its immediate
  callers, before reading the whole file; read the whole file before reading
  the whole directory. Escalate breadth only when the narrower read left a
  real question unanswered.
- **Decompose before dispatching.** A task classified HIGH by breadth alone,
  per `task-complexity` section 6, is split before it is handed to an agent,
  not handed over whole and hoped to fit.
- **Batch mechanical commands.** A search repeated with small variations is
  restated as one command covering all variations, not run once per
  variation. The same command with identical input three times running is
  not waste but a loop, stopped by `engineering-orchestrator` section 6
  rule 6.
- **One pass per finding.** A rejected finding is not re-litigated in the
  same form, per `engineering-orchestrator` section 6 rule 2. Re-raising it
  costs the same tokens twice for the same answer.

## 3b. Session economy

A session's cost grows with its age, not with the difficulty of the task: a
two-line answer late in a long session rereads the whole history, which the
Control Center shows as cache reads per session. Each rule below names where
its effect is measured.

| Rule | Measured by |
|---|---|
| One session per subject and per repository: framing, a feature or a group of features, polish, deployment. A session ends with the `project-continuity` note, and the next starts from it. Suggest a new session when the subject changes or the history is long. | cache reads per session, Control Center |
| Edit a file; never rewrite one already read. Generate a large file with a script, not through the conversation. | `rewrites_per_session`, `session-learning` |
| Command output stays in the history for good: pass it through a filter or a quiet flag, and show a test run as its summary and its failures. | `big_outputs_per_session`, `session-learning`; large outputs, the advisor |
| Read a large file by range after a search, not whole. | repeated exploration, the advisor |
| Screenshots for checking are thumbnails or one grid; full size only for the final look. | input tokens of the turns that carry them |
| Run the tests that cover the change while working, the full suite once before a commit or a push, and let continuous integration run the rest. | repeated commands, the advisor |
| Where agents are in use, heavy reading, a codebase, logs, transcripts, goes to one that writes its findings to a file and returns a few lines. | the subagents' share and the session's work, Control Center |
| Messages to the user are short; detail goes to a file only when asked. | output tokens per turn |

A rule that its measure says made no difference is a candidate for
`session-learning`'s four-week review, like any other.

## 4. Across steps and across agents

- **Canonical documents over re-exploration.** `project-continuity`'s note,
  a `decision-records` entry, or the architecture document already answers
  what a fresh exploration would re-derive at cost. Read the canonical
  document first; explore only what it does not cover.
- **Structured handoffs over context dumps.** `agents/handoff-protocol.md`
  exists precisely so the next agent receives what it needs, not everything
  the previous one saw. A handoff padded with full file contents the next
  agent can read itself has not saved anything; it has moved the cost and
  added a copy that can go stale.
- **Stable context across a sequence.** Reordering steps so that adjacent
  steps share more of their context costs nothing and reduces how much must
  be re-established at each boundary.
- **Governing rules are dropped last.** When context must shrink, a
  compaction, a summary, a handoff, old tool output goes first and the
  rules that govern the work go last: the loaded skill text, the tree's
  constitution, the gates that apply, and the user's approved instructions
  and corrections. A summary that replaces a longer record is written in the
  sections of `project-continuity` and merged by its rules, section 5:
  newest wins, nothing open is dropped silently.

## 5. Proportional output

- An answer sized to the question. A one-line question does not receive a
  restated plan, a summary of context already shared, and a conclusion; it
  receives the answer.
- A generated artefact (a report, a document, a bulk file set) is sized to
  what was asked for, not padded to demonstrate thoroughness.
- A finding is stated once, with its evidence, not restated in a summary that
  repeats the same evidence a second time.
- An output too large to be read whole, a long log, a full test report, a
  large diff, a generated listing, goes to a file and travels by path. What
  stays inline is its size and the excerpt that carries the result: the
  failing lines, the counts, the verdict line. The reader pages through the
  file for the rest. Evidence a handoff owes is still quoted inline, by that
  excerpt; the path adds the full record, it does not replace the proof. The
  file sits where the receiver can read it, outside the committed tree when
  it is scratch, and holds no secret.
- Tool output that must stay inline is compacted by its kind, keeping what
  answers the question and counting what was dropped, and passed through
  untouched when a filter fails: `resources/tool-output-compaction.md`.

## 6. What this skill does not do

- It does not set a token budget number; no reliable per-task token
  measurement exists at authoring time, and inventing one would be exactly
  the fabricated metric `engineering-core` section 2 forbids.
- It does not override a mandatory gate, a verification requirement, or a
  security finding, per section 2.
- It does not replace `model-routing`'s job of choosing a model tier; the two
  are read together, since a wrong model choice and a wasteful context both
  cost tokens for different reasons.

## 7. Protocol

1. Before reading anything, check whether a canonical document already
   answers the question: `project-continuity`'s note, a decision record, the
   architecture document.
2. Read incrementally, narrowest scope first, escalating only on a real
   unanswered question.
3. Before dispatching a task to an agent, apply `task-complexity` section 6:
   decompose a breadth-driven HIGH or CRITICAL task before dispatch.
4. Write the handoff per `agents/handoff-protocol.md`, referencing canonical
   documents rather than repeating their content.
5. Size the output to the question, and send a large output by path with
   its excerpt, per section 5.
6. Never apply steps 1 through 5 in a way that skips a gate from
   `engineering-orchestrator` section 4 or a finding that needs verification.

## 8. Auto-critique

Score from 0 to 5: no file was re-read that an existing note already covered,
no oversized dispatch was sent where decomposition applied, the handoff
referenced canonical documents instead of repeating them, the output was
sized to the question, a large output went by path with its excerpt, the
governing rules survived every compaction, no gate or verification was
skipped in the name of this skill.

Threshold: no axis below 3, average at least 4. Skipping a gate or a
verification step to save tokens scores 0 on that axis regardless of the
rest, because section 2 makes that trade categorically wrong, not merely
costly.

## 9. Interfaces

- Upstream: `engineering-core`.
- Lateral: `task-complexity` for decomposition triggers, `model-routing` for
  the escalation events both skills read, `project-continuity` and
  `decision-records` for the canonical documents section 4 reuses,
  `agents/handoff-protocol.md` for the handoff format.
- Downstream: `engineering-orchestrator` anti-loop rules, which this skill
  supports rather than restates.
- Measured, retrospectively, by: `control-center/advisor.py`, per the
  correspondence table in section 1.
