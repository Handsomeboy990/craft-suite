# project-pricing

Prices a client project viability first: a vision is answered with an
analysis and a proposed first version, a scoped first version with modules
estimated in human days, each with its uncertainty, then a price, a friend
discount, milestones and a calendar computed by a script from the owner's
rates in the configuration. The floor is never crossed and a faster delivery
never lowers the price. The quote is handed over, never sent.

- Inputs: the brief, the `pricing` section of the configuration.
- Outputs: viability analysis, scoped first version, effort breakdown,
  quote, calendar.
- Depends on: engineering-core, requirements-analysis,
  scope-and-change-control.
- Lateral: delivery-planning, research-core, client-discovery.
- Downstream: document-core, administrative-writing, delivery-orchestrator.

```
python3 resources/scripts/quote.py quote.json --lang fr
python3 resources/scripts/test_quote.py
```

Rebuilt from the review of Forge, with its author's agreement. The rates
there live in a file inside the skill; here they live in the owner's
configuration, and a missing one stops the quote by name. This version adds
an uncertainty margin per module shown as visible days, refuses a day rate
under the floor and a friend price with no floor, takes any currency and
milestone split, writes the document in English or French, and prints the
figures as JSON for checking. Each of its 51 tests was checked by planting
the fault it guards against.
