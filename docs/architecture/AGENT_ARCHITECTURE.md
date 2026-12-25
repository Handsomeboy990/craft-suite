# Agent architecture

How the suite separates three concerns that are routinely collapsed into one:
what a skill knows, who is responsible for applying it, and who decides which
responsibility is needed at all.

```
Skill            how a kind of work is done correctly, and to what standard
Agent            who owns a piece of work, what they may touch, what they hand on
Orchestration    which agents run, in what order, with what context, and when
                 the work is actually finished
```

A skill has no boundary and no state; two agents can load the same one. An
agent is deliberately thin: it names the skills it uses in a `Skills`
section and restates none of them, so the skill and the agent cannot drift
apart from each other. Full rationale in `documentation/agents.md`; this
document covers the architecture the agents sit inside, not the agents
individually.

## Layers

```
User
  |
Requirements / intake        requirements-analysis, clarification-gate
  |
Orchestration                delivery-orchestrator (a project)
                              principal-engineer (a multi-surface request)
                              engineering-orchestrator (one task)
  |
  +-- task-complexity          one classification, read by every branch below
  +-- model-routing            model tier and effort, from that classification
  |
  +-- Architecture             software-architect
  +-- Design                   ui-ux-engineer
  +-- Implementation           frontend-engineer, backend-engineer, database-engineer,
  |                            llm-engineer
  +-- Site templates           site-template-engineer
  +-- Security                 security-engineer
  +-- QA / Testing             qa-engineer, test-author, playwright-engineer
  +-- Documentation            documentation-engineer
  +-- DevOps                   devops-engineer, release-engineer, incident-responder,
                               automation-engineer, n8n-engineer
  |
Verification                  code-review-protocol, testing-quality, evidence
  requirements from the agent that did the work, read by the orchestrator
  |
Delivery                      client-handover, release-readiness
```

This mirrors the layered flow requested for the suite's evolution, adapted to
what actually exists: `delivery-orchestrator` and `principal-engineer` already
fill the role a generic "Project Lead" would have filled, so no third,
overlapping orchestrator was added on top of them. The three roles that this
page once recorded as unfilled, `source-of-truth`, `checkup` and
`final-verifier`, were built in Phase 4 and are in the core group below. What
remains unfilled is recorded in `multi-agent-assessment.md` section 3 and in
`docs/agents/README.md`, rather than filled with a thin, unreviewed stand-in.

## The forty-nine agents, by group

Agents live in `agents/<group>/`, a repository-wide tree independent of any
single skill domain, so each domain's plugin carries its own agents rather than
bundling them all in one: the security plugin ships `security-engineer`,
`web-auditor` and `penetration-tester`, the research plugin ships `researcher`,
`data-collection-engineer` and `library-scout` (which the engineering plugin
also carries), the documents plugin ships `community-manager`, the media plugin ships
`video-producer` and `motion-designer`,
the engineering plugin the 29-agent delivery team (which keeps
`security-engineer`, since its delivery flow dispatches it). The mapping lives
in `install.sh` (`agent_domains`); `web-auditor`, `penetration-tester`,
`researcher`, `data-collection-engineer`, `community-manager`,
`video-producer` and `motion-designer` are each
specific to their own domain, every other agent belongs to engineering. Catalog
and public contracts: `agents/README.md` and `documentation/agents.md`.

| Group | Agents | Owns |
|---|---|---|
| `core` | `delivery-orchestrator`, `principal-engineer`, `requirements-analyst`, `compliance-verifier`, `pr-author`, `pr-reviewer`, `source-of-truth`, `checkup`, `final-verifier`, `delivery-manager`, `codebase-cartographer`, `digital-law-verifier` | the project lifecycle, a multi-surface request, requirements, the launch gate, opening and reviewing pull requests, canonical project truth, the pre-intervention inspection, the independent final gate, the schedule and deadline, the codebase map, the digital law of each country a product reaches |
| `development` | `software-architect`, `frontend-engineer`, `backend-engineer`, `database-engineer`, `performance-engineer`, `site-template-engineer`, `llm-engineer` | architecture, client and server implementation, schema, measured performance, client site templates with their back office, model-backed features and gateways |
| `design` | `ui-ux-engineer`, `design-verification`, `design-research`, `design-director` | the rendered experience and accessibility, generic-design detection, reference research, direction and sign-off over the whole design |
| `security` | `security-engineer`, `web-auditor`, `penetration-tester` | audits and fixes, URL-driven site audit, authorized offensive testing |
| `testing` | `qa-engineer`, `test-author`, `playwright-engineer` | test strategy, tests written blind from the criteria, browser verification |
| `documentation` | `documentation-engineer` | documentation matching the implementation |
| `devops` | `devops-engineer`, `release-engineer`, `incident-responder`, `ci-cd-engineer`, `automation-engineer`, `n8n-engineer` | environments and pipeline, release verification, incident response, the CI/CD pipeline and its gates, automation decisions and n8n |
| `research` | `researcher`, `data-collection-engineer`, `library-scout` | a research question answered from real, cited sources and verification of a contested claim, lawful data collection with provenance, templates and libraries found and checked at their sources |
| `communication` | `community-manager` | the editorial line and the social content plan, drafted and handed over, never published |
| `media` | `video-producer`, `motion-designer` | a project video from brief to handover, with the owner's permission, never published; its animated layer |

## The agent contract

Eight mandatory sections, the same for every agent, checked by
`tests/validate-orchestration.sh` check 10: Role, Mission, Responsibilities,
Inputs, Outputs, Boundaries, Verification, Handoff, plus a `Skills` section
naming what it loads. `Boundaries` is the section that makes a set of agents
work together rather than collide: it states what an agent explicitly does
not do, so two agents do not silently edit the same concern with different
intentions.

## Handoff

Every agent finishes with the seven-field block in
`agents/handoff-protocol.md`: Completed, Changed, Decisions, Verified, Known
issues, Next action, For. The two fields that carry the most are `Verified`
and `Known issues`, because they are what tells the next agent where the
reliable ground ends. This is the suite's answer to the requested handoff
protocol; it predates this phase and was not changed by it.

## Model routing, at the agent boundary

Two mechanisms are real, verified against this runtime's own tool
definitions rather than a secondary source: an agent's frontmatter can
declare a default model, and the orchestrating session can override that
model when it dispatches the agent. `model-routing` decides which model tier
applies to a given dispatch, from the classification `task-complexity`
produces. Detail, and what is deliberately not claimed: `MODEL_ROUTING.md`.

## Safety

Enforced today at `engineering-orchestrator` section 6 (anti-loop rules) and
`delivery-orchestrator`'s gate structure, not duplicated here:

- a skill runs at most twice per task, the second run stating what changed;
- a rejected finding is not re-raised in the same form;
- verification is not repeated when its inputs are unchanged;
- a plan producing no progress twice in a row stops and reports the exact
  blocker rather than cycling.

Full detail, including delivery-level gates and escalation: `ORCHESTRATION.md`.

## What this phase did not change

No agent's Role, Mission, Responsibilities, Boundaries or Handoff content
changed. The sixteen files moved; none was rewritten. Review gates between
agents (`agents/README.md`, "Review gates") are unchanged.
