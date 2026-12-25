---
name: automation-engineering
description: Decides what to automate and on which engine, then designs automations that survive production. Inventories the manual work and measures it before automating, refuses automations that cost more than they save or that remove a human decision the law or the owner requires, chooses the engine from hard constraints and evidence with a dated benchmark and a scorecard script that refuses a score without evidence, and designs each automation with an owner, a trigger, idempotency, bounded retries, an error path, a human in the loop where judgment is needed, secrets outside the workflow, observability and an exit plan. Engine-agnostic: hands the build to workflow-automation over a connector, to n8n-engineering on n8n, or to background-jobs when the automation belongs in the application's code. Use when a project asks for automation, integrations between tools, scheduled business processes, or a choice between automation tools.
license: MIT
metadata:
  category: devops-skills
  version: 1.0.0
  depends_on: [engineering-core, devops-core]
  outputs: [automation-inventory, automation-decision, engine-scorecard, benchmark-results, automation-design, runbook]
---

# Automation Engineering

An automation is a small production system that runs when nobody watches. It
saves time only if it keeps doing the right thing on the bad days: the
duplicate webhook, the partner API that answers slowly, the record that is
missing a field. Most failed automations were not built badly; they were
chosen badly, or nobody owned them.

## 1. Measure before automating

```
inventory   each candidate process: who does it, how often, how long each
            time, what it touches, what goes wrong today
value       time saved per month, errors avoided, delay removed; against
            the cost to build, to run and to keep running
judgment    the steps that need a human decision stay with a human; the
            automation prepares and routes, it does not decide what the law
            or the owner reserves to a person
volume      a process done twice a year by one person is documented, not
            automated, unless an error in it is costly
```

The result is a ranked list with the reason for each yes and each no. "We
could automate it" is never the reason.

## 2. Where the automation lives

| Situation | Home |
|---|---|
| glue between business tools, changed by people who do not write code | a workflow engine, per section 3 |
| logic that belongs to the product, needs its data model and its tests | the application's own jobs and queues, per `background-jobs` |
| long running processes that must survive restarts for days | a durable execution engine or the application with a state machine |
| a one-off migration or a data fix | a script under `database-operations`, not an automation |

## 3. Choosing the engine

Hard constraints eliminate, then weighted criteria rank, each score backed by
evidence: `resources/engine-benchmark.md` holds the constraints, the criteria,
the benchmark run and the facts gathered with their dates and confidence.

- Licence is a constraint, read at its primary source on the decision date:
  an engine whose licence forbids hosting it for clients cannot run client
  automations sold as a service, however good it is.
- Data residency and the countries concerned come from
  `digital-law-compliance`.
- On a shortlist of two or three, the same representative workflow is built
  and abused on each, per the benchmark run; the results are the evidence.
- The scorecard is a file, ranked by `resources/scripts/engine_scorecard.py`,
  which refuses a score without evidence, eliminates on a failed constraint,
  sets aside a candidate with an unsourced constraint, and says when the top
  two are too close for the scores to decide.
- The choice and what would reverse it are recorded with `decision-records`.

## 4. Designing each automation

```
owner        a named person who is told when it fails and decides on changes
trigger      what starts it, and what must not: a test event, a replay, a
             loop between two automations that trigger each other
idempotency  every effect keyed so a repeated trigger does not repeat it:
             no second invoice, email or record
retries      bounded, with backoff, only on errors that can succeed later;
             never on a refusal, a validation error or a payment decline
error path   a failure goes to a named place: an error workflow, an alert to
             the owner, a queue of items to handle by hand; never silence
human step   approval or review where judgment is needed, with a timeout and
             what happens when nobody answers
secrets      in the engine's credential store or the secret manager, never in
             the workflow definition, a node parameter or a log
data         only the fields the step needs; personal data handled per
             `data-privacy`; retention of execution logs set, not default
limits       rate limits of every API called, respected; a cap on items per
             run so a bad trigger cannot send ten thousand messages
observe      execution history kept, failures alerted, a weekly look at
             volume and error rate
exit         the definition exported as a file and versioned; what would be
             lost moving to another engine is known
```

## 5. Verifying before it runs alone

- Run the happy path, then each failure the design names: the duplicate
  trigger, the slow or failing API, the missing field, the empty batch.
- Run it on test data or a sandbox account; never against real customers
  during development.
- Confirm the error path reaches the owner, by causing an error.
- Write the runbook: what it does, how to pause it, how to replay a failed
  item, who owns it.

## 6. Prohibitions

- No automation without a named owner and an error path.
- No automation of a decision the law or the owner reserves to a person.
- No secret in a workflow definition, parameter, export or log.
- No engine chosen without its licence read for the intended use.
- No score in a scorecard without evidence; no benchmark fact without a date
  and a source.
- No retry on an error that cannot succeed later.
- No automation sending to real people before it was run on test data.

## 7. Protocol

1. Inventory and measure the candidates per section 1; rank them.
2. Decide where each automation lives per section 2.
3. If an engine is needed and none is chosen, run section 3: constraints,
   benchmark run on a shortlist, scorecard, decision record.
4. Design each automation per section 4.
5. Hand the build: `workflow-automation` over a connector, `n8n-engineering`
   on n8n, `background-jobs` in the application.
6. Verify per section 5 and deliver the runbook.
7. Review volume, errors and value after a month; retire what does not pay.

## 8. Interfaces

- Upstream: `engineering-core`, `devops-core`, `requirements-analysis`.
- Downstream: `workflow-automation` to build through a connector,
  `n8n-engineering` for n8n, `background-jobs` for automation inside the
  application, `observability` for alerts, `technical-documentation` for the
  runbook.
- Lateral: `decision-records` for the engine choice, `secrets-management`,
  `data-privacy`, `digital-law-compliance` for residency and the countries
  concerned, `dependency-selection` for extensions and community nodes,
  `rate-limiting` for the APIs called.
- Run by: the automation-engineer agent, named without backticks because it
  is not a skill.

## 9. Auto-critique

Score from 0 to 5: every automation justified by a measured value, judgment
left with people, the engine chosen on constraints and evidence with its
licence read, every design with an owner, idempotency, bounded retries and an
error path, no secret in a definition, verified on its failures before running
alone, and a runbook.

Threshold: no axis below 3, average at least 4. An automation without an
owner or an error path scores 0 on the fourth axis and is not delivered.
