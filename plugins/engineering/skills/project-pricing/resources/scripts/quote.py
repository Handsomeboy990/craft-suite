#!/usr/bin/env python3
"""Price a scoped project from its modules and the owner's configured rates.

    python3 quote.py <project.json> [--config PATH] [--lang en|fr] [--json]

The rates are read from the `pricing` section of the suite's configuration
(default ~/.claude/craft.config.yaml, or $CLAUDE_CONFIG_FILE), never from this
script or its skill. A required field that is missing stops the quote and is
named: a rate is never assumed.

project.json:
    {"project": "name", "mode": "fixed|time|addition", "existing": false,
     "friend": false, "currency_zone": "local|international",
     "modules": [{"name": "...", "days": 3, "kind": "code|fixed",
                  "uncertainty": "low|medium|high", "track": "optional"}]}

Every figure of the quote is computed here; nothing in the document it
prints is typed by hand.
"""

import json
import math
import os
import re
import sys

CONFIG_FILE = os.environ.get(
    "CLAUDE_CONFIG_FILE", os.path.join(os.path.expanduser("~"), ".claude", "craft.config.yaml")
)
MODES = ("fixed", "time", "addition")
KINDS = ("code", "fixed")
UNCERTAINTY = ("low", "medium", "high")
DEFAULTS = {
    "milestones": [40, 30, 30],
    "uncertainty_margins": [0, 15, 30],
    "code_speedup": 1.0,
    "calendar_buffer_weeks": 1,
    "days_per_week": 5,
}
REQUIRED = ("currency", "day_rate")


class QuoteError(ValueError):
    pass


# ------------------------------------------------------------ configuration

def _scalar(text):
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_scalar(x) for x in inner.split(",")] if inner else []
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    if text == "":
        return ""
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text


def read_pricing(path):
    """The `pricing` section of the configuration as a dict of scalars and
    inline lists. The suite's configuration is flat YAML; nothing more is read."""
    try:
        with open(path, errors="replace") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return None
    out, inside = {}, False
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if not raw.startswith((" ", "\t")):
            inside = raw.split("#", 1)[0].strip() == "pricing:"
            continue
        if not inside or ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        value = re.sub(r"\s+#.*$", "", value)
        out[key.strip()] = _scalar(value)
    return out


def _number(rates, key, positive=True):
    v = rates.get(key)
    if v in ("", None):
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise QuoteError(f"pricing.{key} must be a number, found {v!r}")
    if positive and v <= 0:
        raise QuoteError(f"pricing.{key} must be above zero")
    if not positive and v < 0:
        raise QuoteError(f"pricing.{key} cannot be negative")
    return v


def resolve_rates(raw):
    """Check the configured rates and apply the documented defaults."""
    if raw is None:
        raise QuoteError("no configuration file: write the pricing section first "
                         "(config/README.md, section pricing)")
    missing = [k for k in REQUIRED if raw.get(k) in ("", None)]
    if missing:
        raise QuoteError("pricing fields missing: " + ", ".join(f"pricing.{k}" for k in missing)
                         + "; a rate is never assumed")
    r = {"currency": str(raw["currency"]).strip()}
    r["day_rate"] = _number(raw, "day_rate")
    for key in ("friend_day_rate", "floor_day_rate", "monthly_min_income", "monthly_costs",
                "billable_days_per_month", "rounding", "warranty_days",
                "international_day_rate"):
        r[key] = _number(raw, key, positive=key != "monthly_costs")
    r["international_currency"] = str(raw.get("international_currency") or "").strip()
    r["maintenance_monthly"] = raw.get("maintenance_monthly") or None
    for key, default in DEFAULTS.items():
        value = raw.get(key)
        r[key] = default if value in ("", None) else value
    for key in ("code_speedup", "calendar_buffer_weeks", "days_per_week"):
        if isinstance(r[key], bool) or not isinstance(r[key], (int, float)) or r[key] < 0:
            raise QuoteError(f"pricing.{key} must be a non-negative number")
    if r["code_speedup"] < 1 or r["days_per_week"] <= 0:
        raise QuoteError("pricing.code_speedup must be at least 1 and pricing.days_per_week above 0")
    ms = r["milestones"]
    if (not isinstance(ms, list) or not ms or any(isinstance(x, bool) or not isinstance(x, (int, float)) or x <= 0 for x in ms)
            or abs(sum(ms) - 100) > 1e-9):
        raise QuoteError(f"pricing.milestones must be positive percentages summing to 100, found {ms!r}")
    um = r["uncertainty_margins"]
    if not isinstance(um, list) or len(um) != 3 or any(not isinstance(x, (int, float)) or x < 0 for x in um):
        raise QuoteError("pricing.uncertainty_margins must be three non-negative percentages: low, medium, high")
    r["floor"], r["floor_source"] = floor_rate(r)
    if r["floor"] is not None and r["day_rate"] < r["floor"]:
        raise QuoteError(f"pricing.day_rate {r['day_rate']} is below the floor {r['floor']} "
                         f"({r['floor_source']}): raise the rate or revisit the floor")
    return r


def floor_rate(r):
    """The day rate under which no quote goes, and where it comes from."""
    if r.get("floor_day_rate"):
        return r["floor_day_rate"], "pricing.floor_day_rate"
    inc, cost, days = r.get("monthly_min_income"), r.get("monthly_costs"), r.get("billable_days_per_month")
    if inc and days and cost is not None:
        return math.ceil((inc + cost) / days), "(monthly_min_income + monthly_costs) / billable_days_per_month"
    return None, None


# ------------------------------------------------------------ the quote

def validate(project):
    if not isinstance(project, dict):
        raise QuoteError("the project file must hold an object")
    mode = project.get("mode", "fixed")
    if mode not in MODES:
        raise QuoteError(f"mode must be one of {', '.join(MODES)}")
    if mode == "addition" and not project.get("existing"):
        raise QuoteError("mode addition prices an addition to an existing product: set existing to true")
    modules = project.get("modules")
    if not isinstance(modules, list) or not modules:
        raise QuoteError("no modules: a quote prices a scoped module list, never a vision")
    seen = set()
    for m in modules:
        if not isinstance(m, dict) or not str(m.get("name") or "").strip():
            raise QuoteError("every module needs a name")
        name = m["name"]
        if name in seen:
            raise QuoteError(f"module {name!r} is listed twice")
        seen.add(name)
        d = m.get("days")
        if isinstance(d, bool) or not isinstance(d, (int, float)) or d <= 0:
            raise QuoteError(f"module {name!r}: days must be a number above zero")
        if m.get("kind", "code") not in KINDS:
            raise QuoteError(f"module {name!r}: kind must be code or fixed")
        if m.get("uncertainty", "low") not in UNCERTAINTY:
            raise QuoteError(f"module {name!r}: uncertainty must be low, medium or high")
    if project.get("friend") and mode == "time":
        raise QuoteError("a friend price is a discount on a fixed price; in time mode, agree a day rate instead")
    return mode, modules


def _round_money(x):
    return int(math.floor(x + 0.5))


def compute(project, rates):
    mode, modules = validate(project)
    margins = dict(zip(UNCERTAINTY, rates["uncertainty_margins"]))
    rows = []
    for m in modules:
        margin = margins[m.get("uncertainty", "low")]
        quoted = round(m["days"] * (1 + margin / 100), 2)
        rows.append({"name": m["name"], "days": m["days"], "margin_pct": margin, "quoted_days": quoted,
                     "kind": m.get("kind", "code"), "track": m.get("track") or "",
                     "amount": _round_money(quoted * rates["day_rate"])})
    estimate_days = round(sum(r["days"] for r in rows), 2)
    days = round(sum(r["quoted_days"] for r in rows), 2)
    standard = sum(r["amount"] for r in rows)

    floor_total = _round_money(days * rates["floor"]) if rates["floor"] else None
    net, discount, friend_note = standard, 0, None
    if project.get("friend"):
        if floor_total is None:
            raise QuoteError("a friend price needs a floor: set pricing.floor_day_rate, or "
                             "monthly_min_income, monthly_costs and billable_days_per_month")
        rate = rates["friend_day_rate"] or rates["day_rate"]
        friend = days * rate
        step = rates["rounding"]
        if step:
            friend = math.floor(friend / step) * step
        friend = _round_money(friend)
        if friend < floor_total:
            friend = math.ceil(floor_total / step) * step if step else floor_total
            friend_note = "raised to the floor"
        net = min(friend, standard)
        discount = standard - net

    milestones = []
    if mode != "time":
        paid = 0
        for i, pct in enumerate(rates["milestones"]):
            last = i == len(rates["milestones"]) - 1
            amount = net - paid if last else _round_money(net * pct / 100)
            paid += amount
            milestones.append({"pct": pct, "amount": amount})

    speed = rates["code_speedup"]
    load = {}
    for r in rows:
        d = r["quoted_days"] / speed if r["kind"] == "code" else r["quoted_days"]
        load[r["track"]] = load.get(r["track"], 0) + d
    parallel = [v for k, v in load.items() if k]
    calendar_days = load.get("", 0) + (max(parallel) if parallel else 0)
    target_weeks = math.ceil(round(calendar_days, 6) / rates["days_per_week"])
    solo_weeks = math.ceil(round(days, 6) / rates["days_per_week"])

    intl = None
    if project.get("currency_zone") == "international":
        if not rates["international_day_rate"] or not rates["international_currency"]:
            raise QuoteError("an international quote needs pricing.international_day_rate "
                             "and pricing.international_currency")
        intl = {"currency": rates["international_currency"],
                "net": _round_money(days * rates["international_day_rate"])}

    return {
        "project": project.get("project") or "",
        "mode": mode, "friend": bool(project.get("friend")), "currency": rates["currency"],
        "day_rate": rates["day_rate"], "rows": rows, "estimate_days": estimate_days, "days": days,
        "standard": standard, "net": net, "discount": discount, "friend_note": friend_note,
        "floor_rate": rates["floor"], "floor_source": rates["floor_source"], "floor_total": floor_total,
        "milestones": milestones, "target_weeks": target_weeks,
        "announced_weeks": target_weeks + int(rates["calendar_buffer_weeks"]),
        "solo_weeks": solo_weeks, "code_speedup": speed,
        "tracks": {k: round(v, 2) for k, v in load.items() if k},
        "warranty_days": rates["warranty_days"], "maintenance_monthly": rates["maintenance_monthly"],
        "international": intl,
    }


# ------------------------------------------------------------ the document

LABELS = {
    "en": {
        "title": "Quote: {p}", "mode": "Billing mode: {m}.",
        "modes": {"fixed": "fixed price, closed scope", "time": "time and materials, billed per day worked",
                  "addition": "fixed price for an addition to an existing product"},
        "cols": "| # | Module | Estimate (days) | Margin | Quoted days | Amount |",
        "total": "Total", "standard": "Standard price ({d} days at {r})", "discount": "Friend discount",
        "net": "Net to pay", "floor_ok": "Floor ({d} days at {r}): {t}. Respected.",
        "floor_none": "No floor is configured: pricing.floor_day_rate, or the three fields it is computed from.",
        "raised": "The friend price was raised to the floor.",
        "time_note": "Time and materials at {r} a day. The total above is an estimate, not a fixed price.",
        "ms_cols": "| Milestone | % | Amount |", "ms": ["Signature, before any work", "Intermediate demo", "Delivery, code and access handed over after this payment"],
        "ms_mid": "Milestone {i}",
        "warranty": "Warranty: {n} days of bug fixes included.", "maint": "Maintenance afterwards: {lo} to {hi} a month.",
        "calendar": "Calendar: target {t} weeks, announced {a} weeks after signature and the first payment; worked alone, about {s} weeks.",
        "speed": "Code days are counted {x} times faster on the calendar, from the configured pricing.code_speedup; the price counts every human day.",
        "tracks": "Calendar load per track (working days): {t}.",
        "intl": "Billed outside the local currency zone: {n} {c}.",
        "signed": "A written, signed quote before any work.",
    },
    "fr": {
        "title": "Devis : {p}", "mode": "Mode de facturation : {m}.",
        "modes": {"fixed": "forfait, périmètre fermé", "time": "régie, facturée au jour travaillé",
                  "addition": "forfait pour un ajout à un produit existant"},
        "cols": "| # | Module | Estimation (jours) | Marge | Jours facturés | Montant |",
        "total": "Total", "standard": "Tarif standard ({d} jours à {r})", "discount": "Remise amicale",
        "net": "Net à payer", "floor_ok": "Plancher ({d} jours à {r}) : {t}. Respecté.",
        "floor_none": "Aucun plancher configuré : pricing.floor_day_rate, ou les trois champs dont il se calcule.",
        "raised": "Le prix d'ami a été relevé au plancher.",
        "time_note": "Régie à {r} par jour. Le total ci-dessus est une estimation, pas un forfait.",
        "ms_cols": "| Jalon | % | Montant |", "ms": ["Signature, avant tout travail", "Démo intermédiaire", "Livraison, code et accès remis après ce paiement"],
        "ms_mid": "Jalon {i}",
        "warranty": "Garantie : {n} jours de correction de bugs inclus.", "maint": "Maintenance ensuite : {lo} à {hi} par mois.",
        "calendar": "Calendrier : objectif {t} semaines, annoncé {a} semaines après signature et premier paiement ; seul, environ {s} semaines.",
        "speed": "Les jours de code comptent {x} fois plus vite au calendrier, selon pricing.code_speedup ; le prix compte chaque jour humain.",
        "tracks": "Charge calendaire par lot (jours ouvrés) : {t}.",
        "intl": "Facturé hors de la zone monétaire locale : {n} {c}.",
        "signed": "Un devis écrit et signé avant tout travail.",
    },
}


def money(n, currency, lang):
    s = f"{int(n):,}"
    s = s.replace(",", "\u202f") if lang == "fr" else s
    return f"{s} {currency}"


def num(x, lang):
    s = f"{x:g}"
    return s.replace(".", ",") if lang == "fr" else s


def milestone_labels(n, L):
    if n == 3:
        return L["ms"]
    return [L["ms"][0]] + [L["ms_mid"].format(i=i) for i in range(2, n)] + [L["ms"][2]] if n >= 2 else [L["ms"][2]]


def to_markdown(q, lang="en"):
    L = LABELS[lang]
    cur = q["currency"]
    out = [f"## {L['title'].format(p=q['project'] or '-')}", "", L["mode"].format(m=L["modes"][q["mode"]]), "",
           L["cols"], "|---|---|---|---|---|---|"]
    for i, r in enumerate(q["rows"], 1):
        out.append(f"| {i} | {r['name']} | {num(r['days'], lang)} | {r['margin_pct']} % "
                   f"| {num(r['quoted_days'], lang)} | {money(r['amount'], cur, lang)} |")
    out += [f"| | **{L['total']}** | **{num(q['estimate_days'], lang)}** | | **{num(q['days'], lang)}** "
            f"| **{money(q['standard'], cur, lang)}** |", ""]
    out += [f"| | {cur} |", "|---|---|",
            f"| {L['standard'].format(d=num(q['days'], lang), r=money(q['day_rate'], cur, lang))} | {money(q['standard'], cur, lang)} |"]
    if q["friend"]:
        out.append(f"| {L['discount']} | - {money(q['discount'], cur, lang)} |")
    out += [f"| **{L['net']}** | **{money(q['net'], cur, lang)}** |", ""]
    if q["floor_total"] is not None:
        out.append(L["floor_ok"].format(d=num(q["days"], lang), r=money(q["floor_rate"], cur, lang),
                                        t=money(q["floor_total"], cur, lang)))
    else:
        out.append(L["floor_none"])
    if q["friend_note"]:
        out.append(L["raised"])
    out += ["", L["signed"], ""]
    if q["mode"] == "time":
        out += [L["time_note"].format(r=money(q["day_rate"], cur, lang)), ""]
    else:
        labels = milestone_labels(len(q["milestones"]), L)
        out += [L["ms_cols"], "|---|---|---|"]
        out += [f"| {labels[i]} | {m['pct']} % | {money(m['amount'], cur, lang)} |" for i, m in enumerate(q["milestones"])]
        out.append("")
    if q["warranty_days"]:
        out.append(L["warranty"].format(n=int(q["warranty_days"])))
    mm = q["maintenance_monthly"]
    if isinstance(mm, list) and len(mm) == 2 and all(isinstance(x, (int, float)) for x in mm):
        out.append(L["maint"].format(lo=money(mm[0], cur, lang), hi=money(mm[1], cur, lang)))
    out += ["", L["calendar"].format(t=q["target_weeks"], a=q["announced_weeks"], s=q["solo_weeks"])]
    if q["code_speedup"] != 1:
        out.append(L["speed"].format(x=num(q["code_speedup"], lang)))
    if q["tracks"]:
        out.append(L["tracks"].format(t=", ".join(f"{k} {num(v, lang)}" for k, v in sorted(q["tracks"].items()))))
    if q["international"]:
        out += ["", L["intl"].format(n=money(q["international"]["net"], "", lang).strip(), c=q["international"]["currency"])]
    return "\n".join(out)


def main(argv):
    args, opts, i = [], {"--config": CONFIG_FILE, "--lang": "en"}, 0
    flags = set()
    while i < len(argv):
        a = argv[i]
        if a in ("--config", "--lang") and i + 1 < len(argv):
            opts[a] = argv[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            flags.add(a)
        else:
            args.append(a)
        i += 1
    if len(args) != 1 or opts["--lang"] not in LABELS:
        print("usage: quote.py <project.json> [--config PATH] [--lang en|fr] [--json]", file=sys.stderr)
        return 2
    try:
        with open(args[0]) as fh:
            project = json.load(fh)
    except (OSError, ValueError) as e:
        print(f"error: the project file cannot be read: {e}", file=sys.stderr)
        return 2
    try:
        q = compute(project, resolve_rates(read_pricing(opts["--config"])))
    except QuoteError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(json.dumps(q, indent=1, ensure_ascii=False) if "--json" in flags else to_markdown(q, opts["--lang"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
