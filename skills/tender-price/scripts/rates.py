#!/usr/bin/env python3
"""The company rates form, an ordinary Excel file.

rates.py form --out our-rates.xlsx [--answers answers.json] [--from old-rates.xlsx]
rates.py show [our-rates.xlsx]
rates.py confirm [--answers answers.json] [--from old-rates.xlsx] [--out our-rates.xlsx]
rates.py day-cost --out day-cost-helper.xlsx
"""
import argparse
import csv
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = Path.home() / ".tender-price"  # the company's own rates live here, never in the repository
CHANCES = ("low", "medium", "high")
PACES = ("safe", "steady", "fast", "fastest")
PRICINGS = ("premium", "standard", "sharp", "volume", "low")
CHOICES = {"pace": PACES, "pricing": PRICINGS}

# key, label, meaning
FIGURES = [
    ("company", "Company name", "Printed on the quotation"),
    ("profit_percent", "Normal profit, %", "Added on top of full cost. 15 means RM15 for every RM100 of cost"),
    ("lowest_profit_percent", "Lowest profit you accept, %", "The calculator warns you below this"),
    ("overhead_percent", "Overhead, %", "Rent, admin, sales and other running costs, as a share of direct cost"),
    ("sst_percent", "SST, %", "Service tax charged to the client. Put 0 if you are not registered"),
    ("days_client_pays_late", "Days you wait to be paid", "From sending the invoice to getting the money"),
    ("loan_interest_percent", "Yearly cost of borrowing, %", "What it costs you to pay staff while you wait"),
    ("warranty_fix_percent", "Free fixes in the warranty, %", "Share of build cost you spend fixing faults for free"),
    ("yearly_price_rise_percent", "Yearly price rise, %", "Used for hosting and support that run for years"),
    ("bond_fee_percent", "Bank fee for a performance bond, % a year", "The bank's charge, not the bond amount. Ask your bank"),
    ("stamp_duty_percent", "Stamp duty, % of contract value", "Check with your company secretary or tax agent"),
    ("hours_per_day", "Working hours a day", "Usually 8"),
    ("hours_per_point", "Hours for one size point", "Leave as it is. Your finished projects replace this figure"),
    ("fast_hours_per_point", "Hours for one size point, fast team", "Leave as it is. Used for the likely price range"),
    ("slow_hours_per_point", "Hours for one size point, slow team", "Leave as it is. Used for the likely price range"),
    ("pace", "Usual pace", "The timeline we promise: safe, steady, fast or fastest"),
    ("steady_pace_percent", "Steady pace, % of the traditional time", "80 means a 10-month job takes 8. About what studies of modern tools support"),
    ("fast_pace_percent", "Fast pace, % of the traditional time", "A target. Needs modern tools and ready-made parts"),
    ("fastest_pace_percent", "Fastest pace, % of the traditional time", "A target for small, clear jobs with quick approvals"),
    ("agency_weeks", "Weeks waiting for the client", "Reviews, user testing and approvals, added to every timeline"),
    ("pricing", "Usual way to price", "premium, standard, sharp, volume or low"),
    ("premium_profit_percent", "Premium profit, %", "When we are clearly the best choice"),
    ("volume_profit_percent", "Volume profit, %", "Less on each job, for many small similar jobs"),
]
NEW_LINES = {"pace", "steady_pace_percent", "fast_pace_percent", "fastest_pace_percent", "agency_weeks", "pricing",
             "premium_profit_percent", "volume_profit_percent"}  # forms made before version 0.6 do not have these
SHEETS = ("Company", "Day costs", "Standard prices", "Risks", "Finished projects")
CONFIRMED = "Confirmed by us? Yes or No"
OLD_CONFIRMED = "Checked with finance? Yes or No"  # forms made before version 0.3
SIMPLE_FORM = 4  # size points of a simple form, the everyday measure of work speed


class RatesError(Exception):
    pass


def defaults():
    return json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))


def find(private=PRIVATE):
    """The company's own rates if there are any, otherwise the defaults that come with the skill."""
    for name in ("our-rates.xlsx", "settings.json"):
        if (private / name).exists():
            return private / name
    return ROOT / "settings.json"


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def merge(base, answers):
    """Put a person's answers over the current figures. An unknown name is an error, not a silent skip."""
    out, answers = json.loads(json.dumps(base)), dict(answers)
    if "days_for_a_simple_form" in answers:
        days = answers.pop("days_for_a_simple_form")
        if isinstance(days, bool) or not isinstance(days, (int, float)) or days <= 0:
            raise RatesError("days_for_a_simple_form must be a number above 0")
        speed = days * base["hours_per_day"] / SIMPLE_FORM
        for key in ("fast_hours_per_point", "slow_hours_per_point"):  # keep the range around the new speed
            if base.get(key):
                answers.setdefault(key, round(base[key] * speed / base["hours_per_point"], 2))
        answers["hours_per_point"] = speed
    allowed = {k for k, _, _ in FIGURES} | {"sample_rates", "day_cost", "cost_items", "risk_items"}
    for key, value in answers.items():
        if key not in allowed:
            raise RatesError(f"{key}: not a known figure. Known: {', '.join(sorted(allowed))}")
        if key in CHOICES and value not in CHOICES[key]:
            raise RatesError(f"{key}: must be one of {', '.join(CHOICES[key])}, got {value!r}")
        if key == "day_cost":
            out[key].update(value)
        elif key in ("cost_items", "risk_items"):
            for item, fields in value.items():
                out[key][item] = {**out[key].get(item, {}), **fields}
        else:
            out[key] = value
    return out


def add_projects(past, new):
    """Finished projects from a conversation. The same name replaces the older entry."""
    out = {p["name"]: p for p in past}
    for p in new:
        unknown = set(p) - {"name", "points", "hours", "price", "result"}
        if unknown or not str(p.get("name") or "").strip():
            raise RatesError(f"finished project {p.get('name')}: needs a name, and only points, hours, price (before SST) and result")
        for k in ("points", "hours", "price"):
            v = p.get(k)
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0):
                raise RatesError(f"finished project {p['name']}: {k} must be a number above 0, or left out when it is not known")
        out[p["name"]] = {k: p.get(k) for k in ("name", "points", "hours", "price", "result")}
    return list(out.values())


def write_form(path, s, past=()):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    wb.remove(wb.active)
    fill = PatternFill("solid", fgColor="FFF6D6")

    def sheet(name, note, heads, widths, rows, inputs, blanks=0, hidden=()):
        ws = wb.create_sheet(name)
        ws.append([note])
        ws["A1"].font = Font(bold=True)
        ws.append([])
        ws.append(heads)
        for c in ws[3]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDECF9")
        for r in list(rows) + [[None] * len(heads)] * blanks:
            ws.append(list(r))
            for i, c in enumerate(ws[ws.max_row]):
                if isinstance(c.value, str):
                    c.data_type = "s"  # typed text must never run as a formula
                c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
                if i in inputs:
                    c.fill = fill
        for letter, w in zip("ABCDEFGH", widths):
            ws.column_dimensions[letter].width = w
        for letter in hidden:
            ws.column_dimensions[letter].hidden = True
        ws.freeze_panes = "A4"
        return ws

    def choice(ws, cells, values):
        v = DataValidation(type="list", formula1=f'"{",".join(values)}"', allow_blank=True)
        ws.add_data_validation(v)
        v.add(cells)

    note = "Fill in the yellow boxes. Keep this file private: it shows your cost and profit"
    usual = defaults()
    rows = [(label, s.get(key, usual[key] if key in NEW_LINES else 0), why) for key, label, why in FIGURES]
    rows.append((CONFIRMED, "No" if s.get("sample_rates") else "Yes", "Put Yes when these figures are right for us. Until then every quotation is marked as a draft"))
    ws = sheet("Company", note, ("What", "Your figure", "What it means"), (44, 26, 74), rows, {1})
    choice(ws, f"B{ws.max_row}", ("Yes", "No"))
    for i, (key, _, _) in enumerate(FIGURES, 4):
        if key in CHOICES:
            choice(ws, f"B{i}", CHOICES[key])
    sheet("Day costs", "What one day of each person costs you. Use an average for the role, never one person's salary",
          ("Role", "Cost for one day, RM"), (34, 26), s["day_cost"].items(), {0, 1}, 6)
    rows = [(i["name"], i["unit"], i.get("rate"), "Yes" if i.get("monthly") else "No", "No" if i.get("sst") is False else "Yes", key)
            for key, i in s["cost_items"].items()]
    ws = sheet("Standard prices", "What you pay, before your profit. Add your own rows at the bottom",
               ("Item", "Unit", "Your cost for one, RM", "Paid every month?", "Charge SST on it?", "Code"), (40, 16, 24, 20, 20, 18),
               rows, {0, 1, 2, 3, 4}, 15, "F")
    choice(ws, f"D4:E{ws.max_row}", ("Yes", "No"))
    rows = [(r["name"], r["use_when"], r["chance"].title(), r.get("cost"), r.get("days"), key) for key, r in s["risk_items"].items()]
    ws = sheet("Risks", "Money set aside for things that often go wrong. Low is 1 in 10, Medium is 3 in 10, High is 5 in 10",
               ("Risk", "Use it when", "Chance", "Cost if it happens, RM", "Or days late", "Code"), (42, 46, 14, 24, 16, 18),
               rows, {0, 1, 2, 3, 4}, 6, "F")
    choice(ws, f"C4:C{ws.max_row}", ("Low", "Medium", "High"))
    sheet("Finished projects", "Three or more teach the calculator your real speed. No client or staff names. "
          "If you do not know the size, attach the old requirements and ask Claude to size them",
          ("Project", "Size in points", "Actual hours", "Price before SST, RM", "Won or Lost"), (36, 18, 18, 24, 16),
          [[p.get(k) for k in ("name", "points", "hours", "price", "result")] for p in past], {0, 1, 2, 3, 4}, 20)
    wb.save(path)


def read_form(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True)
    for name in SHEETS:
        if name not in wb.sheetnames:
            raise RatesError(f"{path.name}: sheet '{name}' is missing. Start again from a new rates form")

    def rows(name, width):
        for i, r in enumerate(wb[name].iter_rows(min_row=4, max_col=width), 4):
            if any(c.value not in (None, "") for c in r):
                yield f"{name}, row {i}", r

    def num(cell, where, label, empty=False):
        v = cell.value
        if v in (None, "") and empty:
            return None
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise RatesError(f"{where}: {label} must be a number, got {v!r}")
        if v < 0:
            raise RatesError(f"{where}: {label} cannot be below 0")
        return round(v * 100, 6) if "%" in (cell.number_format or "") else v  # Excel stores a typed 15% as 0.15

    def yes(cell, where, label):
        v = str(cell.value or "No").strip().lower()
        if v not in ("yes", "no"):
            raise RatesError(f"{where}: {label} must be Yes or No, got {cell.value!r}")
        return v == "yes"

    s = defaults()
    labels, seen = {label: key for key, label, _ in FIGURES}, set()
    for where, r in rows("Company", 2):
        label = str(r[0].value or "").strip()
        label = CONFIRMED if label == OLD_CONFIRMED else label
        if label == CONFIRMED:
            s["sample_rates"] = not yes(r[1], where, label)
        elif label not in labels:
            raise RatesError(f"{where}: '{label}' is not a known line. Do not rename the first column")
        elif labels[label] == "company":
            s["company"] = str(r[1].value or "").strip() or "[YOUR COMPANY]"
        elif labels[label] in CHOICES:
            value, allowed = str(r[1].value or "").strip().lower(), CHOICES[labels[label]]
            if value not in allowed:
                raise RatesError(f"{where}: {label} must be one of {', '.join(allowed)}, got {r[1].value!r}")
            s[labels[label]] = value
        else:
            s[labels[label]] = num(r[1], where, label)
        seen.add(label)
    lost = [x for x in [*labels, CONFIRMED] if x not in seen and labels.get(x) not in NEW_LINES]
    if lost:
        raise RatesError(f"Company: missing line '{lost[0]}'")
    standard, s["day_cost"] = list(s["day_cost"]), {}
    for where, r in rows("Day costs", 2):
        s["day_cost"][str(r[0].value or "").strip()] = num(r[1], where, "cost for one day")
    used = {role for stage in s["stages"].values() for role in stage if role != "share"}
    for role in standard:
        if role in used and role not in s["day_cost"]:
            raise RatesError(f"Day costs: the role '{role}' is needed. Put it back, even if one person does two roles")
    s["cost_items"] = {}
    for where, r in rows("Standard prices", 6):
        if not r[0].value:
            raise RatesError(f"{where}: the item has no name")
        s["cost_items"][str(r[5].value or slug(r[0].value))] = {
            "name": str(r[0].value).strip(), "unit": str(r[1].value or "").strip(), "rate": num(r[2], where, "your cost", True),
            "monthly": yes(r[3], where, "Paid every month"), "sst": str(r[4].value or "Yes").strip().lower() != "no"}
    s["risk_items"] = {}
    for where, r in rows("Risks", 6):
        chance = str(r[2].value or "").strip().lower()
        if chance not in CHANCES:
            raise RatesError(f"{where}: chance must be Low, Medium or High, got {r[2].value!r}")
        item = {"name": str(r[0].value or "").strip(), "use_when": str(r[1].value or "").strip(), "chance": chance}
        cost, days = num(r[3], where, "cost", True), num(r[4], where, "days late", True)
        if (cost is None) == (days is None):
            raise RatesError(f"{where}: fill in either the cost or the days late, not both")
        s["risk_items"][str(r[5].value or slug(r[0].value))] = {**item, **({"cost": cost} if days is None else {"days": days})}
    past = []
    for where, r in rows("Finished projects", 5):
        past.append({"name": r[0].value or where, "points": num(r[1], where, "size", True), "hours": num(r[2], where, "hours", True),
                     "price": num(r[3], where, "price", True), "result": r[4].value or ""})
    return s, past


def read_past(path):
    past = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            try:
                past.append({"name": row.get("name"), "points": float(row["points"] or 0), "hours": float(row["hours"] or 0),
                             "price": float(row.get("price") or 0), "result": row.get("result", "")})
            except (KeyError, TypeError, ValueError) as e:
                raise RatesError(f"{path.name}, {row.get('name')}: points, hours and price must be numbers") from e
    return past


def load(path=None):
    """Settings and finished projects, from an Excel form or from settings.json with past-projects.csv beside it."""
    path = Path(path) if path else find()
    if path.suffix.lower() == ".xlsx":
        s, past = read_form(path)
    else:
        beside = path.parent / "past-projects.csv"
        s, past = json.loads(path.read_text(encoding="utf-8")), read_past(beside) if beside.exists() else []
    s["own_rates"] = path.resolve() != (ROOT / "settings.json").resolve()
    return s, past


def write_day_cost(path):
    """A private sheet that turns salaries into day costs. Formulas only, so no salary ever has to be typed into a chat."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Day cost"
    ws["A1"] = "Private. Do not attach this file to a chat. Copy only the last column into the rates form"
    ws["A1"].font = Font(bold=True, color="B00020")
    rates = [("EPF, pay up to RM5,000", 0.13), ("EPF, pay above RM5,000", 0.12), ("SOCSO, about", 0.0175), ("SOCSO, most a month, RM", 104.15),
             ("EIS", 0.002), ("EIS, most a month, RM", 11.9), ("HRD Corp levy (0 if you do not pay it)", 0.01),
             ("Working days a year, before leave", 260), ("Public holidays, annual, sick and training days", 32),
             ("Share of time on paid projects", 0.75)]
    ws["A3"] = "Check these against the current EPF, SOCSO and HRD Corp rates"
    for i, (label, v) in enumerate(rates, 4):
        ws.cell(i, 1, label)
        c = ws.cell(i, 2, v)
        c.fill = PatternFill("solid", fgColor="FFF6D6")
        if v < 1:
            c.number_format = "0.00%"
    for i, h in enumerate(("Role", "Average basic pay a month, RM", "Bonus, months a year", "Other yearly cost for one person, RM", "Cost a year, RM", "Cost for one day, RM"), 1):
        ws.cell(16, i, h).font = Font(bold=True)
    for r, role in enumerate(defaults()["day_cost"], 17):
        ws.cell(r, 1, role)
        for col in (2, 3, 4):
            ws.cell(r, col).fill = PatternFill("solid", fgColor="FFF6D6")
        month = f"B{r}+B{r}*IF(B{r}<=5000,$B$4,$B$5)+MIN(B{r}*$B$6,$B$7)+MIN(B{r}*$B$8,$B$9)+B{r}*$B$10"
        ws.cell(r, 5, f'=IF(B{r}="","",12*({month})+B{r}*C{r}*(1+IF(B{r}<=5000,$B$4,$B$5))+D{r})').number_format = "#,##0"
        ws.cell(r, 6, f'=IF(B{r}="","",E{r}/(($B$11-$B$12)*$B$13))').number_format = "#,##0.00"
    for letter, w in zip("ABCDEF", (48, 30, 22, 36, 18, 22)):
        ws.column_dimensions[letter].width = w
    wb.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    f = sub.add_parser("form")
    f.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("confirm")
    c.add_argument("--out", type=Path, default=PRIVATE / "our-rates.xlsx")
    for p in (f, c):
        p.add_argument("--answers", type=Path)
        p.add_argument("--from", dest="source", type=Path)
    sub.add_parser("show").add_argument("file", type=Path, nargs="?")
    sub.add_parser("day-cost").add_argument("--out", type=Path, required=True)
    o = ap.parse_args()
    try:
        if o.do == "day-cost":
            write_day_cost(o.out)
            print(f"Wrote {o.out}")
        elif o.do in ("form", "confirm"):
            if o.do == "confirm":
                o.source = o.source or find()
            if o.out.exists() and not (o.source and o.source.exists() and o.source.samefile(o.out)):
                raise RatesError(f"{o.out} already exists. To change it, add --from {o.out}")
            s, past = load(o.source)
            if o.answers:
                answers = json.loads(o.answers.read_text(encoding="utf-8"))
                past = add_projects(past, answers.pop("finished_projects", []))
                s = merge(s, answers)
            if o.do == "confirm":
                s["sample_rates"] = False
            o.out.parent.mkdir(parents=True, exist_ok=True)
            if o.out.exists():
                kept = o.out.with_name(f"{o.out.stem}.before-{datetime.now():%Y%m%d-%H%M%S}{o.out.suffix}")
                shutil.copy2(o.out, kept)
                print(f"Earlier version kept as {kept}")
            write_form(o.out, s, past)
            read_form(o.out)  # a form that cannot be read back must not be handed over
            print(f"Wrote {o.out}")
        else:
            path = o.file or find()
            s, past = load(path)
            state = "confirmed" if not s.get("sample_rates") else "your own file, NOT CONFIRMED YET" if s["own_rates"] else "DEFAULTS, NOT CONFIRMED YET"
            d = defaults()
            mark = lambda same: " (default)" if same else ""
            print(f"Rates from: {path} ({state})")
            for key, label, _ in FIGURES:
                value = s.get(key, d[key] if key in NEW_LINES else 0)
                print(f"- {label}: {value}{mark(value == d.get(key))}")
            print(f"In everyday words: one simple form takes about {s['hours_per_point'] * SIMPLE_FORM / s['hours_per_day']:g} days of everyone's time, from first talk to go-live. Answer key: days_for_a_simple_form")
            print("Day costs, RM: " + ", ".join(f"{k} {v:,.2f}{mark(v == d['day_cost'].get(k))}" for k, v in s["day_cost"].items()))
            print("Standard prices, use the code as `item`:")
            for key, i in s["cost_items"].items():
                price = "no price" if i.get("rate") is None else f"RM{i['rate']:,.2f}"
                print(f"- {key}: {i['name']}, {price}, unit: {i['unit']}{', paid every month' if i.get('monthly') else ''}{mark(i.get('rate') is not None and i['rate'] == d['cost_items'].get(key, {}).get('rate'))}")
            print("Risks, use the code as `item`:")
            for key, r in s["risk_items"].items():
                amount = f"RM{r['cost']:,.0f}" if "cost" in r else f"{r['days']:g} days late"
                same = all(r.get(k) == d["risk_items"].get(key, {}).get(k) for k in ("cost", "days", "chance"))
                print(f"- {key}: {r['name']}, {amount}, {r['chance']} chance. Use when {r['use_when']}{mark(same)}")
            sized = sum(1 for p in past if p["points"] and p["hours"])
            print(f"Finished projects: {len(past)}, of which {sized} have both size and hours. Your own work speed is used from 3")
    except (RatesError, OSError, json.JSONDecodeError) as e:
        sys.exit(f"Cannot read the rates: {e}")


if __name__ == "__main__":
    main()
