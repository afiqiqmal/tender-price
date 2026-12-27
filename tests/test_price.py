"""Run: python3 -m unittest discover tests"""
import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/tender-price/scripts"))
import price as P
import rates as R

T = json.loads((ROOT / "tests/mockup-tender.json").read_text())
S = json.loads((ROOT / "tests/mockup-settings.json").read_text())
# Exact day costs behind the mockup, before rounding to sen
S["day_cost"] = dict(zip(S["day_cost"], [m / 15 for m in (9500 * (1.15 + 1 / 12) + 450, 7000 * (1.15 + 1 / 12) + 450,
                     6000 * (1.15 + 1 / 12) + 450, 4800 * (1.15 + 1 / 12) + 450, 7000 * (1.15 + 1 / 12) + 450)]))
SPEED = {"hours": 9130 / 731, "fast": 11.7, "slow": 13.3, "source": "test"}


class PriceTest(unittest.TestCase):
    def setUp(self):
        self.t, self.s = copy.deepcopy(T), copy.deepcopy(S)

    def run_it(self):
        P.check(self.t, self.s)
        return P.assess(self.t, self.s, SPEED)

    def test_matches_mockup(self):
        c, a = self.run_it()
        self.assertEqual((c["points"], round(c["days"])), (179, 279))
        self.assertEqual([round(c[k]) for k in ("price", "lowest", "profit")], [521935, 453856, 63036])
        self.assertEqual({round(o["price"]) for o in a["options"]} >= {521935, 494914, 485626}, True)
        self.assertEqual(a["blocks"], [])

    def test_quote_adds_up_and_hides_cost(self):
        c, a = self.run_it()
        rows, net, sst, total = P.quote_rows(c)
        self.assertEqual((sum(r[2] for r in rows), net + sst), (net, total))
        with tempfile.TemporaryDirectory() as d:
            P.write_quote(Path(d) / "q.docx", self.t, self.s, c, a)
            import zipfile
            xml = zipfile.ZipFile(Path(d) / "q.docx").read("word/document.xml").decode().lower()
        for word in ("profit", "overhead", "risk", "man-day"):
            self.assertNotIn(word, xml)

    def test_too_low_and_over_budget(self):
        self.t["price"] = 430000
        _, a = self.run_it()
        self.assertTrue(a["verdict"].startswith("TOO LOW") and a["blocks"])
        self.assertIn("RM521,935", a["advice"])
        self.t["price"], self.t["budget"] = None, 490000
        _, a = self.run_it()
        self.assertTrue(a["verdict"].startswith("OVER BUDGET"))
        self.t["budget"] = 300000
        self.assertIn("do not bid", self.run_it()[1]["advice"])

    def test_missing_price_and_unconfirmed_block_quote(self):
        self.t["confirmed"] = False
        self.t["costs"].append({"name": "Reader", "qty": 2, "unit": "units", "rate": None})
        self.assertEqual(len(self.run_it()[1]["blocks"]), 2)

    def test_over_budget_holds_quote_until_accepted(self):
        self.t["budget"] = 490000
        self.assertEqual(self.run_it()[1]["blocks"], ["The price is over the client budget"])
        self.t["accept_over_budget"] = True
        self.assertEqual(self.run_it()[1]["blocks"], [])

    def test_over_budget_offers_the_best_profit_that_fits(self):
        self.t["price"], self.t["budget"] = None, 510000
        for f in self.t["functions"]:
            f["required"] = True
        c, a = self.run_it()
        fit = [o for o in a["options"] if o["scope"] == "full"][1]
        self.assertTrue(self.s["lowest_profit_percent"] < fit["margin"] < self.s["profit_percent"])
        self.assertLessEqual(fit["price"], 510000)
        self.assertIn(fit["name"], a["advice"])
        self.t["margin"] = fit["margin"] + 0.5
        self.assertGreater(self.run_it()[0]["price"], 510000)

    def test_thin_profit_is_not_called_safe(self):
        self.t["price"] = 460000
        _, a = self.run_it()
        self.assertTrue(a["verdict"].startswith("THIN PROFIT"))
        self.assertNotIn("Quote RM460,000", a["advice"])

    def test_missing_price_says_incomplete(self):
        self.t["costs"][0]["rate"] = None
        self.assertTrue(self.run_it()[1]["verdict"].startswith("INCOMPLETE"))

    def test_no_quote_advice_before_the_price_is_ready(self):
        self.s["sample_rates"] = False
        self.assertTrue(self.run_it()[1]["advice"].startswith("Quote RM"))
        self.assertTrue(self.run_it()[1]["verdict"].startswith("SAFE"))
        for change in ({"confirmed": False}, {"price": 540000}):
            self.t.update(copy.deepcopy(T), **change)
            self.assertNotIn("Quote RM", self.run_it()[1]["advice"])
        self.t = copy.deepcopy(T)
        self.s["sample_rates"] = True
        self.assertIn("Do not quote yet", self.run_it()[1]["advice"])
        self.assertIn("first estimate only", self.run_it()[1]["verdict"])
        self.t.update(budget=490000, accept_over_budget=True)
        self.assertIn("Do not quote yet", self.run_it()[1]["advice"])
        self.t = copy.deepcopy(T)
        self.t["costs"][0]["rate"] = None
        self.assertNotIn("SAFE", self.run_it()[1]["verdict"])

    def test_floor_keeps_the_minimum_profit(self):
        _, a = self.run_it()
        self.t["margin"] = self.s["lowest_profit_percent"]
        self.assertAlmostEqual(self.run_it()[0]["price"], a["floor"])

    def test_budget_tax_question_only_when_unknown(self):
        asks = lambda: any("ask which one the budget means" in w for w in self.run_it()[1]["warnings"])
        self.assertTrue(asks())
        self.t["budget_before_sst"] = False
        self.assertFalse(asks())

    def test_supplier_price_that_ends_too_early(self):
        self.t.update(closing="2027-01-20", valid_days=90)
        self.t["costs"].append({"name": "Computer", "qty": 1, "unit": "units", "rate": 100, "quote_until": "2027-02-18"})
        self.assertTrue(any("Computer ends on 2027-02-18, before our quotation ends on 2027-04-20" in w for w in self.run_it()[1]["warnings"]))
        self.t["costs"][-1]["quote_until"] = "2027-04-20"
        self.assertFalse(any("supplier price" in w for w in self.run_it()[1]["warnings"]))
        self.t["closing"] = "20 January"
        with self.assertRaisesRegex(P.InputError, "closing"):
            self.run_it()

    def test_malay_quotation(self):
        import re
        import zipfile
        self.t.update(language="ms", terms=["Tempoh siap: 8 bulan"], scope="required")
        c, a = self.run_it()
        with tempfile.TemporaryDirectory() as d:
            P.write_quote(Path(d) / "q.docx", self.t, self.s, c, a)
            text = re.sub(r"<[^>]+>", " ", zipfile.ZipFile(Path(d) / "q.docx").read("word/document.xml").decode())
        self.assertIn("Sebut Harga", text)
        for word in P.WORDS["en"].values():
            for part in [word] if isinstance(word, str) else word:
                if part not in ("days",):
                    self.assertNotIn(part.split("{")[0].strip() + " ", text)
        self.t["language"] = "fr"
        with self.assertRaisesRegex(P.InputError, "language"):
            self.run_it()
        self.assertEqual(set(P.WORDS["en"]), set(P.WORDS["ms"]))

    def test_one_of_something(self):
        self.assertEqual([P.amount(1, "days"), P.amount(2, "days"), P.amount(1, "lot")], ["1 day", "2 days", "1 lot"])

    def test_compare_prints_the_difference(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            new = Path(d) / "new.json"
            new.write_text(json.dumps({**T, "margin": 5}))
            out = subprocess.run([sys.executable, str(P.ROOT / "scripts/price.py"), str(new), "--out", d, "--settings", str(ROOT / "tests/mockup-settings.json"),
                                  "--compare", str(ROOT / "tests/mockup-tender.json")], capture_output=True, text=True)
            self.assertFalse((Path(d) / "quotation.docx").exists())  # nobody has chosen this price yet
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertRegex(out.stdout, r"Price with SST: was RM[\d,]+, now RM[\d,]+, down RM[\d,]+")

    def test_cost_question_and_start_month(self):
        self.t["costs"] = [{"item": "support", "qty": 24, "start_month": 13}, {"item": "manuals", "qty": 1, "question": "How many sets?",
                           "answer": "One set", "bigger": {"answer": "Two", "qty": 2}}]
        c, a = self.run_it()
        self.assertAlmostEqual(c["costs"][0]["total"], 12 * 2500 * (1.03 + 1.03 ** 2))
        self.assertAlmostEqual(a["questions"][0]["extra"], 5000 * (1.1 + 60 / 365 * 0.07) * 1.15 * 1.08)

    def test_bigger_answer_on_our_own_days(self):
        rate = self.s["day_cost"]["Developer"]
        self.t["costs"] = [{"name": "Help desk", "role": "Developer", "qty": 12, "days_each": 2, "question": "Who answers at night?",
                            "answer": "Someone on call", "bigger": {"answer": "Someone awake", "days_each": 5}}]
        self.assertAlmostEqual(self.run_it()[1]["questions"][0]["extra"], 12 * 3 * rate * (1.1 + 60 / 365 * 0.07) * 1.15 * 1.08)
        self.t["costs"][0]["bigger"] = {"answer": "Someone awake", "rate": 900}  # our own people have a day cost, so this would change nothing
        with self.assertRaisesRegex(P.InputError, "days_each"):
            self.run_it()

    def test_bigger_answer_without_a_price_is_not_zero(self):
        self.t["costs"] = [{"name": "Licence", "qty": 1, "unit": "licence", "rate": None, "question": "How many?", "answer": "One",
                            "bigger": {"answer": "Three", "qty": 3}}]
        _, a = self.run_it()
        self.assertIsNone(a["questions"][0]["extra"])
        with tempfile.TemporaryDirectory() as d:
            P.write_excel(Path(d) / "w.xlsx", self.t, self.s, SPEED, *self.run_it())

    def test_over_budget_says_what_would_fit(self):
        self.t["budget"] = 400000
        c, a = self.run_it()
        self.assertLess(a["fit"]["hours"], SPEED["hours"])
        again = P.work_out(self.t, self.s, SPEED, margin=self.s["lowest_profit_percent"], hours=a["fit"]["hours"])
        self.assertAlmostEqual(again["compare"] / 400000, 1, places=3)
        self.t["budget"] = 50000  # less than the other costs alone
        _, a = self.run_it()
        self.assertIsNone(a["fit"]["hours"])
        self.assertGreater(a["fit"]["without_build"], 50000)
        self.t["budget"] = a["fit"]["without_build"] + 100  # room for almost no work is no room
        self.assertIsNone(self.run_it()[1]["fit"]["hours"])
        self.t["budget"] = 9000000
        self.assertIsNone(self.run_it()[1]["fit"])

    def test_standard_risk_amounts_come_from_settings(self):
        self.t["risks"] = [{"item": "old_data", "cost": 99999}, {"item": "late_delivery", "penalty_per_day": 300}]
        self.assertAlmostEqual(self.run_it()[0]["risk"], 0.5 * 12000 + 0.3 * 30 * 300)
        self.t["risks"] = [{"item": "late_delivery"}]
        with self.assertRaisesRegex(P.InputError, "penalty_per_day"):
            self.run_it()

    def test_private_figures_win_over_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(R.find(Path(d)), R.ROOT / "settings.json")
            for name in ("settings.json", "our-rates.xlsx"):
                (Path(d) / name).write_text("{}")
                self.assertEqual(R.find(Path(d)), Path(d) / name)

    def test_repository_holds_only_defaults(self):
        self.assertIs(R.defaults()["sample_rates"], True)
        self.assertEqual(R.defaults()["company"], "[YOUR COMPANY]")
        self.assertEqual(len((P.ROOT / "past-projects.csv").read_text().splitlines()), 1)

    def test_bad_input_is_named(self):
        for change, text in (({"type": "XX"}, "type must"), ({"files": 1, "fields": None}, "both"), ({"files": -1}, "0 or more")):
            t = copy.deepcopy(T)
            t["functions"][0].update(change)
            with self.assertRaisesRegex(P.InputError, text):
                P.check(t, S)
                P.assess(t, S, SPEED)

    def test_size_edges(self):
        size = lambda k, a, b: P.size_of({"name": "x", "type": k, "files": a, "fields": b})
        self.assertEqual([size("EI", 1, 15), size("EI", 1, 16), size("EI", 2, 4), size("EI", 3, 5)], [0, 1, 0, 2])
        self.assertEqual([size("EO", 1, 19), size("EO", 4, 6), size("ILF", 1, 50), size("ILF", 6, 20)], [0, 2, 0, 2])

    def test_own_speed_needs_three_projects(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.csv"
            f.write_text("name,points,hours\nA,100,1000\nB,100,1200\n")
            self.assertEqual(P.team_speed(S, R.read_past(f))["hours"], 15)
            f.write_text(f.read_text() + "C,100,1400\n")
            self.assertEqual(P.team_speed(S, R.read_past(f))["hours"], 12)

    def test_tender_text_never_becomes_formula(self):
        from openpyxl import load_workbook
        self.t["functions"][0]["name"] = '=HYPERLINK("http://x","y")'
        c, a = self.run_it()
        with tempfile.TemporaryDirectory() as d:
            P.write_excel(Path(d) / "w.xlsx", self.t, self.s, SPEED, c, a)
            ws = load_workbook(Path(d) / "w.xlsx")["Functions"]
        self.assertEqual(ws["B4"].data_type, "s")

    def test_modules_and_features_add_up(self):
        for change in ({}, {"price": 500000}, {"costs": [], "risks": [], "contract": {"eperolehan": "once"}}):
            self.t = {**copy.deepcopy(T), **change}
            c, _ = self.run_it()
            features = P.by_feature(c)
            modules = P.by_module(features)
            self.assertEqual(P.total_of(features)["net"], P.quote_rows(c)[0][0][2])
            self.assertEqual(len(features), len(c["functions"]))
            for rows in (features, modules):
                add = lambda k: sum(x[k] for x in rows)
                self.assertEqual(add("net"), P.quote_rows(c)[0][0][2])
                self.assertEqual(add("build"), round(c["build"]))
                self.assertEqual(add("profit"), add("net") - add("cost"))
                for r, x in c["roles"].items():
                    self.assertAlmostEqual(sum(y["roles"][r] for y in rows), x["days"])
        # With nothing else to pay for, the features carry the whole cost, profit and price
        self.assertEqual([add("cost"), add("net"), add("price")], [round(c[k]) for k in ("cost", "net", "price")])

    def test_module_sheet_only_for_software(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            for functions, shown in ((self.t["functions"], True), ([], False)):
                self.t["functions"] = functions
                c, a = self.run_it()
                P.write_excel(Path(d) / "w.xlsx", self.t, self.s, SPEED, c, a)
                self.assertEqual("Modules" in load_workbook(Path(d) / "w.xlsx").sheetnames, shown)

    def test_service_without_software(self):
        self.t["functions"] = []
        self.t["costs"] = [{"name": "Laptop", "qty": 30, "unit": "units", "rate": 3000, "sst": False, "profit_percent": 8},
                           {"name": "Set up laptops", "role": "Developer", "qty": 6}]
        self.t["risks"] = []
        c, a = self.run_it()
        waiting = (90000 + 6 * self.s["day_cost"]["Developer"]) * 60 / 365 * 0.07
        labour = 6 * self.s["day_cost"]["Developer"]
        self.assertAlmostEqual(c["net"], 90000 * 1.1 * 1.08 + labour * 1.1 * 1.15 + waiting * 1.15)
        rows, net, sst, total = P.quote_rows(c)
        self.assertEqual([r[0] for r in rows], ["Laptop", "Set up laptops"])
        self.assertEqual((sum(r[2] for r in rows), net + sst), (net, total))
        self.assertAlmostEqual(sst, rows[1][2] * 0.08, delta=1)  # goods carry no service tax
        self.assertAlmostEqual(rows[0][2], 90000 * 1.1 * 1.08, delta=1)  # waiting cost goes on our own work, not on the laptops
        self.assertIsNone(a["second"])
        with tempfile.TemporaryDirectory() as d:
            P.write_excel(Path(d) / "w.xlsx", self.t, self.s, SPEED, c, a)
            P.write_quote(Path(d) / "q.docx", self.t, self.s, c, a)

    def test_contract_fees_follow_the_circulars(self):
        self.t["price"] = None
        plain = self.run_it()[0]
        self.s["bond_fee_percent"] = 2
        fees = lambda net, months=None, **k: {r[0]: r[1] for r in P.contract_charges(net, 1.08, {"contract": k, "duration_months": months}, self.s)}
        self.assertAlmostEqual(fees(100000, eperolehan="once")["ePerolehan fee"], 800)
        self.assertEqual(fees(2000000, eperolehan="once")["ePerolehan fee"], 9600)
        self.assertEqual(fees(5000000, eperolehan="payments", payments=2)["ePerolehan fee"], 9600)
        bond = "Performance bond, bank fee"
        self.assertEqual(fees(200000, bond_months=12)[bond], 0)
        self.assertAlmostEqual(fees(400000, bond_months=12)[bond], 400000 * 0.025 * 0.02)
        self.assertAlmostEqual(fees(800000, bond_months=12)[bond], 800000 * 0.05 * 0.02)
        self.assertAlmostEqual(fees(300000, 24, bond_months=36)[bond], 3750 * 0.02 * 3)  # example 1 in PK 4.2
        self.assertAlmostEqual(fees(300000, 24, bond_months=36, bond_percent=5)[bond], 15000 * 0.02 * 3)  # the tender's own percentage
        self.t["contract"] = {"eperolehan": "once", "bond_months": 24}
        c, _ = self.run_it()
        self.assertAlmostEqual(c["net"] - sum(r[1] for r in c["charges"]), plain["net"], places=2)
        self.assertAlmostEqual(c["profit"], plain["profit"], places=2)
        self.t["costs"].append({"item": "bond", "qty": 1})
        with self.assertRaisesRegex(P.InputError, "twice"):
            self.run_it()

    def test_budget_before_sst(self):
        self.t["price"], self.t["budget"] = None, 500000
        self.assertTrue(self.run_it()[1]["verdict"].startswith("OVER BUDGET"))
        self.t["budget_before_sst"] = True
        self.assertIn("under budget", self.run_it()[1]["verdict"])

    def test_changed_functions_are_smaller(self):
        f = {"name": "x", "type": "EI"}
        self.assertEqual([round(P.points_of({**f, "work": w}), 2) for w in ("new", "change_own", "change_other", "remove")], [4, 2.52, 3.36, 2])

    def test_range_second_opinion_time_and_awards(self):
        self.t["build_months"], self.t["pace"] = 3, "safe"
        self.t["similar"] = [{"name": n, "price": p, "year": 2026, "source": "test"} for n, p in (("a", 300000), ("b", 500000), ("c", 900000))]
        c, a = self.run_it()
        self.assertTrue(a["span"]["low"] < c["price"] < a["span"]["high"])
        self.assertAlmostEqual(a["second"]["work"], 179 * 10 / 8 * 2439191 / 3311)
        self.assertEqual((a["time"]["late"], a["similar"]["middle"]), (True, 500000))
        self.t["similar"][0].pop("source")
        with self.assertRaisesRegex(P.InputError, "source"):
            self.run_it()

    def default_run(self, **changes):
        s = {**R.defaults(), "sample_rates": False}
        speed = {"hours": 10, "fast": 7, "slow": 15, "own": False, "source": "test"}
        t = {**self.t, "budget": None, "price": None, "margin": None, **changes}
        P.check(t, s)
        return t, s, *P.assess(t, s, speed)

    def test_pace_moves_the_timeline_and_not_the_price(self):
        runs = {p: self.default_run(pace=p) for p in R.PACES}
        self.assertEqual(len({round(r[2]["price"]) for r in runs.values()}), 1)
        paces = runs["fast"][3]["time"]["paces"]
        for p, share in (("steady", 0.8), ("fast", 0.5), ("fastest", 0.3)):
            self.assertAlmostEqual(paces[p]["months"], paces["safe"]["months"] * share)
            self.assertAlmostEqual(paces[p]["people"], paces["safe"]["people"])
            self.assertAlmostEqual(paces[p]["total"] - paces[p]["months"], 4 / P.WEEKS)
        said = {p: any("target, not proven" in w for w in r[3]["warnings"]) for p, r in runs.items()}
        self.assertEqual(said, {"safe": False, "steady": False, "fast": True, "fastest": True})

    def test_time_too_short_holds_the_quotation(self):
        total = self.default_run()[3]["time"]["paces"]
        a = self.default_run(pace="safe", build_months=total["steady"]["total"] + 0.1)[3]
        self.assertEqual((a["time"]["late"], a["time"]["fits"]), (True, "steady"))
        self.assertIn("The timeline is longer than the time the client gives", a["blocks"])
        self.assertEqual(self.default_run(pace="safe", build_months=1, show_timeline=False)[3]["blocks"], [])
        self.assertEqual(self.default_run(build_months=0.5)[3]["time"]["fits"], "none")

    def test_small_job_time_follows_the_work(self):
        s = R.defaults()
        self.assertLess(P.work_months(10, 10, s), 1)
        edge = 3 * 19 * 8 / 10  # points in 3 staff-months, where the two rules meet
        self.assertAlmostEqual(P.work_months(edge * 0.9999, 10, s), P.work_months(edge * 1.0001, 10, s), 2)

    def test_low_prices_show_the_loss_and_need_a_yes(self):
        ways = {w["way"]: w for w in self.default_run()[3]["ways"]}
        prices = [ways[w]["price"] for w in ("premium", "standard", "sharp", "volume", "low")]
        self.assertEqual(prices, sorted(prices, reverse=True))
        self.assertAlmostEqual(ways["low"]["profit"], 0, 2)
        self.assertLess(ways["low"]["slip"], 0)
        self.assertIsNone(ways["low"]["jobs"])
        self.assertAlmostEqual(ways["volume"]["year_profit"], ways["volume"]["profit"] * 12 / ways["volume"]["months"])
        self.assertAlmostEqual(ways["standard"]["slip"], ways["standard"]["profit"])
        _, _, c, a = self.default_run(pricing="low", budget=10**7)
        self.assertAlmostEqual(c["price"], ways["low"]["price"])
        self.assertIn("low price is not accepted", " ".join(a["blocks"]))
        self.assertIn("accept the risk", a["advice"])
        a = self.default_run(pricing="low", budget=10**7, accept_low_price=True)[3]
        self.assertEqual(a["blocks"], [])
        self.assertTrue(a["verdict"].startswith("LOW ON PURPOSE") and "SAFE" not in a["verdict"])
        self.assertTrue(self.default_run(pricing="low", accept_low_price=True, price=1000)[3]["verdict"].startswith("TOO LOW"))

    def test_own_speed_is_not_made_faster_twice(self):
        s = R.defaults()
        own = {"hours": 5, "fast": 4, "slow": 7, "own": True}
        self.assertEqual(P.pace_hours(s, own), {"safe": 7, "steady": 5, "fast": 4.5, "fastest": 4})
        self.assertEqual(P.pace_hours({**s, "hours_per_point": 6}, {**own, "own": False})["steady"], 5)

    def test_unknown_pace_or_pricing_is_named(self):
        for key in ("pace", "price_pace", "pricing"):
            with self.assertRaisesRegex(P.InputError, key):
                self.default_run(**{key: "turbo"})

    def test_quotation_shows_weeks_and_not_how(self):
        import zipfile
        for language, title in (("en", "Timeline"), ("ms", "Jadual pelaksanaan")):
            t, s, c, a = self.default_run(language=language)
            rows = P.client_timeline(t, s, a, P.WORDS[language])
            self.assertEqual(len(rows), 7)
            with tempfile.TemporaryDirectory() as d:
                P.write_quote(Path(d) / "q.docx", t, s, c, a)
                xml = zipfile.ZipFile(Path(d) / "q.docx").read("word/document.xml").decode()
            self.assertIn(title, xml)
            self.assertIsNone(re.search(r"\b(AI|pace|modern|volume|standard|traditional)\b", xml))
            self.assertEqual(P.client_timeline({**t, "show_timeline": False}, s, a, P.WORDS[language]), [])

    def test_yearly_penalty_uses_budget(self):
        self.t["budget"] = 365000
        self.t["risks"] = [{"item": "late_delivery", "penalty_percent_a_year": 8}]
        self.assertAlmostEqual(self.run_it()[0]["risk"], 0.3 * 30 * 80)


class RatesTest(unittest.TestCase):
    def test_form_keeps_every_figure(self):
        base = R.defaults()
        past = [{"name": "Old job", "points": 100, "hours": 900, "price": 50000, "result": "Won"}]
        with tempfile.TemporaryDirectory() as d:
            R.write_form(Path(d) / "r.xlsx", base, past)
            s, back = R.load(Path(d) / "r.xlsx")
        self.assertEqual(back, past)
        plain = lambda x: {k: {**v, "sst": v.get("sst", True), "monthly": bool(v.get("monthly"))} for k, v in x["cost_items"].items()}
        self.assertEqual(plain(s), plain(base))
        for key in set(base) - {"cost_items"}:
            self.assertEqual(s[key], base[key], key)

    def test_person_edits_in_excel(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.xlsx"
            R.write_form(f, R.defaults())
            wb = load_workbook(f)
            for r in wb["Company"].iter_rows(min_row=4):
                if r[0].value == "Overhead, %":
                    r[1].value, r[1].number_format = 0.12, "0%"
                if r[0].value == R.CONFIRMED:
                    r[1].value = "yes"
            wb["Standard prices"].cell(wb["Standard prices"].max_row + 1, 1, "Drone")
            wb.save(f)
            s, _ = R.load(f)
            self.assertEqual((s["overhead_percent"], s["sample_rates"], s["cost_items"]["drone"]["rate"]), (12, False, None))
            wb["Company"]["B5"] = "about 15"
            wb.save(f)
            with self.assertRaisesRegex(R.RatesError, "Company, row 5.*must be a number"):
                R.load(f)

    def test_unknown_answer_is_refused(self):
        self.assertEqual(R.merge(R.defaults(), {"day_cost": {"Developer": 480}})["day_cost"]["Developer"], 480)
        with self.assertRaisesRegex(R.RatesError, "overheads"):
            R.merge(R.defaults(), {"overheads": 5})

    def test_existing_form_is_not_lost(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "our-rates.xlsx"
            run = lambda *a: subprocess.run([sys.executable, str(R.ROOT / "scripts/rates.py"), "form", "--out", str(f), *a], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            self.assertIn("already exists", run().stderr)
            self.assertEqual(run("--from", str(f)).returncode, 0)
            self.assertEqual(len(list(Path(d).glob("our-rates.before-*.xlsx"))), 1)

    def test_finished_projects_from_a_conversation(self):
        past = R.add_projects([{"name": "Clinic", "points": 200, "hours": 1890}],
                              [{"name": "Clinic", "points": 210, "hours": 1890, "price": 310000, "result": "Won"}, {"name": "Assets", "hours": 900}])
        self.assertEqual([(p["name"], p["points"], p["price"]) for p in past], [("Clinic", 210, 310000), ("Assets", None, None)])
        for bad in ({"points": 5}, {"name": "A", "hours": "many"}, {"name": "A", "hours": 0}, {"name": "A", "client": "X"}):
            with self.assertRaises(R.RatesError):
                R.add_projects([], [bad])

    def rates(self, *args):
        import subprocess
        return subprocess.run([sys.executable, str(R.ROOT / "scripts/rates.py"), *map(str, args)], capture_output=True, text=True)

    def test_confirm_keeps_the_answers_and_stops_asking(self):
        with tempfile.TemporaryDirectory() as d:
            f, a = Path(d) / "new/our-rates.xlsx", Path(d) / "answers.json"
            source = R.ROOT / "settings.json"
            self.assertIn("NOT CONFIRMED YET", self.rates("show", source).stdout)
            self.assertEqual(self.rates("confirm", "--from", source, "--out", f).returncode, 0)
            self.assertEqual(R.load(f)[0]["overhead_percent"], R.defaults()["overhead_percent"])
            self.assertIs(R.load(f)[0]["sample_rates"], False)
            a.write_text(json.dumps({"overhead_percent": 18, "cost_items": {"hosting": {"rate": 1200}}}))
            self.assertEqual(self.rates("confirm", "--from", f, "--out", f, "--answers", a).returncode, 0)
            shown = self.rates("show", f).stdout
            self.assertIn("(confirmed)", shown)
            self.assertIn("Overhead, %: 18\n", shown)
            self.assertIn("Hosting in Malaysia, RM1,200.00, unit: months, paid every month\n", shown)
            self.assertIn("Security test, RM10,000.00, unit: test (default)", shown)
            self.assertEqual(len(list(f.parent.glob("our-rates.before-*.xlsx"))), 1)

    def test_form_made_with_the_old_question_still_reads(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.xlsx"
            R.write_form(f, R.defaults())
            wb = load_workbook(f)
            for answer, draft in (("No", True), ("Yes", False)):
                for r in wb["Company"].iter_rows(min_row=4):
                    if r[0].value in (R.CONFIRMED, R.OLD_CONFIRMED):
                        r[0].value, r[1].value = R.OLD_CONFIRMED, answer
                wb.save(f)
                self.assertIs(R.load(f)[0]["sample_rates"], draft)

    def test_older_form_reads_without_the_new_lines(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.xlsx"
            R.write_form(f, R.merge(R.defaults(), {"pace": "steady", "pricing": "volume"}))
            self.assertEqual([R.load(f)[0][k] for k in ("pace", "pricing")], ["steady", "volume"])
            wb = load_workbook(f)
            ws, new = wb["Company"], {label for key, label, _ in R.FIGURES if key in R.NEW_LINES}
            for i in range(ws.max_row, 3, -1):
                if ws.cell(i, 1).value in new:
                    ws.delete_rows(i)
            wb.save(f)
            self.assertEqual([R.load(f)[0][k] for k in ("pace", "pricing")], ["fast", "standard"])
        with self.assertRaisesRegex(R.RatesError, "pace"):
            R.merge(R.defaults(), {"pace": "turbo"})

    def test_work_speed_in_everyday_words(self):
        s = R.merge(R.defaults(), {"days_for_a_simple_form": 4})
        self.assertEqual([s[k] for k in ("hours_per_point", "fast_hours_per_point", "slow_hours_per_point")], [8, 5.6, 12])
        self.assertNotIn("days_for_a_simple_form", s)
        for bad in (0, "four", True):
            with self.assertRaisesRegex(R.RatesError, "days_for_a_simple_form"):
                R.merge(R.defaults(), {"days_for_a_simple_form": bad})

    def test_own_file_is_told_apart_from_the_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            R.write_form(Path(d) / "r.xlsx", R.defaults())
            self.assertTrue(R.load(Path(d) / "r.xlsx")[0]["own_rates"])
        self.assertFalse(R.load(R.ROOT / "settings.json")[0]["own_rates"])


class HelpersTest(unittest.TestCase):
    def test_each_helper_has_its_model_and_cannot_leak(self):
        expected = {"reader": ("haiku", "Read, Grep, Glob"), "checker": ("opus", "Read, Grep, Glob"),
                    "researcher": ("sonnet", "WebSearch, WebFetch")}
        found = {}
        for f in (ROOT / "agents").glob("*.md"):
            head = dict(line.split(": ", 1) for line in f.read_text().split("---")[1].strip().splitlines())
            found[head["name"]] = (head["model"], head["tools"])
        self.assertEqual(found, expected)

    def test_guides_named_in_the_skill_exist(self):
        skill = ROOT / "skills/tender-price"
        for f in [skill / "SKILL.md", *(skill / "references").glob("*.md")]:
            for name in re.findall(r"`(?:references/)?([a-z-]+\.md)`", f.read_text()):
                self.assertTrue((skill / "references" / name).exists(), f"{f.name} names {name}")


if __name__ == "__main__":
    unittest.main()
