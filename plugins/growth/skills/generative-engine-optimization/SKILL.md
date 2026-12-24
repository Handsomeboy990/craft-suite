---
name: generative-engine-optimization
description: Makes a page likely to be cited by AI answer engines (Google AI Overviews and AI Mode, ChatGPT, Perplexity, Gemini, Claude) rather than only ranked by classic search: content structured as extractable, verifiable answers, genuine expertise and sources an engine can trust, machine-readable facts, and the access and freshness signals an answer engine weighs, measured by whether the page is actually cited. Use to make content citable by AI search, alongside classic SEO.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [citability-assessment, answer-structure, citation-tracking]
---

# Generative Engine Optimization

Classic SEO earns a ranking; this earns a citation. An answer engine reads a
page, judges whether it is a source worth quoting, and either cites it in its
generated answer or does not. This skill makes a page the kind of source an
answer engine trusts and extracts from, on the same honesty the whole tree
requires: the page is cited because it is genuinely the best answer, not because
it was gamed.

A page optimised for citation that misleads the reader is worse than invisible:
an answer engine that quotes a wrong claim and is corrected learns not to quote
the source again.

## 1. Answer the question the user actually asks

Answer engines serve questions. The page states the question it answers and
answers it directly, early, in a form that can be lifted as a self-contained,
correct statement. A buried or hedged answer is not extracted.

- lead with the direct answer, then support it;
- make each answer self-contained, so a quoted sentence is still true out of
  context;
- cover the real follow-up questions on the same topic.

## 2. Be a source an engine can trust

Answer engines weigh the trustworthiness of a source. The page earns it the way
a reader would:

- genuine expertise, experience and authority, shown with specifics;
- claims backed by sources the engine can follow and verify;
- a clear author, a clear date, and corrections when facts change;
- accuracy that survives checking, because an engine cross-checks.

Trust here is the growth-core honesty rule under another name: a fabricated
credential or an unverifiable statistic costs citations.

## 3. Make the facts machine-readable

An engine extracts facts more reliably when they are structured:

- structured data for the entity, the article, the FAQ, the how-to;
- facts in lists and tables, not only prose;
- consistent, unambiguous naming of the entities the page is about;
- a clear statement of what the page is and who it is for.

## 4. Be reachable and fresh

An answer engine can only cite what its crawler can reach and render, and it
favours current information. The access and freshness signals matter:

- crawlable and renderable by the answer engines' agents, not blocked;
- `llms.txt` and agent-readable structure where the site supports it;
- a real, dated last-updated signal when the content is genuinely maintained,
  never a fake refresh.

## 5. Measure citation, not just ranking

Success is being cited. It is measured by watching whether the target engines
cite the page for its questions, from real checks, dated, and by the referral
traffic answer engines send. A claim that a page is cited is verified by seeing
the citation, never assumed from a ranking.

## 6. Prohibitions

- No answer written to be extractable that is not also true and complete.
- No fabricated expertise, source or statistic to win trust; it loses it.
- No fake freshness: a last-updated date reflects real maintenance.
- No blocking of answer-engine agents while claiming to want citations, and no
  cloaking a different page to them.
- No claim that a page is cited without having seen the citation, dated.

## 7. Protocol

1. Identify the real questions the page should be the cited answer to.
2. Structure the direct, self-contained, correct answer first, then support it.
3. Earn source trust: real expertise, verifiable sources, clear author and date.
4. Make the facts machine-readable with structured data and clear entities.
5. Ensure answer-engine agents can reach and render the page, with honest
   freshness signals.
6. Track actual citations and answer-engine referrals, dated, and keep what
   works.

## 8. Interfaces

- Upstream: `growth-core` for the honesty and measurement rules.
- Lateral: `seo-technical` for crawlability and rendering, `seo-engineering` in
  the engineering tree for implementing structured data and access, `editorial-line`
  for the content voice, `source-verification` for the sources the page relies on.
- Downstream: `analytics-instrumentation` for referral measurement,
  `project-continuity` for the citation-tracking record.

## 9. Auto-critique

Score from 0 to 5: the direct answer is also true and self-contained, source
trust earned with real expertise and verifiable sources, facts made
machine-readable, answer-engine agents allowed to reach the page, freshness
honest, and citation measured from real, dated checks rather than assumed.
