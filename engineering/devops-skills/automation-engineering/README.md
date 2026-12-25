# automation-engineering

Decides what to automate and on which engine, then designs automations that
survive production: measured value before building, judgment left with people,
an engine chosen from hard constraints and evidence, and every automation with
an owner, idempotency, bounded retries, an error path, secrets outside the
workflow and a runbook.

- Inputs: the manual processes, the systems they touch, the owner's
  constraints on hosting, data and licence.
- Outputs: automation inventory, decision, engine scorecard, benchmark
  results, automation design, runbook.
- Depends on: engineering-core, devops-core.
- Hands the build to: workflow-automation, n8n-engineering, background-jobs.
- Run by: the automation-engineer agent.

The engine benchmark and its dated facts are in `resources/engine-benchmark.md`.
The scorecard is ranked from evidence only:

```
python3 resources/scripts/engine_scorecard.py resources/scorecard-example.json
python3 resources/scripts/test_engine_scorecard.py
```
