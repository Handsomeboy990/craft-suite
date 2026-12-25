# Canonical execution plans

One plan per task category. Machine checkable format: a `category:` line
followed by a single `plan:` line whose steps are separated by `->`. Every
step is the exact directory name of a skill in `dev-skills/`.

These are starting points, not scripts. The orchestrator adapts them under the
rules of `SKILL.md` sections 3, 4 and 5, and states every adaptation.

`engineering-core` is implicit in every plan and never listed.
`engineering-orchestrator` is the caller and never lists itself.
`task-complexity`, `model-routing` and `token-optimization` are implicit in
every plan as well: the orchestrator consults them before composing and
dispatching the plan, and they are never listed as a plan step, the same way
`engineering-core` is never listed.

`adversarial-review` is invoked on demand rather than as a routine step: the
orchestrator may put any result or verdict, including its own, through it
before the result is accepted, and the `devils-advocate` and
`decision-challenger` agents carry it out under the skill's stop rule.

`session-learning` runs outside every plan, between pieces of work: it reads
the sessions those plans produced and proposes edits to the skills and agents
that ran them, so it is never a step of the task it learns from. The routing
table names when it is suggested.

## EXPLORATION

category: EXPLORATION
plan: project-exploration -> codebase-mapping -> technical-documentation -> project-continuity

Answer a question about the codebase. No code changes, so no test or review
gate. Documentation only when the answer is worth keeping.

## ARCHITECTURE

category: ARCHITECTURE
plan: project-exploration -> architecture-design -> api-design -> database-design -> dependency-selection -> decision-records -> technical-documentation -> project-continuity

Design work with no implementation yet. `dependency-selection` runs only when
the design implies a new library.

## FRONTEND

category: FRONTEND
plan: project-exploration -> template-selection -> ui-ux-engineering -> frontend-engineering -> font-loading -> animation -> input-validation -> testing-quality -> test-integrity -> playwright-automation -> accessibility-testing -> accessibility-remediation -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`template-selection` runs only when the build starts from a template rather
than a blank page, and hands the chosen one to `ui-ux-engineering` for
customisation. `input-validation` covers client side form constraints and any
server action the page introduces. `playwright-automation` is dropped when the
repository has no browser tooling and the change does not justify adding it.
`accessibility-remediation` runs only when `accessibility-testing` returns
findings; each fix goes back to the verify loop of `accessibility-testing`,
run by another agent, which alone closes a finding.

## BACKEND

category: BACKEND
plan: project-exploration -> architecture-design -> backend-engineering -> host-plugin-development -> sandboxed-execution -> knowledge-base-design -> llm-integration -> support-bot-engineering -> llm-gateway-engineering -> input-validation -> security-audit -> testing-quality -> test-integrity -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`architecture-design` is dropped for a change confined to one existing module.
`security-audit` is never dropped when the endpoint returns user scoped data.
`llm-integration` runs only when the change involves a language model, and
`llm-gateway-engineering` only when it is a provider adapter, a model gateway
or a fallback chain rather than a feature built on one.
`host-plugin-development` runs only when the change is a plugin or extension
loaded by a host the team does not control.
`sandboxed-execution` runs when the feature executes code supplied at run
time: by a model, an agent, a user or an untrusted build or data step.
`knowledge-base-design` runs when a help centre, a searchable wiki or the
corpus a model retrieves from is created or restructured, and
`support-bot-engineering` when the feature is an assistant that answers a
product's customers or users.

## FULLSTACK

category: FULLSTACK
plan: project-exploration -> architecture-design -> api-design -> fullstack-engineering -> backend-engineering -> admin-console -> ui-ux-engineering -> frontend-engineering -> input-validation -> security-audit -> testing-quality -> test-integrity -> playwright-automation -> accessibility-testing -> regression-testing -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow -> release-readiness

The widest plan. `release-readiness` runs only when the request is to ship.

## DATABASE

category: DATABASE
plan: project-exploration -> database-design -> schema-evolution -> backend-engineering -> database-operations -> testing-quality -> test-integrity -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Migrations are treated as production changes: reversibility, ordering and
index impact are decided before writing the migration file.

## API

category: API
plan: project-exploration -> api-design -> backend-engineering -> input-validation -> security-audit -> testing-quality -> test-integrity -> api-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Contract changes require the documentation step, never optional here.

## AUTHENTICATION

category: AUTHENTICATION
plan: project-exploration -> architecture-design -> security-audit -> backend-engineering -> input-validation -> testing-quality -> test-integrity -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`security-audit` runs before implementation as well as after, because the
threat model constrains the design.

## SECURITY

category: SECURITY
plan: project-exploration -> security-audit -> security-testing -> debugging -> backend-engineering -> input-validation -> testing-quality -> test-integrity -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`debugging` establishes exploitability before anything is changed. The fix
skill is chosen by surface: `backend-engineering`, `frontend-engineering` or
`fullstack-engineering`.

## VALIDATION

category: VALIDATION
plan: project-exploration -> input-validation -> backend-engineering -> testing-quality -> test-integrity -> security-audit -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

## DEBUGGING

category: DEBUGGING
plan: project-exploration -> debugging -> backend-engineering -> testing-quality -> test-integrity -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Exploration is dropped only when every file involved was already read in this
session. The fix skill follows the surface of the defect.

## PERFORMANCE

category: PERFORMANCE
plan: project-exploration -> performance-engineering -> debugging -> caching-strategy -> backend-engineering -> testing-quality -> test-integrity -> regression-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

No optimisation without a measurement. `performance-engineering` runs first to
produce the baseline, and again at the end to prove the delta.

## UI_UX

category: UI_UX
plan: project-exploration -> template-selection -> ui-ux-engineering -> design-system -> font-loading -> frontend-engineering -> design-authenticity -> animation -> testing-quality -> test-integrity -> playwright-automation -> accessibility-testing -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`library-discovery` runs before `template-selection` or `dependency-selection`
when candidates must first be found and checked at their sources.
`template-selection` runs only when the design starts from a template rather
than a blank page; it shortlists clean, licence-clear candidates for the user
to choose and hands the chosen one on for customisation. Accessibility and
responsive verification live inside `ui-ux-engineering` and
`playwright-automation`; they are not separate steps.

## TESTING

category: TESTING
plan: project-exploration -> quality-engineering -> testing-quality -> test-integrity -> api-testing -> playwright-automation -> regression-testing -> test-reporting -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

## BROWSER_AUTOMATION

category: BROWSER_AUTOMATION
plan: project-exploration -> playwright-automation -> testing-quality -> test-integrity -> accessibility-testing -> test-reporting -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

## DOCUMENTATION

category: DOCUMENTATION
plan: project-exploration -> technical-documentation -> living-docs -> code-review-protocol -> project-continuity -> git-workflow

Documentation is reviewed against the implementation it describes, which is
why the review step stays.

## GIT

category: GIT
plan: project-exploration -> project-continuity -> git-workflow

The continuity note is a tracked file, so it is written before the commit that
carries it, not after.

## RELEASE

category: RELEASE
plan: project-exploration -> testing-quality -> test-integrity -> regression-testing -> security-audit -> performance-engineering -> test-reporting -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow -> release-readiness

## REFACTORING

category: REFACTORING
plan: project-exploration -> technical-debt -> testing-quality -> test-integrity -> refactoring -> regression-testing -> code-review-protocol -> performance-engineering -> technical-documentation -> living-docs -> project-continuity -> git-workflow

Tests come before the refactor, as the behaviour contract that must not move.
A refactor with no covering test is a rewrite in disguise.

## DEPENDENCY

category: DEPENDENCY
plan: project-exploration -> library-discovery -> dependency-selection -> security-audit -> testing-quality -> test-integrity -> regression-testing -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

## QUALITY_CAMPAIGN

category: QUALITY_CAMPAIGN
plan: project-exploration -> quality-engineering -> testing-quality -> test-integrity -> api-testing -> playwright-automation -> exploratory-testing -> bug-hunting -> accessibility-testing -> reliability-testing -> security-testing -> regression-testing -> test-reporting -> code-review-protocol -> project-continuity -> git-workflow

A whole product validated rather than one change verified.
`quality-engineering` selects which disciplines apply and drops the rest with
a stated reason. `security-testing` runs only inside a written authorization.

## ACCESSIBILITY

category: ACCESSIBILITY
plan: project-exploration -> accessibility-testing -> accessibility-remediation -> ui-ux-engineering -> design-system -> frontend-engineering -> testing-quality -> test-integrity -> playwright-automation -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

The audit runs first, because the findings decide what is built.
`accessibility-remediation` triages them, escalates the intent questions and
chooses each fix by barrier family; `frontend-engineering` makes the change.
`design-system` enters only when the fix belongs to a shared component. The
plan lists `accessibility-testing` once, but it runs twice: the audit first,
then its verify loop on every fix, run by an agent other than the fixer. Only
that loop's outcome class "fixed" closes a finding.

## REGRESSION

category: REGRESSION
plan: project-exploration -> regression-testing -> testing-quality -> test-integrity -> api-testing -> playwright-automation -> test-reporting -> project-continuity -> git-workflow

Selection is derived from the diff. The layers below the browser run first,
since a failure there makes the browser results uninterpretable.

## MIGRATION

category: MIGRATION
plan: project-exploration -> legacy-code -> migration-engineering -> database-design -> schema-evolution -> backend-engineering -> testing-quality -> test-integrity -> database-operations -> regression-testing -> decision-records -> code-review-protocol -> technical-documentation -> living-docs -> project-continuity -> git-workflow

`legacy-code` is dropped when the source system is well covered.
`database-design` and `database-operations` are dropped for a migration that
does not move data.

## LEGACY

category: LEGACY
plan: project-exploration -> codebase-mapping -> legacy-code -> debugging -> testing-quality -> test-integrity -> refactoring -> technical-debt -> regression-testing -> code-review-protocol -> technical-documentation -> living-docs -> project-continuity -> git-workflow

Characterization tests come before any structural change, which is why
`testing-quality` precedes `refactoring` here.

## INCIDENT

category: INCIDENT
plan: incident-response -> observability -> debugging -> testing-quality -> test-integrity -> regression-testing -> production-verification -> technical-documentation -> project-continuity -> git-workflow

The only plan that does not begin with exploration: service is restored
first. `debugging` starts once the bleeding has stopped, and
`production-verification` proves the recovery rather than a dashboard.

## INFRASTRUCTURE

category: INFRASTRUCTURE
plan: project-exploration -> devops-core -> infrastructure-as-code -> environment-management -> secrets-management -> ci-cd-pipelines -> deployment-engineering -> production-verification -> technical-documentation -> project-continuity -> git-workflow

`infrastructure-as-code` decides first whether a provisioning tool is
warranted at all.

## PAYMENTS

category: PAYMENTS
plan: project-exploration -> architecture-design -> payment-engineering -> api-design -> database-design -> schema-evolution -> backend-engineering -> input-validation -> security-audit -> testing-quality -> test-integrity -> reliability-testing -> security-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

No step is dropped here except by written decision. `reliability-testing` is
mandatory: the timeout after capture is the defining failure of this surface.

## JOBS

category: JOBS
plan: project-exploration -> architecture-design -> background-jobs -> backend-engineering -> input-validation -> testing-quality -> test-integrity -> reliability-testing -> observability -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Covers queues, workers, schedulers and webhook consumers. `reliability-testing`
verifies duplicate delivery and failure mid job.

## REALTIME

category: REALTIME
plan: project-exploration -> architecture-design -> realtime-systems -> api-design -> backend-engineering -> frontend-engineering -> testing-quality -> test-integrity -> reliability-testing -> security-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`security-testing` is kept because channel authorization is the defect this
surface produces most often.

## FILES

category: FILES
plan: project-exploration -> file-handling -> input-validation -> backend-engineering -> security-audit -> testing-quality -> test-integrity -> security-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Uploads, downloads, media and generated documents. The adversarial matrix of
`file-handling` is run before release, never after.

## I18N

category: I18N
plan: project-exploration -> internationalization -> ui-ux-engineering -> frontend-engineering -> backend-engineering -> testing-quality -> test-integrity -> playwright-automation -> accessibility-testing -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`backend-engineering` stays because mails, documents and error messages are
the surfaces usually left untranslated.

## SEO

category: SEO
plan: project-exploration -> seo-engineering -> frontend-engineering -> performance-engineering -> testing-quality -> test-integrity -> playwright-automation -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Public surfaces only. Verification happens on rendered output, which is why
`playwright-automation` stays in the plan.

## DESIGN_SYSTEM

category: DESIGN_SYSTEM
plan: project-exploration -> brand-identity -> ui-ux-engineering -> design-system -> frontend-engineering -> design-authenticity -> animation -> accessibility-testing -> testing-quality -> test-integrity -> playwright-automation -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

Tokens are applied to the existing product before any component is rewritten.
`brand-identity` runs only when the product has no signed identity, or the
request is for one; it is dropped when a signed charter and token file exist.
Its tokens reach `design-system` only after `design-director` has signed off,
and never on the signature of the agent that drafted them.

## PRIVACY

category: PRIVACY
plan: project-exploration -> data-privacy -> digital-law-compliance -> database-design -> schema-evolution -> security-audit -> backend-engineering -> database-operations -> testing-quality -> test-integrity -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

The inventory precedes everything, because erasure and export cannot be built
against an unknown set of copies. `digital-law-compliance` follows it when the
product is deployed in or aimed at a country: the inventory feeds the
processing register, the privacy notice and the filings that country's law
requires before processing starts.

## CACHING

category: CACHING
plan: project-exploration -> performance-engineering -> caching-strategy -> backend-engineering -> testing-quality -> test-integrity -> reliability-testing -> observability -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`performance-engineering` runs first and often ends the plan: most caching
requests are answered by an index or a smaller payload.

## ANALYTICS

category: ANALYTICS
plan: project-exploration -> analytics-instrumentation -> data-privacy -> backend-engineering -> frontend-engineering -> testing-quality -> test-integrity -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`data-privacy` is never dropped here: an analytics event is personal data
until proven otherwise. Business figures are emitted server side, which is why
`backend-engineering` precedes the client work.

## FEATURE_FLAGS

category: FEATURE_FLAGS
plan: project-exploration -> feature-flags -> backend-engineering -> frontend-engineering -> testing-quality -> test-integrity -> regression-testing -> release-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

`release-engineering` owns the rollout steps and their thresholds.
`regression-testing` runs on flag removal as well as on flag introduction,
since deleting a branch changes behaviour for whoever was on it.

## SITE_TEMPLATE

category: SITE_TEMPLATE
plan: project-exploration -> library-discovery -> template-selection -> brand-identity -> site-template-generation -> design-system -> ui-ux-engineering -> frontend-engineering -> backend-engineering -> admin-console -> authentication-security -> rate-limiting -> input-validation -> file-handling -> data-privacy -> design-authenticity -> animation -> seo-engineering -> security-audit -> accessibility-testing -> testing-quality -> test-integrity -> playwright-automation -> performance-engineering -> code-review-protocol -> technical-documentation -> project-continuity -> git-workflow

A site delivered to a client, driven by a content file the client edits from a
back office. `site-template-generation` fixes the content contract, both token
palettes and the legal surface before any component exists, and holds the
sixteen point gate at the end. The back office is why this plan carries the
server side skills: it authenticates, it writes, it accepts uploads and it holds
the client's messages, which makes it the highest value target on the
deployment. `template-selection` runs only when the work starts from an existing
template. `brand-identity` runs only when the client has no identity to give,
and its signed palette replaces the trade palette as the source of both token
sets. `animation` is reduced to almost nothing on a trade whose motion
intensity is low, and is not dropped, because the intensity is still a decision.
