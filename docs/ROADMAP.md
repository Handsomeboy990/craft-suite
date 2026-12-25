# Roadmap

What is left to build, as a checklist, ordered by leverage rather than by wish.
Tick an item when it lands on `dev`. Each carries its rough size and, where it
matters, what it waits on. This complements `CONTINUITY.md`, which records what
was done and the live constraints; this file records what comes next.

Sizes are relative: S is a sitting, M is a focused session, L is several
sessions or a precondition outside the repository.

## Phase 0: foundation hygiene, do first

- [x] **Count-consistency check** (S). `tests/validate-counts.sh` compares the
  counts written in the key docs against the real directory counts and fails on
  drift, wired into the CI job as a sixth check. On landing it caught live
  drift: `delivery-skills` at 10, the security tree at 10, `security-assurance`
  at 2, the core agents at 6, and the agent total at 16, all stale; every one
  was corrected. It checks the tree diagrams, category tables, installer menus
  and totals; it does not parse free prose or plugin bundle sizes.

## Phase 1: close the original specification

- [x] **`rate-limiting` skill** (M). Per-endpoint limits by sensitivity: login,
  one-time codes, password reset, uploads, search, public forms, keyed by IP,
  user and resource cost. Today scattered across `input-validation` and
  `authentication-security`.
- [x] **`tls-certificates` skill** (M). Certificate lifecycle: installation,
  renewal, HSTS, HTTPS enforcement, expiry monitoring, reverse proxy,
  development versus production certificates.
- [x] **`admin-console` skill** (M). Back-office architecture: role-based
  access, permissions, audit logs, user management, operational controls, with
  no secret exposed to the browser. The original section 22, never built.

## Phase 2: the highest-value new capability

- [x] **`llm-integration` skill** (M). Building features driven by a language
  model: prompt design, evaluations, retrieval-augmented generation, cost and
  latency, guardrails, handling refusals and truncated output. Written against
  the real API constraints.
- [x] **`email-deliverability` skill** (S). SPF, DKIM, DMARC, sending-domain
  configuration, reputation.

## Phase 3: design and animation

The reference-analysis capability and the animation skill, so the frontend
agents can build motion that is intended rather than defaulted, and prove it on
a real reference.

- [x] **`animation` skill** (M). When to use a CSS transition, a CSS
  animation, a scroll-driven animation, or a JS library such as GSAP or Motion,
  and when to use none; the patterns that read as designed (reveal on scroll,
  staggered entrance, parallax, smooth-scroll, hover micro-interaction, page
  transition); performance, the compositor-only properties, and
  `prefers-reduced-motion` as a hard requirement. Informed by the reference
  analysis below, and paired with `design-authenticity` so motion is a choice,
  not the hover-everywhere default.
- [x] **Reference analysis of a real site** (S). Analyse a site such as
  `pear.no` for its animation, rendering and interaction patterns, extract the
  principles rather than the code, and record them as reference material the
  `animation` skill teaches from. Reference, inspiration, pattern and
  implementation are kept distinct; no protected code or asset is copied.
- [x] **`design-research` agent** (M). Searches and inspects legitimate
  references, identifies useful layout, typography, interaction and animation
  patterns, and distinguishes reference from inspiration from pattern from
  implementation. The original section 11, deferred until now.
- [x] **`template-selection` skill** (M). Finds clean, licence-clear templates
  that fit the project, shortlists a few with their trade-offs for the user to
  choose, confirms the chosen template's licence before use, and hands it to
  customisation. It understands the project first, judges each candidate for fit
  and cleanliness with `design-authenticity` rather than the screenshot, never
  picks for the user, never uses a template against its licence, and never ships
  one unchanged. Wired into the FRONTEND and UI_UX plans as a conditional step,
  run by `design-research` and `ui-ux-engineer` before building.
- [x] **`site-template-generation` skill and its agent** (L). Requested by the
  user after Phase 7. Builds a client site as a template driven by a content
  file: the contract per kind, portfolio for a person and showcase for a
  company; tokens chosen by trade, with a motion intensity scalar rather than a
  second template; a no-code field map verified to be wired; legal pages
  assembled from the company's real facts, with a visible marker for every fact
  not provided and no clause the template drafted itself; a ten point gate.
  `site-template-engineer` scaffolds from a trade and a kind. Two reference
  implementations under the skill's `examples/`, a coach portfolio and an
  electrician showcase, both built and exported for real.
- [x] **Exercise the frontend agents on a motion task** (M). Done on a real
  target: the `lauret-chacha` portfolio. A read-only audit dispatched
  `ui-ux-engineer` on its design and motion, then the `animation` skill drove a
  full motion pass (terminal typewriter, scroll-reveal, a contact terminal,
  section tags), reduced motion honoured throughout via `MotionConfig` and a
  global CSS guard. The redesign shipped to the portfolio's `main`.

## Phase 4: harden verification

- [x] **`source-of-truth` agent** (M). Maintains canonical project knowledge
  and reconciles stale documentation against the code. Original section 5.2.
- [x] **`checkup` agent** (M). Inspects a project before intervention:
  architecture, debt, risks, safe boundaries. Original section 5.3.
- [x] **`final-verifier` agent** (M). The independent, evidence-only final
  verification that trusts no previous agent. Original section 32.
- [x] **Exercise the full agent layer** (M). The portfolio audit dispatched
  `ui-ux-engineer`, `security-engineer` and `performance-engineer` on a real
  target. The eight newer agents (`compliance-verifier`,
  `design-verification`, `web-auditor`, `pr-author`, `pr-reviewer`,
  `source-of-truth`, `checkup`, `final-verifier`) ran on 2026-10-22 against
  `dashboard-hotel-operations` on localhost (#106); the record is
  `docs/reports/2026-10-22-agent-layer-exercise.md`.

## Phase 5: distribution and telemetry

- [x] **Per-domain agent packs** (M). Agents used to be bundled only in the
  engineering plugin, so `--security` installed the `website-audit` skill but
  not the `web-auditor` agent. Each domain now carries its own agents: the
  security plugin ships `security-engineer` and `web-auditor`, the engineering
  plugin its 24-agent delivery team (which keeps `security-engineer`, since its
  flow dispatches it). The mapping lives in `install.sh` (`agent_domains`) and
  is checked per domain by `validate-plugins.sh` check 4.
- [x] **Control Center agent panel** (M). The agent-dispatch telemetry was
  collected and reachable through the report and the JSON but had no browser
  panel. Added an Agents tab: the dispatch total, the dispatched-work records,
  and the breakdowns by agent and by model, with EN and FR strings and a
  measured-zero empty state. The report's data-limitation note no longer says
  the telemetry is undisplayed.
- [x] **Advisor agent-level waste** (M). `advisor.py` gained three
  agent-dispatch detections: `agent-fan-out` (the same agent dispatched four or
  more times in a session), `agent-on-light-session` (a dispatch in a session
  that produced under fifteen thousand work tokens), and
  `dispatch-without-recorded-work` (informational, since a missing subagent
  transcript can mean the records are not on this disk). Honest limit, written
  into the code: the telemetry records which agent ran under which model, never
  the task's complexity nor what a direct action would have cost, so the advisor
  cannot prove an agent was unnecessary or a model tier too strong. These report
  measurable patterns and, like every finding here, assert no waste. EN and FR
  interface templates added; eleven new tests, and the detections stay silent on
  the real data because it shows none of these patterns.

## Phase 6: proof

- [x] **Delivery demonstration project** (L). A worked example of the fourteen
  delivery phases now lives under `engineering/examples/delivery-link-shortener/`,
  run on one small application (a link shortener), sized small, with the four
  approval gates shown as explicit stops and every phase producing its
  deliverable, including the `not applicable` ones with a reason.
- [x] **Documents demonstration set** (M). `documents/examples/jeu-conges/`
  writes one fictional subject (an internal time-off system) for three readers,
  a user guide, a technical manual and a deployment report, each passed through
  the eight-point gate, with an artefact recording the gate reports, the
  reader-split check and a PDF render verification. Produced through a
  multi-agent workflow: one writer per reader following its skill, a gate review
  per document, and a cross-set critique of the reader split.

## Phase 7: the documentation a user actually needs

- [x] **Usage guide** (M). `documentation/usage.md` and `usage.fr.md`. The
  suite described what it contained in eleven documents and never described
  what to do with it. The guide covers the host requirement, the install, how a
  skill is selected (the frontmatter `description`, which nothing else here
  explained), the routing table, what the gates demand, when not to use an
  agent, and what to verify. `docs/README.md` states the boundary between
  `documentation/` (usage) and `docs/` (design reasoning and history).
- [x] **The claims the audit falsified** (M). Roughly 25 files out of 204
  READMEs and 30 documents. Six agents named a shipped, a table titled "The
  seventeen" over sixteen rows for twenty-five agents, a transitive-resolution
  example that was false, post-install counters of 75, 155 and 16 against 84,
  166 and 25, and the security tree written as 10 in six places.
- [x] **The bugs behind the claims** (M). Four in `install.sh`, each reproduced
  before the fix: `--configure` deleting `model_routing`, `career` and any
  managed field its scope did not ask about; `depends_on` resolved for
  `--skill` only, so `--security` shipped `vulnerability-assessment` without
  `security-audit`; the cross domain pair double counted on a trailing slash;
  an empty agents directory for `--research`.
- [x] **Close the drifting zone** (S). `validate-counts.sh` now covers the
  plugin tables, the per-scope table, the `AGENTS.md` tree table, counts
  written in words, and an agent named as unbuilt while its file exists.
  `validate-structure.sh` fails on a skill missing from its category index.
  Each check was mutation-tested.
- [x] **Deflate `overview.md`**. Done in #104: the installation,
  configuration and plugin sections of both overviews are paragraphs linking
  the canonical pages (644 to 464 and 662 to 478 lines). Measured: 73
  non-blank lines were verbatim from `installation.md`, not 54. The installer
  menu is now checked only where it lives, in `installation.md`.
- [x] **Translate `installation.md` and `configuration.md`**. Done in #103:
  `installation.fr.md` and `configuration.fr.md`, same structure and numbers,
  linked from every French page; `validate-counts.sh` checks the French
  installation page and, in both languages, the scoped installation list,
  which had drifted (82 and 24 for `--dev` against 87 and 29).

## Phase 8: resources by domain, studied from real projects

The suite becomes a library of resources, not only of knowledge: code a project
installs and runs, built per domain, each domain led by an agent under the one
chief orchestrator. Every resource is an original implementation drawn from the
patterns of real projects, never a copy, and passes the gates before it ships.
The direction, the target shape and the reference projects are in
`docs/architecture/RESOURCE_LIBRARY.md`. Sequenced by leverage: structure
first, then the UI library, then the agent and operations layers.

### 8.0 Structure and hygiene, do first

- [x] **The resource-library decision record** (S). Done:
  `docs/decisions/0001-resource-library-structure.md`, accepted. An immutable
  `decision-records` entry capturing the target shape, why the skill trees stay
  at root, and the originality-from-reference rule. This file is the proposal;
  the record is its ratification once approved.
- [x] **Changelog versus continuity** (S). Done: `CHANGELOG.md` rebuilt as
  the version history, newest first, with an Unreleased section. `CHANGELOG.md` is a stale second
  copy of `CONTINUITY.md`, same title, diverged session numbering. Make it a
  real changelog, one entry per released version rebuilt from history;
  `CONTINUITY.md` stays the running state. Removes a standing source of
  contradiction.
- [x] **The `libraries/` home** (S). Done: `libraries/README.md` and the CI
  guard. Create `libraries/` with its README and
  the contract a library obeys: own licence, own tests, a documentation page
  per component, a build or validation step wired into CI. No code yet, just
  the shape and the gate.

### 8.1 The UI library

- [x] **Analyse the UI references** (M). Done:
  `docs/architecture/UI_REFERENCES.md`. First-hand read of `shark-ui`,
  `neonblade-ui`, `start-theme-demo`, and React Bits for patterns only, each
  with its licence confirmed and recorded. Output: the pattern and principle
  notes `design-research` produces, not code.
- [x] **`libraries/ui` foundation** (M). Done: tokens, `Dialog`, Radix chosen
  in `docs/decisions/0002-ui-primitive-base.md`, typecheck and tests in CI. Design tokens as CSS variables
  (colour, type scale, spacing, radius, elevation, motion), then the accessible
  primitives, on the shadcn ownership model: code a project owns, not a
  dependency. Governed by `design-system`, built to pass `accessibility-testing`
  and `frontend-engineering`. `dependency-selection` decides Radix or Base UI
  for the hard primitives before any is added.
- [x] **Consolidate the duplicated site code**. Done in #89: the shared code
  lives once, in `examples/_shared` (64 files), installed by both apps as the
  local package `site-template-shared`, each app passing its own content model
  in through `lib/instance.ts`; the CI guard checks the single source, and the
  examples workflow (#90) builds all three apps.
- [x] **The motion layer**. Every named effect is built and tested:
  `Reveal`, `Stagger`, `Magnetic`, `Tilt`, `Marquee`, `StackedCards`,
  `GradientBackdrop` (with its pause control, WCAG 2.2.2), `Counter`,
  `useReducedMotion`, `useInViewOnce` and `Tooltip`, with a first render that
  stays visible without JavaScript. 73 jsdom tests and 45 real-browser tests in
  Chromium (#88, `BROWSER_PASS.md`), run in CI (#90). Left for a person, at the
  end with the owner's other checks: a screen reader pass, Firefox and WebKit,
  and the `design-director` sign-off of the set.

### 8.2 Fonts and front-end performance

- [x] **Analyse `google-webfonts-helper`** (S). Done: MIT, read for patterns,
  and the `font-loading` skill (3.30.0). Licence confirmed, then a font
  self-hosting resource: subsetting, `font-display`, preload, no layout shift.
  Feeds `seo-engineering` and the performance concerns, not a dependency.

### 8.3 The agent and orchestration layer

- [x] **Analyse Graft and `opencode`** (M), first-hand, for the context-map and
  the subagent-orchestration patterns. `codebase-mapping` already carries the
  Graft idea; this pass finds what the chief and the orchestration skills still
  lack. Done: Graft's README, and opencode read from its source (commit
  `0112a92c`, MIT) in `docs/architecture/AGENT_REFERENCES.md`, with fifteen
  recommended skill changes listed there. Those changes are the next work for
  the chief, each its own skill change.
- [x] **Sharpen the chief** (M). Strengthen the skills `delivery-orchestrator`
  and `engineering-orchestrator` load, and `model-routing` and `task-complexity`
  under them, so the one orchestrator over all agents dispatches, gates and
  escalates better. No second chief is added. Done so far:
  `delivery-orchestrator` 1.1.0, with every one of the thirty-three agents in a
  team (`resources/team-routing.md`), conflict-free parallel dispatch, handoff
  evidence and an escalation ladder, and the deadline held without trading a
  gate; then `engineering-orchestrator` 1.2.0, `task-complexity` 1.1.0 and
  `model-routing` 1.2.0 aligned with that team map.

### 8.4 Security and accessibility, measured

- [x] **Analyse OpenSec and `curb`** (M), first-hand. Done:
  `docs/architecture/SECURITY_REFERENCES.md` (OpenSec Apache 2.0; curb, the
  owner's, unlicensed), then `security-audit`, `authorized-pentesting` and
  `accessibility-testing` at 1.1.0. OpenSec's probe, validate
  by attack-path, ledger pattern feeds `security-audit` and the authorized
  testing agents. `curb`'s measured-outcome and verify-loop discipline feeds
  `accessibility-testing`.
- [x] **Accessibility remediation capability** (L, decide first). Done: ADR
  0005 accepted by the owner on 2026-10-03, one skill and no new agent, then
  built as `accessibility-remediation` (skill 170, manifests 3.31.0): triage,
  decision rules per barrier family, native elements before ARIA, an explicit
  escalation list, and every fix handed back to the verify loop of
  `accessibility-testing`, which alone closes a finding. Given to
  `frontend-engineer`; no agent both fixes and verifies. Its example is
  measured: on one booking form, scanner-clean 100 percent against fixed 22
  percent from the scanner report, and fixed 78 percent with two escalations,
  then 100 percent, by the rules. Whether the
  suite gains a remediation skill and agent that fix a surface and verify the
  fix helped assistive-technology users, not merely silenced a scanner.
  `technology-selection` decides scope before any build.

### 8.5 PHP and templating, if warranted

- [x] **Decide the PHP question** (M). Done: ADR 0003
  (`docs/decisions/0003-no-php-templating-domain.md`), proposed for the owner:
  no PHP or templating domain and no PHP code; patterns recorded as candidate
  notes for `input-validation` and `security-audit`. Reopens on a PHP-stack
  project or an owner decision. `dependency-selection` and
  `technology-selection` judge, from `Twig`, `twig-stack-extension`,
  `webmozarts/assert` and `theseer/tokenizer`, whether a PHP or templating
  domain earns its place against what the suite builds. The recommendation is
  recorded before any PHP code lands; a no is a valid, recorded outcome.

### 8.6 Applications as worked references

- [x] **Analyse `confhub` and `yc_directory`** (M). Done:
  `docs/architecture/APP_REFERENCES.md`; neither is licensed for reuse as full applications, not
  libraries: what they teach the delivery and full-stack skills, captured as
  reference notes, with nothing copied.
- [x] **The gest-hotel dashboard as a template kind** (M). Done so far:
  `dashboard` is a third kind of `site-template-generation`, with
  `resources/dashboard-contract.md` and its twenty-six point gate, and the
  `dashboard-hotel-operations` specification, drawn from the principles of the
  owner's back office and correcting its gaps; then the example built as a
  runnable app, `npm run gate` checking D1 to D26, 26 of 26 on the recorded run.
  Still open: a screen-reader pass, a second browser engine, timing over a real
  network, and `middleware.ts` to `proxy.ts` across all three examples.

## Phase 9: from brief to brand, content and site

The owner's goal, stated 2026-10-04: define what is wanted as a community
manager, a designer and similar roles, agree a brief (an editorial line, a
branding, a portfolio and the like), have that brief turned into a clean
visual identity, a moodboard and a prototype on the Claude Design canvas, then
have the agents take the prototype and build the real site from it. What
exists today: the brief side (`project-brief`, `requirements-analysis`,
`clarification-gate`, `delivery-orchestrator`), the design side
(`design-research`, `design-director`, `design-system`,
`design-authenticity`, `design-verification`) and the build side
(`site-template-generation`, `libraries/ui`, `frontend-engineering`). What is
missing: any skill or agent for brand identity, editorial line or community
management, and a written handoff from a Claude Design canvas to code.

Facts the plan rests on, checked 2026-10-04: an agent can create a Design
artifact (the Claude Design canvas) from Claude Code with the Artifact tool and
fill it from a brief; a Claude Design prototype is a self-contained HTML
bundle an agent can read back; the `DesignSync` tool, started by the owner
through `/design-sync`, keeps a claude.ai/design design-system project and
`libraries/ui` in step one component at a time; Vercel can import a Claude
Design bundle as a hosted prototype. No tool lets an agent hand a brief to
Claude Design and receive its own generation back unattended, so the flow
below has the agent fill the canvas, or the owner paste the brief into
claude.ai/design and hand back the link.

- [x] **Decide the scope**. ADR 0006, accepted by the owner 2026-10-10:
  `brand-identity` in `engineering/dev-skills/`, `editorial-line` and
  `social-content` in a new `documents/communication/`, a `community-manager`
  agent in `agents/communication/` that drafts and never publishes, the
  handoff as a resource of `design-system`. Built in the order below.
- [x] **`brand-identity`**. Delivered in 3.32.0 (#92), owned by
  `design-director`, no new agent: a measured palette in both themes, a
  sourced moodboard, the charter, and sign-off before tokens reach
  `design-system`.
- [x] **`editorial-line`**. Delivered in 3.33.0 (#94), in the new
  `documents/communication/` category, routed by `delivery-orchestrator` until
  `community-manager` exists.
- [x] **`social-content`**. Delivered in 3.34.0 (#96): drafts and never
  publishes; network specifications cited with a date or left as fields; no
  invented figure.
- [x] **`community-manager` agent**. Delivered in 3.35.0 (#98), in
  `agents/communication/`, shipped in the documents bundle; it drafts and
  never publishes.
- [x] **The design-to-code handoff**. Delivered as
  `design-system/resources/design-to-code-handoff.md` (#100): eight gated
  steps, the canvas in three modes, `/design-sync` started only by the owner.
- [ ] **A worked run** (M). One real brief taken end to end: editorial line,
  charter, moodboard and prototype on the canvas, then the site, every gate
  observed.

## Phase 10: model gateways and installed software

From the review, on 2026-10-22, of an open-source model provider plugin: its
engineering was worth encoding, its access method was not. Each item landed
alone, in order.

- [x] **`llm-gateway-engineering` skill** (M). 3.36.0 (#108).
- [x] **`self-updating-software` skill** (M). 3.37.0 (#109).
- [x] **`host-plugin-development` skill** (M). 3.38.0 (#110).
- [x] **`llm-engineer` agent** (S). 3.39.0 (#111).
- [x] **Two resources from the same review** (S). Tool-output compaction as a
  resource of `token-optimization`, and the publishing side of supply chain
  integrity as a resource of `dependency-security` (#124).

## Phase 11: project videos

Videos that present a project, often one other people built: demos,
presentations, shorts and tutorials with a voice-over and animation, made with
the owner's permission and never published by an agent. Decided on 2026-10-22:
a ninth tree, Remotion, Playwright and ffmpeg as the reference pipeline, a local
voice by default. Each item landed alone, in order.

- [x] **The media tree and `video-core`** (L). 3.40.0 (#113).
- [x] **`video-scripting`, `screen-capture`, `motion-design`, `voice-over`,
  `video-assembly`, `video-delivery`** (M each). 3.41.0 to 3.46.0 (#114 to
  #119).
- [x] **`video-producer` and `motion-designer` agents** (S each). 3.47.0 and
  3.48.0 (#120, #121).
- [ ] **A first real video** (M). One project, with its owner's permission,
  taken through the whole pipeline and the gate. Recorded on 2026-12-12: the
  suite's own demo, in English and French, from real runs, with Playwright and
  ffmpeg instead of Remotion and captions instead of a voice (#153, #154).
  Open: the owner's music and its licence, the loudness measurement, and the
  owner's end to end viewing, gate lines 9 and 12.

## Phase 12: repository expansion

Agreed with the owner on 2026-10-25, from five studied repositories and three
agent pairs. Each chantier is one pull request off `dev`, landing alone when it
adds a skill or an agent.

Decisions locked: SEO and GEO go in a new tree, `growth/`, with its own
`growth-core`; the pentest pair is an attacker and a verifier under
`authorized-pentesting`; `reverse-engineering` drives an optional
reverse-engineering MCP; Tavily is reached through its hosted MCP, no key
stored. Refused and never built: a map of rewordings that carries a forbidden
request past a model's guardrails, and any agent described as having no
restriction.

- [x] **B. `adversarial-review`, `devils-advocate`, `decision-challenger`**
  (M). #127.
- [x] **C. `tech-watch`, `stack-watcher`, `vulnerability-watcher`** (M). #128.
- [x] **A.1. `reconnaissance` and `offensive-tooling`** (M). #129.
- [x] **A.2. `reverse-engineering` and `reverse-engineer`** (M). #130.
- [x] **A.3. `pentest-attacker` and `pentest-verifier`** (S). #131.
- [x] **G. Tavily as an optional research provider** (S). #132, the
  `research_provider` field.
- [x] **D. The `growth/` tree** (L). 3.60.0 (#171) and 3.61.0 (#172):
  `growth-core`, `seo-technical`, `generative-engine-optimization`,
  `structured-data`, `local-search`, `commerce-search`,
  `international-search` and `agent-readiness`, wired in the installer,
  the `craft-growth` plugin and the validators.
- [x] **E. `support-bot-engineering` and `knowledge-base-design`** (M each),
  in `engineering/dev-skills`. 3.62.0 (#176).
- [x] **F. Model routing and token economy** (M). 3.63.0. Fallback in
  `model-routing` (#180); tool-result compression already in
  `token-optimization` (`7ecb500`); the local gateway and a
  bring-your-own-key registry, mode 0600, in `llm-integration` (#181); a new
  skill, `sandboxed-execution` (#182).

## Phase 13: Control Center redesign

The working agreement is `docs/control-center-redesign-brief.md`, the design
and data specification `docs/control-center-redesign-spec.md`. One pull
request per step, in order.

Decided by the owner on 2026-12-11, overriding section 2.3 of the
specification: consumption is reported in tokens, never in a currency. No
price table is read or kept.

- [x] **1. Reader** (M). Subagent consumption, per-kind tokens, real dispatch
  models (#126), and the comparison of the installation with the repository.
- [x] **2. Token accounting** (M). In tokens by period, every breakdown summing
  to the totals (#135).
- [x] **3. Advisor** (M). Findings with the tokens at stake, their measure
  and basis, and the action; the score removed (#143).
- [x] **4. The new page** (L). The inventory and tier conformance (#149), the
  page rebuilt on five screens with the terminal report (#150).
- [x] **5. Documentation** (S). Both languages, and the redesign record (#155).

## Phase 14: a verification machine of our own

From the review, on 2026-12-11, of Forge, a private build pipeline its author
built on a snapshot of this suite, reused here with that author's agreement as
reported by the owner. Its lesson: put a mechanical check where the suite
relies on discipline. Everything below is rebuilt in this repository, under
its nomenclature and its gates, and improved; once it is ready, the owner
uninstalls Forge locally and installs these instead. Where a name is the
same, ours replaces Forge's at that point.

- [x] **`test-integrity` skill and its scripts** (L). 3.50.0 (#138). Tests written from the
  acceptance criteria before the code, the red run kept as proof, a matrix of
  production scenarios each covered or rejected in writing, mutation testing
  on the files a change touched with every survivor a finding, a tamper check
  of the diff (skipped or focused tests, removed assertions, regenerated
  snapshots, lowered thresholds, narrowed mutation scope, new suppressions,
  destructive SQL in production), and a limitations register. Wired into
  `testing-quality`, `code-review-protocol` and `qa-engineer`.
- [x] **`test-author` agent** (S). 3.51.0 (#139). Writes the tests of a change from its
  criteria and public interface without reading the implementation, and
  returns the red run.
- [x] **`living-docs` skill and a drift check** (M). 3.52.0 (#140). A package map, one class
  diagram per package and a sequence diagram per key flow, updated in the
  change that alters the code, and a script that fails when a diagram names
  what the code no longer has; a structured known issues register.
- [x] **`schema-evolution` skill** (M). 3.53.0 (#142); challenged and fixed (#144). The schema as a draft revised after
  each feature before production, expand and contract only after, and a
  schema ledger either way; it hands to `database-operations` in production.
- [x] **`session-learning`, in the Control Center** (M). 3.57.0 (#157). Incidents read from
  the transcripts without a model: corrections the owner typed,
  interruptions, tool errors, whole-file rewrites, oversized outputs; edits
  proposed with their evidence, applied only once approved, each rule kept
  with the metric it should move and reviewed four weeks later. After phase
  13 step 4.
- [x] **Project profiles** (S). #158. Landing, front-end application, full stack
  and API, each with the gates it keeps and drops, in
  `engineering-orchestrator` and `task-complexity`.
- [x] **`project-pricing` skill** (M). 3.58.0 (#159). Viability first, a scoped first
  version, effort per module, then the price from the owner's rates, read
  from the configuration and never written in a skill.
- [x] **Owner conventions** (S). 3.59.0 (#164). The owner's stack conventions as a file the
  configuration points at, read by `engineering-core`, never hardcoded.
- [x] **Smaller items** (S each). 3.59.0 (#165, #166, #167). A mandatory break attempt in
  `final-verifier`'s verdict; a pitfalls register per repository; the checks
  tests do not see (local formats, demo data that gives every screen
  meaning); session economy in `token-optimization`; an installer that never
  overwrites a skill it did not install and can target Antigravity; faults
  planted in the six validators to prove each one catches its defect.
- [ ] **Switch over** (S, the owner's step). Uninstall Forge locally, install
  these, and check one real project end to end.

## Phase 15: automation, discovery and digital law

Asked by the owner on 2026-12-25.

- [x] **Digital law compliance** (M). 3.64.0 (#186). A skill and an agent that
  find the digital law of each country a product reaches, read it at its
  official source, and verify the legal pages and flows against it; a first
  profile for Benin.
- [x] **Automation** (M). 3.65.0 (#190). An automation engineer agent,
  engine-agnostic, and a skill to decide what to automate and on which
  engine, with a sourced benchmark of the engines and a reproducible scorecard.
- [x] **n8n** (M). 3.65.0 (#190). An n8n engineer agent and an `n8n-engineering` skill:
  self-hosting safely, credentials, workflows versioned as files, error
  workflows, testing; the n8n end-to-end item below becomes its live proof.
- [x] **Template and library discovery** (M). 3.66.0 (#194). A deep-search agent that finds
  templates and libraries at legitimate sources, records their licence and
  health, and hands a ranked shortlist to `template-selection` and
  `dependency-selection` before anything is built on them.

## Parked and external

Not waiting on work in this repository.

- [ ] **n8n end to end** (parked). The `workflow-automation` skill is
  delivered, but the n8n MCP server must be configured and authorized
  interactively by the user, and no workflow has been built or run against a
  live instance. The user parked this on 2026-09-17.
- [x] **Release to `main`** (done, 3.17.0). Everything from 3.1.0 to 3.17.0 is
  on `main`. The two branches had diverged in topology, and skills had moved
  between categories on `dev`, so a plain merge risked conflicts and resurrected
  files. The promotion went through `release/v3.17.0`, started from `dev` and
  merging `main` with the `ours` strategy: `dev`'s content stayed authoritative
  and `main` became an ancestor, so the merge applied cleanly. Verified before
  and after: `main`'s tree is identical to `dev`'s. `main` was then merged back
  into `dev` to keep the histories joined for the next promotion.
- [ ] **Second code owner** (parked). `enforce_admins` stays off until
  `.github/CODEOWNERS` names a second reviewer, because a lone owner cannot
  approve their own request and turning it on would remove every path to a
  merge.

## Recommended order

```
0  count-consistency check        cheap, pays back on everything after it
1  or 2, by preference             the original brief, or the highest-value gap
3  animation and reference analysis, then exercise the frontend agents
4  the core verification agents, then exercise the full agent layer
5  per-domain agent packs, then the Control Center panel
6  the two demonstration projects
7  the usage guide, and the claims and bugs the audit found
```

The count check comes first either way; the demonstration projects come last
because they exercise everything above them. Phase 7 came after them for a bad
reason, which is worth recording: the suite was documented for its author, who
already knew how to use it, so the missing document was invisible until an
audit went looking for what a new reader could not do.

## Known limitations carried forward

Recorded so they are chosen, not stumbled into. Detail in `CONTINUITY.md` and
`docs/architecture/`.

- Model routing recommends a model and an effort but cannot enforce the effort
  on an arbitrary dispatch; only model choice is a real lever. Stated in
  `MODEL_ROUTING.md`.
- The agent layer's review gates and boundaries are a documented discipline,
  not a runtime guarantee; a runtime that grants every subagent full write
  access enforces none of them.
- Counts are enforced by `tests/validate-counts.sh`, which since Phase 7 also
  covers the plugin bundles and the one prose location that kept drifting, the
  number word at the top of a category index. Free prose elsewhere is still by
  hand, and that is the remaining exposure.
