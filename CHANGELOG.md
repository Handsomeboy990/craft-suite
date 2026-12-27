# Changelog

What changed in the suite, one entry per released version, newest first.

This file is the version history. `CONTINUITY.md` is the running state of the
repository for whoever takes it over, and holds the detail behind each entry
here; where this changelog is terse, that file is the source. The two had
drifted into near-duplicates with diverging session numbering, so this file was
rebuilt from `CONTINUITY.md`'s own record and now keeps only the per-version
summary.

The suite has no git version tags, so these versions are the manifest versions
(`marketplace.json` and the seven `plugin.json`), bumped in lockstep on an
additive change. Per-version dates were not recorded and are not invented here.
Work before 3.0.0 predates versioning, when the project was
`claude-writer-suite`; it is summarised at the end rather than split into
versions it never had.

## Unreleased

Nothing since 3.66.1.

## 3.66.1 agent counts and reinstalling

- Stale agent totals fixed where no check read them: the README install line,
  the engineering share of agents, the next-steps table, both overviews, the
  installer's usage header and the installer menu in both installation guides
  (45 or 44 to 49, 33 or 32 to 37); the README names nine plugins.
- `tests/validate-counts.sh` now checks each of those lines, so they cannot
  drift again; six planted faults were each caught.
- `plugins/build.sh` rewrites an agent hook's skills path to
  `${CLAUDE_PLUGIN_ROOT}/skills`; the engineering bundle had shipped the build
  machine's absolute path in `test-author`. `tests/validate-plugins.sh` check 5
  now fails on any absolute local path in a bundle.
- "Reinstalling from scratch" in both installation guides, linked from both
  READMEs, and a README tagline that names every tree.

## 3.66.0 template and library discovery

- `library-discovery` (engineering), skill 208, and the `library-scout`
  agent, agent 49 (#194): templates, kits and libraries found at legitimate
  sources, their licence, releases, maintainers, advisories and archive state
  read at the source and dated, sorted by `candidate_health.py` (24 tests, in
  CI), the shortlist inspected in isolation, a ranked few handed to
  `template-selection` or `dependency-selection`, or a build brief when
  nothing fits.
- `template-selection` and `dependency-selection` 1.1.0 point to it.

## 3.65.0 automation and n8n

- `automation-engineering` and `n8n-engineering` (devops), skills 206 and
  207, with the `automation-engineer` and `n8n-engineer` agents, 47 and 48
  (#190).
- `automation-engineering`: measured value before automating, judgment left
  with people, an engine chosen from hard constraints and a benchmark run,
  and `engine_scorecard.py`, which refuses a score without evidence (27
  tests, in CI); a benchmark of engine licences read on 2026-12-25 with the
  confidence of each fact.
- `n8n-engineering`: the licence read for the intended use, a production
  deployment with a backed-up encryption key, workflows as reviewed files,
  error workflows proven by an automatic failure, Code and community nodes
  reviewed, upgrades from the release notes.
- `workflow-automation` 1.1.0 points to both.

## 3.64.0 digital law compliance

- `digital-law-compliance` (engineering), skill 205, and the
  `digital-law-verifier` agent, agent 46 (#186): a site or app held to the
  digital law of every country it is deployed in or aimed at, from texts read
  at official live sources and dated; a jurisdiction profile with an article
  per obligation; an obligation matrix verified on the built product; filings
  prepared for the owner and never filed; never a compliance verdict.
- First stored profile: Benin, from Loi 2017-20 (books IV to VI) and the
  APDP's current forms and templates, read on 2026-12-25.
- `site-template-generation` 2.4.0 and `launch-readiness` 1.1.0 point to it.

## 3.63.0 model routing fallback, a key registry, sandboxed execution

- `model-routing` 1.8.0 (#180): when a tier's model does not run at all,
  `model_routing.fallback` moves the dispatch one tier stronger (`up`, the
  default) or stops and reports (`none`); never downward, before work only,
  triggered only by the availability classes of the gateway's failure
  vocabulary.
- `llm-integration` 1.2.0 (#181): keys a user brings live in a registry
  outside every repository, mode 0600, read from standard input, never shown
  beyond their last four characters; `key_registry.py`, 30 tests.
- `sandboxed-execution` (engineering), skill 204 (#182): code supplied at run
  time isolated for its threat, no network, secrets or host mounts by
  default, limits on every resource, a fresh sandbox per run, and an escape
  suite replayed on every change.
- Tool-result compression, the remaining item of chantier F, was already in
  `token-optimization` (`7ecb500`).

## 3.62.0 support assistants and knowledge bases

- `knowledge-base-design` (engineering), skill 202 (#176): one question per
  article, metadata as data, an owner and a review date on every article, a
  stale rule that reaches model retrieval, chunking that follows structure,
  visibility enforced before retrieval, a retrieval evaluation set.
- `support-bot-engineering` (engineering), skill 203 (#176): grounded and
  cited answers, an honest "I do not know", disclosure, a person always
  reachable with context, identity before account data, confirmed and
  authorized actions, nothing promised beyond policy, measured by verified
  resolution rather than deflection.

## 3.61.0 the growth tree, complete

- Five skills (#172), the growth tree from 3 to 8, skill 201:
  `structured-data` (type from what the page is, every marked-up fact
  visible, eligibility read from current dated documentation, no
  self-serving reviews), `local-search` (one true profile per real
  location, reviews earned and never bought, profile edits handed to the
  owner), `commerce-search` (one price and stock across page, markup and
  feed, a facet rule, a stock lifecycle), `international-search` (a recorded
  structure, reciprocal alternates, no forced redirect, fluent review) and
  `agent-readiness` (crawler access per purpose decided by the owner from
  dated vendor documentation, content readable without scripts, no hidden
  text for AI, proposals such as `llms.txt` labelled as unproven).

## 3.60.0 the growth tree

- The tenth tree, `growth/` (#171): `growth-core`, its constitution,
  `seo-technical` (a live site diagnosed from a real crawl, the dominant
  defect fixed first and proven) and `generative-engine-optimization`.
  `install.sh --growth`, the `craft-growth` plugin. The boundary with
  `seo-engineering`, which builds in the code, is written in both.
- Drift closed: the skills guide's headings were two skills behind and a
  dozen prose totals were unchecked; prose now carries no number where none
  is needed, and the remaining totals and every guide heading are checked
  by `validate-counts.sh`.

## 3.59.0 owner conventions, smaller items, a safe installer

- Owner conventions (#164): `engineering.conventions_file` names the owner's
  own stack conventions, a file outside the repository. `engineering-core`
  1.1.0 reads it below the suite's rules and gates and below the project's
  own conventions; a line that would lower a gate is ignored and reported.
  A template and `conventions_check.py`, 29 tests.
- Smaller items (#165): `final-verifier` issues no done without a break
  attempt per changed surface, run and recorded; a pitfalls register per
  repository in `project-continuity` 1.2.0, read first by
  `project-exploration` 1.2.0; what tests do not see in
  `exploratory-testing` 1.1.0 (local formats from a dated official source,
  demo data that gives every screen meaning); session economy in
  `token-optimization` 1.3.0, each rule with its measure.
- Installer (#166): `.craft-suite-installed` records what it put in each
  target; a same-name entry from elsewhere is left alone and named, `--force`
  replaces it and never writes through a link, `--remove` takes only what
  the list holds, `--antigravity` installs the skills for Antigravity.
  Fixes a defect: copying an agent onto a link wrote into the linked
  repository's file. `tests/test-install.sh`, 27 checks.
- Validator faults (#167): `tests/test-validators.sh` plants 19 faults
  across the six validators in copies of the tree, each required to fail
  with its message; its own CI job. `validate-plugins.sh` validates the
  structure once instead of per install: 394 s to 32 s locally, and the
  required CI job from about 3 to under 2 minutes.

## 3.58.0 project-pricing

- `project-pricing` (delivery), skill 193 (#159): viability before any
  number, a scoped first version with an explicit out-of-scope list, modules
  in human days with their uncertainty, and `quote.py`, which computes the
  price, the friend discount, the milestones and the calendar from the new
  `pricing` section of the configuration and stops, naming the field, when a
  rate is missing. The floor is never crossed and a faster delivery never
  lowers the price.
- Project profiles (#158): landing, front-end application, full stack and
  API, what each keeps and drops in `engineering-orchestrator`, and
  `profile_guess.py`, which suggests one from the manifests with its
  evidence, never a landing; read by `task-complexity`,
  `delivery-orchestrator` and `project-brief`.

## 3.57.0 session-learning

- `session-learning` (engineering), skill 192 (#157), and
  `control-center/learning.py`: incidents read from the session and subagent
  transcripts without a model, each with the agent or skill in charge;
  edits proposed with their evidence and applied only once the owner
  approves; every rule measured four weeks before and after. The Control
  Center's Suite screen shows the counts, never an excerpt.

## 3.56.0 the Control Center redesigned, a logo, a real demo

- The Control Center redesign is complete. The reader adds the inventory of
  every installed skill and agent, with origin and state against the
  repository, and tier conformance against `agent-tiers.md` (#149); the page
  is rebuilt around four decisions, five screens instead of ten tabs, tokens
  only, keyboard-sortable tables and charts with table twins, checked in
  Chromium at three widths and both themes (#150); the user documentation
  exists in English and French and the redesign is recorded, with a false
  claim about HTML, CSV and PDF exports corrected (#155).
- The suite's logo, a carpenter's square closed into a C, with its usage note
  and every colour pair measured, shown in both readmes (#151).
- A demo of the agents at work, recorded from real Claude Code runs on a
  fictional project, in English and French, with ten screenshots and the
  sources and one command that re-render it (#153, #154).
- `blind_guard` restricts `test-author` only; a live run showed it had also
  blocked the main session. `test-integrity` 1.6.0 tells the dispatcher to
  create a throwing stub before the test author writes against a module that
  does not exist yet (#152).

## 3.55.0 test-author's blindness enforced

- `blind_guard.py` (test-integrity), a PreToolUse hook declared in
  `test-author`'s frontmatter and active only while it runs: reads, searches,
  writes and commands outside the scope the dispatcher writes are refused, and
  everything is refused without a scope (#148). The owner's decision, from the
  devils-advocate finding that the read log was only self-reported.

## 3.54.0 the advisor in tokens, and the phase 14 tools challenged

- The Control Center advisor ranks findings by the tokens at stake instead of a
  0 to 100 score: each finding names its measure and its basis, measured,
  estimated or upper bound, the action that addresses it and its skill; the
  reader records the size of repeated patterns, never their text (#143).
- An independent `devils-advocate` run on #138 to #142 reproduced 8 major and 5
  minor defects in the phase 14 scripts; all fixed, each reproduction now a
  test (#144). `test-integrity` 1.4.0, `living-docs` 1.1.0, `schema-evolution`
  1.1.0; `test-author`'s read log is described as self-reported and
  `qa-engineer` cross-checks it.
- 3.53.0, `schema-evolution`, skill 191 (#142): the schema as a draft before
  production, expand and contract after, and `ledger_check.py`.

## 3.52.0 living-docs

- `living-docs` (engineering), skill 190 (#140): a package map, class and
  sequence diagrams and a known issues register kept in the repository, and
  `docs_check.py`, which fails when a diagram names a type, a member or a
  participant the code no longer has. Delivery phase 12 and the documentation,
  refactoring, migration and legacy plans run it.

## 3.51.0 test-author

- `test-author` (agents/testing), agent 45 (#139): writes a change's tests from
  its criteria without reading the implementation, and returns the log of
  every file it opened so its blindness can be checked.

## 3.50.0 test-integrity

- `test-integrity` (engineering), skill 189 (#138): tests from the criteria
  with the red run kept, a production scenario matrix, mutation survivors as
  findings, a limitations register, and `tamper_check.py`, which reads a diff
  for skipped or weakened tests, lowered thresholds and softened test
  commands. Every plan that runs `testing-quality` runs it next.
- Since 3.49.0, without a version of its own: the Control Center accounts for
  consumption in tokens by period (#135); the readmes, the catalogues and the
  installer menu state the real counts (#136); the Copilot merge commit is
  mapped to the owner in `.mailmap` (#137).

Phase 14 items so far are rebuilt from the review of Forge, with its author's
agreement as reported by the owner.

## 3.49.0 repository expansion, first series

The manifests moved to 3.49.0 with the first series of the repository
expansion (roadmap phase 12); the entry below is everything since 3.48.0.

- `adversarial-review` (engineering), with `devils-advocate` and
  `decision-challenger` (agents/core) (#127): a result and a decision are
  challenged by an agent that did not produce them.
- `tech-watch` (research), with `stack-watcher` and `vulnerability-watcher`
  (agents/research) (#128), mapped to the research scope in the installer.
- `reconnaissance` and `offensive-tooling` (security-assurance) (#129):
  passive first, active only in a written scope, every tool invocation logged.
- `reverse-engineering` (security-assurance) and `reverse-engineer`
  (agents/security) (#130): an owned or authorized artifact understood from
  evidence, no protection defeated.
- `pentest-attacker` and `pentest-verifier` (agents/security) (#131): an
  authorized test run as a pair, every proof reproduced before it is reported.
- `research_provider` (#132): Tavily as an optional provider for
  `research-core` and `source-research`, through its hosted MCP.
- The Control Center reader counts subagent consumption by token kind and the
  real dispatch models, and compares the installation with the repository
  (#126).
- Examples: `next` 16.4.2, the forwarded address read as the proxy appended
  it, and the flaky gate lines D18, D20 and D23 fixed (#125); tool-output
  compaction and publishing integrity resources (#124).
- The pre-push hook checks only unpublished commits, and no longer passes a
  new branch without reading it (#133).

Suite: 188 skills and 44 agents.

## 3.48.0 motion-designer

The manifests moved to 3.48.0 with the `motion-designer` agent; the entry below
is everything since 3.47.0.

- `motion-designer` (agents/media), agent 37 (#121): the media team's
  specialist for the animated layer, under `video-producer`, never inventing a
  brand or animating an action the product did not perform. `motion-design` is
  dispatched to it. `delivery-orchestrator` 1.8.0, `engineering-orchestrator`
  1.8.0, `model-routing` 1.7.0.

## 3.47.0 video-producer

The manifests moved to 3.47.0 with the `video-producer` agent; the entry below
is everything since 3.46.0.

- `video-producer` (agents/media), agent 36 (#120): lead of a tenth team,
  media, owning a project video from brief to handover with the owner's
  permission, never publishing, never running line 12 of the gate itself.
  A media agent group in the validators; `--media` installs it.
  `delivery-orchestrator` 1.7.0, `engineering-orchestrator` 1.7.0,
  `model-routing` 1.6.0.

## 3.46.0 video-delivery

The manifests moved to 3.46.0 with `video-delivery`; the entry below is
everything since 3.45.0.

- `video-delivery` (media), skill 183 (#119): exports from each destination's
  current specification, shorts rebuilt at 9:16, metadata that claims only
  what the video shows, every file probed and played, the gate with an
  independent viewer, and a handover package. `video-core` 1.1.0 names the six
  working skills in pipeline order.

## 3.45.0 video-assembly

The manifests moved to 3.45.0 with `video-assembly`; the entry below is
everything since 3.44.0.

- `video-assembly` (media), skill 182 (#118): the edit as a text decision
  list, licensed music ducked under speech, a mix measured and normalised to
  the destination's target, captions built from the voice transcript, chapters,
  one render command.

## 3.44.0 voice-over

The manifests moved to 3.44.0 with `voice-over`; the entry below is everything
since 3.43.0.

- `voice-over` (media), skill 181 (#117): narration in the configured voice,
  local by default, the engine verified before audio is promised, no imitated
  voice, consent for a human reader, one clip per beat measured against the
  timing sheet.

## 3.43.0 motion-design

The manifests moved to 3.43.0 with `motion-design`; the entry below is
everything since 3.42.0.

- `motion-design` (media), skill 180 (#116): a motion system from the
  project's identity, Remotion compositions driven by the timing sheet,
  diagrams that build with the narration and draw the project as built, zooms
  from the zoom map, nothing that flashes.

## 3.42.0 screen-capture

The manifests moved to 3.42.0 with `screen-capture`; the entry below is
everything since 3.41.0.

- `screen-capture` (media), skill 179 (#115): the real product filmed in the
  agreed environment, seeded data and a fresh profile, scripted Playwright
  journeys at a fixed resolution, zooms as data, every take logged and
  reviewed frame by frame.

## 3.41.0 video-scripting

The manifests moved to 3.41.0 with `video-scripting`; the entry below is
everything since 3.40.0.

- `video-scripting` (media), skill 178 (#114): the takeaway first, a structure
  per format, narration timed at a stated speaking rate, every claim confirmed
  by the owner, and the storyboard, timing sheet and lexicon the other skills
  read.

## 3.40.0 media tree

The manifests moved to 3.40.0 with the media tree and `video-core`; the entry
below is everything since 3.39.0.

- The media tree and `video-core`, skill 177 (#113): a ninth tree for videos
  that present a project, often one other people built, with the `craft-media`
  plugin, the `--media` scope and a `media` configuration section
  (`video_language`, `voice_provider`, local by default, `voice_model`).
  `video-core` holds the owner's written permission, truthfulness, four
  formats, source-built video under Remotion, Playwright and ffmpeg, captions
  and measured audio, a twelve line gate, and handover without publishing.

## 3.39.0 llm-engineer

The manifests moved to 3.39.0 with the `llm-engineer` agent; the entry below is
everything since 3.38.0.

- `llm-engineer` (agents/development), agent 35 (#111): owns the code that
  calls a language model, features built on one and the gateway under them,
  citing `llm-integration`, `llm-gateway-engineering` and
  `host-plugin-development`. It never builds on provider access the operator
  does not hold. The engineering team counts eight agents; its tier rule is
  table, with `security-driving-signal` when a slice exposes a model endpoint,
  holds provider keys or gates an action on model output; `llm-integration`
  and `llm-gateway-engineering` are dispatched to it rather than to
  `backend-engineer`. `delivery-orchestrator` 1.6.0, `model-routing` 1.5.0,
  `engineering-orchestrator` 1.6.0.

## 3.38.0 host-plugin-development

The manifests moved to 3.38.0 with `host-plugin-development`; the entry below is
everything since 3.37.0.

- `host-plugin-development` (engineering/dev-skills), skill 176 (#110): a
  plugin for a host the team does not control. One seam module alone imports
  the host, a declared range is tested at both ends, late services are awaited,
  every registration is disposed, values handed over are resolved and finite,
  and failures are contained so the host carries on. In the BACKEND plan, for
  a plugin only. `engineering-orchestrator` 1.5.0.

## 3.37.0 self-updating-software

The manifests moved to 3.37.0 with `self-updating-software`; the entry below is
everything since 3.36.0.

- `self-updating-software` (engineering/devops-skills), skill 175 (#109): the
  updater of installed software, under one rule, that one whole version is
  installed and runs at every instant. A managed installation stands down; the
  manifest is signed against an embedded key and refuses replays; the
  transaction stages, hashes, backs up, journals, replaces atomically, reads
  back and health checks, or rolls back code and data, including after an
  interruption. Phase 14, for a product that updates itself.
  `delivery-orchestrator` 1.5.0.

## 3.36.0 llm-gateway-engineering

The manifests moved to 3.36.0 with `llm-gateway-engineering`; the entry below is
everything since 3.35.0.

- `llm-gateway-engineering` (engineering/dev-skills), skill 174 (#108): the
  layer between clients and model providers. One stream over several wires,
  a response read by its body, tool calls kept paired, one failure vocabulary
  that alone decides retry and routing, no retry after output, chains that
  switch only before content, effort controls measured to bind, a loopback
  endpoint with a redacted key, tests with the network closed. Built only on
  access the operator holds. In the BACKEND plan, conditional.
  `engineering-orchestrator` 1.4.0. The three skills and the agent of 3.36.0
  to 3.39.0 came from one review of an open-source model provider plugin,
  whose engineering was kept and whose access method, a copied client
  identity and pooled accounts, was refused.

- The agent layer exercised (#106): the eight agents that had never run
  (`checkup`, `source-of-truth`, `design-verification`, `web-auditor`,
  `compliance-verifier`, `pr-author`, `pr-reviewer`, `final-verifier`)
  dispatched for real against `dashboard-hotel-operations` on localhost,
  recorded in `docs/reports/2026-10-22-agent-layer-exercise.md` with a row per
  dispatch and the app's findings listed, not fixed. Eight definitions gain
  the constraint their run showed missing; none loosens a boundary.
- Roadmap ticks (#102): the consolidated site code and the motion layer, both
  already delivered, are marked done; the motion layer keeps its human pass
  (screen reader, Firefox and WebKit, the `design-director` sign-off) for the
  owner's end-of-work checks.
- `overview.md` and `overview.fr.md` deflated (#104): the installation,
  configuration and plugin sections link the canonical pages instead of
  repeating them, and the validation section lists all six scripts.
- French installation and configuration guides (#103):
  `installation.fr.md` and `configuration.fr.md`, linked from every French
  page, the French overview included. Stale counts corrected in passing:
  `--dev` 87 skills and 29 agents, `--security` 3 agents, `--documents` its
  agent, 173 skills in the configuration guides and the engineering README;
  `validate-counts.sh` now checks the scoped installation list in both
  languages.
- The design-to-code handoff (#100):
  `design-system/resources/design-to-code-handoff.md`, the path ADR 0006
  decided from a validated brief to a delivered site, in eight gated steps
  each with its owner, artefact and blocking condition. The canvas has three
  modes: filled by the agent, the owner's claude.ai/design link read back, or
  no canvas at all, with the tokens, charter and static mock-ups in the
  repository. The resource states that no tool hands a brief to the canvas and
  returns its generation unattended. `/design-sync` is started only by the
  owner; the build reads the prototype as reference, never pasting its markup;
  `design-verification` keeps a drift record; `production-verification`
  comes before anything is called delivered. `design-system` 1.2.0,
  `site-template-generation` 2.2.0 and `frontend-engineering` 1.2.0 name it,
  and the last two also name `editorial-line`.

## 3.35.0 community manager

The manifests moved to 3.35.0 with the `community-manager` agent, the fourth
count-changing step of ADR 0006; the entry below is everything since 3.34.0.

- `community-manager` (agents/communication), agent 34 (#98): owner of
  `editorial-line` and `social-content`, in a ninth team of
  `team-routing.md` that replaces the chief's interim hold on both skills. It
  drafts the line and the content plan and hands everything over: it never
  publishes, schedules or replies from a real account, never invents a figure,
  a testimonial, an audience number or a client fact, and never approves its
  own draft. Visual questions and any conflict with a signed identity go to
  `design-director`, decided with the owner; site copy goes to
  `site-template-engineer` through `delivery-orchestrator`; values that must
  be read at a live source go to `researcher`. Tools: read and write only. It
  ships in the documents bundle, so `--documents` now installs 11 skills and
  1 agent. `delivery-orchestrator` 1.4.0, `model-routing` 1.4.0,
  `editorial-line` 1.2.0, `social-content` 1.1.0. `validate-counts.sh` now
  checks the documents and research bundle agent counts, and agent counts that
  had drifted in the overviews, usage, installation and plugins prose were
  corrected. 173 skills, 34 agents.

## 3.34.0 social content

The manifests moved to 3.34.0 with `social-content`, the third skill ADR 0006
decided; the entry below is everything since 3.33.0.

- `social-content` (documents/communication), skill 173 (#96): the community
  manager's method. A calendar per channel at a cadence derived from the
  client's stated capacity; network formats and sizes read at the network's
  own page on a stated date, or left as fields to check at publication;
  captions held to the editorial line and visual posts under the signed
  identity; a moderation and reply policy with an escalation matrix and a list
  of what is never done; a measurement plan stating what each number can and
  cannot attribute, with no invented reach, engagement or audience figure; and
  a handover record per post. It drafts and never publishes, schedules or
  replies from a real account: the configuration's `delegation` section has no
  publishing field, so every post is handed to the owner. Its example
  continues the fictional Tidewell co-op and holds its posts as provisional
  while the voice conflict stays open. `editorial-line` 1.1.0 names it;
  `design-director` decides the visual questions a post raises. 173 skills,
  documents 9.

## 3.33.0 editorial line

The manifests moved to 3.33.0 with `editorial-line`, the second skill ADR 0006
decided, in a new `documents/communication/` category; the entry below is
everything since 3.32.0.

- `editorial-line` (documents/communication), skill 172 (#94): the audience,
  the promise in one sentence, three to five pillars each with what it never
  covers, tone and vocabulary per output language with words kept and
  refused, what is never said, the formats, and the review rule (nobody
  approves their own draft; the agent never publishes). Governed by
  `document-core`: no invented client fact, statistic, testimonial or
  audience figure. It extends a signed `brand-identity` and never contradicts
  one; a conflict goes to `design-director` and the owner. Its example
  continues the fictional Tidewell co-op and escalates a voice conflict rather
  than settling it. The new category is registered in `install.sh`,
  `tests/validate-structure.sh` and `tests/validate-orchestration.sh`, and
  `tests/validate-counts.sh` checks its rows. Routed by `delivery-orchestrator`
  until the `community-manager` agent exists; `brand-identity` 1.1.0 names it.
  172 skills, documents 8, nineteen skill groups.

## 3.32.0 phase 9 opened, brand identity

Roadmap phase 9 opened. The manifests moved to 3.32.0 with `brand-identity`,
the first skill ADR 0006 decided; the entries below are everything since
3.31.0.

- ADR 0006, accepted by the owner (#91): `brand-identity` beside
  `design-system`, `editorial-line` and `social-content` in a new
  `documents/communication/` category, one `community-manager` agent that
  drafts and never publishes, `design-director` keeping design authority, and
  the canvas-to-code handoff as a resource of `design-system`. One
  count-changing pull request at a time.
- `brand-identity` (engineering/dev-skills), skill 171 (#92): a visual
  identity from a validated brief, with a palette measured in both themes
  against WCAG 2.2, a sourced and licence-noted moodboard, the charter, and
  sign-off by `design-director` before any token reaches `design-system`. No
  vendor tool is required. Its example, a fictional repair co-op, computes
  every ratio with a script: one pair fails in round 1 and all 20 pass in
  round 2; the sign-off is refused on purpose, glyph coverage being asserted
  rather than checked. Wired into the DESIGN_SYSTEM and SITE_TEMPLATE plans;
  `design-system` and `design-authenticity` 1.1.0. 171 skills, engineering 87,
  dev-skills 60.
- Roadmap phase 9, from brief to brand, content and site (#87): the pipeline
  from an agreed brief to a brand identity, an editorial line, social content
  and a built site, planned on the tool facts verified on 2026-10-04 and gated
  on ADR 0006. `CONTINUITY.md` gained a procedure for resuming the work from a
  local clone.
- `libraries/ui` in a real browser (#88): 45 Playwright tests beside the 73
  jsdom unit tests, `npm run test:browser`, covering focus, dialogs, tooltips,
  reduced motion and the scroll primitives in Chromium, with the observed
  pass recorded in `BROWSER_PASS.md`. A screen reader, Firefox, WebKit and
  the `design-director` sign-off remain for a person.
- Site-template examples (#89): the code the two site examples share lives
  once, in `examples/_shared` (64 files), installed as the local package
  `site-template-shared`; each example keeps its own values in
  `lib/instance.ts`. The three examples moved from `middleware.ts` to Next 16
  `proxy.ts`, and the validate job's guard checks the single source.
- CI (#90, `.github/workflows/examples.yml`): the three examples are installed,
  typechecked and built on every pull request that touches them; the
  `libraries/ui` browser tests and the dashboard gate D1 to D26 run in
  Playwright's Chromium as their own jobs, non-blocking until proved stable,
  with traces and the gate report uploaded. Observed before the change: three
  builds clean, 45 of 45 browser tests and 26 of 26 gate lines passed.

## 3.31.0 remediation, measured

Phase 8 of `docs/ROADMAP.md` continued. The manifests moved to 3.31.0 with
`accessibility-remediation`, the second skill of the phase and the build ADR
0005 decided; the entries below are everything since 3.30.0: the reference
lessons carried into the chief's, backend and security skills, the verify loop
in `accessibility-testing`, and the remediation skill that hands every fix
back to it.

- `accessibility-remediation` (engineering/dev-skills), skill 170, ADR 0005
  accepted by the owner and built: triage of an audit's findings, decision
  rules per barrier family from WCAG 2.2 and the criteria map, native elements
  before ARIA with the custom select as the reason, an explicit escalation
  list where escalation is a valid outcome, and a record in which no finding
  is called fixed; only the verify loop of `accessibility-testing` closes one.
  A measured example: one booking form, nine findings, checks proven before
  any fix; from the scanner report, scanner-clean 100 percent and fixed 22
  percent; by the rules, fixed 78 percent with two escalations, then 100
  percent once answered. Given to `frontend-engineer`, never to a verifier;
  wired into the ACCESSIBILITY and FRONTEND plans and `agent-dispatch.md`.
  `accessibility-testing` 1.2.0 and `frontend-engineering` 1.1.0 name it.
  Manifests 3.31.0.
- `libraries/ui` released under MIT (ADR 0004); ADR 0003 accepted.
- The opencode lessons in the chief's skills: `delivery-orchestrator` 1.2.0
  (permits as data, sub-dispatch inheriting denies and never allows, one level
  of nesting, a rejection cancelling the other pending requests),
  `validation-gate` 1.1.0 (plan mode until the user's explicit yes),
  `engineering-orchestrator` 1.3.0 (loop rule 6), `project-continuity` 1.1.0
  (next move and a merge rule), `token-optimization` 1.1.0 (large output by
  path), `model-routing` 1.3.0 (`text-only-transform`), `codebase-mapping`
  1.1.0 (convention files per node).
- The confhub and yc_directory lessons, each skill at 1.1.0:
  `backend-engineering`, `api-design`, `llm-integration`,
  `fullstack-engineering`, `database-operations`, `deployment-engineering`,
  `environment-management` (the server boundary declared with every handler,
  visibility and ownership decided on the server, atomic counters, no schema
  push to a shared database, build gates kept on, model output parsed against
  the input schema).
- Security and accessibility, measured: `docs/architecture/SECURITY_REFERENCES.md`
  (OpenSec and curb read first-hand), `security-audit` 1.1.0 (probe, validate
  and assess; a findings ledger), `authorized-pentesting` 1.1.0 (the attack path
  traced before exploitation), `accessibility-testing` 1.1.0 (the verify loop
  and outcome classes); ADR 0005 proposed.
- The architecture notes brought in line: six override conditions and fourteen
  fixtures in `MODEL_ROUTING.md`, the dispatch bounds in `ORCHESTRATION.md`.
- The last reference follow-ups (82): `task-complexity` 1.2.0 (text-only steps
  sized on their own), `project-exploration` 1.1.0 (root and per-directory
  instruction files read), `delivery-orchestrator` 1.3.0 (no test command or
  pipeline keeps the release at no go), `architecture-design` 1.1.0 (the
  dependency direction written down and checked), `rate-limiting` 1.1.0 (atomic
  check-and-increment), `fullstack-engineering` 1.2.0 (a worked server boundary
  example).
- `libraries/ui` (83): `Reveal` and `Stagger` visible without JavaScript through
  a shared `useEntrance` hook, and a pause control on `GradientBackdrop`
  (WCAG 2.2.2), on by default. 72 tests, jsdom only.
- Check 14 of `validate-orchestration.sh` (84): `agent-tiers.md`,
  `team-routing.md` and `agent-dispatch.md` must each list every agent; it found
  five agents missing from `agent-dispatch.md`, now added.

## 3.30.0 the library of resources begins

Phase 8 of `docs/ROADMAP.md`, the turn from a library of knowledge into a
library of resources. The manifests moved to 3.30.0 with `font-loading`, the
first skill added in this phase; the entries below are everything since 3.29.0.

- The resource-library direction and the phase 8 roadmap:
  `docs/architecture/RESOURCE_LIBRARY.md` and the phase 8 plan.
- The `libraries/` home for shippable code, its contract, and an empty-safe CI
  guard; the first architecture decision record,
  `docs/decisions/0001-resource-library-structure.md`.
- This changelog, rebuilt and separated from `CONTINUITY.md`.
- The UI reference analysis (`docs/architecture/UI_REFERENCES.md`) and the
  headless-base decision (`docs/decisions/0002-ui-primitive-base.md`, Radix).
- The `libraries/ui` foundation: design tokens as CSS variables, and the first
  accessible primitive (`Dialog`) wrapping Radix behind the suite's own API,
  with its own toolchain, tests and a tightened CI gate.
- The start of the motion layer: `useReducedMotion` and a `Reveal` component,
  CSS-driven and reduced-motion safe, the original of the Reveal the two site
  examples each copy.
- A drift guard on the site-template examples: `examples/shared-files.txt` names
  the twenty-nine files the two examples share, and a CI step fails if any
  drifts between them. The full single-source refactor is deferred because the
  shared files import the per-app content model.
- The motion layer continued in `libraries/ui`: `Tooltip`, `Marquee` and
  `Counter`, accessible and reduced-motion safe.
- A third kind for `site-template-generation`: `dashboard`, an operations
  application for an organisation's staff, with its contract, a twenty-six point
  gate and a hotel operations specification, drawn from the principles of the
  owner's back office.
- The chief sharpened: `delivery-orchestrator` 1.1.0 leads all thirty-three
  agents as teams under named leads, dispatches in parallel without merge
  conflicts, accepts handoffs on evidence, escalates by a fixed ladder, and
  never trades a gate for a date.
- The documentation brought in line: the agent count in the delivery system,
  the orchestrator agent's delegation pointing at the team map, and the
  dashboard kind in the site-template agent and the skills index.
- The motion layer completed in `libraries/ui`: `Stagger`, `Magnetic`, `Tilt`,
  `StackedCards`, `GradientBackdrop` and the shared `useInViewOnce` hook;
  `Reveal` now uses that hook, with no behaviour change. 60 tests, jsdom only.
- `font-loading` (engineering/dev-skills), skill 169: self-hosted web fonts with
  woff2 subsets by `unicode-range`, `font-display` per role, one critical
  preload, a metric-matched fallback, variable fonts on byte counts, immutable
  caching, font licence and privacy, and before and after CLS, LCP and bytes.
  Wired into the FRONTEND and UI_UX plans. Manifests 3.30.0.
- The orchestration skills under the chief aligned with its team map:
  `engineering-orchestrator` 1.2.0 (agent dispatch per category and plan step,
  a conflict check before any pull request), `task-complexity` 1.1.0 (size once,
  feed team composition and waves, re-size on scope change), `model-routing`
  1.2.0 (a tier rule for every agent, a verifier floor, one explicit model per
  parallel worker).
- `dashboard-hotel-operations` built as a runnable Next.js application, with
  `npm run gate` checking D1 to D26 by id; 26 of 26 passed on the recorded run,
  in Chromium only, with no screen reader.
- ADR 0003 (proposed): no PHP or templating domain and no PHP code; the four PHP
  references read first-hand, licences confirmed, patterns recorded.
- Reference notes: `docs/architecture/AGENT_REFERENCES.md` (opencode, read from
  source) and `docs/architecture/APP_REFERENCES.md` (confhub, yc_directory,
  neither licensed for reuse).

## 3.29.0 the codebase map

The `codebase-mapping` skill and the `codebase-cartographer` agent: a durable,
commit-stamped structural map of a codebase that agents consult instead of
re-reading the repository, never trusted while stale.

## 3.28.0 the multi-role expansion

Five agents, 27 to 32: `penetration-tester`, `ci-cd-engineer`,
`design-director`, `delivery-manager`, `data-collection-engineer`, each
composing skills that already existed.

## 3.27.0 the research agent and an authorized reproduction exception

The `researcher` agent, the output-quality escalation trigger in model
routing, and the narrowly gated reproduction exception in `design-research`.

## 3.26.0 the conventions the skill never wrote down

The site-template conventions made explicit.

## 3.25.0 the autonomy of a client who knows nothing

The back office driven by a non-technical owner.

## 3.24.0 the security and operations audit

## 3.23.0 the gate run against the two templates

The site-template gate exercised on both reference builds.

## 3.22.0 the animation that never ran

## 3.21.0 the back office behind the site template

The `admin-console` work behind `site-template-generation`.

## 3.20.0 the site-template-generation skill

The skill and its `site-template-engineer` agent, with two reference builds.

## 3.19.0 the documentation audit and what it uncovered

The audit that falsified several shipped claims and the counts behind them.

## 3.18.0 the advisor agent-level detections

Roadmap phase 5 last item: the Control Center advisor's agent-dispatch
detections.

## 3.17.0 the documents demonstration

Roadmap phase 6: the three-reader documents demonstration set. Also the release
that brought `main` up to date with `dev`.

## 3.16.0 the portfolio redesign

Roadmap phase 6: the portfolio redesign, exercising the frontend agents on a
real motion task.

## 3.15.0 the count-consistency check

Roadmap phase 0: `tests/validate-counts.sh`, which caught live count drift on
landing.

## 3.14.0 the Control Center agent panel

Roadmap phase 5 second item: the Agents tab over the dispatch telemetry.

## 3.13.0 per-domain agent packs

Roadmap phase 5 first item: each domain's plugin carries its own agents.

## 3.12.0 the verification layer

Roadmap phase 4: the `source-of-truth`, `checkup` and `final-verifier` agents.

## 3.11.0 the template-selection skill

## 3.10.0 the design-research role

Roadmap phase 3: the `design-research` agent.

## 3.9.0 roadmap phase 2

The `llm-integration` and `email-deliverability` skills.

## 3.8.0 roadmap phase 1

The `rate-limiting`, `tls-certificates` and `admin-console` skills.

## 3.7.0 the roadmap and the animation skill

## 3.6.0 the pull request roles

The `pr-author` and `pr-reviewer` agents.

## 3.5.0 workflow automation

The `workflow-automation` skill, last of the original cluster B.

## 3.4.0 the website auditor

The `web-auditor` agent (cluster D).

## 3.3.0 design authenticity

The `design-authenticity` skill and `design-verification` agent (cluster C).

## 3.0.0 the rename and the front page

`claude-writer-suite` becomes Craft Suite, when the writing tree stopped being
the whole of it. Versions 3.1.0 and 3.2.0 shipped between here and 3.3.0 and
were not recorded as distinct entries.

## Before 3.0.0

The origin, before versioning, as `claude-writer-suite`:

- Session 1: the engineering system, twenty `dev-skills` and the orchestration
  validation.
- Session 2: delivery and operations, the `delivery-skills` and
  `devops-skills` and the first agents with the handoff protocol.
- Session 3: the reorganisation into trees.
- Sessions 4 to 6: the shared, documents, security, research, career and
  opportunity trees, the plugins and the Control Center.

Detail for all of the above is in `CONTINUITY.md`.
