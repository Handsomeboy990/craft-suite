# Sources for discovery

Where to look, by kind, and how each is read. Endpoints were checked on
2026-12-25; re-check them when one fails rather than switching to an
unofficial mirror.

## Registries and metadata

| Ecosystem | Read from | Gives |
|---|---|---|
| npm | registry.npmjs.org/<package>/<version> for one version; the full document is large | version, licence field, maintainers, dependencies, install scripts |
| PyPI | pypi.org/pypi/<package>/json | version, licence expression, release history |
| several | api.deps.dev/v3/systems/<system>/packages/<package> | every version with its publication date and deprecation |
| several | api.osv.dev/v1/query with the package, ecosystem and version | open advisories against that version |
| code host | the repository API or page: licence file, last push, archived flag, releases, issues | licence SPDX identifier, activity, archive state |

The licence that counts is the licence file at the version considered. A
README badge or a registry field that disagrees with the file is recorded as
a discrepancy and resolved before shortlisting.

## Templates and kits

- The framework's own template or starter directory, and the platform's
  official marketplace, with the author's licence shown on the listing.
- Design system documentation and its official starter.
- Code host search by topic (for example `template`, `starter`,
  `boilerplate`, plus the framework), filtered by language and recent push.
- A premium template only from its author's store, under its licence, with the
  owner's purchase; never from a rehosting site.

## Names only

Curated lists, articles, rankings and forum answers locate candidates. Their
claims about quality, popularity or licence are never recorded as facts.

## The candidates file

One JSON file per discovery, read by `scripts/candidate_health.py`: the
observation date, the project's allowed licences and staleness threshold, and
one entry per candidate with the facts of `SKILL.md` section 3. Facts that
could not be read are left out, not guessed.
