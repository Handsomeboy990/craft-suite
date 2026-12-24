# Project profiles

A category says what one request is; a tier says how deep that request goes.
A profile says what kind of project the request lands in, and it holds for
the project's whole life: which steps of a plan have purchase on it at all.
A landing has no schema to evolve and no API to test; an API has no screen to
check for accessibility. Without a profile, every plan relearns that, or
worse, carries steps that produce nothing but tokens.

## 1. The four profiles

| Profile | What it is |
|---|---|
| `landing` | one or a few pages of content: no account, no stored data, no logic beyond presentation |
| `frontend-app` | an application in the browser that consumes an API it does not own; no database of its own |
| `fullstack` | a front end and the back end and data it owns, in one repository or one delivery |
| `api` | a service with no screen: endpoints, jobs, data |

## 2. What each keeps and drops

`keep` runs as the canonical plan says; `scoped` runs on the part named;
`drop` is dropped for the profile, with the profile as the stated reason.

| Step | landing | frontend-app | fullstack | api |
|---|---|---|---|---|
| `testing-quality` | scoped: the executed checks of section 3 stand for unit tests | keep: journeys and logic | keep | keep |
| `test-integrity` | drop | scoped: logic modules and critical journeys | keep | keep |
| `living-docs` | drop: the README is the documentation | scoped: package map and known issues | keep | keep |
| `schema-evolution`, `database-design` | drop | drop | keep | keep |
| `api-design`, `api-testing` | drop | drop: consumes a contract, checks it with `api-testing` only when it owns a mock | keep | keep |
| `security-audit` | scoped: `security-headers` and third-party scripts | scoped: when it authenticates or holds user data | keep | keep |
| pentest before release, `pentest-gate` | drop | when it authenticates or holds user data | after a large feature, and before release | after a large feature, and before release |
| `ui-ux-engineering`, `design-authenticity`, `accessibility-testing` | keep | keep | keep | drop |
| `playwright-automation` | keep: visual check at three widths | keep | keep | drop |
| `seo-engineering` | keep | when it has public pages | when it has public pages | drop |
| `performance-engineering` | keep: a measured page weight and load budget | on a symptom | on a symptom | on a symptom |

Every row not listed runs as the canonical plan of the category says.

## 3. What a profile never drops

The mandatory gates of `SKILL.md` section 4 hold in every profile. A profile
only says where a gate's trigger cannot occur:

- **Test before done.** A landing's behaviour is its markup and content, so
  the gate is met by checks that are executed and observed: the build, the
  linter, the type check, an accessibility scan, a link check and a visual
  check at three widths. Any logic in a script is unit-tested like anywhere
  else.
- **Review before delivery** and **Continuity before handoff** hold whatever
  the profile.
- **Security review before merge** and **Validation before persistence** are
  set off by the surface, not the profile: section 4.

## 4. A surface outranks the profile

A profile describes the project; a surface describes the change. When the
change brings a surface the profile does not have, the steps that surface
needs come back for that change, and the profile is reviewed:

| The change adds | Comes back | Profile review |
|---|---|---|
| a form that stores or sends what visitors type | `input-validation`, `rate-limiting`, `security-audit`, `data-privacy` | a landing with a stored inbox is a `fullstack` project |
| sign-in, accounts or roles | `authentication-security`, `authorization-design`, `security-audit` | a landing becomes `frontend-app` or `fullstack` |
| a payment | `payment-engineering`, `security-audit` | at least `fullstack` |
| a database or a table | `database-design`, `schema-evolution` | `frontend-app` becomes `fullstack` |
| a screen on an API | the interface rows of section 2 | `api` becomes `fullstack` |

The profile is never used to argue a surface's steps away.

## 5. Choosing and recording the profile

1. On first contact with a repository, run the suggester:

   ```bash
   python3 <skill>/resources/scripts/profile_guess.py <repository>
   ```

   It reads manifests and a few folder names, never source files, and prints
   a suggestion with its evidence. It never suggests `landing`: nothing in a
   manifest tells a landing from an application's first page, so it lists
   the hints that point at one instead. With no evidence it suggests nothing.
2. The owner confirms the profile, or chooses it, before the first feature.
   A guess is never acted on silently.
3. Record it with its evidence where the project's working agreement lives:
   the brief of `project-brief`, or the continuity note of
   `project-continuity`.
4. Change it only through section 4 or the owner's decision, and record the
   change with its reason.

## 6. What reads the profile

| Reader | Uses it to |
|---|---|
| `engineering-orchestrator` section 3 | drop the steps the profile drops, stating the profile as the reason |
| `task-complexity` | nothing: the tier is sized from the request's signals; the profile only removes steps that have no purchase, it never lowers a tier |
| `delivery-orchestrator` | the same drops across the fourteen phases; a project brief fixes the profile in phase 1 |
| `test-integrity`, `living-docs`, `schema-evolution` | the scope they are applied to, per section 2 |
