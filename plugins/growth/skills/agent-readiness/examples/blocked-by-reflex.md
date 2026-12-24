# Example: blocked by reflex

A documentation site added a rule blocking every user agent it did not
recognise, after a scraper slowed it down. Months later the owner notices that
answer engines cite competitors' documentation, never theirs.

What the server logs show: the answer engines' fetchers are refused, and so are
the search crawlers of two vendors whose agents were renamed since the rule
was written. The scraper that caused the rule still gets through, under a
browser's user agent.

The access decision, prepared and taken by the owner:

| Purpose | Decision |
|---|---|
| search indexing | allowed |
| live answers for a user's question | allowed |
| model training | refused |

The robots rules are rewritten from each vendor's current documentation, one
block per named crawler, with the sources and the date recorded beside the
file. The scraper is handled where it belongs, by `rate-limiting` on request
rates, not by guessing names.

The docs pages already render on the server; two forms lacked labels and are
fixed with `accessibility-testing`.

Measured: refused fetches by those crawlers in the logs, before and after;
referrals from answer engines; and citations checked by
generative-engine-optimization on the same questions, each dated.
