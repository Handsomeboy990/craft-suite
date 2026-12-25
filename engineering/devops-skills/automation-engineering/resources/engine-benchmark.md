# Automation engine benchmark

How engines are compared, and the facts gathered so far. The facts table is
dated and every row says how sure it is; it is re-read at its sources on the
day of a decision, because licences and pricing change. Pricing is never
copied here: it is read from the vendor's page on the decision date.

## Hard constraints first

A constraint eliminates; a criterion ranks. Typical constraints, chosen with
the owner before any scoring:

```
hosting        must run on infrastructure the owner controls, or may be a
               hosted service
residency      where the data may be stored and processed, per
               digital-law-compliance for each country concerned
licence        the use intended is permitted: internal automation only, or
               automations delivered to clients, or the engine embedded in a
               product sold to others
connectors     the systems that must be reached have a maintained connector
               or a documented API the engine can call
operations     who runs it: a team that can operate a server, a database and
               a queue, or nobody
```

## Criteria, weighted per decision

| Criterion | What is measured, never assumed |
|---|---|
| fit | the share of the planned workflows the engine expresses without custom code, counted on the real list |
| reliability | retries, error paths, idempotency support, durable execution, observed by killing a run halfway |
| operations | what must be run and backed up (database, queue, workers, key), and the upgrade path |
| security | secret storage and encryption, access control, audit log, isolation of code steps, supply chain of extensions |
| versioning | whether workflows live as reviewable files with environments, or only in a database |
| observability | execution history, alerting on failure, metrics, log export |
| cost | at the expected volume, from the pricing page or the infrastructure bill, dated |
| exit | export format and how much is lost moving to another engine |

Scores are 0 to 5 with the evidence that produced them, recorded in a
scorecard and ranked with `scripts/engine_scorecard.py`. A score without
evidence is refused by the script.

## The benchmark run

On a shortlist of two or three, the same representative workflow is built on
each (a webhook in, a lookup, a branch, a call out, an error path), then:

1. Kill the run between the lookup and the call out; record what resumes and
   what is duplicated.
2. Make the outbound call fail three times; record the retries and the alert.
3. Send the same webhook twice; record whether the effect happens twice.
4. Export the workflow, delete it, import it on a clean instance; record what
   is lost.
5. Measure the operator's time to install, upgrade and back up.

The results are evidence for the reliability, versioning, operations and exit
scores.

## Facts gathered, 2026-12-25

| Engine | Kind | Licence | Self-hosting | Status of the fact |
|---|---|---|---|---|
| n8n | visual workflows with code steps | Sustainable Use License (fair-code, not OSI open source); files marked `.ee.` under the n8n Enterprise License. Use limited to internal business purposes or non-commercial use; the licence FAQ lists hosting n8n as a service and letting clients build workflows as prohibited | yes, the community edition is the self-hosted version; queue mode with Redis and workers, Postgres recommended over SQLite for it | official: docs.n8n.io, licence pages and queue mode pages |
| Node-RED | flow-based, event and device oriented | Apache 2.0, copyright the OpenJS Foundation | yes | official: nodered.org/about/license |
| Activepieces | visual workflows | community edition MIT; enterprise features under a commercial licence | yes | official: activepieces.com/docs/about/license |
| Kestra | declarative orchestration, YAML | open source edition Apache 2.0; enterprise paid | yes | secondary sources only; read the repository LICENSE |
| Windmill | scripts and flows, developer oriented | core AGPLv3, enterprise commercial; one source reports a LICENSE change on 2026-10-25 | yes | secondary sources only; the reported change is unconfirmed: read the repository LICENSE |
| Trigger.dev | background jobs as code | reported Apache 2.0 | reported yes | one secondary source; to verify |
| Temporal | durable execution as code | not confirmed | not confirmed | not verified: read the server repository LICENSE |
| Zapier, Make | hosted services | proprietary | no | to verify on the vendors' terms on the decision date |

A row marked secondary or not verified never decides a licence constraint;
the constraint is checked at the primary source first.

## Sources read

- docs.n8n.io: Sustainable Use License; community license FAQ; enable queue
  mode; set a custom encryption key; Error Trigger node. Read 2026-12-25.
- nodered.org/about/license. Read 2026-12-25.
- activepieces.com/docs/about/license. Read 2026-12-25.
- Secondary, to locate only: automationatlas.io, openalternative.co, vendor
  comparison blogs. Read 2026-12-25.
