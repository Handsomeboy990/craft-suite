# Production scenarios

What happens to code once real users, real networks and real data reach it.
Cite a scenario by its id in the acceptance criteria and in the report's
matrix. For each one the change exposes: a test, or one line rejecting it with
the reason. "Not applicable" without a reason is not a decision.

## Concurrency and repetition

| Id | Scenario | What the test shows |
|---|---|---|
| PS-01 | The same request twice in a row, a double click | the second is idempotent or refused; one row, one charge, one mail |
| PS-02 | Two writers on the same resource at once | the invariant holds: capacity, balance, stock, unique slot |
| PS-03 | The client retries after a partial success | no duplicated side effect |
| PS-04 | A webhook replayed, or delivered out of order | the same event id applied once; a late event does not undo a newer state |

## Dependencies

| Id | Scenario | What the test shows |
|---|---|---|
| PS-05 | A third party hangs | the call times out fast with a clear error, no partial write |
| PS-06 | A third party answers 429 or 5xx | retried with backoff or surfaced, never swallowed |
| PS-07 | A third party answers 200 with a body that is not what the contract says | rejected at the boundary, logged, no crash further in |
| PS-08 | A dependency is down when the application starts | it starts degraded and says so, or fails loudly; never half working |

## Data integrity

| Id | Scenario | What the test shows |
|---|---|---|
| PS-09 | A failure in the middle of a write across several tables | the transaction rolls back, no orphan row |
| PS-10 | A migration on a table that already has rows | existing rows migrated, constraints hold, the migration can be rolled back or the reason it cannot is written |
| PS-11 | A referenced row deleted or soft-deleted | reads and writes behave as specified, no dangling foreign key shown as data |
| PS-12 | Money and rounding | integer minor units, rounding rule stated and tested at the half |

## Access

| Id | Scenario | What the test shows |
|---|---|---|
| PS-13 | A valid user asks for someone else's id | 404 or 403 as specified, nothing leaked in the body or the timing |
| PS-14 | An expired or revoked session or token | 401, and no action performed |
| PS-15 | A user calls a route reserved for a higher role | 403 |
| PS-16 | The endpoint is called far faster than a person would | rate limited per the rule of `rate-limiting` |

## Input

| Id | Scenario | What the test shows |
|---|---|---|
| PS-17 | Unicode, emoji, right-to-left text, very long strings, whitespace only | validated at the boundary, stored and shown intact |
| PS-18 | An empty value, a null and an absent field | the three are not confused |
| PS-19 | A file of the wrong type renamed, oversized, or empty | refused by its content, not its extension |
| PS-20 | Local formats: decimal comma, phone numbers of the target country, currency, address shape | accepted as people type them, stored normalised |

## Time and volume

| Id | Scenario | What the test shows |
|---|---|---|
| PS-21 | Time zones and daylight saving changes | stored in UTC, rules evaluated in the right zone, the night the clock moves included |
| PS-22 | A deadline exactly at its boundary | the inclusive or exclusive edge is the one specified |
| PS-23 | Ten to a hundred thousand rows | pagination holds, no query per row, response time bounded |
| PS-24 | Pagination at its edges while data changes | the last page, a page past the end, no duplicate and no hole |

## Client and release

| Id | Scenario | What the test shows |
|---|---|---|
| PS-25 | The connection drops mid-action, on a phone | the action is either done or clearly not, and can be retried safely |
| PS-26 | An old client talks to the new server during a deployment | the previous contract still answers, or the client is told to update |
| PS-27 | The cache serves a value the write just changed | the reader sees the new value when the specification says it must |

Add a scenario here when a real incident shows one missing, with the next free
id. Never renumber: ids are cited in reports that outlive this file.
