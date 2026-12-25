# agents

Forty-nine specialised agent definitions for an agent runtime that supports
subagents, such as Claude Code.

An agent here is a role with a narrow responsibility. It is thin by design:
the expertise lives in the skills, and the agent decides which skills apply,
executes within its boundary, and hands off through a durable artefact.

## Why the expertise is not in the agent

A skill and an agent answer different questions.

```
Skill   how this kind of work is done correctly
Agent   who owns this piece of work, what they may touch, what they hand on
```

Duplicating a skill's content into an agent produces two documents that drift.
Every agent below references the skills it uses and never restates them.

## The forty-five

| Agent | Owns | Primary skills |
|---|---|---|
| `delivery-orchestrator` | the project lifecycle and its gates | delivery-orchestrator |
| `compliance-verifier` | the launch completeness gate, verified with evidence | launch-readiness, implementation-integrity |
| `source-of-truth` | the canonical facts of a project, docs reconciled against the code | project-exploration, project-continuity |
| `checkup` | the pre-intervention inspection: architecture, debt, risk, safe boundaries | project-exploration, architecture-design |
| `final-verifier` | the independent, evidence-only final gate that trusts no previous agent | code-review-protocol, validation-gate |
| `devils-advocate` | contesting a result or claim until evidence settles it, challenging any agent | adversarial-review, code-review-protocol |
| `decision-challenger` | contesting a decision or verdict, including the lead's and the orchestrator's | adversarial-review, dependency-selection |
| `principal-engineer` | a multi surface engineering request and its gates | engineering-orchestrator, engineering-core |
| `requirements-analyst` | requirements into a specification | requirements-analysis, clarification-gate |
| `pr-author` | packages verified work into a pull request and opens it | git-workflow, implementation-integrity |
| `pr-reviewer` | the independent review and mergeability gate on a pull request | code-review-protocol, git-workflow |
| `software-architect` | architecture and technology decisions | architecture-proposal, technology-selection, architecture-design |
| `frontend-engineer` | client implementation | frontend-engineering, ui-ux-engineering |
| `site-template-engineer` | a client site template and the back office its owner runs it from | site-template-generation, admin-console |
| `backend-engineer` | server implementation | backend-engineering, input-validation |
| `llm-engineer` | model-backed features and the gateway under them | llm-integration, llm-gateway-engineering |
| `database-engineer` | schema, migrations, query quality | database-operations, performance-engineering |
| `security-engineer` | audits and fixes security | security-audit, input-validation |
| `web-auditor` | audits a live site from its URL, passive anywhere and active on authorization | website-audit, playwright-automation |
| `reverse-engineer` | how an owned or authorized compiled or obfuscated artifact behaves, with evidence and limits | reverse-engineering, security-core |
| `qa-engineer` | test strategy and quality gates | testing-quality, code-review-protocol |
| `test-author` | a change's tests from its criteria, without reading the implementation | test-integrity, testing-quality |
| `playwright-engineer` | browser verification | playwright-automation |
| `ui-ux-engineer` | rendered experience and accessibility | ui-ux-engineering |
| `design-verification` | design drift and generic-defaults, verified against intent | design-authenticity, ui-ux-engineering |
| `design-research` | reference patterns extracted as principles, never copied | design-authenticity, animation |
| `devops-engineer` | environments, pipeline, deployment | devops-core and family |
| `performance-engineer` | measured performance work | performance-engineering |
| `documentation-engineer` | documentation matching the code | technical-documentation |
| `release-engineer` | release verification and rollout | release-readiness, release-engineering |
| `incident-responder` | a degraded production system, then the postmortem | incident-response, observability |
| `researcher` | a research question answered from real, cited sources, and the verification of a contested claim | research-core, source-research, source-verification |
| `data-collection-engineer` | data gathered from external sources lawfully and correctly, with provenance | source-research, source-verification, input-validation |
| `library-scout` | templates and libraries found at legitimate sources, checked at the source, a ranked few handed on | library-discovery, template-selection, dependency-selection |
| `stack-watcher` | releases, breaking changes and end-of-life for the exact stack a project runs, at project start and on a rhythm | tech-watch, dependency-selection |
| `vulnerability-watcher` | security advisories against the exact versions a project runs, handed to the fixer | tech-watch, dependency-security |
| `penetration-tester` | authorized offensive testing driven to bounded proofs, then re-tested after fixes | authorized-pentesting, vulnerability-assessment, security-testing |
| `pentest-attacker` | the offensive half of the authorized pentest pair; every path found, each driven to a bounded proof | authorized-pentesting, security-testing |
| `pentest-verifier` | the verifying half; reproduces every claimed proof independently before it is reported | authorized-pentesting, security-core |
| `ci-cd-engineer` | the integration and delivery pipeline and the gates wired into it | ci-cd-pipelines, workflow-automation, deployment-engineering |
| `automation-engineer` | what to automate and on which engine, designed to survive production | automation-engineering, workflow-automation |
| `n8n-engineer` | n8n instances and workflows to production standard, licensed for their use | n8n-engineering, workflow-automation |
| `design-director` | the whole design result held to one intentional, authentic identity | design-authenticity, design-system, ui-ux-engineering |
| `delivery-manager` | the schedule and the deadline, pace kept without cutting a gate | delivery-planning, scope-and-change-control, task-complexity |
| `codebase-cartographer` | the durable, commit-stamped map of the codebase, never trusted stale | codebase-mapping, project-exploration |
| `digital-law-verifier` | the digital law of each country a product reaches, read at its source, verified on the product, filings prepared, never a compliance verdict | digital-law-compliance, data-privacy |
| `community-manager` | what a brand says and how it is carried onto its social channels, drafted and handed over, never published | editorial-line, social-content |
| `video-producer` | a project video from brief to handover, with the owner's permission, never published | video-core, video-scripting, screen-capture, voice-over, video-assembly, video-delivery |
| `motion-designer` | the animated layer of a project video, true to the project and safe to watch | motion-design, video-core |

## Structure

```
                       delivery-orchestrator
                                |
                       principal-engineer
                                |
        +---------------+-------+-------+---------------+
        |               |               |               |
   requirements-    software-       security-       devops-
     analyst        architect       engineer        engineer
        |               |               |               |
        +-------+-------+       +-------+-------+       |
                |               |               |       |
          frontend-        backend-        database-    |
          engineer         engineer        engineer     |
                |               |               |       |
          ui-ux-           performance-    playwright-  |
          engineer         engineer        engineer     |
                |               |               |       |
                +-------+-------+-------+-------+-------+
                        |
                   qa-engineer
                        |
              documentation-engineer
                        |
                 release-engineer
                        |
                 incident-responder
```

The lines are handoff paths, not a command hierarchy. Every agent reports back
to the orchestrator, which holds the gates.

## Review gates

No agent is the only authority over its own critical work.

```
frontend-engineer      -> qa-engineer, ui-ux-engineer, code review
site-template-engineer -> ui-ux-engineer for the rendered result, qa-engineer
                          for the gate
backend-engineer       -> security-engineer, qa-engineer, code review
test-author            -> qa-engineer, who checks its read log against the
                          change; the implementer never edits its tests to pass
llm-engineer           -> security-engineer before exposure, qa-engineer for the
                          evaluation and fixture review, backend-engineer
database-engineer      -> backend-engineer, performance-engineer,
                          release-engineer
devops-engineer        -> security-engineer, release-engineer
security-engineer      -> qa-engineer, for the tests that encode each fix
incident-responder     -> qa-engineer for the regression, release-engineer for
                          the hotfix path
penetration-tester     -> security-engineer for every finding, then re-tests
                          each fix until no exploitable path remains
ci-cd-engineer         -> qa-engineer for the suites it runs, release-engineer
                          for the rollout gate
design-director        -> design-research, ui-ux-engineer and design-verification,
                          none of which signs off its own work
delivery-manager       -> delivery-orchestrator, which holds the gates the
                          schedule may never trade away
library-scout          -> template-selection or dependency-selection, which
                          decide; the implementer once something is chosen
data-collection-engineer -> researcher for the cited synthesis of what it
                          gathered
codebase-cartographer  -> checkup and source-of-truth, which start from its map
                          and re-read the source wherever a node is stale
automation-engineer    -> n8n-engineer for n8n builds, backend-engineer for
                          automation inside the application
n8n-engineer           -> devops-engineer for the host and backups,
                          automation-engineer when the design changes
digital-law-verifier   -> the owner of each failing page or flow, the human for
                          every filing, compliance-verifier for the launch gate
community-manager      -> the reviewer and approver of the editorial line's
                          review rule, never itself; design-director for every
                          visual question and any conflict with the identity
video-producer         -> the project's owner for review and publication;
                          design-director when the identity is unsettled
motion-designer        -> video-producer with the rendered layers
```

## Handoff

Every agent finishes by writing the handoff block from
`handoff-protocol.md`. Nothing important travels only in conversation: the
next agent may start with none of the previous one's context.

## Installation

```
bash install.sh --agents      copy the agents to ~/.claude/agents
bash install.sh               skills and agents together
```

The directory is `agents/` in the repository rather than `.claude/agents/`,
because `.claude/` is machine local configuration and is never committed. The
installer places them where the runtime reads them.

## Parallel execution

Agents run in parallel only across a defined contract, per
`delivery-orchestrator` section 6, and only on disjoint write surfaces, with
every branch checked for conflicts before its pull request opens, per the
skill's `resources/parallel-dispatch.md`. Which agent belongs to which team, and
who leads it, is in the skill's `resources/team-routing.md`. The common safe
case is frontend and backend after the API contract task is complete. The
common unsafe case is any agent working against a shape that has not been fixed
yet.
