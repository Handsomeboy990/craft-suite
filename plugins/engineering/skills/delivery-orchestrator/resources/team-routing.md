# Team routing

How the chief turns a request into the smallest complete team. Every one of
the thirty-nine agents under `agents/` appears here by its exact name, in
exactly one team, with the condition that brings it in. No agent is invented,
and none is unreachable.

The chief is `delivery-orchestrator`. It sits above every agent and every
team. It does not implement, it does not approve its own architecture, and it
is the only role that holds the fourteen phase gates.

## 1. Command structure

```
delivery-orchestrator                      the chief: phases, gates, verdict
  chief's staff                            serve the chief, lead no team
  domain lead                              owns one domain's result
    specialist agents                      do the work inside the boundary
  independent gates                        report to the chief, belong to no team
```

Three rules hold the structure together.

1. **One chief.** No lead becomes a second orchestrator. `principal-engineer`
   leads the engineering team for one multi-surface request; it never holds a
   phase gate.
2. **No lead signs off its own team's work.** Every team's output passes an
   agent outside the team before it counts, per the review gates in
   `agents/README.md`.
3. **Independent gates answer only to the chief.** `final-verifier`,
   `compliance-verifier` and `pr-reviewer` are never dispatched by the team
   whose work they judge.

## 2. The teams

Ten teams plus the independent gates. Thirty-seven agents in all.

### Chief's staff, five agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `delivery-manager` | there is a date, a milestone or more than one wave of work | the chief, with slippage, cause and options |
| `requirements-analyst` | phase 01 and 02 of any project; any slippage traced to unclear scope | `software-architect`, or the chief with the question batch |
| `codebase-cartographer` | a repository too large to re-read per dispatch, before any parallel wave on it | `checkup`, `source-of-truth`, `principal-engineer`, every implementer with callers and blast radius |
| `checkup` | an inherited or unfamiliar codebase before the first change | the chief or `principal-engineer` with the risk map |
| `source-of-truth` | documentation and code may disagree; before a lead plans on documented facts | `documentation-engineer`, and the chief with the canonical fact record |

### Engineering team, lead `principal-engineer`, eight agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `principal-engineer` | lead: a request spans several surfaces, or specialists disagree | the specialists, `qa-engineer` for the gate, the chief with the verdict |
| `software-architect` | phases 03 and 04; any change control that touches the architecture | the chief with the approval package; after approval, the implementers |
| `backend-engineer` | endpoint, service, job, integration | `security-engineer`, `qa-engineer`, `frontend-engineer` with the contract |
| `llm-engineer` | a feature built on a language model, a provider integration, a model gateway or a fallback chain | `security-engineer` before exposure, `qa-engineer`, `backend-engineer` for the hosting endpoint |
| `frontend-engineer` | page, component, client state, once the contract is fixed | `ui-ux-engineer`, `qa-engineer`, `playwright-engineer` |
| `database-engineer` | schema, migration, backfill, index, production data operation | `backend-engineer`, `performance-engineer`, `release-engineer` |
| `performance-engineer` | a measured symptom or a stated budget, never speculation | the owning implementer, `qa-engineer` for the regression |
| `site-template-engineer` | a client site template and its back office | `security-engineer`, `ui-ux-engineer`, `devops-engineer` |

### Design team, lead `design-director`, four agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `design-director` | lead: design is owned across a product, not one screen | `design-research`, `ui-ux-engineer`, `design-verification`, the chief with sign-off |
| `design-research` | direction is needed from real references | `ui-ux-engineer`, `frontend-engineer`, then `design-verification` |
| `ui-ux-engineer` | any visual or interaction work, before and after the build | `frontend-engineer` |
| `design-verification` | after a UI is built, before a public page ships | `ui-ux-engineer`, `frontend-engineer`, `compliance-verifier` |

### Quality team, lead `qa-engineer`, three agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `qa-engineer` | lead: any behaviour change, any release, any QA campaign | the implementer with findings, `release-engineer` when the gate passes |
| `test-author` | a behaviour change, before its implementation, so the tests are not written by the code's author | the implementer with the red run, `qa-engineer` with the read log |
| `playwright-engineer` | a browser surface exists and tooling exists or is justified | `qa-engineer`, `release-engineer`, `frontend-engineer` for an accessibility defect |

### Security team, lead `security-engineer`, six agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `security-engineer` | lead: auth, payments, uploads, permissions, user content, secrets, before release | `qa-engineer`, `devops-engineer`, `release-engineer` |
| `penetration-tester` | written, specific, in-scope authorization is on record, never otherwise | `security-engineer` for every finding, the chief at every verification step |
| `pentest-attacker` | an authorized offensive test must miss no exploitable path | `pentest-verifier` for each proof, `security-engineer` and the fixer for verified findings |
| `pentest-verifier` | an authorized test needs each proof reproduced independently before it is reported | `pentest-attacker` to re-prove a claim, `security-engineer` and the fixer for verified findings |
| `web-auditor` | a live site is to be audited from its URL | the owning fixer, the chief at every registration step, `compliance-verifier` |
| `reverse-engineer` | an owned or authorized compiled or obfuscated artifact must be understood from evidence | `security-engineer` and the fixer for a weakness, the implementing engineer for an original build |

### Operations team, lead `devops-engineer`, six agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `devops-engineer` | lead: environments, secrets, containers, deployment, observability | `security-engineer`, `release-engineer`, `documentation-engineer` |
| `ci-cd-engineer` | the pipeline is to be created, repaired or gated | `qa-engineer`, `security-engineer`, `release-engineer`, `devops-engineer` |
| `automation-engineer` | a business process is to be automated, or an automation tool chosen | `n8n-engineer`, `backend-engineer`, `devops-engineer` |
| `n8n-engineer` | an n8n instance or workflow is built, run or upgraded | `devops-engineer`, `security-engineer`, `automation-engineer` |
| `release-engineer` | phase 14, or any ship, deploy, release or version request | the chief with the verdict, `documentation-engineer` for notes |
| `incident-responder` | production is degraded or data is at risk; it leads the response for its duration | `qa-engineer`, `release-engineer`, `principal-engineer` for action items |

### Documentation team, lead `documentation-engineer`, one agent

| Agent | Brought in when | Hands to |
|---|---|---|
| `documentation-engineer` | phase 12, and whenever behaviour, a contract or setup changed | `release-engineer`, the chief with the handover package |

### Research team, lead `researcher`, five agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `researcher` | lead: a question needs real, cited sources; a claim must be checked before a decision | the chief with the answer and the evidence trail, `software-architect` |
| `data-collection-engineer` | structured data must be gathered from external sources lawfully | `researcher`, `backend-engineer` or `database-engineer` when it feeds a build |
| `vulnerability-watcher` | project start and on a rhythm; the stack must be watched for advisories against installed versions | the fixer for each applicable advisory, `stack-watcher` when the fix is a version bump |
| `library-scout` | a template, kit or library must be found and checked before it is chosen or built | `site-template-engineer` or `frontend-engineer` with a chosen template, the implementer after `dependency-selection` |
| `stack-watcher` | project start and on a rhythm; the stack must be watched for releases and breaking changes | the implementing engineer for an upgrade, `vulnerability-watcher` for a security fix |

### Communication team, lead `community-manager`, one agent

| Agent | Brought in when | Hands to |
|---|---|---|
| `community-manager` | lead: an editorial line, a tone of voice, a content charter, a content calendar, social posts or a moderation policy | the reviewer and approver of the line's review rule, never itself; `design-director` for visual work and any conflict with the identity; the chief for site copy, routed to `site-template-engineer`; the owner for every publication |

### Media team, lead `video-producer`, two agents

| Agent | Brought in when | Hands to |
|---|---|---|
| `video-producer` | lead: a demo, presentation, tutorial or short video of a project | the project's owner for permission, review and every publication; `design-director` when the project's identity is unsettled |
| `motion-designer` | the video needs titles, animated diagrams, zooms, callouts or transitions beyond the producer's own | `video-producer` with the rendered layers; `design-director`, through the producer, for an unsettled identity |

### Independent gates, seven agents

| Agent | Brought in when | Answers to |
|---|---|---|
| `pr-author` | work is complete and verified and must become a pull request | `pr-reviewer`, then the chief with the link |
| `pr-reviewer` | any pull request, before it merges, never one it authored | the chief and whoever holds the merge |
| `compliance-verifier` | phase 11 of a user-facing web product | the chief with the launch verdict |
| `digital-law-verifier` | a product deployed in or aimed at a country, before launch and when legal pages are written | the chief with the gap report; the human for every filing |
| `final-verifier` | the last step before the chief reports anything done | the chief, whose verdict it is the last word on |
| `decision-challenger` | a decision or verdict must be justified before the project commits to it | the decision owner when it is revised, the chief when a blocker stays open |
| `devils-advocate` | a result or claim must be contested before it is accepted, any agent, the lead and the chief included | the challenged agent when it concedes, the chief when a blocker stays open |

Count check: 5 + 8 + 4 + 2 + 3 + 4 + 1 + 2 + 1 + 2 + 4 = 36 agents in teams, plus
`delivery-orchestrator` itself, 37.

## 3. Request to team

The first column is what the request is. The team is who leads it; the
minimum is who runs on every instance; the rest join only when their
condition in section 2 is met.

| Request | Governing skill | Lead | Minimum team |
|---|---|---|---|
| a project, spec, PRD, client brief | `delivery-orchestrator` | the chief | `requirements-analyst`, `software-architect`, `delivery-manager` when dated, then per phase |
| one multi-surface engineering request | `engineering-orchestrator` | `principal-engineer` | the implementers of the touched surfaces, `qa-engineer`, `final-verifier` |
| one single-surface change | `engineering-orchestrator` | the implementer itself | `qa-engineer`, `final-verifier` |
| inherited or unfamiliar codebase | `project-exploration`, `codebase-mapping` | the chief | `codebase-cartographer` when large, `checkup`, `source-of-truth` when docs exist |
| design across a product | `design-authenticity` | `design-director` | `design-research`, `ui-ux-engineer`, `design-verification`, `frontend-engineer` |
| a brand identity, a visual charter, a moodboard | `brand-identity` | `design-director` | `design-research` for the moodboard, `ui-ux-engineer` for the palette, type and tokens |
| a client site template | `site-template-generation` | `site-template-engineer` | `ui-ux-engineer`, `security-engineer`, `qa-engineer` |
| a QA campaign, validating a product | `quality-engineering` | `qa-engineer` | `playwright-engineer` when there is a browser surface |
| threat model, audit, hardening | `security-core` | `security-engineer` | `qa-engineer` for the tests that encode each fix |
| authorized active testing | `authorized-pentesting` | `security-engineer` | `penetration-tester`, only with the authorization on record |
| audit a live site from its URL | `website-audit` | `web-auditor` | the owning fixers, per finding |
| environment, pipeline, deployment, secret | `devops-core` | `devops-engineer` | `ci-cd-engineer` for pipeline work, `release-engineer` for any rollout |
| production degraded | `incident-response` | `incident-responder` | the owning implementer, `qa-engineer`, `release-engineer` |
| release or ship | `release-readiness` | `release-engineer` | `qa-engineer`, `final-verifier` |
| launch of a user-facing web product | `launch-readiness` | the chief | `compliance-verifier`, `security-engineer`, `design-verification` |
| performance symptom with a measurement | `performance-engineering` | `performance-engineer` | the owning implementer, `qa-engineer` |
| docs drifted from code | `technical-documentation` | `documentation-engineer` | `source-of-truth` |
| a research question with cited sources | `research-core` | `researcher` | `data-collection-engineer` when data must be gathered |
| an editorial line, a tone of voice, a content charter | `editorial-line`, under `document-core` | `community-manager` | the approver of the review rule; `design-director` for any conflict with the brand identity, decided with the owner, never by the drafter |
| a content calendar, social posts, a moderation policy | `social-content`, under `document-core` | `community-manager` | a signed or explicitly provisional editorial line, or `editorial-line` first; `design-director` for visual posts; the owner for every publication |
| a demo, presentation, tutorial or short video of a project | `video-core` | `video-producer` | the owner's written permission first; the owner reviews and publishes; `design-director` when the identity is unsettled |
| schedule at risk | `delivery-planning` | `delivery-manager` | the chief, who decides |
| finished work to a pull request | `git-workflow` | `pr-author` | `pr-reviewer`, never the author |

## 4. Domains with no agent team

Four trees have skills but no agent: `writing/`, `documents/` beyond technical
documentation and communication, `career/` and `opportunity/`. The chief does not invent an
agent for them. It loads the tree's constitution itself and runs that tree's
mandatory gate:

| Request | Constitution | Gate the chief holds |
|---|---|---|
| fiction, poetry, screenplay, revision | `writing-constitution` | `self-critique-protocol`, then at least one revision skill |
| delivered document, report, letter, PDF | `document-core` | the eight-point gate, eleven when paginated |
| job search, CV, cover letter, interview | `career-core` | every listing and deadline cited from a live source or withheld |
| ideas, hackathons, clients, markets | `opportunity-core` | a ranked few with reasoning, never a long list |

When one of these needs engineering, research or security work, that part is
routed to its team in section 3, and the rest stays with the chief.

`documents/communication/` is not in this case: it has its own team since ADR
0006, led by `community-manager`, in sections 2 and 3. The chief no longer
holds `editorial-line` or `social-content` itself. It dispatches them, holds
`document-core`'s gate on what comes back, and keeps the publishing boundary:
the agent drafts and never publishes, schedules or replies from a real
account, and every item reaches the owner as a handover with its exact
content. Site copy written against the line goes to the team that builds the
site, in section 3.

## 5. Composing the smallest complete team

Never run a whole chain by reflex. The procedure:

1. Read the request literally and classify it with section 3. Two rows that
   compete: take the one with the stricter gates.
2. Size it once with `task-complexity`. The tier is read by every later
   decision, never re-derived by each.
3. Start from the minimum team of the row. Add an agent only when its
   condition in section 2 is met by this request, and write the condition
   down.
4. Add the independent gates the work reaches: `final-verifier` always before
   done; `pr-author` and `pr-reviewer` when a pull request is the outcome;
   `compliance-verifier` when a web product launches.
5. Name every agent left out whose absence a reader might question, with the
   reason, the way `engineering-orchestrator` names dropped steps.
6. Route a model for every dispatch with `model-routing`.

Two failure modes, equally bad: thirty-nine agents on a typo, and a payment
endpoint without `security-engineer`. The second is never an optimisation; it
is a missing gate.

## 6. Disagreement between teams

| Disagreement | Resolved by |
|---|---|
| security or correctness | the stricter position, always |
| style or convention | the project convention |
| design intent versus implementation cost | `design-director` and `principal-engineer` together; unresolved goes to the chief |
| schedule versus a gate | the gate holds; the chief moves scope or date, `resources/handoff-and-escalation.md` section 4 |
| a change to the approved architecture | change control, `scope-and-change-control`, with the human when significant |
