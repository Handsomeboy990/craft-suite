---
name: structured-data
description: Decides which structured data a page should carry and proves it is true and valid: the type chosen from what the page actually is, every marked-up fact visible on the page, eligibility for a search feature read from the engine's current documentation and dated, validation with the engine's own test and a schema validator, and the effect measured in the search console. Never marks up what the page does not show, never self-serving reviews, never a type chosen for a feature the content does not earn. Use before adding or changing structured data, and when a rich result disappears.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [markup-plan, validation-record, feature-measurement]
---

# Structured Data

Structured data tells a machine what a page is in a vocabulary it already
knows. It is a description, not a lever: a search engine or an answer engine
uses it when it agrees with what the page shows, and distrusts the whole site
when it does not.

This skill decides what to mark up and proves the markup is true and valid.
Writing the markup into templates belongs to `seo-engineering`.

## 1. The type follows the page

One question first: what is this page, for the person who opens it? A product,
an article, an event, a recipe, an organisation, a local business, a course, a
job posting, a software application. The type is the answer to that question,
taken from the shared vocabulary (schema.org), and nothing else.

```
right    a product page marked as Product, with its Offer
wrong    a category page marked as Product to win a price snippet
wrong    every page marked as FAQPage because a question appears on it
```

## 2. Every fact is visible

What the markup says, the page shows, to every visitor, in the same words and
figures:

- the price and currency in the markup are the price on the page, today;
- availability, ratings, dates, authors and addresses match what is displayed;
- nothing hidden, collapsed out of reach, or present only in the markup;
- a rating comes from real reviews shown on the page, with their count.

A fact that changes (price, stock, date) is generated from the same source as
the page, never typed twice.

## 3. Eligibility is read, never remembered

Which types produce a visible search feature, and under which conditions,
changes: types are added, restricted to certain kinds of sites, or retired.
Before promising any feature:

```
read      the engine's current structured-data documentation and its
          feature gallery, with the date it was read
note      the required and recommended properties for that feature
note      any restriction on who may use it
record    the page, the type, the feature sought, the source and its date
```

Markup for a feature the engine no longer shows is not removed in a panic: it
still describes the page. It is simply no longer counted as a growth lever.

## 4. Validation

- The engine's own rich result test on the rendered page, not the template.
- A schema validator for the vocabulary itself.
- Zero errors; each warning either fixed or recorded with the reason it stays.
- JSON-LD in the page's HTML unless the project already uses another format
  consistently.

## 5. Measurement

The search console's enhancement reports and performance data, filtered to the
feature, before and after, dated. A rich result that appears is a measured
fact; one that is "expected" is a projection and is labelled so.

## 6. Prohibitions

- No markup of content the page does not show.
- No self-serving reviews: an organisation or business does not mark up
  reviews of itself that it collected on its own site.
- No invented ratings, review counts, prices, dates or authors.
- No type chosen to win a feature the page does not genuinely qualify for.
- No feature promised without the current documentation, read and dated.
- No claim of effect without the search console's measurement.

## 7. Protocol

1. List the page templates and state what each page is, for its reader.
2. Map each template to its type and properties from the vocabulary.
3. Read the engine's current documentation for any feature sought; record it
   with the date.
4. Check every property against what the page shows; drop what it does not.
5. Hand the implementation to `seo-engineering`, generated from the page's own
   data source.
6. Validate the rendered pages with the engine's test and a schema validator.
7. Measure the feature in the search console, before and after, dated.

## 8. Interfaces

- Upstream: `growth-core` for the evidence and honesty rules.
- Lateral: `seo-engineering` writes the markup into templates;
  `generative-engine-optimization` uses the same facts for citability;
  `local-search`, `commerce-search` and `international-search` use the types
  their pages need.
- Downstream: `analytics-instrumentation` for measurement,
  `project-continuity` for the markup plan and its validation record.

## 9. Auto-critique

Score from 0 to 5: each type follows from what the page is, every marked-up
fact visible and generated from the page's source, eligibility read from
current dated documentation, validated on rendered pages, no self-serving or
invented review, and every claimed effect measured.
