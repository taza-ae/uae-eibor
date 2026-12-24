"""The data files: shape, ranges, and that they are what the build script produces."""
import csv
import datetime
import json
import os
import subprocess
import sys
import unittest
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import fixings  # noqa: E402

T = fixings.TENORS


def read(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Daily(unittest.TestCase):
    rows = read("eibor_daily_2009_2016.csv")

    def test_range_and_order(self):
        dates = [r["date"] for r in self.rows]
        self.assertEqual(dates, sorted(set(dates)))
        self.assertEqual(dates[0], "2009-10-01")
        self.assertEqual(dates[-1], "2016-12-29")
        self.assertGreater(len(dates), 2000)

    def test_only_the_open_years_are_republished(self):
        # Daily fixings after 2016 exist only on the Central Bank's site, whose terms do not
        # allow republishing them; this file must never grow past the open portal's file.
        self.assertTrue(all(r["date"] <= "2016-12-31" for r in self.rows))
        tracked = subprocess.run(["git", "ls-files", "incoming"], cwd=ROOT, capture_output=True, text=True).stdout
        self.assertFalse([p for p in tracked.split() if p.lower().endswith((".xls", ".xlsx"))])

    def test_rates_are_plausible(self):
        for r in self.rows:
            datetime.date.fromisoformat(r["date"])
            vals = [float(r[t]) for t in T if r[t] != ""]
            self.assertGreaterEqual(len(vals), 5, r)
            self.assertTrue(all(0 < v < 6 for v in vals), r)

    def test_first_row_matches_the_source(self):
        first = self.rows[0]
        self.assertEqual(first["value_date"], "2009-10-04")
        self.assertEqual(first["week_1"], "0.74286")
        self.assertEqual(first["month_3"], "1.97857")
        self.assertEqual(first["year_1"], "2.49571")
        self.assertEqual(first["overnight"], "")

    def test_tenor_coverage(self):
        on = [r["date"] for r in self.rows if r["overnight"]]
        m2 = [r["date"] for r in self.rows if r["month_2"]]
        self.assertEqual(on[0], "2013-06-25")
        self.assertEqual(m2[-1], "2013-12-09")


class Monthly(unittest.TestCase):
    rows = read("eibor_monthly.csv")

    def test_months_run_without_a_gap(self):
        months = [r["month"] for r in self.rows]
        self.assertEqual(months[0], "2009-10")
        y, m = 2009, 10
        for got in months:
            self.assertEqual(got, "%04d-%02d" % (y, m))
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)

    def test_averages_come_from_the_daily_file(self):
        daily = read("eibor_daily_2009_2016.csv")
        for row in self.rows:
            if row["source"] != "open_data_portal_daily":
                continue
            days = [d for d in daily if d["date"].startswith(row["month"])]
            self.assertEqual(len(days), int(row["fixing_days"]))
            vals = [Decimal(d["month_3"]) for d in days if d["month_3"]]
            exact = sum(vals) / len(vals)
            self.assertLessEqual(abs(Decimal(row["month_3"]) - exact), Decimal("0.00005"), row["month"])

    def test_halves_round_up_in_every_python_version(self):
        # The exact averages end in 5 at the fifth decimal: 2.14375, 2.26945, 1.62075.
        rows = {r["month"]: r for r in self.rows}
        self.assertEqual(rows["2010-12"]["month_3"], "2.1438")
        self.assertEqual(rows["2011-04"]["month_6"], "2.2695")
        self.assertEqual(rows["2013-01"]["year_1"], "1.6208")
        self.assertEqual(rows["2009-10"]["month_3"], "1.9797")
        self.assertEqual(fixings.average([0.1, 0.2, 0.00015]), 0.1001)
        self.assertEqual(fixings.average([1.00005]), 1.0001)
        self.assertIsNone(fixings.average([]))

    def test_sources_are_named(self):
        self.assertTrue(all(r["source"] in ("open_data_portal_daily", "central_bank_yearly_file") for r in self.rows))
        self.assertTrue(all(r["source"] == "open_data_portal_daily" for r in self.rows if r["month"] <= "2016-12"))


class Reported(unittest.TestCase):
    """The 3-month EIBOR stated in the Central Bank's own reports."""
    rows = read("eibor_3m_reported.csv")
    MEASURES = {"start of month", "middle of month", "end of month", "month", "quarter average"}

    def test_every_figure_names_its_report_and_page(self):
        for r in self.rows:
            self.assertTrue(r["source_url"].startswith("https://centralbank.ae/media/") and r["source_url"].endswith(".pdf"), r)
            self.assertRegex(r["where"], r"^page \d+, section 4\.\d")
            self.assertIn(r["measure"], self.MEASURES)
            self.assertRegex(r["period"], r"^20(1[7-9]|2\d)-(Q[1-4]|0[1-9]|1[0-2])$")
            self.assertEqual("Q" in r["period"], r["measure"] == "quarter average", r)

    def test_one_preferred_figure_for_each_period(self):
        keys = {(r["period"], r["measure"]) for r in self.rows}
        preferred = [(r["period"], r["measure"]) for r in self.rows if r["preferred"] == "yes"]
        self.assertEqual(sorted(keys), sorted(preferred))

    def test_two_reports_on_one_period_agree_to_a_tenth(self):
        by = {}
        for r in self.rows:
            by.setdefault((r["period"], r["measure"]), []).append(float(r["rate_pct"]))
        for key, vals in by.items():
            self.assertLessEqual(max(vals) - min(vals), 0.1, key)

    def test_known_figures(self):
        got = {(r["period"], r["measure"]): r["rate_pct"] for r in self.rows if r["preferred"] == "yes"}
        self.assertEqual(got[("2017-12", "end of month")], "1.80")
        self.assertEqual(got[("2019-Q1", "quarter average")], "2.81")
        self.assertEqual(got[("2019-Q3", "quarter average")], "2.43")
        self.assertEqual(got[("2020-Q2", "quarter average")], "1.05")
        self.assertEqual(got[("2021-12", "month")], "0.39")

    def test_it_stays_a_list_of_quoted_figures(self):
        # Statements from reports, never a copy of the daily series.
        self.assertLess(len(self.rows), 100)


class MortgageRules(unittest.TestCase):
    rows = {r["id"]: r for r in read("mortgage_rules.csv")}

    def test_the_seven_rules(self):
        self.assertEqual(sorted(self.rows), ["cbuae.dbr_housing_programme", "cbuae.dbr_max", "cbuae.dbr_rent_deduction",
                                             "cbuae.dbr_stress_test", "cbuae.income_multiple_max", "cbuae.ltv",
                                             "cbuae.tenor_max"])

    def test_rent_and_housing_programme(self):
        self.assertEqual(self.rows["cbuae.dbr_rent_deduction"]["value"], "2")
        v = json.loads(self.rows["cbuae.dbr_housing_programme"]["value"])
        self.assertEqual((v["dbr_max"], v["ltv_max"], v["property_value_lte"]), (0.6, 0.85, 5000000))
        self.assertEqual(self.rows["cbuae.dbr_housing_programme"]["where"], "Article (5)")

    def test_reference_only_where_the_record_exists_there(self):
        for i in ("cbuae.dbr_rent_deduction", "cbuae.dbr_housing_programme"):
            self.assertEqual(self.rows[i]["reference"], "")
        self.assertTrue(self.rows["cbuae.ltv"]["reference"].endswith("/dubai-property-rules"))


class Words(unittest.TestCase):
    """What a reader sees first must match the files."""

    def text(self, name):
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            return " ".join(f.read().split())

    def test_the_period_is_in_the_first_lines(self):
        head = self.text("README.md").split("## In short")[0]
        for phrase in ("October 2009 to December 2016", "2017 to 2021", "July 2020", "CSV"):
            self.assertIn(phrase, head)

    def test_versions_agree(self):
        import re
        version = re.search(r"## (\d+\.\d+\.\d+) ", self.text("CHANGELOG.md")).group(1)
        self.assertIn('version: "%s"' % version, self.text("CITATION.cff"))

    def test_columns_are_described_for_every_table(self):
        with open(os.path.join(ROOT, ".github", "editions", "uae-eibor", "columns.json"), encoding="utf-8") as f:
            described = json.load(f)
        for name in sorted(os.listdir(os.path.join(ROOT, "data"))):
            if name.endswith(".csv"):
                with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
                    self.assertEqual(next(csv.reader(f)), list(described[name]["columns"]), name)


class LastCheck(unittest.TestCase):
    def test_a_silent_source_keeps_its_date(self):
        import tempfile
        import refresh
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "last_check.json")
            refresh.record_check({"a": "no new file", "b": "no new change"}, "2027-01-04", p)
            doc = refresh.record_check({"a": None, "b": "no new change"}, "2027-02-04", p)
        self.assertEqual(doc["looked_on"], "2027-02-04")
        self.assertEqual(doc["sources"]["a"]["answered_on"], "2027-01-04")
        self.assertEqual(doc["sources"]["b"]["answered_on"], "2027-02-04")


class BaseRate(unittest.TestCase):
    rows = read("base_rate.csv")

    def test_chain(self):
        self.assertGreaterEqual(len(self.rows), 15)
        dates = [r["effective_date"] for r in self.rows]
        self.assertEqual(dates, sorted(set(dates)))
        for prev, row in zip(self.rows, self.rows[1:]):
            self.assertEqual(row["previous_rate_pct"], prev["rate_pct"], row)
            self.assertEqual(int(row["change_bp"]), round((float(row["rate_pct"]) - float(prev["rate_pct"])) * 100), row)

    def test_every_change_has_an_announcement(self):
        for r in self.rows:
            self.assertTrue(r["source_url"].startswith("https://www.wam.ae/"), r)
            self.assertIn(r["level_basis"], ("stated", "derived from the previous level", "derived from the next level"))


class Parser(unittest.TestCase):
    def test_central_bank_layout(self):
        # The layout of the Central Bank's own table: tenor short names, long dates, value date last.
        rows = [["EIBOR Rates"], [],
                ["Date", "O/N", "1W", "1M", "3M", "6M", "1Y", "Value Date"],
                ["02 January 2017", "0.5", "0.8", "1.0", "1.4", "1.7", "2.1", "04 January 2017"],
                ["03 January 2017", "0.7", "1.0", "1.2", "1.6", "1.9", "2.3", "05 January 2017"],
                ["Source: Central Bank"],
                ["42767", "0.6", "0.9", "1.1", "1.5", "1.8", "2.2", "42769"]]
        daily = fixings.parse_table(rows)
        self.assertEqual([d["date"] for d in daily], ["2017-01-02", "2017-01-03", "2017-02-01"])
        self.assertEqual(daily[0]["value_date"], "2017-01-04")
        self.assertIsNone(daily[0]["month_2"])
        monthly = fixings.monthly_averages(daily, "central_bank_yearly_file")
        self.assertEqual(monthly[0]["month"], "2017-01")
        self.assertEqual(monthly[0]["fixing_days"], 2)
        self.assertAlmostEqual(monthly[0]["month_3"], 1.5)
        self.assertAlmostEqual(monthly[1]["overnight"], 0.6)

    def test_conflicting_rows_are_refused(self):
        rows = [["Date", "1W", "1M", "3M"], ["01-02-2015", "1", "1", "1"], ["01-02-2015", "2", "2", "2"]]
        with self.assertRaises(ValueError):
            fixings.parse_table(rows)


class Build(unittest.TestCase):
    def test_committed_files_are_current(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_summary(self):
        with open(os.path.join(ROOT, "data", "summary.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["example_one_point"]["difference_per_month"], 597.11)
        self.assertEqual(s["daily_first"], "2009-10-01")


if __name__ == "__main__":
    unittest.main()
