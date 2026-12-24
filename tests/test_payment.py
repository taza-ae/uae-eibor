"""The payment functions against the shared vectors and a few properties."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
import uae_eibor as ue  # noqa: E402

with open(os.path.join(ROOT, "tests", "vectors.json"), encoding="utf-8") as f:
    V = json.load(f)


class Payment(unittest.TestCase):
    def test_vectors(self):
        for c in V["payment"]:
            self.assertAlmostEqual(ue.monthly_payment(c["principal"], c["rate_pct"], c["years"]), c["expected"], delta=0.006)

    def test_moves(self):
        for c in V["move"]:
            got = ue.one_point_move(c["principal"], c["rate_pct"], c["years"], c["move_pp"])
            self.assertAlmostEqual(got["difference_per_month"], c["difference_per_month"], delta=0.011)

    def test_payment_rises_with_the_rate(self):
        last = 0
        for q in range(0, 60):
            pay = ue.monthly_payment(1000000, q / 4.0, 25)
            self.assertGreater(pay, last)
            last = pay

    def test_loan_is_repaid(self):
        self.assertAlmostEqual(ue.balance_after(1000000, 5.25, 25, 300), 0.0, delta=0.01)
        self.assertAlmostEqual(ue.balance_after(1000000, 5.25, 25, 0), 1000000, delta=0.01)
        self.assertLess(ue.balance_after(1000000, 5.25, 25, 120), 1000000)

    def test_zero_rate(self):
        self.assertAlmostEqual(ue.monthly_payment(120000, 0, 10), 1000.0)

    def test_floor(self):
        self.assertEqual(ue.loan_rate(0.5, 1.5, floor_pct=2.99), 2.99)
        self.assertAlmostEqual(ue.loan_rate(4.6, 1.5, floor_pct=2.99), 6.1)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            ue.monthly_payment(1000, 5, 0)
        with self.assertRaises(ValueError):
            ue.ltv_cap(1000000, "tourist", "first")


class Rules(unittest.TestCase):
    def test_ltv(self):
        for c in V["ltv"]:
            self.assertEqual(ue.ltv_cap(c["price"], c["buyer"], c["home"]), c["expected"], c)

    def test_max_loan(self):
        self.assertEqual(ue.max_loan(2000000, "expatriate", "first"), 1600000)

    def test_rent_counted(self):
        for c in V["rent_counted"]:
            self.assertEqual(ue.rent_counted(c["annual_rent"]), c["expected"])
        with self.assertRaises(ValueError):
            ue.rent_counted(-1)

    def test_debt_burden(self):
        for c in V["debt_burden"]:
            got = ue.debt_burden(c["payment"], c["income"], c["other"])
            self.assertAlmostEqual(got["share"], c["share"], places=4)
            self.assertEqual(got["within_cap"], c["within_cap"])

    def test_stress_band(self):
        rows = ue.stress_test(1600000, 6.1, 25, 40000)
        self.assertEqual([r["case"] for r in rows], ["current", "stress_low", "stress_high"])
        self.assertAlmostEqual(rows[1]["rate_pct"], 8.1)
        self.assertAlmostEqual(rows[2]["rate_pct"], 10.1)
        self.assertLess(rows[0]["payment"], rows[1]["payment"])

    def test_term_cap_is_25(self):
        self.assertEqual(ue.load_rules()["cbuae.tenor_max"]["value"], 25)


if __name__ == "__main__":
    unittest.main()
