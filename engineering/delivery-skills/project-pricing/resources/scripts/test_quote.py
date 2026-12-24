#!/usr/bin/env python3
"""Tests for quote.py. Plain assertions; every rate is a fixture written into
a temporary configuration, never a real one.

    python3 test_quote.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quote  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


TMP = tempfile.mkdtemp(prefix="quote-")
BASE = """identity:
  author_name: "Someone"
pricing:
  currency: "EUR"            # the unit
  day_rate: 500
{extra}
media:
  voice_provider: local
"""


def rates(extra=""):
    path = os.path.join(TMP, "c.yaml")
    with open(path, "w") as fh:
        fh.write(BASE.format(extra=extra))
    return quote.resolve_rates(quote.read_pricing(path))


def err(fn):
    try:
        fn()
    except quote.QuoteError as e:
        return str(e)
    return ""


def project(**kw):
    p = {"project": "Demo", "modules": [{"name": "A", "days": 4}, {"name": "B", "days": 6, "kind": "fixed"}]}
    p.update(kw)
    return p


# ------------------------------------------------------------ configuration

raw = quote.read_pricing(os.path.join(TMP, "none.yaml"))
check("a missing configuration reads as None", raw is None)
check("a missing configuration stops the quote", "no configuration" in err(lambda: quote.resolve_rates(None)))
r = rates()
check("the pricing section is read, comments stripped", r["currency"] == "EUR" and r["day_rate"] == 500)
check("other sections are not read into pricing", "voice_provider" not in quote.read_pricing(os.path.join(TMP, "c.yaml")))
check("documented defaults apply", r["milestones"] == [40, 30, 30] and r["code_speedup"] == 1.0)
with open(os.path.join(TMP, "m.yaml"), "w") as fh:
    fh.write("pricing:\n  currency: \"\"\n  day_rate: \"\"\n")
e = err(lambda: quote.resolve_rates(quote.read_pricing(os.path.join(TMP, "m.yaml"))))
check("missing required fields are named, never assumed", "pricing.currency" in e and "pricing.day_rate" in e)
check("a non-number rate is refused", "must be a number" in err(lambda: rates("  friend_day_rate: cheap")))
check("milestones must sum to 100", "summing to 100" in err(lambda: rates("  milestones: [50, 30]")))
check("custom milestones are accepted", rates("  milestones: [30, 70]")["milestones"] == [30, 70])
check("a speed-up below 1 is refused", "at least 1" in err(lambda: rates("  code_speedup: 0.5")))
check("a day rate below the floor is refused", "below the floor" in err(lambda: rates("  floor_day_rate: 600")))
r = rates("  monthly_min_income: 3000\n  monthly_costs: 1000\n  billable_days_per_month: 15")
check("the floor is computed from income, costs and billable days", r["floor"] == 267)
check("the floor names where it came from", "billable_days_per_month" in r["floor_source"])
check("negative costs are refused", "cannot be negative" in err(lambda: rates("  monthly_costs: -5")))
check("zero costs are accepted", rates("  monthly_min_income: 3000\n  monthly_costs: 0\n  billable_days_per_month: 15")["floor"] == 200)
check("an explicit floor wins", rates("  floor_day_rate: 300\n  monthly_min_income: 9000\n  monthly_costs: 0\n  billable_days_per_month: 10")["floor"] == 300)

# ------------------------------------------------------------ the quote

q = quote.compute(project(), rates())
check("price is quoted days times the day rate", q["standard"] == 5000 and q["net"] == 5000)
check("milestones add up exactly to the net", sum(m["amount"] for m in q["milestones"]) == q["net"])
check("milestones follow the configured split", [m["amount"] for m in q["milestones"]] == [2000, 1500, 1500])
q = quote.compute(project(modules=[{"name": "A", "days": 1}]), rates("  milestones: [33, 33, 34]\n  day_rate: 1001"))
check("rounding leftovers fall on the last milestone", sum(m["amount"] for m in q["milestones"]) == q["net"])

q = quote.compute(project(modules=[{"name": "A", "days": 10, "uncertainty": "high"},
                                   {"name": "B", "days": 10, "uncertainty": "medium"}]), rates())
check("uncertainty margins add visible days", q["estimate_days"] == 20 and q["days"] == 24.5)
check("each row shows its margin", [r["margin_pct"] for r in q["rows"]] == [30, 15])

fr = "  friend_day_rate: 400\n  floor_day_rate: 350\n  rounding: 1000"
q = quote.compute(project(friend=True), rates(fr))
check("a friend price is rounded down and shown as a discount", q["net"] == 4000 and q["discount"] == 1000)
q = quote.compute(project(friend=True), rates("  friend_day_rate: 100\n  floor_day_rate: 350\n  rounding: 1000"))
check("a friend price never goes under the floor", q["net"] >= q["floor_total"] and q["friend_note"])
check("a friend price needs a floor", "needs a floor" in err(lambda: quote.compute(project(friend=True), rates("  friend_day_rate: 400"))))
check("a friend price in time mode is refused", "time mode" in err(lambda: quote.compute(project(friend=True, mode="time"), rates(fr))))

q = quote.compute(project(mode="time"), rates())
check("time mode has no milestones", q["milestones"] == [])
check("an addition needs an existing product", "existing" in err(lambda: quote.compute(project(mode="addition"), rates())))
check("an addition to an existing product is priced", quote.compute(project(mode="addition", existing=True), rates())["net"] == 5000)
check("an unknown mode is refused", "mode must be" in err(lambda: quote.compute(project(mode="forfait"), rates())))
check("a vision with no modules is refused", "never a vision" in err(lambda: quote.compute(project(modules=[]), rates())))
check("a module with zero days is refused", "above zero" in err(lambda: quote.compute(project(modules=[{"name": "A", "days": 0}]), rates())))
check("a duplicated module is refused", "twice" in err(lambda: quote.compute(project(modules=[{"name": "A", "days": 1}, {"name": "A", "days": 2}]), rates())))
check("an unknown kind is refused", "kind" in err(lambda: quote.compute(project(modules=[{"name": "A", "days": 1, "kind": "ai"}]), rates())))

q = quote.compute(project(), rates("  code_speedup: 2"))
check("a speed-up shortens the calendar, never the price", q["net"] == 5000 and q["target_weeks"] == 2 and q["solo_weeks"] == 2)
q = quote.compute(project(modules=[{"name": "A", "days": 10}, {"name": "B", "days": 10}]), rates("  code_speedup: 2"))
check("code days are divided by the speed-up", q["target_weeks"] == 2 and q["solo_weeks"] == 4)
check("the announced calendar adds the buffer", q["announced_weeks"] == 3)
q = quote.compute(project(modules=[{"name": "Setup", "days": 5, "kind": "fixed"},
                                   {"name": "Web", "days": 10, "track": "web"},
                                   {"name": "API", "days": 15, "track": "api"}]), rates())
check("parallel tracks take the longest, shared steps add up", q["target_weeks"] == 4)

check("an international quote needs its rate", "international" in err(lambda: quote.compute(project(currency_zone="international"), rates())))
q = quote.compute(project(currency_zone="international"), rates("  international_day_rate: 300\n  international_currency: USD"))
check("an international quote is priced in its currency", q["international"] == {"currency": "USD", "net": 3000})

# ------------------------------------------------------------ the document

q = quote.compute(project(friend=True), rates(fr + "\n  warranty_days: 30\n  maintenance_monthly: [100, 150]"))
md = quote.to_markdown(q, "en")
check("the document shows the net", "4,000 EUR" in md)
check("the document shows the discount", "Friend discount" in md and "1,000 EUR" in md)
check("the document states the floor", "Respected" in md)
check("the document has warranty and maintenance", "30 days" in md and "100 EUR to 150 EUR" in md)
fr_md = quote.to_markdown(q, "fr")
check("the French document uses French labels and spacing", "Net à payer" in fr_md and "4\u202f000 EUR" in fr_md)
check("no em dash in either document", "\u2014" not in md + fr_md)
md = quote.to_markdown(quote.compute(project(), rates()), "en")
check("a quote with no floor says so", "No floor is configured" in md)
md = quote.to_markdown(quote.compute(project(), rates("  milestones: [50, 50]")), "en")
check("two milestones are labelled signature and delivery", "Signature" in md and "Delivery" in md and "Intermediate" not in md)

# ------------------------------------------------------------ the command line

cfg = os.path.join(TMP, "cli.yaml")
with open(cfg, "w") as fh:
    fh.write(BASE.format(extra=""))
pj = os.path.join(TMP, "p.json")
with open(pj, "w") as fh:
    json.dump(project(), fh)
run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, "quote.py"), *a], capture_output=True, text=True)  # noqa: E731
res = run(pj, "--config", cfg, "--lang", "fr")
check("the command prints the document", res.returncode == 0 and "Devis : Demo" in res.stdout)
res = run(pj, "--config", os.path.join(TMP, "m.yaml"))
check("the command fails on missing rates and names them", res.returncode == 1 and "pricing.day_rate" in res.stderr)
res = run(pj, "--config", cfg, "--json")
check("the command can print the figures as JSON", res.returncode == 0 and json.loads(res.stdout)["net"] == 5000)

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
