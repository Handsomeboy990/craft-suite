# Example: forty thousand URLs for nine hundred products

A crawl of a clothing shop finds about forty thousand URLs for nine hundred
products: every size, colour, brand and sort combination is crawlable and most
are indexed. The search console shows many product pages "discovered, currently
not indexed". A sample of twenty products finds three whose feed price is the
pre-sale price.

The rules written:

- Indexable facets: brand and the three colour categories people search for,
  each with its own title and a short text.
- Other single facets: crawlable, canonical to the category.
- Sorts and every multi-facet combination: blocked from crawling.
- The feed is regenerated from the catalogue on every price change, the same
  job that updates the page and the structured data.
- Out of stock for a season: the page stays, marked out of stock, with similar
  products shown.

Handed to seo-engineering for the implementation.

Measured after the re-crawl: indexed URLs and "discovered, not indexed" counts
in the search console, the feed's price mismatch errors in the merchant tools,
each with its date. The three price discrepancies are re-checked and gone.
