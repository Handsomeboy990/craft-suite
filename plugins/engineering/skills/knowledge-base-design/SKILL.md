---
name: knowledge-base-design
description: Designs a knowledge base that serves two readers at once, a person searching a help centre and a model retrieving passages to answer from: article types with one question per article, a taxonomy and metadata (product, version, audience, locale, visibility), an owner and a review date on every article, chunking that follows the article's own structure, permissions that keep internal and customer-specific content out of public retrieval, gap analysis from real searches and unanswered questions, and retirement of what is stale. Measured by search success and a retrieval evaluation set, never by article count. Use before building a help centre, an internal wiki meant to be searched, or the corpus a support assistant or any retrieval feature will answer from.
license: MIT
metadata:
  category: dev-skills
  version: 1.0.0
  depends_on: [engineering-core]
  outputs: [article-model, taxonomy-and-metadata, lifecycle-rules, gap-report, retrieval-evaluation-set]
---

# Knowledge Base Design

A knowledge base fails in two ways that look alike from outside: the answer is
not in it, or the answer is in it and cannot be found. A model retrieving from
it adds a third: it finds a passage that is stale, internal, or about another
version, and answers confidently from it. This skill designs the structure and
the lifecycle so that the right passage exists, is current, is found, and is
only shown to whom it may be shown.

It designs the knowledge base. Writing the articles is `user-documentation`,
in the documents tree, read by its audience; building retrieval on top is
`llm-integration`.

## 1. Article types, one question each

```
how-to           one task, its steps, its result
troubleshooting  one symptom, its causes in order of likelihood, the fix
reference        one thing described: a setting, a limit, a field, a plan
policy           one rule the organisation applies: refunds, data, eligibility
concept          one idea a reader needs before the others make sense
```

Every article answers one question, stated in its title in the reader's words.
An article that answers three questions is three articles. A model retrieving
a passage from it gets one answer instead of a mixture.

## 2. Taxonomy and metadata

Each article carries, as data and not only as prose:

```
type         from section 1
product      and area, from a closed list
version      the versions it applies to, or "all"
audience     customer, administrator, agent, internal
locale       the language, and the market where it differs
visibility   public, signed-in customers, internal only
owner        a named team or person who answers for it
reviewed     the date it was last checked against the product
```

The closed lists are short and owned. A tag invented per article is noise.
Metadata is what lets retrieval filter by version, locale and visibility
before ranking, instead of hoping the right passage ranks first.

## 3. Lifecycle

```
created     from a real question: a ticket, a search with no result, a
            product change
reviewed    on a fixed interval per type, and on every product change that
            touches it; the review date is updated only by a real check
stale       past its review date: flagged to its owner, and demoted or
            excluded from model retrieval until reviewed
retired     when the feature is gone: removed from search and retrieval, the
            URL redirected to its replacement or answering gone
```

A product release lists the articles it touches; the release is not finished
while they are unreviewed.

## 4. Retrieval readiness

- Chunks follow the article's structure: a heading and its section, a step
  list whole, a table with its header; never a fixed character count that cuts
  a step in half.
- Each chunk carries its article's metadata and its title, so a passage
  retrieved alone still says what it is about and for which version.
- Duplicates are merged: two articles answering the same question compete and
  drift apart.
- Internal and customer-specific content is in a separate index or filtered by
  visibility before retrieval, never only hidden from the search page.
- Numbers that change (prices, limits, dates) come from one source, quoted
  with their date, so the article and the product cannot disagree for long.

## 5. Gaps and measurement

- Searches with no result, searches followed by a ticket, and questions a
  support assistant could not answer are the gap list, reviewed on a rhythm.
- Search success: the share of searches followed by an article view and no
  ticket, read from the analytics, dated, with its definition stated.
- A retrieval evaluation set: real questions with the article that should
  answer each, run on every change to the corpus or the chunking; the share
  retrieved in the top results is reported, never assumed.
- Article count is not a measure.

## 6. Prohibitions

- No article without an owner and a review date.
- No internal or customer-specific content reachable by public retrieval.
- No chunking that splits steps, tables or warnings from what they qualify.
- No stale article left in model retrieval past its review date.
- No duplicate articles for one question.
- No success figure without its definition, source and date.

## 7. Protocol

1. Collect the real questions: tickets, searches, product areas, and the
   questions the assistant will face.
2. Define the article types, the closed lists and the metadata schema.
3. Audit the existing content: map each article to a type and a question;
   split, merge and retire.
4. Assign owners and review intervals; set the stale rule.
5. Specify chunking and visibility filtering with `llm-integration`.
6. Build the retrieval evaluation set from real questions; record the
   baseline.
7. Hand the article writing to `user-documentation`.
8. Review gaps and the evaluation result on a rhythm; record each run, dated.

## 8. Interfaces

- Upstream: `engineering-core`, `requirements-analysis` for who reads and what
  the product does.
- Lateral: `user-documentation` writes the articles, `llm-integration` builds
  retrieval and runs the evaluation set, `support-bot-engineering` answers from
  this corpus, `internationalization` for locales, `data-privacy` for what may
  not enter the corpus, `analytics-instrumentation` for search measurement.
- Downstream: `living-docs` for drift between the product and the articles,
  `project-continuity` for the model, the owners and the evaluation baseline.

## 9. Auto-critique

Score from 0 to 5: one question per article in the reader's words, metadata
as data with closed lists, an owner and a real review date on every article, a
stale rule that reaches model retrieval, chunking that follows structure,
visibility enforced before retrieval, gaps collected from real questions, and
success measured with a stated definition and an evaluation set.
