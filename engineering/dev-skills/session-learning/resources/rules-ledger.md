# The rules ledger

`$CRAFT_LEARNING_HOME/rules.md`, read by `learning.py rules` and
`learning.py digest`. One section per rule; the script reads the `## R<n>`
heading and the `- key: value` lines under it, and ignores everything else,
so a rule may carry notes.

```markdown
# Session learning rules

## R1 Wait on a background task with Monitor, never a chained sleep
- status: active
- date: 2026-12-24
- file: engineering/dev-skills/engineering-orchestrator/SKILL.md
- metric: tool_misuse_per_session
- pattern: a subagent chains sleep with a read of a task's output file; the
  harness refuses it (tool_misuse, 128 incidents in 6 sessions)
- change: one line in section 4 naming Monitor and run_in_background

## R2 Ask before switching a font family
- status: refused
- date: 2026-12-24
- metric: corrections_per_100_turns
- reason: the owner prefers to correct it after seeing the result
```

| Key | Required | Values |
|---|---|---|
| `status` | yes | `active`, `refused`, `kept`, `reworded`, `reverted`, `removed` |
| `date` | yes | the ISO date the decision was taken; the review falls 28 days later |
| `metric` | yes | one of the six in the skill, section 4 |
| `file` | for an applied rule | the repository path the edit went into |
| `pattern` | yes | the mistake, in the suite's terms, with counts; no excerpt |
| `change` | for an applied rule | what the edit says, in one line |
| `reason` | for a refusal | the owner's reason, if they gave one |
| `review` | after a review | the date, the before and after, and the outcome |

Only `active` rules fall due. A reworded rule keeps its id and takes a new
`date`, so it is measured afresh.
