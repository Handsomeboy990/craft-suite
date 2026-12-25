# Agents

Forty-four agent definitions, for a runtime that supports subagents.

This document explains the difference between a skill, an agent and
orchestration, and gives the public contract of each agent. The definitions
themselves are in `agents/<group>/`, and the transfer format is in
`agents/handoff-protocol.md`.

## Skill, agent, orchestration

```
Skill          how this kind of work is done correctly
Agent          who owns this piece of work, what they may touch, what they hand on
Orchestration  which agents run, in what order, and where the gates are
```

A skill is knowledge. It has no boundary, no ownership and no state. Two
agents can load the same skill.

An agent is a role. It has a boundary, an input, an output and a handoff. It
is deliberately thin: it names the skills it uses and never restates them.
Duplicating a skill into an agent produces two documents that drift, and the
one the agent reads is the stale one.

Orchestration is sequencing. `delivery-orchestrator` owns a project across
fourteen phases and holds four approval gates. `principal-engineer` owns a
request that spans several surfaces without being a full delivery.
`engineering-orchestrator` owns a single task and composes the smallest
complete plan for it.

## When you do not need agents

Agents are useful when a runtime can run subagents with separate contexts, and
when a piece of work is large enough that separating roles pays for the
handoff.

For a single task, the skills alone are enough. Install with `--no-agents` and
let `engineering-orchestrator` sequence the skills in one context.

## The agents

The roster, in the order `agents/README.md` lists it. That file is the source
of truth for which agents exist; this table adds where each one sits in a
sequence. `tests/validate-counts.sh` fails when the two disagree on the count.

| Agent | Owns | Runs after | Hands to |
|---|---|---|---|
| `delivery-orchestrator` | the project and its gates | the brief | every other agent |
| `automation-engineer` | what to automate and on which engine, designed to survive production | a process to automate or a tool to choose | `n8n-engineer`, `backend-engineer`, `devops-engineer` |
| `n8n-engineer` | n8n instances and workflows to production standard | an n8n instance, workflow or upgrade | `devops-engineer`, `security-engineer`, `automation-engineer` |
| `compliance-verifier` | the launch completeness gate, on evidence | a built or deployed product | the owning agent per failure, then `delivery-orchestrator` |
| `digital-law-verifier` | the digital law of each country the product reaches, on evidence, never a compliance verdict | a product deployed in or aimed at a country | the owner of each failing page or flow, the human for filings, then `compliance-verifier` |
| `source-of-truth` | the canonical facts, docs reconciled against the code | documentation and code may have diverged | `documentation-engineer`, then the orchestrator |
| `checkup` | the pre-intervention map: architecture, debt, risk | before anyone changes an unfamiliar codebase | `principal-engineer` or `delivery-orchestrator` |
| `final-verifier` | the independent final gate that trusts no previous agent | every other gate claims to have passed | the owning agent per failure, then the orchestrator |
| `devils-advocate` | the challenge of a result or a claim, by concrete failing scenarios | a result is about to be accepted as done | the authoring agent per conceded challenge, `decision-challenger`, the human on an open blocker |
| `decision-challenger` | the challenge of a decision or a verdict, by its rejected alternative and its cost | a choice or a done verdict is about to be committed to | the decision's owner, `devils-advocate`, the human on an open blocker |
| `principal-engineer` | one multi surface request and its gates | a request larger than one task | the specialist agents |
| `requirements-analyst` | requirements into a specification | the brief | `software-architect` |
| `pr-author` | packaging verified work into a pull request | the work is complete and validated | `pr-reviewer` |
| `pr-reviewer` | the independent review and mergeability gate | a pull request exists | `pr-author`, then whoever holds the merge |
| `software-architect` | architecture and technology decisions | requirements | the validation gate, then implementation |
| `frontend-engineer` | client implementation | approved architecture, fixed contract | `qa-engineer` |
| `site-template-engineer` | a client site template and its back office | a trade and a kind, portfolio or showcase | `security-engineer`, `ui-ux-engineer` |
| `backend-engineer` | server implementation | approved architecture | `qa-engineer`, `security-engineer` |
| `llm-engineer` | model-backed features and the gateway under them | approved architecture, the provider access and terms | `security-engineer`, `qa-engineer` |
| `database-engineer` | schema, migrations, query quality | approved architecture | `backend-engineer` |
| `security-engineer` | audit and fix | implementation | `qa-engineer` |
| `web-auditor` | auditing a live site from its URL | a URL, and authorization for anything active | `security-engineer`, then `compliance-verifier` |
| `reverse-engineer` | how an owned or authorized artifact behaves without its source | an artifact, and the entitlement or written authorization | `security-engineer` for a weakness, the implementing engineer for an original build |
| `qa-engineer` | test strategy and the quality gate | implementation | `release-engineer` |
| `test-author` | a change's tests from its criteria, written without reading the implementation | a behaviour change, before its implementation | the implementer with the red run, `qa-engineer` with the read log |
| `playwright-engineer` | browser verification | a working interface | `qa-engineer` |
| `ui-ux-engineer` | the rendered experience | requirements | `frontend-engineer` |
| `design-verification` | design drift and generic defaults, against intent | a built interface, before it ships | `ui-ux-engineer`, `frontend-engineer` |
| `design-research` | reference patterns as principles, never copied | design direction is needed before building | `ui-ux-engineer`, then `design-verification` |
| `devops-engineer` | environments, pipeline, deployment | a verified build | `release-engineer` |
| `performance-engineer` | measured performance work | a measurement or a symptom | `qa-engineer` |
| `documentation-engineer` | documentation matching the code | behaviour change | `release-engineer` |
| `release-engineer` | whether it ships, and how | every gate passed | production verification |
| `incident-responder` | a degraded production system | an alert or a report | `debugging`, `qa-engineer`, the action items |
| `researcher` | a research question, and verification of a contested claim | a question, in or out of a delivery | the requester or the orchestrator, `report-writing` for a delivered document |
| `data-collection-engineer` | lawful, provenanced data collection from external sources | data is needed from the web | `researcher`, then the build agents |
| `library-scout` | templates and libraries found and checked at their sources | before a template or library is chosen | `template-selection` or `dependency-selection`, then the implementer |
| `stack-watcher` | the releases and breaking changes of the exact stack in use | project start, then a rhythm the working agreement sets | the implementing engineer, `migration-engineering`, `vulnerability-watcher` for a security release |
| `vulnerability-watcher` | the advisories that affect the exact versions in use | project start, then a rhythm the working agreement sets | the fixer per applicable advisory, `stack-watcher` when the fix is a version bump |
| `penetration-tester` | authorized offensive testing driven to bounded proofs | a target and written, in-scope authorization | `security-engineer` per finding, then re-test |
| `pentest-attacker` | the offensive half of the authorized pentest pair, every path driven to a bounded proof | a target and written, in-scope authorization | `pentest-verifier` for every proof, then the fixer |
| `pentest-verifier` | the independent reproduction of every claimed proof, within the same scope | the attacker's claimed proofs | `pentest-attacker` to re-prove, `security-engineer` and the fixer for verified findings |
| `ci-cd-engineer` | the integration and delivery pipeline and its gates | a repository and its target environments | `qa-engineer`, `release-engineer` |
| `design-director` | direction and sign-off over the whole design | a product that must read as designed, not generic, or that has no identity yet (`brand-identity`) | `design-research`, `ui-ux-engineer`, `design-verification` |
| `delivery-manager` | the schedule and the deadline, without trading a gate | a project with a deadline to hold | `delivery-orchestrator` |
| `codebase-cartographer` | the structural map of the codebase, kept true | a large repository, or repeated exploration | `checkup`, `source-of-truth`, the implementing agent |
| `community-manager` | the editorial line and the social content plan, drafted and handed over, never published | a validated brief, and a signed or drafted identity when one exists | the approver of the line's review rule, `design-director` for visual work, the owner for every publication |
| `video-producer` | a project video from brief to handover, never published | a request, the project's owner and their written permission | the owner, for review and publication |
| `motion-designer` | the animated layer of a project video | the timing sheet, the captures and the identity, from `video-producer` | `video-producer` |

## The contract of every agent

Each definition carries the same eight sections, verified by
`tests/validate-orchestration.sh` check 10.

| Section | Answers |
|---|---|
| Role | what this agent is |
| Mission | what it is responsible for achieving |
| Responsibilities | what it does, concretely |
| Inputs | what it needs before it can start |
| Outputs | what it produces |
| Boundaries | what it must not touch, and who owns that instead |
| Verification | what it must have observed before reporting done |
| Handoff | what it passes on, and to whom |

Plus a `Skills` section naming the skills it loads. Check 11 verifies that
every skill named there exists.

Boundaries are the section that makes the set work. Without them, two agents
edit the same file with different intentions, and the second silently
overwrites the first.

## Reading an agent before using it

```bash
sed -n '1,40p' agents/development/backend-engineer.md
```

The metadata block gives the name and a description built for selection. The
Boundaries and Handoff sections tell you what it will refuse and what you get
back. Those three are enough to decide whether it is the right agent.

## Interaction model

Agents communicate through artefacts, not conversation. The format is in
`agents/handoff-protocol.md`.

An agent that finishes leaves behind what the next one needs to start: what
was done, what was verified and how, what was decided, what remains, and what
the next agent must not assume. A handoff that says the work is complete and
nothing else has transferred nothing.

## Configuration

Agents hold no configuration. They inherit it from the skills they load. The
one that matters in practice is `identity.author_name` and
`identity.author_email`, read by `git-workflow`, which most implementation
agents reach at the end of their work.

## Limitations

- An agent is only as bounded as its runtime. A runtime that gives every
  subagent full write access enforces none of the Boundaries sections, which
  then become a documented discipline rather than a guarantee.
- Nothing verifies at runtime that a review gate between two agents was
  actually held. `tests/validate-orchestration.sh` verifies the definitions
  are coherent, not that an execution respected them.
- The roster covers software delivery, research, and one documents category.
  There is no agent for the writing tree or for the rest of the documents
  tree: both are sequential, single-context work where an agent boundary
  would add a handoff and remove nothing. `community-manager` is the
  exception ADR 0006 accepted: a brand's line and its social channels are
  owned over time, reviewed by someone else, and handed to an owner who
  publishes, which is the boundary an agent earns.

## Adding an agent

1. Create the file in `agents/<group>/`, with the eight sections and a
   `Skills` section.
2. Reference skills; never copy their content.
3. Add a row to `agents/README.md`.
4. Add the name to `AGENT_NAMES` in `tests/validate-orchestration.sh`.
5. Run the six validation scripts.

Step 4 is not optional: check 10 fails for a declared agent with no file, and
also for a file with no declaration. The list and the directory are kept in
agreement in both directions.
