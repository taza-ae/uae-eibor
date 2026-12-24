"""What a move in EIBOR does to a UAE home-loan payment.

Plain functions, standard library only. Rates are in percent a year, money in dirhams,
terms in years. The loan is a level-payment (annuity) loan with monthly payments and
interest charged on the reducing balance at one twelfth of the yearly rate each month.
Banks' own day-count and rounding rules shift the result by a few dirhams.

The caps come from the Central Bank of the UAE's Regulations Regarding Mortgage Loans
(data/mortgage_rules.json has each rule with its article). Reference figures, not advice.
"""
import csv
import json
import os

__all__ = [
    "monthly_payment", "loan_rate", "one_point_move", "rate_ladder", "balance_after",
    "ltv_cap", "max_loan", "debt_burden", "stress_test", "rent_counted", "load_rules", "load_monthly",
]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def monthly_payment(principal, rate_pct, years):
    """Level monthly payment of a loan of `principal` at `rate_pct` a year over `years`."""
    if principal < 0 or years <= 0:
        raise ValueError("principal must not be negative and the term must be positive")
    n = int(round(years * 12))
    r = rate_pct / 100.0 / 12.0
    if abs(r) < 1e-12:
        return principal / n
    return principal * r / (1.0 - (1.0 + r) ** -n)


def loan_rate(eibor_pct, margin_pct, floor_pct=None):
    """Rate of a variable loan: EIBOR plus the bank's margin, not below the floor if one is set."""
    rate = eibor_pct + margin_pct
    if floor_pct is not None and rate < floor_pct:
        rate = floor_pct
    return rate


def balance_after(principal, rate_pct, years, months_paid):
    """Balance still owed after `months_paid` level payments."""
    n = int(round(years * 12))
    if not 0 <= months_paid <= n:
        raise ValueError("months_paid must be between 0 and the number of payments")
    r = rate_pct / 100.0 / 12.0
    if abs(r) < 1e-12:
        return principal * (1.0 - months_paid / n)
    pay = monthly_payment(principal, rate_pct, years)
    return principal * (1.0 + r) ** months_paid - pay * ((1.0 + r) ** months_paid - 1.0) / r


def one_point_move(principal, rate_pct, years, move_pp=1.0):
    """Payment before and after the rate moves by `move_pp` percentage points.

    The loan is re-priced on the same balance and the same remaining term, which is what
    happens at a reset date of a loan priced as EIBOR plus a margin.
    """
    before = monthly_payment(principal, rate_pct, years)
    after = monthly_payment(principal, rate_pct + move_pp, years)
    n = int(round(years * 12))
    return {
        "rate_before_pct": rate_pct,
        "rate_after_pct": rate_pct + move_pp,
        "payment_before": round(before, 2),
        "payment_after": round(after, 2),
        "difference_per_month": round(after - before, 2),
        "difference_per_year": round((after - before) * 12, 2),
        "difference_pct": round((after / before - 1.0) * 100.0, 2) if before else None,
        "interest_over_term_before": round(before * n - principal, 2),
        "interest_over_term_after": round(after * n - principal, 2),
    }


def rate_ladder(principal, years, rates_pct):
    """Payment at each rate of `rates_pct`: the table behind the chart."""
    return [{"rate_pct": r, "payment": round(monthly_payment(principal, r, years), 2)} for r in rates_pct]


def load_rules(path=None):
    """The mortgage rules as a dict id -> record."""
    with open(path or os.path.join(ROOT, "data", "mortgage_rules.json"), encoding="utf-8") as f:
        return {r["id"]: r for r in json.load(f)["rules"]}


def ltv_cap(price, buyer="expatriate", home="first", rules=None):
    """Highest loan-to-value share the Central Bank allows for this buyer and home.

    buyer: 'uae_national' or 'expatriate'. home: 'first', 'second_or_investment' or 'off_plan'.
    A first home priced at exactly AED 5,000,000 bought by an expatriate is covered by neither
    band of the text ('less than' and 'more than'); the lower cap is returned for it.
    """
    rules = rules or load_rules()
    bands = rules["cbuae.ltv"]["value"]
    if home == "off_plan":
        return next(b["ltv_max"] for b in bands if b["home"] == "off_plan")
    if buyer not in ("uae_national", "expatriate"):
        raise ValueError("buyer must be 'uae_national' or 'expatriate'")
    if home not in ("first", "second_or_investment"):
        raise ValueError("home must be 'first', 'second_or_investment' or 'off_plan'")
    fits = []
    for b in bands:
        if b["buyer"] != buyer or b["home"] != home:
            continue
        if "property_value_lte" in b and not price <= b["property_value_lte"]:
            continue
        if "property_value_lt" in b and not price < b["property_value_lt"]:
            continue
        if "property_value_gt" in b and not price > b["property_value_gt"]:
            continue
        fits.append(b["ltv_max"])
    if fits:
        return min(fits)
    return min(b["ltv_max"] for b in bands if b["buyer"] == buyer and b["home"] == home)


def max_loan(price, buyer="expatriate", home="first", rules=None):
    """Largest loan the loan-to-value cap allows on a home of this price."""
    return round(price * ltv_cap(price, buyer, home, rules), 2)


def debt_burden(payment, monthly_income, other_debt_payments=0.0, rules=None):
    """All monthly debt payments as a share of gross monthly income, against the cap."""
    rules = rules or load_rules()
    cap = rules["cbuae.dbr_max"]["value"]
    if monthly_income <= 0:
        raise ValueError("monthly income must be positive")
    share = (payment + other_debt_payments) / monthly_income
    return {"share": round(share, 4), "cap": cap, "within_cap": share <= cap + 1e-12}


def stress_test(principal, rate_pct, years, monthly_income, other_debt_payments=0.0, rules=None):
    """The debt burden at the loan's rate and at the lender's stress rates.

    The Regulations ask lenders to test the debt burden at 2 to 4 percentage points above the
    loan's current rate; both ends of that band are returned.
    """
    rules = rules or load_rules()
    band = rules["cbuae.dbr_stress_test"]["value"]
    out = []
    for label, pp in (("current", 0.0), ("stress_low", band["min_pp"]), ("stress_high", band["max_pp"])):
        pay = monthly_payment(principal, rate_pct + pp, years)
        row = {"case": label, "rate_pct": rate_pct + pp, "payment": round(pay, 2)}
        row.update(debt_burden(pay, monthly_income, other_debt_payments, rules))
        out.append(row)
    return out


def rent_counted(annual_rent, rules=None):
    """The most a lender may count of a year's rent from an investment property in the debt burden calculation.

    The Regulations ask for a deduction of at least two months' rent for empty periods; a lender may deduct more.
    """
    rules = rules or load_rules()
    if annual_rent < 0:
        raise ValueError("rent must not be negative")
    return round(annual_rent * (12 - rules["cbuae.dbr_rent_deduction"]["value"]) / 12.0, 2)


def load_monthly(path=None):
    """Monthly averages of EIBOR as a list of dicts (numbers as floats, gaps as None)."""
    out = []
    with open(path or os.path.join(ROOT, "data", "eibor_monthly.csv"), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rec = {"month": row["month"], "fixing_days": int(row["fixing_days"]), "source": row["source"]}
            for k, v in row.items():
                if k not in rec:
                    rec[k] = float(v) if v != "" else None
            out.append(rec)
    return out
