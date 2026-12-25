---
name: library-discovery
description: Searches deeply and legitimately for the templates, starter kits, component libraries and packages a project could build on, before anything is written from scratch or added on reputation. Turns the need into search questions, searches official registries, galleries and code hosts rather than listicles, reads each candidate's facts at its source (licence, last release, maintainers, advisories, deprecation, archive state, what it actually contains), sorts candidates with a script into shortlist, caution, reject or unverified, inspects the shortlisted ones by installing or opening them in isolation, and hands a ranked few with evidence to template-selection or dependency-selection, or, when nothing fits, a build brief for the team to make its own. Use when a project needs a template, a UI kit, a library or a starter, or asks to find the best existing options before building.
license: MIT
metadata:
  category: dev-skills
  version: 1.0.0
  depends_on: [engineering-core]
  outputs: [search-plan, candidate-facts, health-verdicts, inspection-notes, ranked-shortlist, build-brief]
---

# Library Discovery

The best line of code is often one someone else maintains, and the worst
dependency is the one picked because it ranked first in a search. This skill
does the search properly: many sources, facts read at the source, every
candidate checked the same way, and the decision left to the skills that own
it.

It finds and checks. `template-selection` chooses and customises a template,
`dependency-selection` decides whether a library enters the project, and
`dependency-security` watches it afterwards.

## 1. From need to search questions

```
need          what the project needs, in its own words, and what it must not
              bring: a framework, a licence, a size, a runtime
must          the requirements that eliminate: stack and version, licence
              family, accessibility, internationalisation, offline, licence
              for commercial and client use
nice          what ranks among the survivors
questions     three to six concrete searches, in the vocabulary each source
              uses: registry keywords, gallery categories, code host topics
```

## 2. Where to search, legitimately

`resources/sources.md` lists the sources by kind. In order of trust:

- Official registries and their metadata APIs: npm, PyPI, crates.io,
  Packagist, RubyGems, Maven Central, Go modules, through their own endpoints
  or deps.dev.
- Official galleries and template directories of a framework or a platform,
  and design system documentation.
- Code hosts: repository search by topic and language, release history,
  issues, the licence file.
- Curated lists maintained in the open, used to find names, never as
  evidence of quality.
- Articles and rankings only to find names, never as a source of facts.

Never: a pirated or "nulled" premium template, a scraped copy, a site that
rehosts someone else's work, a package from an unofficial mirror. Search
results that cannot be traced to the author's own publication are dropped.

## 3. Facts read at the source

For each candidate, from its registry or repository, with the date read:

```
identity      name, author, the canonical source URL, the version considered
licence       the SPDX identifier from the licence file, not the README badge;
              for a template, the licence of the template and of every asset
              it ships (fonts, images, icons)
activity      date of the last release, releases in the last year, open and
              closed issue trend, maintainers
risk          archived, deprecated, open advisories against the version
              considered (OSV or the registry's advisory feed), install
              scripts, size and transitive dependencies
fit           the stack and versions it supports, what it actually contains
              versus what its page claims
```

A fact that could not be read is left empty, which makes the candidate
unverified; it is never filled from memory or from a star count.

## 4. Sorting by evidence

The facts go into a file and `resources/scripts/candidate_health.py` sorts
them: reject for archived, deprecated, a licence outside the project's allowed
list, or an open advisory against the version; unverified for any missing
fact; caution for a stale release history, a single maintainer or no release
in a year; shortlist otherwise. Popularity is not an input: a much-starred
package with an open advisory is rejected like any other.

## 5. Inspecting the shortlist

The top candidates, usually three, are opened for real, in isolation: a
scratch directory or a container, never the project's working tree.

- Install or clone; read what an install runs; build the example.
- For a template: render it, check accessibility and responsiveness on the
  real build, list the assets and their licences, look for placeholder
  content that would ship by accident.
- For a library: try the one call the project needs, read its types and its
  error behaviour, measure its weight in a minimal build.
- Record what was observed, with commands and outputs. Nothing from the
  candidate's code is copied into the project at this step.

## 6. The handover

The result is a ranked few, never a long list: for each, the facts, the
verdict, the inspection notes, what fits and what would need changing, and
the licence obligations. It goes to `template-selection` for a template,
where the user chooses, and to `dependency-selection` for a library, which
decides with its twelve point evaluation.

When nothing fits, the result says so and becomes a build brief: what the
team should build itself, what was learned from the candidates (as
principles, not code), and the parts that may be reused under their licences.
A template or library the team then builds follows `site-template-generation`
or the usual engineering plan.

## 7. Prohibitions

- No candidate from an illegitimate source; no premium work obtained outside
  its licence.
- No fact stated without its source and date; no fact filled from memory, a
  badge or a star count.
- No candidate shortlisted with an unverified fact or an open advisory.
- No candidate installed or run in the project's working tree during
  discovery; no code copied from a candidate at this step.
- No long list delivered as the result.
- No adoption decided here: the decision belongs to `template-selection` or
  `dependency-selection`.

## 8. Protocol

1. Write the need, the musts and the search questions per section 1.
2. Search the sources of section 2; keep every candidate with its source.
3. Read each candidate's facts per section 3 into the candidates file.
4. Sort with `candidate_health.py`.
5. Inspect the top of the shortlist in isolation per section 5.
6. Hand over the ranked few, or a build brief, per section 6.

## 9. Interfaces

- Upstream: `engineering-core`, `requirements-analysis`, `technology-selection`
  for the stack the candidates must fit.
- Downstream: `template-selection` for templates, `dependency-selection` for
  libraries, `site-template-generation` when the team builds its own template,
  `dependency-security` once something is adopted.
- Lateral: `research-core` and `source-verification` for reading sources,
  `design-authenticity` when a template's look is judged, `accessibility-testing`
  for the rendered template, `sandboxed-execution` for running unknown code.
- Run by: the library-scout agent, named without backticks because it is not a
  skill.

## 10. Auto-critique

Score from 0 to 5: the need written with its musts before searching, only
legitimate sources, every fact read at its source with a date, every candidate
sorted by the script, the shortlist inspected in isolation, a ranked few or a
build brief handed to the skill that decides, nothing adopted or copied here.

Threshold: no axis below 3, average at least 4. A shortlisted candidate whose
licence was taken from a badge rather than its licence file scores 0 on the
third axis.
