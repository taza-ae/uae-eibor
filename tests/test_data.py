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
