---
name: international-search
description: Makes a site serve the right language and country version to each searcher: a URL structure chosen once (country domains, subdirectories or subdomains) with its reasons, language and region alternates declared reciprocally with a default, one canonical per version, no automatic redirect that hides versions from crawlers or visitors, content actually translated and reviewed by a fluent reader with local prices, formats and contact, and each version measured on its own. Never machine-spun pages left unreviewed, a version reachable only by IP detection, or alternates that point one way. Use when a site serves more than one language or country.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [market-version-map, alternate-link-plan, translation-review-record, per-market-measurement]
---

# International Search

A site in several languages or countries has to say, page by page, which
version is for whom, and then deserve it. The engines show the version they
believe fits the searcher; they believe the site's declarations when the
declarations are consistent and the versions are genuinely made for their
audience.

This skill decides the structure and the declarations and checks the result.
Making the product itself work in several languages belongs to
`internationalization`; writing the alternate links into templates belongs to
`seo-engineering`.

## 1. Versions follow markets

```
language    a version for speakers of a language, wherever they are
country     a version for a country, with its prices, delivery, law, contact
both        a language in a country, when either differs from the others
```

A country version exists when something real differs: currency, prices,
delivery, legal terms, products, contact. A copy of another country's pages
with only the flag changed is a duplicate, and it is out.

## 2. One structure, chosen once

| Structure | Gives | Costs |
|---|---|---|
| country domains | the clearest country signal | separate domains to hold, each earns its authority alone |
| subdirectories | one domain's authority shared, simple to run | a weaker country signal on its own |
| subdomains | separation for separate teams or hosting | authority split, more to maintain |

The choice is recorded with its reasons in a decision record. It is not changed
later without a migration plan from `migration-engineering`.

## 3. Alternates and canonicals

- Every version lists every other version of the same page, and itself, with
  its language and, where it applies, region code.
- The list is reciprocal: if A names B, B names A. A one-way alternate is
  ignored.
- A default version is named for searchers who match none.
- Each version's canonical points to itself, never to another language.
- The declarations are in one place, the HTML head or the sitemap, generated
  from the same list as the language switcher.

## 4. No hidden versions

- No automatic redirect by IP address or browser language that prevents a
  crawler or a visitor from reaching another version. Suggest, do not force:
  a banner offering the likely version, with every version reachable by a link.
- Every version is linked from the others, through a switcher that crawlers can
  follow.

## 5. Translated, reviewed, local

- Content translated for the market, then reviewed by a fluent reader of that
  market before it is published; a machine translation left unreviewed is not
  published as a version.
- Prices in the local currency, dates, numbers, addresses and phone numbers in
  the local format (see `internationalization`).
- Contact, delivery and legal information true for that country.
- Search terms researched per market; a literal translation of the source
  market's keywords is a guess.

## 6. Measurement

Each version measured on its own, in the search console filtered by country
and by the version's URLs: impressions, clicks, and which version is shown to
which country. A version shown in the wrong country is a defect in the
declarations, investigated before anything else.

## 7. Prohibitions

- No alternate that is not reciprocal, and no canonical across languages.
- No forced redirect by IP or browser language that hides a version.
- No country version that only changes the flag.
- No machine translation published without a fluent review.
- No keyword list translated literally and presented as research.
- No change of URL structure without a migration plan.

## 8. Protocol

1. List the markets and what really differs in each.
2. Choose the structure; record the decision and its reasons.
3. Build the version map: each page, its versions, their codes, the default.
4. Hand the alternates and canonicals to `seo-engineering`, generated from the
   map.
5. Review each version's translation and local facts with a fluent reader.
6. Crawl: check reciprocity, self-canonicals, reachability of every version.
7. Measure each version per country in the search console, dated.

## 9. Interfaces

- Upstream: `growth-core`, `project-brief` for the markets.
- Lateral: `internationalization` for the product's languages and formats,
  `seo-engineering` for the alternate links, `seo-technical` for crawl and
  index, `structured-data` for language-specific facts, `decision-records` for
  the structure choice, `migration-engineering` for a structure change.
- Downstream: `analytics-instrumentation` for per-market measurement,
  `project-continuity` for the version map.

## 10. Auto-critique

Score from 0 to 5: versions that follow real market differences, a recorded
structure choice, reciprocal alternates with a default and self-canonicals,
every version reachable without forced redirects, translations reviewed by a
fluent reader with local facts, and each version measured on its own.
