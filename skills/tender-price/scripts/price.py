#!/usr/bin/env python3
"""Work out a tender price from tender.json. Usage: price.py tender.json --out folder"""
import argparse
import json
import math
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

import rates

ROOT = rates.ROOT
WEIGHTS = {"EI": (3, 4, 6), "EO": (4, 5, 7), "EQ": (3, 4, 6), "ILF": (7, 10, 15), "EIF": (5, 7, 10)}
TYPES = {"EI": "Input form", "EO": "Report", "EQ": "Search or view", "ILF": "Internal data", "EIF": "Outside system"}
SIZES = ("Low", "Medium", "High")
CHANCE = {"low": 0.1, "medium": 0.3, "high": 0.5}
# Share of a new function's size when an existing system is changed (Brazil SISP guide 3.0, 2026)
WORK = {"new": 1, "change_own": 0.63, "change_other": 0.84, "remove": 0.5}
# JDN circular 1/2025: 10 hours a point. JDN price catalogue 2.2, example A: RM2,439,191 for 3,311 days
AGENCY_HOURS, AGENCY_DAY = 10, 2439191 / 3311
ONE = {"days": "day", "months": "month", "sessions": "session", "trips": "trip", "units": "unit", "sets": "set", "users": "user",
       "licences": "licence", "tests": "test", "hours": "hour", "people": "person"}
# Fixed words in the client quotation
WORDS = {
    "en": {"draft": "DRAFT, OUR FIGURES ARE NOT CONFIRMED. NOT FOR SENDING", "title": "Quotation", "from": "From", "company": "[YOUR COMPANY]", "to": "To", "client": "[CLIENT]",
           "number": "Quotation number: [NUMBER]", "date": "Date: [DATE]", "valid": "Valid for {} days",
           "heads": ("No.", "Item", "Quantity", "Amount, RM"), "build": "System design, build and testing", "system": "1 system", "days": "days",
           "net": "Price before SST", "tax": "SST {}%", "part": " on taxable items", "total": "Total", "assumes": "This price assumes",
           "page": "tender page", "change": "If the actual need is different, we will confirm the change in price before starting that work.",
           "untaxed": "No SST is charged on", "terms": "Terms", "with": "Optional functions included", "without": "Optional functions not included",
           "sign": "Approved by: ______________________", "position": "Name and position:"},
    # Not "SST" in Malay, because in perolehan that also means Surat Setuju Terima
    "ms": {"draft": "DRAF, KADAR BELUM DISAHKAN. BUKAN UNTUK DIHANTAR", "title": "Sebut Harga", "from": "Daripada", "company": "[NAMA SYARIKAT]", "to": "Kepada", "client": "[PELANGGAN]",
           "number": "Nombor sebut harga: [NOMBOR]", "date": "Tarikh: [TARIKH]", "valid": "Sah selama {} hari",
           "heads": ("Bil.", "Perkara", "Kuantiti", "Jumlah, RM"), "build": "Reka bentuk, pembangunan dan pengujian sistem", "system": "1 sistem", "days": "hari",
           "net": "Harga sebelum cukai perkhidmatan", "tax": "Cukai perkhidmatan {}%", "part": " atas item bercukai", "total": "Jumlah keseluruhan",
           "assumes": "Andaian bagi harga ini", "page": "muka surat",
           "change": "Jika keperluan sebenar berbeza, kami akan mengesahkan perubahan harga sebelum memulakan kerja tersebut.",
           "untaxed": "Cukai perkhidmatan tidak dikenakan ke atas", "terms": "Terma", "with": "Fungsi pilihan yang termasuk", "without": "Fungsi pilihan yang tidak termasuk",
           "sign": "Diluluskan oleh: ______________________", "position": "Nama dan jawatan:"},
}


class InputError(Exception):
    pass


def amount(qty, unit):
    return f"{qty:g} {ONE.get(unit, unit) if qty == 1 else unit}".strip()


def day(value, label):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise InputError(f"{label}: must be a date like 2027-01-20, got {value!r}") from None


def number(value, label, low=0, high=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise InputError(f"{label}: must be a number, got {value!r}")
    if value < low or (high is not None and value > high):
        limit = f"{low} or more" if high is None else f"from {low} to {high}"
        raise InputError(f"{label}: must be {limit}, got {value}")
    return value


def size_of(f):
    """0 low, 1 medium, 2 high. Without counts, use the standard early estimate."""
    kind, files, fields = f["type"], f.get("files"), f.get("fields")
    is_data = kind in ("ILF", "EIF")
    if files is None and fields is None:
        return 0 if is_data else 1
    if files is None or fields is None:
        raise InputError(f"{f['name']}: give both files and fields, or neither")
    number(files, f"{f['name']} files")
    number(fields, f"{f['name']} fields")
    middle = 2 if kind == "EI" else 5 if is_data else 3
    limits = (19, 50) if is_data else (4, 15) if kind == "EI" else (5, 19)
    row = 0 if files <= 1 else 1 if files <= middle else 2
    col = 0 if fields <= limits[0] else 1 if fields <= limits[1] else 2
    return ((0, 0, 1), (0, 1, 2), (1, 2, 2))[row][col]


def kind_of(f):
    return TYPES[f["type"]] + {"new": "", "change_own": ", change", "change_other": ", change", "remove": ", remove"}[f.get("work", "new")]


def points_of(f):
    return WEIGHTS[f["type"]][size_of(f)] * WORK[f.get("work", "new")]


def check(t, s):
    if not str(t.get("name", "")).strip():
        raise InputError("name: missing")
    if not t.get("functions") and not t.get("costs"):
        raise InputError("functions and costs: both lists are empty, so there is nothing to price")
    for i, f in enumerate(t.get("functions", []), 1):
        if not str(f.get("name", "")).strip():
            raise InputError(f"function {i}: name is missing")
        if f.get("type") not in WEIGHTS:
            raise InputError(f"{f['name']}: type must be one of {', '.join(WEIGHTS)}")
        if f.get("work", "new") not in WORK:
            raise InputError(f"{f['name']}: work must be one of {', '.join(WORK)}")
        if not isinstance(f.get("required", True), bool):
            raise InputError(f"{f['name']}: required must be true or false")
        if f.get("bigger"):
            number(f["bigger"].get("points"), f"{f['name']} bigger points")
    if not isinstance(t.get("confirmed", False), bool):
        raise InputError("confirmed: must be true or false")
    if t.get("scope", "full") not in ("full", "required"):
        raise InputError("scope: must be full or required")
    for key in ("accept_over_budget", "budget_before_sst"):
        if not isinstance(t.get(key, False), bool):
            raise InputError(f"{key}: must be true or false")
    for key in ("budget", "price", "margin", "duration_months", "build_months"):
        if t.get(key) is not None:
            number(t[key], key)
    if t.get("closing"):
        day(t["closing"], "closing")
    if t.get("language", "en") not in WORDS:
        raise InputError(f"language: must be {' or '.join(WORDS)}")
    check_contract(t)
    for x in t.get("costs", []):
        check_bigger(x)
    for x in t.get("similar", []):
        number(x.get("price"), f"similar {x.get('name')} price", 1)
        if not x.get("name") or not x.get("source") or not x.get("year"):
            raise InputError(f"similar {x.get('name')}: give the name, year and source, so a person can check it")
    if t.get("factors") is not None:
        if len(t["factors"]) != 14:
            raise InputError("factors: give all 14, or leave it out")
        for n in t["factors"]:
            number(n, "factors", 0, 5)
    for r in read_risks(t, s):
        if r.get("chance") not in CHANCE:
            raise InputError(f"risk {r.get('name')}: chance must be low, medium or high")
        number(r.get("cost"), f"risk {r.get('name')} cost")
    for key, value in s.items():
        if key.endswith("_percent") or key in ("days_client_pays_late", "loan_interest_percent"):
            number(value, f"settings {key}")
    for key in ("hours_per_point", "hours_per_day", "fast_hours_per_point", "slow_hours_per_point"):
        if key in s and number(s[key], f"settings {key}") == 0:
            raise InputError(f"settings {key}: must be more than 0")
    if abs(sum(x["share"] for x in s["stages"].values()) - 100) > 0.01:
        raise InputError("settings stages: shares must add up to 100")
    for name, stage in s["stages"].items():
        if abs(sum(stage.get(r, 0) for r in s["day_cost"]) - 100) > 0.01:
            raise InputError(f"settings stage {name}: roles must add up to 100")
    for role, cost in s["day_cost"].items():
        number(cost, f"settings day cost {role}")


def check_bigger(x):
    """A bigger answer that the calculator would ignore must not pass as a price rise of zero."""
    allowed = {"answer", "points", "qty", "days_each" if x.get("role") else "rate"}
    unknown = set(x.get("bigger") or {}) - allowed
    if unknown:
        raise InputError(f"{x.get('name') or x.get('item')}: bigger cannot use {', '.join(sorted(unknown))}. Use {', '.join(sorted(allowed))}")


def check_contract(t):
    k = t.get("contract") or {}
    unknown = set(k) - {"eperolehan", "payments", "bond_months", "bond_percent", "stamp_duty"}
    if unknown:
        raise InputError(f"contract: {', '.join(sorted(unknown))} is not known")
    if k.get("eperolehan") not in (None, "once", "payments"):
        raise InputError("contract eperolehan: must be once or payments")
    if k.get("eperolehan") == "payments":
        number(k.get("payments"), "contract payments", 1)
    for key in ("bond_months", "bond_percent"):
        if k.get(key) is not None:
            number(k[key], f"contract {key}")
    if not isinstance(k.get("stamp_duty", False), bool):
        raise InputError("contract stamp_duty: must be true or false")
    if k.get("bond_months") and any(c.get("item") == "bond" for c in t.get("costs", [])):
        raise InputError("The bond is counted twice. Use contract bond_months, or the bond cost item, not both")


def contract_charges(net, tax, t, s):
    """Fees that depend on the price itself. Rates from Treasury circulars PK 5.1 (4.2.3) and PK 4.2 (9.23.8)."""
    k, rows = t.get("contract") or {}, []
    if k.get("eperolehan") == "once":
        rows.append(("ePerolehan fee", min(net * 0.008, 9600), "0.8% of price before SST, at most RM9,600"))
    elif k.get("eperolehan") == "payments":
        rows.append(("ePerolehan fee", min(net * 0.004, 4800 * k["payments"]), "0.4% of each payment, at most RM4,800 each"))
    if k.get("bond_months"):
        years = (t.get("duration_months") or 0) / 12
        own = k.get("bond_percent")  # stated in the tender, so it is taken on the whole contract
        value = net / years if years >= 2 and own is None else net  # by the circular, from two years on it follows one year's value
        percent = own if own is not None else 0 if net <= 200000 else 2.5 if value <= 500000 else 5
        fee = s.get("bond_fee_percent", 0)
        rows.append(("Performance bond, bank fee", value * percent / 100 * fee / 100 * k["bond_months"] / 12,
                     f"Bond of {rm(value * percent / 100)} for {k['bond_months']:g} months at {fee:g}% a year"))
    if k.get("stamp_duty"):
        rows.append(("Stamp duty", net * tax * s.get("stamp_duty_percent", 0) / 100, f"{s.get('stamp_duty_percent', 0):g}% of price with SST"))
    return rows


def add_charges(base, tax, t, s):
    """Smallest price before SST that still leaves `base` after the fees that depend on it."""
    net = base
    for _ in range(200):
        new = base + sum(r[1] for r in contract_charges(net, tax, t, s))
        if new - net < 0.001:
            return new
        net = new
    raise InputError("contract: the fees are too high to work out a price")


def read_risks(t, s):
    rows = []
    for r in t.get("risks", []):
        if r.get("item"):
            if r["item"] not in s["risk_items"]:
                raise InputError(f"risk item {r['item']}: not in the rates file. Known: {', '.join(s['risk_items'])}")
            # Settings win, so two readings of one tender set aside the same amount
            r = {**r, **s["risk_items"][r["item"]]}
            if "days" in r:
                r["cost"] = r["days"] * penalty_a_day(r, t)
        rows.append(r)
    return rows


def penalty_a_day(r, t):
    if r.get("penalty_percent_a_year") is None:
        return number(r.get("penalty_per_day"), f"risk {r['name']} penalty_per_day")
    if not t.get("budget"):
        raise InputError(f"risk {r['name']}: penalty_percent_a_year needs the client budget. Without it, give penalty_per_day")
    return number(r["penalty_percent_a_year"], f"risk {r['name']} penalty_percent_a_year") / 100 * t["budget"] / 365


def read_costs(t, s, change=None):
    """change is (position, new values), used to price a bigger answer."""
    rows = []
    for i, c in enumerate(t.get("costs", [])):
        if change and change[0] == i:
            c = {**c, **change[1]}
        base = {}
        if c.get("item"):
            if c["item"] not in s["cost_items"]:
                raise InputError(f"cost item {c['item']}: not in the rates file. Known: {', '.join(s['cost_items'])}")
            base = s["cost_items"][c["item"]]
        x = {**base, **c}
        if not x.get("name"):
            raise InputError("cost: name is missing")
        if x.get("role"):  # our own people, charged by the day
            if x["role"] not in s["day_cost"]:
                raise InputError(f"{x['name']}: role must be one of {', '.join(s['day_cost'])}")
            x["rate"] = s["day_cost"][x["role"]] * number(x.get("days_each", 1), f"{x['name']} days_each")
            x["unit"] = x.get("unit") or WORDS[t.get("language", "en")]["days"]
        if x.get("quote_until"):
            day(x["quote_until"], f"{x['name']} quote_until")
        if not isinstance(x.get("sst", True), bool):
            raise InputError(f"{x['name']}: sst must be true or false")
        if x.get("profit_percent") is not None:
            number(x["profit_percent"], f"{x['name']} profit_percent")
        number(x.get("qty"), f"{x['name']} qty")
        rate = x.get("rate")
        total = 0
        if rate is not None:
            number(rate, f"{x['name']} rate")
            total = x["qty"] * rate
            if x.get("monthly"):
                rise = 1 + s["yearly_price_rise_percent"] / 100
                start = number(x.get("start_month", 1), f"{x['name']} start_month", 1)
                if int(start) != start or int(x["qty"]) != x["qty"]:
                    raise InputError(f"{x['name']}: months must be whole numbers")
                total = sum(rate * rise ** ((int(start) - 1 + m) // 12) for m in range(int(x["qty"])))
        rows.append({"name": x["name"], "qty": x["qty"], "unit": x.get("unit", ""), "rate": rate,
                     "monthly": bool(x.get("monthly")), "page": x.get("page", ""), "total": total, "sst": x.get("sst", True), "profit_percent": x.get("profit_percent"),
                     "source": x.get("source", ""), "quote_until": x.get("quote_until"), "role": x.get("role"),
                     "question": x.get("question"), "answer": x.get("answer", ""), "bigger": x.get("bigger") or {}})
    return rows


def team_speed(s, past):
    """Own average from three finished projects, otherwise the figures in the rates."""
    done = [(p["points"], p["hours"]) for p in past if p.get("points") and p.get("hours")]
    if len(done) >= 3:
        each = [h / p for p, h in done]
        return {"hours": sum(h for _, h in done) / sum(p for p, _ in done), "fast": min(each), "slow": max(each), "own": True,
                "source": f"your {len(done)} finished projects"}
    return {"hours": s["hours_per_point"], "fast": s.get("fast_hours_per_point"), "slow": s.get("slow_hours_per_point"), "own": False,
            "source": f"the rates file, not your own projects ({len(done)} of 3 finished projects entered)"}


def work_out(t, s, speed, scope=None, margin=None, extra=0, use_price=False, hours=None, change=None):
    scope = scope or t.get("scope", "full")
    fns = [f for f in t.get("functions", []) if scope == "full" or f.get("required", True)]
    raw = sum(points_of(f) for f in fns) + extra
    adjust = 0.65 + (sum(t["factors"]) if t.get("factors") else 35) / 100
    points = raw * adjust
    per_point = hours or speed["hours"]
    days = points * per_point / s["hours_per_day"]
    stages = {n: {"days": days * x["share"] / 100,
                  "roles": {r: days * x["share"] / 100 * x.get(r, 0) / 100 for r in s["day_cost"]}}
              for n, x in s["stages"].items()}
    roles = {}
    for r, cost in s["day_cost"].items():
        d = sum(x["roles"][r] for x in stages.values())
        roles[r] = {"days": d, "rate": cost, "cost": d * cost}
    build = sum(r["cost"] for r in roles.values())
    warranty = build * s["warranty_fix_percent"] / 100
    costs = read_costs(t, s, change)
    once = sum(c["total"] for c in costs if not c["monthly"])
    monthly = sum(c["total"] for c in costs if c["monthly"])
    direct = build + warranty + once + monthly
    overhead = direct * s["overhead_percent"] / 100
    waiting = (build + once) * s["days_client_pays_late"] / 365 * s["loan_interest_percent"] / 100
    risks = [{**r, "added": CHANCE[r["chance"]] * r["cost"]} for r in read_risks(t, s)]
    risk = sum(r["added"] for r in risks)
    core = direct + overhead + waiting + risk
    margin = margin if margin is not None else t["margin"] if t.get("margin") is not None else s["profit_percent"]
    over = 1 + s["overhead_percent"] / 100
    # Each client row carries its own overhead and profit. Rows with their own profit are easy to compare with shop
    # prices, so risk and waiting go on the other rows
    shares = [x["total"] * over * (1 + (margin if x["profit_percent"] is None else x["profit_percent"]) / 100) for x in costs]
    build_share = (build + warranty) * over * (1 + margin / 100)
    rest = build_share + sum(v for v, x in zip(shares, costs) if x["profit_percent"] is None)
    lift = 1 + (waiting + risk) * (1 + margin / 100) / rest if rest else 1
    build_share *= lift
    shares = [v * lift if x["profit_percent"] is None else v for v, x in zip(shares, costs)]
    whole = build_share + sum(shares) or 1
    taxed = (build_share + sum(v for v, x in zip(shares, costs) if x["sst"])) / whole
    tax = 1 + s["sst_percent"] / 100 * taxed
    special = sum(x["total"] * over * (x["profit_percent"] - margin) / 100 for x in costs if x["profit_percent"] is not None)
    net = add_charges(core * (1 + margin / 100) + special, tax, t, s)
    price = net * tax
    if use_price and t.get("price") is not None:
        price = t["price"]
        net = price / tax
    charges = contract_charges(net, tax, t, s)
    cost = core + sum(r[1] for r in charges)
    build_cost = build_share / (1 + margin / 100) + sum(r[1] for r in charges) * build_share / whole
    return dict(build_name=t.get("build_name") or WORDS[t.get("language", "en")]["build"], scope=scope, functions=fns, raw=raw, adjust=adjust, points=points, per_point=per_point, days=days,
                stages=stages, roles=roles, build=build, warranty=warranty, costs=costs, once=once, monthly=monthly,
                direct=direct, overhead=overhead, waiting=waiting, risks=risks, risk=risk, core=core, charges=charges, cost=cost, margin=margin,
                shares=[v / whole for v in shares], taxed=taxed, compare=net if t.get("budget_before_sst") else price,
                build_cost=build_cost, lowest=add_charges(core, tax, t, s) * tax, price=price, net=net, sst=price - net, profit=net - cost)


def rm(n):
    n = round(n)
    return ("-" if n < 0 else "") + f"RM{abs(n):,}"


def second_opinion(t, s, c):
    """What the agency's own method gives for the same list, before SST. JDN catalogue 2.2 allows 10% either way."""
    if not c["functions"]:
        return None
    days = c["points"] * AGENCY_HOURS / 8
    work = days * AGENCY_DAY
    other = (c["once"] + c["monthly"]) * (1 + s["overhead_percent"] / 100) * (1 + s["profit_percent"] / 100)
    middle = work + other
    gap = c["net"] / middle - 1
    # More than 30% under the estimate is India's 2026 line for asking a bidder to explain a low price
    says = "looks low, be ready to explain it" if gap < -0.3 else "looks high, be ready to defend it" if gap > 0.1 else "looks reasonable"
    return dict(days=days, work=work, other=other, low=middle * 0.9, middle=middle, high=middle * 1.1, gap=gap, says=says)


def timing(t, c):
    """Normal time is 3 x cube root of staff-months (McConnell), with 19 working days in a staff-month (COCOMO II)."""
    effort = c["days"] / 19
    if effort < 3:
        return None
    normal, given = 3 * effort ** (1 / 3), t.get("build_months")
    return dict(normal=normal, given=given, people=effort / (given or normal), rushed=bool(given) and given < normal * 0.85)


def similar_awards(t, c):
    rows = sorted(t.get("similar", []), key=lambda x: x["price"])
    if not rows:
        return None
    n = len(rows)
    middle = (rows[(n - 1) // 2]["price"] + rows[n // 2]["price"]) / 2
    return dict(rows=rows, low=rows[0]["price"], middle=middle, high=rows[-1]["price"])


def what_fits(t, s, speed, budget):
    """When no option fits the budget: the work speed that would, or None when the other costs leave no real room."""
    least = s["lowest_profit_percent"]
    without = work_out({**t, "functions": []}, s, speed, margin=least)
    now = work_out(t, s, speed, margin=least)["compare"]
    hours = speed["hours"] * (budget - without["compare"]) / (now - without["compare"])
    biggest = sorted((x for x in without["costs"] if x["total"]), key=lambda x: -x["total"])[:3]
    return dict(hours=hours if hours >= 1 else None, without_build=without["compare"], biggest=biggest)


def assess(t, s, speed):
    c = work_out(t, s, speed, use_price=True)
    budget = t.get("budget")
    options = []
    seen = set()
    for scope, label in (("full", "All functions" if t.get("functions") else "Everything"), ("required", "Required functions only")):
        normal, least = s["profit_percent"], s["lowest_profit_percent"]
        inside = lambda m: budget is None or round(work_out(t, s, speed, scope=scope, margin=m)["compare"]) <= budget
        margins = [normal, least]
        if not inside(normal) and inside(least):  # add the highest profit, in half percents, that still fits the budget
            margins[1:1] = [m / 2 for m in range(math.ceil(normal * 2) - 1, math.floor(least * 2), -1) if inside(m / 2)][:1]
        for m in margins:
            o = work_out(t, s, speed, scope=scope, margin=m)
            key = (len(o["functions"]), m)
            if key not in seen:
                seen.add(key)
                options.append({"name": f"{label}, {m:g}% profit", "scope": scope, "margin": m, "price": o["price"],
                                "profit": o["profit"], "days": o["days"], "compare": o["compare"]})
    fits = [o for o in options if budget is None or round(o["compare"]) <= budget]
    # Most profit that still fits. On equal profit the fuller scope comes first in the list.
    best = max(fits, key=lambda o: o["profit"]) if fits else None
    low = round(c["price"]) < round(c["lowest"])
    high = budget is not None and round(c["compare"]) > budget
    missing = [x["name"] for x in c["costs"] if x["rate"] is None]
    thin = c["profit"] < c["core"] * s["lowest_profit_percent"] / 100 - 0.5
    wait = ("Get the missing prices first" if missing else
            "Do not quote yet. Have the list and the answers confirmed first" if not t.get("confirmed") else
            "Do not quote yet. Confirm the company figures first" if s.get("sample_rates") else None)
    if low:
        verdict = f"TOO LOW. You would lose {rm(-c['profit'])}"
    elif high:
        verdict = f"OVER BUDGET by {rm(c['compare'] - budget)}"
    elif thin:
        verdict = f"THIN PROFIT. {rm(c['profit'])} is under your {s['lowest_profit_percent']:g}% minimum"
    elif budget is None:
        verdict = "Covers cost. Client budget unknown"
    else:
        verdict = f"{'' if wait else 'SAFE. '}{rm(budget - c['compare'])} under budget{', first estimate only' if wait and not missing else ''}"
    if missing:
        verdict = f"INCOMPLETE. No price yet for {', '.join(missing)}, so the real price is higher. So far: {verdict}"
    accepted = high and t.get("accept_over_budget")
    if accepted:
        verdict += ", accepted by you"
    if accepted and not (low or thin):
        advice = wait or f"Quote {rm(c['price'])} as you decided. If the budget is a fixed ceiling, the agency may reject it"
    elif not (low or high or thin):
        tested = f"{rm(c['price'])} is the price you tested. It covers full cost and your minimum profit"
        advice = tested if t.get("price") is not None and not missing else wait or f"Quote {rm(c['price'])}"
    elif best is None:
        advice = (f"No option keeps your {s['lowest_profit_percent']:g}% minimum profit inside this budget. "
                  "Check the list for anything counted too big. If it is right, ask the agency to cut scope, or do not bid")
    else:
        advice = f"{best['name']}: {rm(best['price'])}, profit {rm(best['profit'])}"
    base = work_out(t, s, speed)
    questions = [{"function": f["name"], "page": f.get("question_page", f.get("page", "")), "question": f["question"], "answer": f.get("answer", ""),
                  "bigger": f.get("bigger", {}).get("answer", ""),
                  "extra": work_out(t, s, speed, extra=f.get("bigger", {}).get("points", 0))["price"] - base["price"]}
                 for f in c["functions"] if f.get("question")]
    questions += [{"function": x["name"], "page": x["page"], "question": x["question"], "answer": x["answer"],
                   "bigger": x["bigger"].get("answer", ""),
                   "extra": None if x["rate"] is None else  # unknown until the price is known
                            work_out(t, s, speed, extra=number(x["bigger"].get("points", 0), f"{x['name']} bigger points"),
                                     change=(i, {k: v for k, v in x["bigger"].items() if k in ("qty", "rate", "days_each")}))["price"] - base["price"]}
                  for i, x in enumerate(c["costs"]) if x["question"]]
    over = 1 + s["overhead_percent"] / 100
    own = sum(x["total"] for x in c["costs"] if x["role"])
    bought = sum(x["total"] for x in c["costs"] if not x["role"] and not x["monthly"])
    wrong = [("Build takes 20% longer", (c["build"] + c["warranty"]) * 0.2 * over),
             ("Team cost rises 10%", (c["build"] + c["warranty"] + own) * 0.1 * over),
             ("Every listed risk happens", sum(r["cost"] for r in c["risks"]) - c["risk"]),
             ("Things we buy cost 10% more", bought * 0.1 * over),
             ("Monthly costs rise 50%", c["monthly"] * 0.5 * over)]
    wrong = [w for w in wrong if w[1] > 0]
    blocks = []
    if not t.get("confirmed"):
        blocks.append("The function list, costs and answers are not confirmed yet")
    if missing:
        blocks.append("No price for: " + ", ".join(missing))
    if low:
        blocks.append("The price is below break-even")
    if high and not t.get("accept_over_budget"):
        blocks.append("The price is over the client budget")
    if any(q["answer"] == "" for q in questions):
        blocks.append("An unclear point has no answer to price with")
    warnings = []
    if s.get("sample_rates"):
        warnings.append(("Your company figures are not confirmed yet" if s.get("own_rates") else "The company figures are the defaults that come with this skill, not confirmed yet")
                        + ". Confirm them or give new ones before this price goes to a client")
    if c["functions"] and not speed.get("own", speed["fast"] is not None):
        warnings.append(f"Work speed is {speed['hours']:g} hours a point from {speed['source']}. Your team may be faster or slower")
    if not c["risks"]:
        warnings.append("No risks listed, so nothing is set aside for them")
    if budget is None:
        warnings.append("Client budget not entered, so the price was not checked against it")
    elif t.get("budget_before_sst") is None and c["sst"] > 0.5:
        warnings.append("The budget is compared with the price including SST. Agencies compare service prices without it (PK 1.13), so ask which one the budget means")
    span = None
    if c["functions"] and speed["fast"] and speed["slow"]:
        ends = [work_out(t, s, speed, hours=speed[k]) for k in ("fast", "slow")]
        span = dict(low=ends[0]["price"], high=ends[1]["price"], slow_profit=c["net"] - ends[1]["cost"])
        if span["slow_profit"] < 0:
            warnings.append(f"If the team needs {speed['slow']:g} hours a point, this price loses {rm(-span['slow_profit'])}")
        if budget is not None and not high and round(ends[1]["compare"]) > budget:
            warnings.append(f"Priced for a slow team, this job would be {rm(ends[1]['compare'] - budget)} over the client budget")
    if t.get("closing"):
        ends = day(t["closing"], "closing") + timedelta(days=t.get("valid_days") or 90)
        warnings += [f"The supplier price for {x['name']} ends on {x['quote_until']}, before our quotation ends on {ends}. Ask for a longer one"
                     for x in c["costs"] if x["quote_until"] and day(x["quote_until"], x["name"]) < ends]
    time = timing(t, c)
    if time and time["rushed"]:
        warnings.append(f"The time given is {time['given']:g} months. Work of this size normally takes about {time['normal']:.0f}, and rushing costs more")
    fit = what_fits(t, s, speed, budget) if best is None and c["functions"] else None
    return c, dict(verdict=verdict, advice=advice, options=options, fit=fit, questions=questions, wrong=wrong, blocks=blocks, warnings=warnings,
                   floor=work_out(t, s, speed, margin=s["lowest_profit_percent"])["price"], span=span, second=second_opinion(t, s, c), time=time, similar=similar_awards(t, c))


def quote_rows(c, words=WORDS["en"]):
    """Client rows. Overhead, risk and profit are spread, and the rows add up to the total exactly."""
    rows = [(x["name"], amount(x["qty"], x["unit"]), round(c["net"] * v)) for x, v in zip(c["costs"], c["shares"]) if x["total"]]
    total, net = round(c["price"]), round(c["net"])
    left = net - sum(r[2] for r in rows)
    if c["functions"]:
        rows = [(c["build_name"], words["system"], left)] + rows
    elif rows and left:  # rounding only
        rows[-1] = (*rows[-1][:2], rows[-1][2] + left)
    return rows, net, total - net, total


def split(total, weights):
    """Whole amounts in proportion to the weights. They add up to the total exactly."""
    whole, run, done, out = sum(weights), 0, 0, []
    for w in weights:
        run += w
        upto = round(total * run / whole)
        out.append(upto - done)
        done = upto
    return out


def by_feature(c):
    """Each feature's days, cost and price, shared by size. The prices add up to the system line in the quotation."""
    if not c["functions"]:
        return []
    points = [points_of(f) for f in c["functions"]]
    rows, whole, tax, _ = quote_rows(c)
    net = rows[0][2]
    money = zip(split(round(c["build"]), points), split(round(c["build_cost"]), points),
                split(net, points), split(round(tax * net / (whole * c["taxed"])), points))
    return [{"module": f.get("module") or "Other", "name": f["name"] + ("" if f.get("required", True) else " (optional)"), "points": p,
             "days": c["days"] * p / sum(points), "roles": {r: x["days"] * p / sum(points) for r, x in c["roles"].items()},
             "build": build, "cost": cost, "profit": before - cost, "net": before, "price": before + sst}
            for f, p, (build, cost, before, sst) in zip(c["functions"], points, money)]


def by_module(features):
    groups = {}
    for f in features:
        groups.setdefault(f["module"], []).append(f)
    add = lambda rows, k: sum(x[k] for x in rows)
    return [{"module": m, "count": len(rows), **{k: add(rows, k) for k in ("points", "days", "build", "cost", "profit", "net", "price")},
             "roles": {r: sum(x["roles"][r] for x in rows) for r in rows[0]["roles"]}} for m, rows in groups.items()]


def total_of(features):
    return by_module([{**f, "module": "Total"} for f in features])[0]


def write_excel(path, t, s, speed, c, a):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    wb.remove(wb.active)

    def sheet(name, widths, rows, note=""):
        ws = wb.create_sheet(name)
        ws.append([name + (". " + note if note else "")])
        ws["A1"].font = Font(bold=True, size=14)
        ws.append([])
        for r in rows:
            head = r and r[0] == "#"
            ws.append(list(r[1:]) if head else list(r))
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"  # tender text must never run as an Excel formula
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"
                elif isinstance(cell.value, int):
                    cell.number_format = "#,##0"
                if head:
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill("solid", fgColor="DDECF9")
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        return ws

    r0 = lambda n: int(round(n))
    pc = lambda k: f"{s[k]:g}%"
    price = [("#", "Result", "Amount, RM", ""),
             ("Price with SST", r0(c["price"]), a["verdict"]), ("Price before SST", r0(c["net"]), "Agencies compare service prices without SST"),
             ("Break-even price with SST", r0(c["lowest"]), "Full cost plus SST, no profit. Below this you lose money"),
             ("Price at your minimum profit, with SST", r0(a["floor"]), f"{s['lowest_profit_percent']:g}% profit. Try not to go below this"),
             ("Client budget", t.get("budget") if t.get("budget") is not None else "Not known", "Before SST" if t.get("budget_before_sst") else "Taken as including SST" if t.get("budget") is not None else ""),
             ("Profit", r0(c["profit"]), f"{c['profit'] / c['net'] * 100:.1f}% of price before SST" if c["net"] else ""),
             ("Recommended", "", a["advice"]), (),
             ("#", "Step", "Amount, RM", "How it is worked out"),
             ("Build team", r0(c["build"]), f"{c['days']:.1f} man-days, see Effort"),
             ("Warranty fixes", r0(c["warranty"]), f"Build team x {pc('warranty_fix_percent')}"),
             ("One-time costs", r0(c["once"]), "See Costs and risks"), ("Monthly costs", r0(c["monthly"]), "See Costs and risks"),
             ("Direct cost", r0(c["direct"]), "Sum of the four lines above"),
             ("Overhead", r0(c["overhead"]), f"Direct cost x {pc('overhead_percent')}"),
             ("Waiting for payment", r0(c["waiting"]), f"(Build team + one-time) x {s['days_client_pays_late']:g} / 365 days x {pc('loan_interest_percent')}"),
             ("Risk allowance", r0(c["risk"]), "Each risk's cost x its chance"),
             *[(n, r0(v), how) for n, v, how in c["charges"]],
             ("Full cost", r0(c["cost"]), "Direct + overhead + waiting + risk" + (" + contract charges" if c["charges"] else "")),
             ("Profit", r0(c["profit"]), "Your chosen price before SST - full cost" if t.get("price") is not None else f"{c['margin']:g}% of full cost" + (" before contract charges" if c["charges"] else "")
              + (", except lines with their own profit" if any(x["profit_percent"] is not None for x in c["costs"]) else "")),
             ("Price before SST", r0(c["net"]), "Full cost + profit"), ("SST", r0(c["sst"]), pc("sst_percent") + ("" if c["taxed"] > 0.9999 else f" on {c['taxed'] * 100:.0f}% of the price, the rest has no SST")),
             ("Price with SST", r0(c["price"]), "")]
    if a["warnings"] or a["blocks"]:
        price += [(), ("#", "Check before use", "", "")] + [(w, "", "") for w in a["blocks"] + a["warnings"]]
    ws = sheet("Price", (44, 18, 70), price, "Internal, do not send to the client")
    ws["B4"].font = Font(bold=True, size=14)
    names = list(s["day_cost"])
    features = by_feature(c)
    if features:
        heads = ("Points", "Days", "Build team, RM", "Full cost, RM", "Profit, RM", "Price before SST, RM", "Price with SST, RM", *[f"{r}, days" for r in names])
        line = lambda x: (x["points"], round(x["days"], 1), x["build"], x["cost"], x["profit"], x["net"], x["price"], *[round(x["roles"][r], 1) for r in names])
        modules, total = by_module(features), total_of(features)
        rows = [("#", "Module", "Features", *heads)] + [(m["module"], m["count"], *line(m)) for m in modules + [total]]
        rows += [(), ("#", "Module", "Feature", *heads)] + [(f["module"], f["name"], *line(f)) for m in modules for f in features if f["module"] == m["module"]]
        rows += [("Total", "", *line(total)), (),
                 ("Days and money are shared by size, so features of the same size cost the same, give or take RM1 for rounding.",),
                 ("Full cost is the build team plus its share of warranty, overhead, waiting for payment, risk and fees.",),
                 ("Training, hosting and other items are priced on their own, see Costs and risks.",)]
        sheet("Modules", (30, 36, 9, 9, 13, 13, 12, 14, 14, *[13] * len(names)), rows, "What each module and feature costs us and sells for")
    rows = [("#", "Module", "Function", "Type", "Size", "Points", "Build cost, RM", "Tender says", "Page", "Size from")]
    for f, x in zip(c["functions"], features):
        rows.append((f.get("module", ""), f["name"], kind_of(f), SIZES[size_of(f)], x["points"], x["build"],
                     "Required" if f.get("required", True) else "Optional", str(f.get("page", "")),
                     "Early estimate" if f.get("files") is None else f"{f['files']} files, {f['fields']} fields"))
    rows += [(), ("Points before adjustment", "", "", "", c["raw"]),
             ("Adjustment", "", "", "", round(c["adjust"], 2), "", "0.65 + factors / 100" if t.get("factors") else "Normal, no special demands"),
             ("Final points", "", "", "", round(c["points"], 1))]
    if c["functions"]:
        sheet("Functions", (26, 34, 22, 10, 10, 16, 14, 10, 22), rows, "Points measure size. A bigger function has more points")
    rows = [("#", "Step", "Result", "How it is worked out"), ("Hours", round(c["points"] * c["per_point"], 1), f"{c['points']:.1f} points x {c['per_point']:.2f} hours, from {speed['source']}"),
            ("Man-days", round(c["days"], 1), f"Hours / {s['hours_per_day']:g}"), (),
            ("#", "Role", "Days", "Day cost, RM", "Total, RM")]
    rows += [(r, round(x["days"], 1), float(x["rate"]), r0(x["cost"])) for r, x in c["roles"].items()]
    rows += [("Total", round(c["days"], 1), "", r0(c["build"])), (), ("#", "Days in each stage", "All", *names)]
    rows += [(n, round(x["days"], 1), *[round(x["roles"][r], 1) for r in names]) for n, x in c["stages"].items()]
    if c["functions"]:
        sheet("Effort", (28, 14, 26, 18, 14, 14, 20), rows)
    rows = [("#", "Cost", "Quantity", "Unit", "Rate, RM", "Total, RM", "Page", "Price from")]
    rows += [(x["name"], x["qty"], x["unit"], x["rate"] if x["rate"] is not None else "PRICE NEEDED", r0(x["total"]), str(x["page"]), x["source"]) for x in c["costs"]]
    rows += [(f"Monthly costs go up {pc('yearly_price_rise_percent')} each year.",), (), ("#", "Risk", "Chance", "Cost if it happens, RM", "Added, RM")]
    rows += [(x["name"], f"{CHANCE[x['chance']] * 100:.0f}%", x["cost"], r0(x["added"])) for x in c["risks"]]
    sheet("Costs and risks", (46, 14, 24, 16, 14, 10, 40), rows)
    rows = [("#", "Option", "Price with SST, RM", "Profit, RM", "Man-days" if c["functions"] else "")]
    rows += [(o["name"], r0(o["price"]), r0(o["profit"]), r0(o["days"]) if c["functions"] else "") for o in a["options"]]
    rows += [(), ("#", "If things go wrong", "Costs you, RM", "Profit left, RM")] + [(k, r0(v), r0(c["profit"] - v)) for k, v in a["wrong"]]
    if a["span"]:
        rows += [(), ("#", "Team speed", "Full cost, RM", "Profit left, RM")]
        for k in ("fast", "slow"):
            x = work_out(t, s, speed, hours=speed[k])
            rows.append((f"{k.title()} team, {speed[k]:.1f} hours a point", r0(x["cost"]), r0(c["net"] - x["cost"])))
    sheet("Options", (46, 20, 18, 14), rows)
    rows = [("#", "Question for the agency", "Function", "Page", "Answer used in the price", "If the answer is bigger", "Price goes up, RM")]
    rows += [(q["question"], q["function"], str(q["page"]), q["answer"], q["bigger"], "Needs the price first" if q["extra"] is None else r0(q["extra"])) for q in a["questions"]]
    if a["questions"]:
        sheet("Questions", (44, 26, 10, 44, 40, 18), rows)
    rows = []
    if a["second"]:
        o = a["second"]
        rows += [("#", "The agency's own method", "Before SST, RM", "How it is worked out"),
                 ("Build work", r0(o["work"]), f"{c['points']:.1f} points x {AGENCY_HOURS} hours / 8 x RM{AGENCY_DAY:,.0f} a day (JDN circular 1/2025, catalogue 2.2)"),
                 ("Other items", r0(o["other"]), "Your costs with normal overhead and profit"),
                 ("Agency estimate, low", r0(o["low"]), "10% under"), ("Agency estimate, middle", r0(o["middle"]), ""),
                 ("Agency estimate, high", r0(o["high"]), "10% over"),
                 ("Your price", r0(c["net"]), f"{abs(o['gap']) * 100:.0f}% {'under' if o['gap'] < 0 else 'over'} the middle, {o['says']}"), ()]
    if a["similar"]:
        rows += [("#", "Similar work already awarded", "Price, RM", "Year and source")]
        rows += [(x["name"], r0(x["price"]), f"{x['year']}, {x['source']}") for x in a["similar"]["rows"]]
        rows += [("Middle of these", r0(a["similar"]["middle"]), "Compare only if the size and length are close"), ()]
    if a["time"]:
        o = a["time"]
        rows += [("#", "Time and people", "", ""), ("Normal build time, months", round(o["normal"], 1), "3 x cube root of the staff-months"),
                 ("Build time given, months", o["given"] or "Not known", "Too short, rushing costs more" if o["rushed"] else ""),
                 ("People needed at the same time", round(o["people"], 1), "")]
    if rows:
        sheet("Cross-check", (46, 18, 90), rows, "A second look, not used to work out the price")
    wb.save(path)


def write_quote(path, t, s, c, a):
    def para(text, bold=False, size=22, after=80, right=False):
        style = f"<w:rPr>{'<w:b/>' if bold else ''}<w:sz w:val=\"{size}\"/></w:rPr>"
        return (f"<w:p><w:pPr><w:spacing w:after=\"{after}\"/>{'<w:jc w:val=\"right\"/>' if right else ''}</w:pPr>"
                f"<w:r>{style}<w:t xml:space=\"preserve\">{escape(str(text))}</w:t></w:r></w:p>")
    widths = (700, 4700, 1900, 1900)

    def row(cells, bold=False):
        return "<w:tr>" + "".join(f"<w:tc><w:tcPr><w:tcW w:w=\"{w}\" w:type=\"dxa\"/></w:tcPr>{para(x, bold, 20, 40, i == 3)}</w:tc>"
                                  for i, (x, w) in enumerate(zip(cells, widths))) + "</w:tr>"
    w = WORDS[t.get("language", "en")]
    rows, net, sst, total = quote_rows(c, w)
    borders = "".join(f"<w:{e} w:val=\"single\" w:sz=\"4\" w:color=\"C3CED7\"/>" for e in ("top", "left", "bottom", "right", "insideH", "insideV"))
    table = (f"<w:tbl><w:tblPr><w:tblW w:w=\"{sum(widths)}\" w:type=\"dxa\"/><w:tblBorders>{borders}</w:tblBorders><w:tblLayout w:type=\"fixed\"/>"
             "<w:tblCellMar><w:left w:w=\"100\" w:type=\"dxa\"/><w:right w:w=\"100\" w:type=\"dxa\"/></w:tblCellMar></w:tblPr>"
             f"<w:tblGrid>{''.join(f'<w:gridCol w:w=\"{n}\"/>' for n in widths)}</w:tblGrid>")
    table += row(w["heads"], True)
    table += "".join(row((i, n, q, f"{v:,}")) for i, (n, q, v) in enumerate(rows, 1))
    table += row(("", w["net"], "", f"{net:,}"))
    table += row(("", w["tax"].format(f"{s['sst_percent']:g}") + ("" if c["taxed"] > 0.9999 else w["part"]), "", f"{sst:,}"))
    table += row(("", w["total"], "", f"{total:,}"), True) + "</w:tbl>"
    body = para(w["draft"], True) if s.get("sample_rates") else ""
    body += para(w["title"], True, 40) + para(t["name"], True, 26)
    body += para(f"{w['from']}: {w['company'] if s['company'] == WORDS['en']['company'] else s['company']}") + para(f"{w['to']}: {t.get('client') or w['client']}") + para(w["number"]) + para(w["date"])
    body += para(w["valid"].format(t.get("valid_days") or 90), after=240) + table
    if a["questions"]:
        body += para("", after=120) + para(w["assumes"], True, 24)
        body += "".join(para(f"{i}. {q['answer']} ({q['function']}{', ' + w['page'] + ' ' + str(q['page']) if q['page'] else ''})") for i, q in enumerate(a["questions"], 1))
        body += para(w["change"])
    free = [x["name"] for x in c["costs"] if x["total"] and not x["sst"]]
    if free and s["sst_percent"]:
        body += para("", after=120) + para(w["untaxed"] + ": " + ", ".join(free))
    optional = [f["name"] for f in t.get("functions", []) if not f.get("required", True) and f["type"] not in ("ILF", "EIF")]
    if t.get("terms"):
        body += para("", after=120) + para(w["terms"], True, 24) + "".join(para(f"{i}. {x}") for i, x in enumerate(t["terms"], 1))
    if optional:
        label = w["with"] if c["scope"] == "full" else w["without"]
        body += para("", after=120) + para(label, True, 24) + para(", ".join(optional))
    body += para("", after=300) + para(w["sign"]) + para(w["position"])
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    doc = (f"{head}<w:document {ns}><w:body>{body}<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
           "<w:pgMar w:top=\"1300\" w:right=\"1300\" w:bottom=\"1300\" w:left=\"1300\" w:header=\"700\" w:footer=\"700\" w:gutter=\"0\"/></w:sectPr></w:body></w:document>")
    styles = f'{head}<w:styles {ns}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/></w:rPr></w:rPrDefault></w:docDefaults></w:styles>'
    pkg, off = "http://schemas.openxmlformats.org/package/2006", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    mime = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f'{head}<Types xmlns="{pkg}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="{mime}.document.main+xml"/>'
                   f'<Override PartName="/word/styles.xml" ContentType="{mime}.styles+xml"/></Types>')
        z.writestr("_rels/.rels", f'{head}<Relationships xmlns="{pkg}/relationships"><Relationship Id="r1" Type="{off}/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", f'{head}<Relationships xmlns="{pkg}/relationships"><Relationship Id="r1" Type="{off}/styles" Target="styles.xml"/></Relationships>')
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tender", type=Path)
    ap.add_argument("--out", type=Path, default=Path("."))
    ap.add_argument("--settings", type=Path, help="rates form (.xlsx) or settings.json")
    ap.add_argument("--past", type=Path, help="past-projects.csv, if it is not beside settings.json")
    ap.add_argument("--compare", type=Path, help="another tender.json, to show the difference in price")
    o = ap.parse_args()
    o.settings = o.settings or rates.find()
    try:
        t = json.loads(o.tender.read_text(encoding="utf-8"))
        s, past = rates.load(o.settings)
        if o.past:
            past = rates.read_past(o.past)
        check(t, s)
        speed = team_speed(s, past)
        c, a = assess(t, s, speed)
        if o.compare:
            before = json.loads(o.compare.read_text(encoding="utf-8"))
            check(before, s)
            old = assess(before, s, speed)[0]
    except (InputError, rates.RatesError, OSError, json.JSONDecodeError) as e:
        sys.exit(f"Cannot price this: {e}")
    o.out.mkdir(parents=True, exist_ok=True)
    write_excel(o.out / "working.xlsx", t, s, speed, c, a)
    quote = o.out / "quotation.docx"
    if o.compare:
        a["blocks"].append("This is a comparison. When this price is chosen, run it again without --compare")
    if a["blocks"]:
        quote.unlink(missing_ok=True)  # an older quotation would show a price that no longer holds
    else:
        write_quote(quote, t, s, c, a)
    print(f"Price with SST: {rm(c['price'])}\nCheck: {a['verdict']}\nRecommended: {a['advice']}")
    print(f"Price before SST: {rm(c['net'])}")
    print(f"Break-even price with SST, no profit: {rm(c['lowest'])}")
    print(f"Price with SST at your minimum {s['lowest_profit_percent']:g}% profit: {rm(a['floor'])}\nProfit: {rm(c['profit'])}")
    if c["functions"]:
        print(f"Size: {len(c['functions'])} functions, {c['points']:.1f} points\nEffort: {c['days']:.0f} man-days")
    if a["span"]:
        print(f"Price range: {rm(a['span']['low'])} with a fast team, {rm(a['span']['high'])} with a slow team, both with SST")
    if a["second"]:
        o2 = a["second"]
        tax = c["price"] / c["net"]
        print(f"Agency's own method: {rm(o2['low'])} to {rm(o2['high'])} before SST, {rm(o2['low'] * tax)} to {rm(o2['high'] * tax)} with SST. Your price {o2['says']}")
    if a["similar"]:
        print(f"Similar awards: {rm(a['similar']['low'])} to {rm(a['similar']['high'])}, middle {rm(a['similar']['middle'])}")
    if a["time"]:
        given = f"{a['time']['given']:g} months given" if a["time"]["given"] else "build time not given"
        print(f"Build time: about {a['time']['normal']:.0f} months is normal, {given}, {a['time']['people']:.1f} people at a time")
    if o.compare:
        print(f"\nCompared with {o.compare}:")
        for label, k in (("Price with SST", "price"), ("Price before SST", "net"), ("Profit", "profit")):
            print(f"- {label}: was {rm(old[k])}, now {rm(c[k])}, {'up' if c[k] >= old[k] else 'down'} {rm(abs(round(c[k]) - round(old[k])))}")
        print()
    for n, v, how in c["charges"]:
        print(f"{n}: {rm(v)}. {how}")
    page = lambda n: f" | page {n}" if n else ""
    features = by_feature(c)
    if features:
        print("\nModules:")
        for m in by_module(features) + [total_of(features)]:
            print(f"- {m['module']} | {m['count']} functions | {m['days']:.1f} days | full cost {rm(m['cost'])} | profit {rm(m['profit'])} | "
                  f"price {rm(m['net'])} before SST, {rm(m['price'])} with SST")
        print("\nFunctions:")
    for f, x in zip(c["functions"], features):
        print(f"- {f.get('module', '')} | {f['name']} | {kind_of(f)} | "
              f"{'Required' if f.get('required', True) else 'Optional'}{page(f.get('page'))} | {x['points']:g} points | {x['days']:.1f} days | "
              f"full cost {rm(x['cost'])} | price {rm(x['net'])} before SST")
    print("\nCosts:")
    for x in c["costs"]:
        print(f"- {x['name']} | {amount(x['qty'], x['unit'])} | {rm(x['total']) if x['rate'] is not None else 'PRICE NEEDED'}{page(x['page'])}")
    print("\nRisks:")
    for x in c["risks"]:
        print(f"- {x['name']} | {CHANCE[x['chance']] * 100:.0f}% chance | {rm(x['cost'])} if it happens | adds {rm(x['added'])}")
    print("\nOptions:")
    for x in a["options"]:
        print(f"- {x['name']}: {rm(x['price'])}, profit {rm(x['profit'])}")
    if a["fit"]:
        least, kind = s["lowest_profit_percent"], "before SST" if t.get("budget_before_sst") else "with SST"
        gap = ". This leaves out the missing prices" if any(x["rate"] is None for x in c["costs"]) else ""
        if a["fit"]["hours"]:
            form = lambda hours: f"{hours * rates.SIMPLE_FORM / s['hours_per_day']:.1f}"
            print(f"What would fit: this list at your minimum {least:g}% profit fits the budget only if the team works at about {a['fit']['hours']:.1f} hours a point, "
                  f"now {c['per_point']:.1f}. That is one simple form in {form(a['fit']['hours'])} days, now {form(c['per_point'])}{gap}")
        else:
            print(f"What would fit: no work speed. With no building work at all, the other costs and risks already come to {rm(a['fit']['without_build'])} {kind} "
                  f"at your minimum {least:g}% profit. Biggest: " + ", ".join(f"{x['name']} {rm(x['total'])}" for x in a["fit"]["biggest"]) + gap)
    if a["questions"]:
        print("\nUnclear points:")
        for q in sorted(a["questions"], key=lambda q: -math.inf if q["extra"] is None else -q["extra"]):  # biggest first
            rise = "not known until there is a price" if q["extra"] is None else f"up {rm(q['extra'])}"
            print(f"- {q['question']} Used: {q['answer'] or 'NONE'}. If bigger ({q['bigger']}): {rise}")
    for w in a["warnings"]:
        print(f"\nWARNING: {w}")
    print(f"\nRates from: {o.settings}")
    print(f"Wrote {o.out / 'working.xlsx'}")
    print(f"Wrote {quote}" if not a["blocks"] else "Quotation held back: " + ". ".join(a["blocks"]))


if __name__ == "__main__":
    main()
