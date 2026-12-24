---
name: local-search
description: Makes a business with a real place or service area findable in local search and maps: one accurate business profile per real location, name, address and phone identical everywhere, categories and hours kept true, location pages that genuinely differ, reviews earned and answered but never bought, gated or rewarded, and the result measured from the profile's own insights and the search console. Never a fake address, a keyword stuffed into the business name, or a doorway page per town. Use for any business that serves customers at a place or in an area.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [local-profile-audit, location-page-plan, review-policy, local-measurement]
---

# Local Search

Local results answer "where, near me, open now". They are built from the
business profiles the engines hold, the consistency of the business's details
across the web, the pages of its own site, and its reviews. Each of these can be
made true and complete. None of them can be faked for long, and faking them is
against every engine's guidelines and, for reviews, against consumer law in
many places.

## 1. One true profile per real location

```
location   a place where customers are served, or a declared service area
           for a business that travels to them; never a virtual office, a
           mailbox or a co-working desk used only to claim a town
name       the business's real name, as on its sign and documents; no keyword
           or town added to it
category   the primary category that best states what the business is; a few
           secondary ones only where they are true
hours      kept current, including holidays and exceptional closures
contact    a phone and a site that reach this location
```

The owner of the business holds the profile. The agent prepares changes and
hands them over; it never claims, verifies or edits a profile from an account
that is not the owner's.

## 2. The same details everywhere

Name, address and phone are written the same way on the site, in each profile,
and in the directories that matter for the business's market. One canonical
form is chosen, in the local format of the address and phone, and every
listing is aligned to it. A moved or closed location is updated or marked
closed, never left to confuse.

## 3. Location pages that differ

A business with several locations has one page per location when each page has
something its own: the address and a map, hours, the team or services of that
place, directions, local photographs that are of that place. A page per town
with only the town's name swapped in is a doorway page, and it is out.

Each location page carries its `LocalBusiness` facts from `structured-data`,
matching the profile.

## 4. Reviews: earned, answered, never manufactured

- Ask every customer the same way, after the service, with no condition on
  what they will say.
- Never buy reviews, write them, have staff write them, or reward a review.
- Never filter who is asked by how satisfied they seem.
- Answer reviews, negative ones first, briefly and without disclosing anything
  personal about the customer.
- Never mark up the business's own reviews of itself; see `structured-data`.

## 5. Measurement

The profile's own insights (searches, views, calls, direction requests, site
visits) and the search console for the location pages, before and after,
dated. Positions in a map pack vary by where the searcher stands; a single
screenshot from one place is not a measurement.

## 6. Prohibitions

- No address where customers are not served, and no service area claimed
  without serving it.
- No keyword or town added to the business name.
- No doorway pages, one per town with nothing of its own.
- No bought, written, incentivised or gated review, and no review suppressed
  because it is negative.
- No profile edited from an account that is not the owner's.
- No local ranking claimed from one search in one place.

## 7. Protocol

1. List the real locations and service areas, with the owner.
2. Audit each profile against the facts: name, address, phone, category, hours.
3. Choose the canonical form of the details and align the site and listings.
4. Plan the location pages; drop any page that would only swap a town name.
5. Write the review request and reply policy; hand it to the owner.
6. Hand profile changes to the owner as a list of exact edits.
7. Measure from the profile insights and the search console, dated.

## 8. Interfaces

- Upstream: `growth-core`, `project-brief` for the locations and audience.
- Lateral: `structured-data` for `LocalBusiness` facts, `seo-technical` for the
  location pages' crawl and index, `internationalization` for local formats,
  `editorial-line` for the voice of review replies.
- Downstream: `analytics-instrumentation` for calls and direction requests,
  `project-continuity` for the audit and the handed-over edits.

## 9. Auto-critique

Score from 0 to 5: every location real, details identical everywhere, location
pages that each carry their own content, reviews earned and answered with none
manufactured, profile changes handed to the owner, and every result measured
and dated rather than read from one search.
