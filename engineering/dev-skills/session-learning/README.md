# session-learning

Improves the suite from the owner's real sessions. A script reads the local
transcripts without a model and extracts the incidents worth learning from:
corrections the owner typed, interruptions, tool errors and misuses,
whole-file rewrites, oversized outputs, each with the agent or skill in
charge. The review drafts the smallest edit that would have prevented each
recurring mistake, changes nothing before the owner approves, and measures
every rule four weeks later.

- Inputs: the transcripts under `~/.claude/projects`, the rules ledger.
- Outputs: the digest, numbered proposals, ledger entries, rule reviews.
- Depends on: engineering-core, git-workflow.
- Lateral: token-optimization, adversarial-review.
- Downstream: git-workflow, project-continuity.

```
python3 control-center/learning.py scan
python3 control-center/learning.py digest
python3 control-center/learning.py rules
python3 control-center/learning.py mark-reviewed
python3 control-center/test_learning.py
```

Rebuilt from the review of Forge, with its author's agreement. This version
reads the subagent transcripts as well as the sessions, names the agent or
skill in charge of each incident, separates refusals and non-zero exits from
real errors, does not take an answer to a question for a correction, files
each metric under the week of its records rather than the file's date,
replaces a rewritten transcript's rows instead of counting them twice, and
measures each rule before and after on its own. The Control Center shows the
counts on its Suite screen. Each of its 72 tests was checked by planting the
fault it guards against.
