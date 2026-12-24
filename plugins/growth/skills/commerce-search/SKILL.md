---
name: commerce-search
description: Makes an online shop's products findable and trusted in search and shopping results: product pages with their own description and real images, price and availability identical on the page, in the structured data and in any merchant feed, faceted navigation that does not flood the index, a decided rule for out-of-stock and discontinued products, genuine reviews, and results measured in the search console and the merchant tools. Never a price or stock that differs between page and feed, a manufacturer description copied across thousands of pages, or an index of every filter combination. Use for any site that sells products online.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [catalogue-audit, facet-index-rules, stock-lifecycle-rules, commerce-measurement]
---

# Commerce Search

A shop is found product by product. The engines compare what the page says,
what the structured data says and what the merchant feed says, and a shop whose
three sources disagree on price or stock loses trust on all of them. A shop's
catalogue also multiplies URLs faster than any other site, through filters,
sorts and variants, until the crawler spends its time on pages nobody wants.

## 1. The product page is worth indexing

- A description written for the product, not the manufacturer's paragraph
  shared by every shop that sells it; at minimum the shop's own facts on top
  of it: what is in the box, sizing, compatibility, delivery.
- Images of the product itself, with descriptive alternative text.
- The price, currency, availability and delivery terms visible, in the local
  format.
- Variants handled one way, decided once: one page with selectable variants,
  or one page per variant with a canonical rule written down.

## 2. One price, one stock, everywhere

```
page            what the visitor sees
structured data Product and Offer, from `structured-data`
merchant feed   what the shopping tools ingest
```

All three are generated from the same catalogue record at the same moment. A
price change or a stock-out reaches the three together. A discrepancy found is
a defect, not a detail, and it is fixed at the source.

## 3. Facets: index what people search, block what they do not

Filters (size, colour, brand, price range) and sorts create combinations
without end. A written rule decides, per facet:

```
indexable    a facet people really search for as a category ("red dresses"),
             with its own title, text and a stable URL
crawlable,   other single facets, canonical to the parent category
not indexed
blocked      sorts, multi-facet combinations, session and tracking parameters
```

The rule is checked in the crawl: the number of indexed URLs should track the
number of pages worth indexing, and the search console's exclusions should show
the blocked combinations staying out.

## 4. Out of stock, discontinued, replaced

```
temporarily out   the page stays, availability marked out of stock, an
                  alternative offered; never removed and re-created
discontinued,     a permanent redirect to the closest real replacement, or to
replaced          the category when none is close
discontinued,     the page answers gone (410) or not found (404), and leaves
nothing close     the sitemap and the feed
```

## 5. Reviews and trust

Reviews come from verified buyers, all of them published, the negative ones
answered. None is written, bought, rewarded or filtered by rating. Returns,
delivery and contact details are easy to find; they are trust signals for the
buyer and for the engines.

## 6. Measurement

The search console for product and category pages, the merchant tools for feed
errors, disapprovals and shopping impressions, before and after, dated. Revenue
attributed to search comes from the shop's own analytics with its attribution
model stated.

## 7. Prohibitions

- No price, currency or availability that differs between page, structured
  data and feed.
- No manufacturer description duplicated across the catalogue as the only text.
- No index of sorts, multi-facet combinations or tracking parameters.
- No product page deleted and re-created around a temporary stock-out.
- No review written, bought, rewarded, or hidden for being negative.
- No revenue figure without its source and attribution model.

## 8. Protocol

1. Crawl the catalogue: count product, category, facet and parameter URLs, and
   compare with what is indexed.
2. Check page, structured data and feed agree for a sample of products,
   including recently changed prices.
3. Write the facet rule and the stock lifecycle rule; hand the implementation
   to `seo-engineering`.
4. Improve product pages in order of what they sell or could sell.
5. Re-crawl and re-check the three sources; fix every discrepancy at the source.
6. Measure in the search console and the merchant tools, before and after,
   dated.

## 9. Interfaces

- Upstream: `growth-core`, `project-brief` for the catalogue and market.
- Lateral: `structured-data` for Product and Offer, `seo-technical` for crawl
  budget and canonicals, `seo-engineering` for the implementation,
  `payment-engineering` for the price source of truth, `internationalization`
  for currencies and formats.
- Downstream: `analytics-instrumentation` for attribution, `project-continuity`
  for the rules and the audit.

## 10. Auto-critique

Score from 0 to 5: product pages worth indexing, one price and stock across
page, markup and feed, a written facet rule proven in the crawl, a decided
stock lifecycle, genuine reviews only, and every result measured and dated with
its source.
