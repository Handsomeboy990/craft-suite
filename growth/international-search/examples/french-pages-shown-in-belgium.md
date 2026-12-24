# Example: the wrong French version in Belgium

A shop has `/fr/` for France and `/be-fr/` for Belgium, with Belgian prices and
delivery. Belgian searchers keep landing on `/fr/` and abandoning at checkout,
where French delivery terms appear.

Found in the crawl:

- `/be-fr/` pages list `/fr/` as an alternate, but `/fr/` pages do not list
  `/be-fr/`: the declaration is one-way and ignored.
- `/be-fr/` pages carry a canonical to `/fr/`, which tells the engine they are
  duplicates.
- A redirect sends every visitor with a French browser to `/fr/`, so crawlers
  never reach `/be-fr/` from the home page.

Fixed, from one version map: every page lists `fr-FR`, `fr-BE`, `nl-BE` and an
`x-default`, reciprocally; each version's canonical points to itself; the forced
redirect becomes a banner suggesting the likely version, with a switcher linking
all of them. Handed to seo-engineering, generated from the map.

Measured: in the search console filtered to Belgium, the share of impressions
on `/be-fr/` URLs, before and after the re-crawl, dated.
