---
name: project-pricing
description: Prices a client project the way a professional does, viability first. Refuses to price a vision: it first says whether the project can work and what its first version should be, scopes that version with an explicit out-of-scope list, breaks it into modules estimated in human days with a stated uncertainty, then computes the price, the friend discount, the milestones and the calendar with a script that reads the owner's rates from the configuration, never from a skill. The floor is never crossed, a faster delivery never lowers the price, and the quote is handed to the owner, never sent. Use when the owner asks for a quote, a price, a day rate applied to a project, a friend price or a calendar.
license: MIT
metadata:
  category: delivery-skills
  version: 1.0.0
  depends_on: [engineering-core, requirements-analysis, scope-and-change-control]
  outputs: [viability-analysis, scoped-first-version, effort-breakdown, quote, calendar]
---

# Project Pricing

A price given before the scope is closed is a promise to work for free
later. This skill prices a scoped, deliverable first version, and nothing
else. A vision is answered with an analysis and a proposal for what to build
first, not with a number.

The calculator is `resources/scripts/quote.py`; its tests,
`test_quote.py`, ship beside it. Below, `<skill>` is the directory this file
is in.

## 1. The rates belong to the owner

Every amount comes from the `pricing` section of the configuration, field
reference in `config/README.md`. This skill holds no rate, no currency and no
market figure, and neither does any document it produces, except as
computed from that section.

```
required    currency, day_rate
optional    friend_day_rate, floor_day_rate, or the three fields the floor
            is computed from (monthly_min_income, monthly_costs,
            billable_days_per_month), rounding, milestones, warranty_days,
            maintenance_monthly, code_speedup, calendar_buffer_weeks,
            days_per_week, uncertainty_margins, international_day_rate,
            international_currency
```

A required field that is empty stops the quote, and the script names it.
Ask the owner once, grouped, and never fill a rate with a plausible value.
When the owner asks what to charge, that is a research question for
`research-core`: rates observed in live, cited sources, never a figure from
memory.

## 2. Viability before any number

1. Read the whole brief. Classify it: a scoped product, or a vision, which
   is several products, no target user, no order of priority and no measure
   of success.
2. For a vision, write the viability analysis first. Name the real problems:
   modules nobody has scoped; a two-sided marketplace with no supply at
   launch; an integration that waits on a contract, an app review or a
   payment provider's verification; a regulated payment flow; a dashboard
   with no data source. Name the asset that already brings revenue or users.
3. Propose a first version that serves that existing activity, so it has
   users the day it ships, and move everything else to later phases, each
   priced separately when its turn comes.
4. List the open questions whose answer changes the price: the country and
   currency of billing, volumes, current tools, budget and hard deadline,
   existing design, who provides content. A price-changing unknown is
   written as an open question, never assumed.

## 3. Scope the first version

Write it with `requirements-analysis` and hold it with
`scope-and-change-control`:

```
goal              one sentence, the outcome for the client
roles             who uses it
in scope          the modules
out of scope      listed explicitly; what is not listed is not included
non-functional    performance, accessibility, languages, hosting
client provides   content, accounts, access, decisions, with dates
acceptance        criteria that name a real end-to-end run
change requests   priced at the same day rate, before they are built
```

The project profile of `engineering-orchestrator`'s
`resources/project-profiles.md` is fixed here too: it sets which modules the
quote must carry, a test suite and its documentation for a full stack
project, none of that for a landing.

## 4. Effort, in human days

One row per module, estimated as if one person built it without an agent.
Always present: framing and mockups; infrastructure (environments, pipeline,
backups); acceptance, go-live and handover. Mark each row:

```
kind         code    the work an agent can accelerate
             fixed   framing, the client's validations, acceptance,
                     anything that waits on people
uncertainty  low     done before, scope clear
             medium  a known kind of work with an open detail
             high    a first time, an integration not yet tested, a
                     dependency on a third party
track        optional, the parallel line a module belongs to; modules
             without one are shared steps done one after another
```

The uncertainty margin is added as visible days, never hidden in the rate.
A module rated `high` twice in a row is a module to split or to prototype
before it is priced.

## 5. The calculation

Write the modules to a JSON file and run the calculator; never do the
arithmetic by hand:

```bash
python3 <skill>/resources/scripts/quote.py quote.json --lang fr
python3 <skill>/resources/scripts/quote.py quote.json --json
```

`quote.json`: `{"project", "mode": "fixed|time|addition", "existing",
"friend", "currency_zone": "local|international", "modules": [{"name",
"days", "kind", "uncertainty", "track"}]}`.

What it applies, and what the quote restates:

- Price is quoted days, margins included, times the day rate.
- `fixed` is the default: a closed scope. `time` is for a scope that will
  move: the day rate is billed as work happens and the total is an estimate.
  `addition` prices an addition to an existing product and is refused for a
  project built from nothing.
- A friend price is the friend day rate, rounded down, shown as the standard
  price minus a visible discount, so the reference price stays on paper for
  later phases. It needs a floor, and never goes below it.
- The floor is `floor_day_rate`, or (monthly minimum income plus monthly
  costs) divided by billable days. A day rate under the floor is refused.
- Milestones follow `milestones`, 40, 30, 30 by default: signature, before
  any work; an intermediate demo; delivery, after which the code and the
  access are handed over. The last absorbs the rounding.
- `code_speedup` shortens the calendar on code days only. It never lowers
  the price: the client pays for the value of human days, not for the time
  saved. Set it from the owner's measured past projects, never from a claim.

## 6. The calendar

The script gives the target weeks and the announced weeks, the target plus
`calendar_buffer_weeks`, and the duration worked alone for comparison. Lay it
out week by week with the milestones where they fall, and name what does not
compress: each client validation, a payment provider's verification, started
at signature, and acceptance on real data.

## 7. The quote document

In `language.document_output`, through `document-core` and
`administrative-writing`, which hold its gate: the scope summary, the
out-of-scope list, the module table and the offer exactly as the script
printed them, the milestones, what is included and what is not (domain,
hosting and third-party fees, paid by the client directly), the warranty
and the maintenance, the calendar, the open questions. Then draft the
message to the client.

Nothing is sent by the agent. The owner sends it, after reading it.

## 8. Prohibitions

- No price for a vision; a vision gets the analysis of section 2.
- No rate, currency or market figure written in this skill, in a template
  or in a quote, other than computed from the configuration or cited from a
  live source.
- No arithmetic by hand; every figure comes from the script's output.
- No net under the floor, no day rate under the floor.
- No price lowered because an agent will make the work faster.
- No module priced that the scope does not contain, and no quote without an
  out-of-scope list.
- No quote sent by the agent.

## 9. Protocol

1. Read the `pricing` section; ask once for any required field that is
   empty.
2. Classify the brief; for a vision, write the viability analysis and the
   first version proposal, section 2.
3. Scope the first version, section 3.
4. Break it into modules with kind, uncertainty and track, section 4.
5. Run the calculator, section 5, and lay out the calendar, section 6.
6. Write the quote document and the message, section 7, and hand both over.

## 10. Auto-critique

Score from 0 to 5: viability answered before any number; an explicit
out-of-scope list; every module in the scope and every scope item in a
module; uncertainty stated per module; every figure from the script's
output; the floor respected; the calendar naming what does not compress;
nothing sent.

Threshold: no axis below 3, average at least 4. A quote with a figure typed
by hand, or a rate not read from the configuration, scores 0 overall.

## 11. Interfaces

- Upstream: `engineering-core`, `project-brief`, `requirements-analysis`.
- Lateral: `scope-and-change-control` for the scope and the change
  requests, `delivery-planning` for the modules when an architecture already
  exists, `research-core` when the owner asks what the market charges,
  `client-discovery` for the client behind the brief.
- Downstream: `document-core` and `administrative-writing` for the quote
  document, `delivery-orchestrator` once the quote is signed.
