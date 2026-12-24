# A vision, scoped, then priced

Every figure below is a fixture: the rates are invented for the example and
belong to no one, and the client is fictional. A real quote reads the owner's
configuration.

## The brief

"An app for our three bakeries: online orders, delivery with our own riders,
a loyalty programme, a marketplace for other bakeries in town, and a
dashboard for everything."

## Section 2: viability

A vision, not a product: five products, no priority, no measure of success.

- The marketplace is two-sided and has no other bakery signed: no supply at
  launch.
- Delivery with their own riders needs dispatch, tracking and a rider app:
  a product of its own.
- The dashboard has no data source until orders exist.
- The asset that already earns: three shops with a steady walk-in trade and a
  phone order line the owner says is saturated at lunch.

Proposed first version: online pre-orders for pickup at the three shops,
paid at the counter, replacing the phone line. Users on day one. Delivery,
loyalty and the marketplace become phases 2 to 4, each priced when reached.

Open questions that change the price: one menu or one per shop; whether
payment online is wanted in phase 1 (a provider's verification takes weeks).

## Sections 3 and 4: scope and modules

Out of scope, listed: delivery, loyalty, marketplace, online payment, a
native app.

```json
{
  "project": "Bakery pre-orders, first version",
  "mode": "fixed",
  "modules": [
    {"name": "Framing and mockups", "days": 3, "kind": "fixed"},
    {"name": "Catalogue and shop opening hours", "days": 4, "uncertainty": "low"},
    {"name": "Pre-order and pickup slot", "days": 6, "uncertainty": "medium"},
    {"name": "Shop staff screen", "days": 4, "uncertainty": "medium"},
    {"name": "Infrastructure", "days": 2, "kind": "fixed"},
    {"name": "Acceptance, go-live, handover", "days": 3, "kind": "fixed"}
  ]
}
```

## Section 5: the calculation

With a fixture configuration of `currency: "EUR"`, `day_rate: 400`,
`floor_day_rate: 300`, `code_speedup: 2`, `warranty_days: 30`:

```bash
python3 quote.py bakery.json --config fixture.yaml
```

| # | Module | Estimate (days) | Margin | Quoted days | Amount |
|---|---|---|---|---|---|
| 1 | Framing and mockups | 3 | 0 % | 3 | 1,200 EUR |
| 2 | Catalogue and shop opening hours | 4 | 0 % | 4 | 1,600 EUR |
| 3 | Pre-order and pickup slot | 6 | 15 % | 6.9 | 2,760 EUR |
| 4 | Shop staff screen | 4 | 15 % | 4.6 | 1,840 EUR |
| 5 | Infrastructure | 2 | 0 % | 2 | 800 EUR |
| 6 | Acceptance, go-live, handover | 3 | 0 % | 3 | 1,200 EUR |
| | **Total** | **22** | | **23.5** | **9,400 EUR** |

Net 9,400 EUR; floor 7,050 EUR, respected; milestones 3,760, 2,820 and
2,820 EUR; calendar: target 4 weeks, announced 5, about 5 worked alone. The
speed-up took a week off the calendar and nothing off the price.
