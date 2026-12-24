---
name: seo-technical
description: Fixes the technical legibility that caps everything above it: crawlability and robots rules, indexing and canonicalisation, sitemaps, redirects and status codes, render and JavaScript delivery, Core Web Vitals, mobile and HTTPS, and the duplicate-content and pagination traps. Diagnoses from a real crawl and real field or lab measurement, fixes the dominant defect, and proves the change. Use to make a site reliably crawlable, indexable and fast before content or GEO work.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [crawl-diagnosis, technical-fixes, measured-delta]
---

# SEO Technical

The floor the rest of growth stands on. A page a crawler cannot reach, an index
cannot keep, or a browser renders slowly will not rank or be cited however good
its content. This skill finds the technical defects that cap visibility, fixes
the dominant one, and proves the fix with a measurement, never a guess.

It works on a site that is live: the crawl, the search console and the field
data are its evidence, and the decision of what to fix first is its output.
Building a surface right from the start, and writing the code of a fix, belong
to `seo-engineering` in the engineering tree, which reads the same rules.

## 1. Crawlability

Can the crawler reach the pages that matter, and is it kept off the pages that
do not?

- `robots.txt` allows the important paths and blocks only what should be blocked;
- no important page is orphaned, unreachable by internal links;
- the crawl budget is not wasted on infinite spaces, parameters or duplicates;
- answer-engine and search agents are not accidentally blocked.

## 2. Indexing and canonicalisation

Of what is crawled, what should be indexed, and is each piece of content indexed
once?

- `noindex` only where intended, never on pages that should rank;
- one canonical URL per piece of content, and the `canonical` tag agrees with it;
- duplicate content consolidated, not competing with itself;
- pagination and faceted navigation declared so they do not fragment signals.

## 3. Status codes, redirects, sitemaps

- live pages return 200, gone pages 404 or 410, moved pages a single 301;
- no redirect chains or loops; a redirect goes straight to its destination;
- an accurate XML sitemap lists the canonical, indexable URLs and nothing stale.

## 4. Render and delivery

What the crawler sees after rendering is what counts.

- content and links present in the rendered DOM, not only after an interaction;
- JavaScript delivery that the crawler can render, or server-rendered content;
- no cloaking: the crawler sees the same page the user does.

## 5. Core Web Vitals and mobile

Measured, from field data where it exists and lab data otherwise, dated:

- loading, interactivity and layout stability within their thresholds;
- mobile rendering correct, since indexing is mobile-first;
- HTTPS everywhere, with no mixed content.

Core Web Vitals fixes that are code changes are handed to
`performance-engineering`; this skill diagnoses and measures, and owns the SEO
decision.

## 6. Prohibitions

- No fix claimed without a before-and-after measurement from a real tool, dated.
- No cloaking and no serving the crawler a different page than the user.
- No `noindex` or `robots` block on a page that should rank, and no accidental
  block of a legitimate crawler.
- No sitemap of stale, non-canonical or non-indexable URLs.
- No chasing a vanity score that does not move real crawl, index or vitals data.

## 7. Protocol

1. Crawl the site and read the search console: coverage, exclusions, vitals.
2. Rank the defects by how much visibility each caps; take the dominant one first.
3. Fix crawlability and indexing before render and speed, since they gate the rest.
4. For a code-level Core Web Vitals fix, hand the implementation to
   `performance-engineering` and keep the SEO decision.
5. Re-crawl and re-measure; prove the defect is gone and nothing regressed.
6. Record the baseline, the fix and the measured delta, dated.

## 8. Interfaces

- Upstream: `growth-core` for the measurement and honesty rules.
- Lateral: `seo-engineering` in the engineering tree for the code implementation,
  `performance-engineering` for Core Web Vitals code fixes,
  `generative-engine-optimization` which needs the crawl and render this ensures.
- Downstream: `analytics-instrumentation` for the measurement wiring,
  `project-continuity` for the diagnosis and delta record.

## 9. Auto-critique

Score from 0 to 5: diagnosis from a real crawl and real measurement, defects
ranked by the visibility they cap, crawl and index fixed before speed, no
cloaking or accidental block, every fix proven with a dated before-and-after, and
code-level fixes handed to the right skill.
