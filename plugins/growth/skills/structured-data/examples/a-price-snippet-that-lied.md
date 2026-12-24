# Example: a price snippet that lied

A shop marks every category page as `Product` with the lowest price in the
category, hoping for a price snippet. The search console reports structured
data issues, and the snippets that do appear show a price no single product on
the page has.

The plan, per template:

| Template | What the page is | Type |
|---|---|---|
| product | one product, one price | `Product` with `Offer`, price and availability from the catalogue |
| category | a list of products | no `Product`; `BreadcrumbList` only |
| home | the shop | `Organization` with its real logo and contact points |

The product markup is generated from the same catalogue record the page renders,
so a price change reaches both at once. The engine's documentation for product
features is read and the date recorded. The rendered product pages pass the
engine's test with zero errors.

Measured: the structured data issues in the search console fall to zero after
the re-crawl, dated; the product feature's impressions are compared on the same
period before and after, and reported as read, without a projection.
