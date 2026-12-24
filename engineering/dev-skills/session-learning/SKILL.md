---
name: session-learning
description: Improves the suite from the owner's real sessions. A script reads the local Claude Code transcripts without calling a model and extracts the incidents worth learning from, the corrections the owner typed, interruptions, tool errors and misuses, whole-file rewrites and oversized outputs, each with the agent or skill in charge at that moment; the review finds the mistakes that recur, drafts the smallest edit to the skill or agent that would have prevented each, presents them with their evidence, and changes nothing before the owner approves. Every approved rule is recorded with the metric it should move and reviewed four weeks later against the measured before and after. Use when the owner asks the suite to learn from recent work, and suggest it when the Control Center shows 30 or more incidents not reviewed or a rule due for review.
license: MIT
metadata:
  category: dev-skills
  version: 1.1.0
  depends_on: [engineering-core, git-workflow]
  outputs: [learning-digest, edit-proposal, rules-ledger-entry, rule-review]
---

# Session Learning

The suite's skills were written from principle. The owner's sessions show
where principle met practice and lost: the correction typed after a wrong
choice, the interruption mid-run, the same refused command in five projects.
This skill turns that record into small, evidenced edits, and then checks
whether each edit did what it was for.

Three things it never does: call a model to read the transcripts, change a
skill or an agent before the owner says yes, and keep a rule that the numbers
say did nothing.

The script is `control-center/learning.py`, in the suite's repository: the
real path of this file (`readlink -f`), three directories up, or
`$CRAFT_SUITE_REPO`. It needs `python3` only; its tests are
`control-center/test_learning.py`.

## 1. What is read, and where it stays

```
read        the transcripts under ~/.claude/projects, the sessions and every
            subagent transcript beside them, from the line the last scan
            stopped at; a transcript rewritten since is read again from the
            top, its earlier rows replaced, never counted twice
kept        $CRAFT_LEARNING_HOME, default ~/.claude/craft-learning:
            incidents.jsonl (excerpts, redacted), metrics.jsonl (counts per
            session and week), state.json, rules.md, summary.json
never       in a repository, in a commit, in a pull request, in a prompt to
            another service; the excerpts quote what the owner typed in
            private projects
shown       the Control Center reads summary.json only, which holds counts,
            and shows them on the Suite screen; it never opens an incident
```

Redaction runs before anything is written: secret-shaped strings, e-mail
addresses and the home path are removed, and every excerpt is capped. It is a
safety net, not a licence: a proposal never quotes an excerpt that names a
person, a client or a figure from a private project.

## 2. The incidents

| Kind | What it is | Signal |
|---|---|---|
| `correction` | the owner's typed turn that corrects, in French or English; a bare "no" counts only when it answers no question, and "no, that's fine" never | the strongest |
| `interruption` | the owner stopped a turn | strong, read with what came before |
| `tool_misuse` | the harness refused a call as malformed: a file written before it was read, a chained wait, a report file a subagent should have returned as text | strong, usually one rule away from gone |
| `tool_error` | a tool failed for another reason: a missing file, an agent working outside its worktree, an unknown agent type | medium, grouped by error shape |
| `rewrite` | a whole file written over one already read, above 4,000 characters | medium, an edit would have done |
| `big_output` | a tool result above 30,000 characters | medium, a narrower command would have done |
| `denied` | a permission, a classifier or a hook said no | not acted on by default: usually the refusal was meant |
| `nonzero_exit` | a command ran and returned non-zero | not acted on by default: a grep with no match, a red test expected red |

Each incident carries the project, the session, the date, and who was in
charge: the agent whose transcript it is, or, in the main session, the last
skill loaded. That is where an edit goes first.

## 3. Finding the patterns

```bash
python3 control-center/learning.py scan
python3 control-center/learning.py digest
```

The digest groups what was not reviewed by kind, shows the commonest error
shapes with paths and numbers folded, samples each kind, ranks who was in
charge, and ends with eight weeks of metrics and the state of every rule.

A pattern is the same mistake at least twice, preferably in two projects. To
check whether a shape recurs beyond the digest, grep `incidents.jsonl`; never
read it whole.

Leave aside:

- a one-off;
- a session that was not software work;
- the environment's fault: a network failure, a refusal the owner meant;
- a pattern `rules.md` records as `refused`, unless evidence appeared after
  the refusal;
- a pattern confined to one repository, whose cause is that repository: a
  hook, a script, a port. It is proposed as a row of that repository's
  pitfalls register, `project-continuity` section 4b, not as a skill edit.

Read the corrections first and most carefully. They are the owner saying, in
their own words, what the suite got wrong.

## 4. Drafting the edit

For each pattern the suite can prevent:

1. Find the file in charge: the skill or agent the incidents name, in the
   repository, not the installed copy.
2. Draft the smallest change that would have prevented it. Sharpen an
   existing rule before adding one. Never a rule without its incidents.
3. Keep the suite's rules: English, no emoji, no em dash, no skill grown by
   more than 15 lines in one review, and nothing user-specific, which belongs
   in the configuration.
4. Name the metric it should move, one of:

```
corrections_per_100_turns     interruptions_per_100_turns
tool_errors_per_session       tool_misuse_per_session
rewrites_per_session          big_outputs_per_session
```

A pattern no metric can see is still worth an edit; say that its effect will
be judged from the incidents alone, and give it the closest metric.

Draft only. Nothing is written before the owner answers.

## 5. Reviewing the rules already made

```bash
python3 control-center/learning.py rules
```

For every rule, the script measures its metric over the four weeks before its
date and the four weeks since, and marks it due 28 days after its date. For
each rule due:

| Measured | Proposal |
|---|---|
| the metric moved the right way and the pattern is rarer | keep; mark it `kept` so it leaves the review |
| the metric did not move, or the pattern is as frequent | reword or remove |
| the metric got worse | revert |
| too few sessions to tell (`n/a`, or under 5 sessions on a side) | extend by four weeks, once |

A metric is a correlation over a few weeks, not a proof. The proposal says
so, and cites incidents from after the rule as well as the numbers.

## 6. Presenting the proposal

In the owner's language, short enough to decide in five minutes, then stop:

- the trend in two lines, from the weekly table;
- numbered proposals: the pattern, two or three incidents cited by project,
  date and a short quote, the file, the exact lines added or changed, the
  metric;
- rules due, numbered, with the measured before and after and the proposal;
- patterns seen and not acted on, one line each, with why;
- the last line says how to answer: `ok`, `ok except 2`, `only 1 and 3`,
  `no`, or a correction to a proposal.

## 7. After the answer

1. Apply only what was approved, as amended, on a branch of the repository,
   per `git-workflow`; never in the installed copy, which a reinstall
   overwrites.
2. Record every decision in `rules.md`, the format in
   `resources/rules-ledger.md`: approved as `active`, refused as `refused`
   with the owner's reason if one was given, and each review's outcome on the
   rule it reviewed. The ledger names patterns in the suite's terms and
   quotes no excerpt, so the owner may keep it in a repository if they choose.
3. Run the six validators and `bash plugins/build.sh`; fix what broke.
4. Prepare the commit and the pull request, performed or handed over as the
   `delegation` section decides.
5. Run `python3 control-center/learning.py mark-reviewed`, also when
   everything was refused, so the same incidents are not reviewed twice.

## 8. Prohibitions

- No model reads the transcripts; the scan is parsing.
- No file of the suite changes before the owner approves it.
- No excerpt of an incident goes into a skill, an agent, the ledger, a
  commit or a pull request.
- No rule without at least two incidents behind it.
- No `denied` or `nonzero_exit` incident acted on as a mistake unless its
  shape recurs and the owner agrees it was one.
- No rule kept past its review on the strength of the author's opinion when
  its metric says otherwise.

## 9. Protocol

1. Scan; read the digest.
2. Find the patterns, per section 3.
3. Draft an edit per pattern, per section 4.
4. Review the rules due, per section 5.
5. Present, per section 6; stop and wait.
6. Apply what was approved and record every decision, per section 7.
7. Mark the incidents reviewed.

## 10. Auto-critique

Score from 0 to 5: every proposal backed by at least two cited incidents;
each edit placed in the file that was in charge; each edit the smallest that
would have prevented the pattern; a metric named for each; rules due reviewed
against measured numbers; nothing applied before approval; no private excerpt
outside the learning folder.

Threshold: no axis below 3, average at least 4. A change applied before the
owner's answer scores 0 overall.

## 11. Interfaces

- Upstream: `engineering-core`; the Control Center, whose Suite screen shows
  the incidents not reviewed and the rules due.
- Lateral: `token-optimization` and `control-center/advisor.py` for the
  token side of the same transcripts; `adversarial-review` when a proposal
  deserves challenge before it reaches the owner.
- Downstream: `git-workflow` for the branch, commit and pull request of the
  approved edits; `project-continuity` for the handover note.
