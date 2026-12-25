---
name: n8n-engineering
description: Builds and runs n8n well, self-hosted or on n8n's cloud. Reads the licence for the intended use before anything is installed (the Sustainable Use License forbids hosting n8n as a service for clients), deploys with a database fit for production, a backed-up encryption key, TLS, access control and queue mode with workers when volume needs it, keeps credentials in n8n's store and never in nodes or exports, versions every workflow as a reviewed file promoted between environments, gives every production workflow an error workflow, retries and idempotency, isolates Code nodes and vets community nodes as dependencies, tests with pinned data and a failure run, monitors executions, and upgrades by reading the release notes first. Builds through the n8n MCP server when it is configured, with workflow-automation's connector rules. Use for any n8n instance, workflow or upgrade.
license: MIT
metadata:
  category: devops-skills
  version: 1.0.0
  depends_on: [engineering-core, devops-core, automation-engineering]
  outputs: [licence-check, deployment-plan, workflow-files, error-workflow, test-record, upgrade-record]
---

# n8n Engineering

n8n makes a workflow easy to draw and just as easy to leave fragile: a
credential pasted into a node, a workflow that exists only in one database, a
failure nobody hears about. This skill is the discipline that turns a canvas
into a system someone can run. What to automate, and whether n8n is the right
engine, is decided first by `automation-engineering`.

Every product fact below was read at docs.n8n.io on 2026-12-25 and is re-read
before use: variable names, commands and defaults change between versions.

## 1. The licence, before the install

n8n's self-hosted community edition is under the Sustainable Use License, a
fair-code licence and not an OSI open source licence; files marked `.ee.` are
under the n8n Enterprise License. Use is limited to internal business
purposes or non-commercial use, and the licence FAQ lists hosting n8n as a
service and letting clients build workflows as prohibited.

```
internal    the owner automates their own business on their own instance:
            permitted by the community licence
client      the owner builds workflows for a client: run them on the
            client's own instance, under the client's licence, or check
            with n8n's licensing terms before running them on the owner's
embedded    n8n inside a product sold to others, or n8n offered to clients
            as a service: not under the community licence; a commercial
            agreement with n8n first
```

The use is written down with the licence text's date. When in doubt the
licence FAQ says to contact n8n's licensing address; the agent prepares the
question, the owner sends it.

## 2. Deployment

```
database    Postgres for anything beyond a trial; the docs recommend
            Postgres 13 or later for queue mode and advise against SQLite
            with it
key         n8n encrypts credentials with an encryption key generated at
            first start or supplied; it is set explicitly, stored in the
            secret manager and backed up, because a lost key makes every
            stored credential unreadable; in queue mode every worker needs it
scale       queue mode when one process is not enough: the main instance
            receives triggers and webhooks, Redis queues executions,
            workers run them; the main and every worker set the queue
            execution mode
edge        TLS terminated in front of n8n; the public webhook URL set to
            the external address; the editor not exposed to the internet
            without authentication, preferably behind a private network or
            single sign-on
access      user accounts per person, the least role each needs; the
            public API enabled only when used, with keys scoped and rotated
backup      the database and the encryption key, restored once on a clean
            instance to prove it works, per backup-recovery
logs        execution data retention set deliberately: executions hold the
            data that passed through, often personal
```

Container, infrastructure and secrets follow `containerization`,
`infrastructure-as-code` and `secrets-management`.

## 3. Credentials

Credentials live in n8n's credential store, encrypted with the key, and are
referenced by nodes. Never: a token in a node parameter, an expression
holding a literal secret, a header typed in an HTTP node, a credential
included in an exported workflow file. Each credential is scoped to the least
the workflow needs, named for its purpose, and owned. A credential that
leaked through an export, a screenshot or a log is rotated and reported, per
`secrets-management`.

## 4. Workflows as files

A workflow that exists only in an instance's database is one bad click from
gone. Each production workflow is exported to a file, reviewed as a diff, kept
in the repository, and promoted from a development instance to production by
import, never edited live in production. The export commands are taken from
n8n's CLI documentation for the running version. Exported files are checked
for secrets before every commit. Names follow one convention: domain, verb,
object.

## 5. Making a workflow production-grade

```
error workflow   every production workflow names an error workflow in its
                 settings; it starts from the Error Trigger node, which
                 receives the execution, the error and the last node run,
                 and alerts the owner; it only fires on automatic runs, not
                 manual tests, and the workflow must be published
forced failures  the Stop and Error node turns a business condition (a
                 missing field, an unexpected status) into a real failure
                 that reaches the error workflow, instead of a silent branch
retries          set on the nodes that call unreliable services, bounded,
                 only for errors that can succeed later
idempotency      a key per business event stored and checked before the
                 effect, so a replayed webhook does not act twice
batching         items processed in bounded batches; a cap on items per run
webhooks         authenticated (header, signature or basic auth as the sender
                 supports), validated before use, and answered quickly with
                 the work continued after the response when it is long
```

## 6. Code nodes and community nodes

A Code node runs code on the instance: it gets the same review as any code,
no secrets in it, inputs validated, and no shell or file access unless the
deployment allows it on purpose; untrusted code is never run in it, per
`sandboxed-execution`. A community node is a third-party package installed
into the instance with its access: it is evaluated like a dependency, per
`dependency-selection` and `dependency-security`, pinned to a version, and
refused when unmaintained or when a built-in node or the HTTP node does the
job.

## 7. Testing

- Build against test accounts and test data; pin sample data on the trigger to
  iterate without calling real systems.
- Run the happy path, the duplicate event, the failing service and the missing
  field; confirm the error workflow alerts the owner by causing an automatic
  failure, since a manual run does not trigger it.
- Record the test runs with the workflow file's commit.

## 8. Operations and upgrades

- Monitor: failed executions alerted through the error workflow, the instance
  health watched, volume and error rate reviewed weekly.
- Upgrade: read the release notes and breaking changes for every version
  crossed, back up the database and the key, upgrade a development instance
  first, run the test records, then production; `tech-watch` follows the
  releases and advisories.

## 9. Building through the MCP server

When the n8n MCP server is configured and authorized by the owner, workflows
may be built and run through it, under `workflow-automation`'s connector
rules: the connector is detected, never invented; the owner authorizes it;
nothing runs against production without the owner's go. When it is not
configured, the agent produces the workflow files and the owner imports them.

## 10. Prohibitions

- No install for a use the licence does not permit.
- No production on SQLite with queue mode, no encryption key left unbacked.
- No secret in a node, an expression, an export or a log.
- No production workflow without an error workflow and a named owner.
- No live edit in production; workflows are promoted as reviewed files.
- No community node without a dependency review; no untrusted code in a Code
  node.
- No upgrade without reading the release notes and a backup.

## 11. Protocol

1. Confirm `automation-engineering` chose n8n for this work.
2. Record the licence check per section 1.
3. Deploy or review the instance per section 2.
4. Set up credentials per section 3.
5. Build each workflow per sections 4 to 6, as files.
6. Test per section 7, including an automatic failure.
7. Promote by import, monitor, and keep the upgrade record per section 8.

## 12. Interfaces

- Upstream: `engineering-core`, `devops-core`, `automation-engineering`.
- Lateral: `workflow-automation` for the connector rules and building through
  the MCP server, `secrets-management`, `containerization`,
  `infrastructure-as-code`, `backup-recovery`, `dependency-selection` and
  `dependency-security` for community nodes, `sandboxed-execution` for code,
  `data-privacy` for execution data, `input-validation` for webhooks.
- Downstream: `observability`, `tech-watch` for releases and advisories,
  `technical-documentation` for the runbook.
- Run by: the n8n-engineer agent, named without backticks because it is not a
  skill.

## 13. Auto-critique

Score from 0 to 5: licence checked for the use, a production-fit deployment
with the key backed up and restored, credentials only in the store, every
workflow a reviewed file promoted by import, error workflows proven by an
automatic failure, idempotent and bounded, Code and community nodes reviewed,
upgrades from the release notes with a backup.

Threshold: no axis below 3, average at least 4. A secret found in a workflow
file or export scores 0 overall until it is rotated.
