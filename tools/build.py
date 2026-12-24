#!/usr/bin/env python3
"""Build every data file of this repository from its sources.

    python tools/build.py            rebuild data/ and docs/data.js
    python tools/build.py --check    rebuild in memory and fail if a committed file differs

Sources
  sources/bayanat/*.xlsx   daily fixings October 2009 to December 2016, from the UAE open data
                           portal (CC BY 4.0). Republished here as data/eibor_daily_2009_2016.csv.
  incoming/*.xlsx, *.xls   the yearly workbooks from the Central Bank of the UAE's EIBOR page, if a
                           person has downloaded them. They are read for monthly averages only and
                           are never committed (see SOURCES.md for why).
  data/base_rate.json      the Base Rate, one record per announced change, kept by hand.
  data/mortgage_rules.json the mortgage rules, kept by hand from the official text.
  data/eibor_3m_reported.json  the 3-month EIBOR stated in the Central Bank's own reports, kept by hand.
"""
import csv
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "python"))

import fixings  # noqa: E402
import report  # noqa: E402
import xlsx  # noqa: E402
import uae_eibor  # noqa: E402

T = fixings.TENORS
BAYANAT = os.path.join(ROOT, "sources", "bayanat", "emirates-interbank-offered-rates-2009-2016.xlsx")
SRC_OPEN = "open_data_portal_daily"
SRC_BANK = "central_bank_yearly_file"


def fmt(value, digits):
    return "" if value is None else ("%." + str(digits) + "f") % value


def to_csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def read_workbook(path):
    if path.lower().endswith(".xlsx"):
        return xlsx.read_rows(path)
    try:
        import xlrd  # only the Central Bank's oldest files are .xls
    except ImportError:
        raise SystemExit("%s is an old .xls workbook: run `pip install xlrd` or save it as .xlsx" % path)
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    rows = []
    for i in range(sheet.nrows):
        row = []
        for c in sheet.row(i):
            if c.ctype == xlrd.XL_CELL_DATE:
                row.append(str(int(c.value)))
            else:
                row.append(str(c.value))
        rows.append(row)
    return rows


def blank_thin_tenors(monthly, daily):
    """Leave a tenor's average empty in a month where it was published on fewer than half the days."""
    count = {}
    for rec in daily:
        m = rec["date"][:7]
        for t in T:
            if rec[t] is not None:
                count[(m, t)] = count.get((m, t), 0) + 1
    for row in monthly:
        for t in T:
            if row[t] is not None and count.get((row["month"], t), 0) * 2 < row["fixing_days"]:
                row[t] = None
    return monthly


def period_span(period, measure):
    """First and last month of a period as month numbers, plus the point inside it (0 to 1)."""
    y = int(period[:4])
    if "Q" in period:
        m = y * 12 + (int(period[-1]) - 1) * 3
        return m, m + 3, None
    m = y * 12 + int(period[5:7]) - 1
    return m, m + 1, {"start of month": 0.1, "middle of month": 0.5, "month": 0.5, "end of month": 1.0}[measure]


def reported(doc):
    """Rows of the reported 3-month figures in time order. `preferred` marks one row for each period and measure:
    the figure with the most decimals, and of those the one from the later report."""
    order = ["start of month", "middle of month", "month", "end of month", "quarter average"]
    rows = []
    for k, rep in enumerate(doc["reports"]):
        for f in rep["figures"]:
            rows.append(dict(f, report=rep, k=k))
    best = {}
    for r in rows:
        key = (r["period"], r["measure"])
        rank = (len(r["rate_pct"].split(".")[1]), r["k"])
        if key not in best or rank > best[key][0]:
            best[key] = (rank, id(r))
    for r in rows:
        r["preferred"] = best[(r["period"], r["measure"])][1] == id(r)
    rows.sort(key=lambda r: (period_span(r["period"], r["measure"])[1] if "Q" in r["period"] else
                             period_span(r["period"], r["measure"])[0] + period_span(r["period"], r["measure"])[2],
                             order.index(r["measure"]), r["k"]))
    return rows


def build():
    out = {}

    # 1. the open daily series
    daily = fixings.parse_table(xlsx.read_rows(BAYANAT))
    out["data/eibor_daily_2009_2016.csv"] = to_csv(
        ["date", "value_date"] + T,
        [[r["date"], r["value_date"]] + [fmt(r[t], 5) for t in T] for r in daily])
    monthly = blank_thin_tenors(fixings.monthly_averages(daily, SRC_OPEN), daily)
    by_month = {m["month"]: m for m in monthly}

    # 2. months already published from the Central Bank's files (kept when the files are absent)
    committed = os.path.join(ROOT, "data", "eibor_monthly.csv")
    if os.path.exists(committed):
        for row in uae_eibor.load_monthly(committed):
            if row["source"] == SRC_BANK and row["month"] not in by_month:
                by_month[row["month"]] = row

    # 3. the Central Bank's yearly files, when a person has put them in incoming/
    overlap = []
    files = sorted(glob.glob(os.path.join(ROOT, "incoming", "*.xls*")))
    for path in files:
        bank_daily = fixings.parse_table(read_workbook(path))
        for m in blank_thin_tenors(fixings.monthly_averages(bank_daily, SRC_BANK), bank_daily):
            have = by_month.get(m["month"])
            if have and have["source"] == SRC_OPEN:
                for t in T:
                    if have[t] is not None and m[t] is not None:
                        overlap.append(abs(have[t] - m[t]))
                continue  # the open series stays the published one for its months
            by_month[m["month"]] = m
    if overlap:
        print("cross-check with the Central Bank's files on %d month-tenor pairs: largest gap %.4f points"
              % (len(overlap), max(overlap)), file=sys.stderr)
    monthly = [by_month[m] for m in sorted(by_month)]
    out["data/eibor_monthly.csv"] = to_csv(
        ["month", "fixing_days"] + T + ["source"],
        [[m["month"], m["fixing_days"]] + [fmt(m[t], 4) for t in T] + [m["source"]] for m in monthly])

    # 4. the Base Rate
    with open(os.path.join(ROOT, "data", "base_rate.json"), encoding="utf-8") as f:
        base = json.load(f)["changes"]
    out["data/base_rate.csv"] = to_csv(
        ["effective_date", "rate_pct", "previous_rate_pct", "change_bp", "announced", "level_basis", "source_url"],
        [[b["effective_date"], fmt(b["rate_pct"], 2), fmt(b.get("previous_rate_pct"), 2),
          "" if b.get("change_bp") is None else b["change_bp"], b.get("announced", ""),
          b.get("level_basis", "stated"), b["source_url"]] for b in base])

    # 4a. the 3-month EIBOR stated in the Central Bank's reports
    with open(os.path.join(ROOT, "data", "eibor_3m_reported.json"), encoding="utf-8") as f:
        reported_doc = json.load(f)
    rep_rows = reported(reported_doc)
    out["data/eibor_3m_reported.csv"] = to_csv(
        ["period", "measure", "rate_pct", "preferred", "report", "where", "source_url", "read"],
        [[r["period"], r["measure"], r["rate_pct"], "yes" if r["preferred"] else "no", r["report"]["title"],
          r["report"]["where"], r["report"]["url"], reported_doc["read"]] for r in rep_rows])

    # 5. the mortgage rules as a flat table
    with open(os.path.join(ROOT, "data", "mortgage_rules.json"), encoding="utf-8") as f:
        rules_doc = json.load(f)
    out["data/mortgage_rules.csv"] = to_csv(
        ["id", "title", "summary", "value", "unit", "effective_from", "where", "source_title", "source_url",
         "reference", "checked"],
        [[r["id"], r["title"], r["summary"], json.dumps(r["value"], separators=(",", ":")), r["unit"],
          r["effective_from"], r["where"], rules_doc["source"]["title"], rules_doc["source"]["url"],
          "" if r.get("read_here") else rules_doc["reference_repository"], r["checked"]] for r in rules_doc["rules"]])

    # 6. what a move of one point does: per AED 1,000,000 borrowed
    rows = []
    for years in (10, 15, 20, 25):
        for q in range(4, 41):  # 1.00% to 10.00% in steps of 0.25
            rate = q / 4.0
            mv = uae_eibor.one_point_move(1000000, rate, years, 1.0)
            rows.append([years, fmt(rate, 2), fmt(mv["payment_before"], 2), fmt(mv["payment_after"], 2),
                         fmt(mv["difference_per_month"], 2), fmt(mv["difference_pct"], 2)])
    out["data/payment_sensitivity.csv"] = to_csv(
        ["term_years", "rate_pct", "payment_aed", "payment_one_point_higher_aed", "difference_aed", "difference_pct"],
        rows)

    # 7. headline numbers, each from the files above
    m3 = [(r["date"], r["month_3"]) for r in daily if r["month_3"] is not None]
    lo, hi = min(m3, key=lambda x: x[1]), max(m3, key=lambda x: x[1])
    ex = uae_eibor.one_point_move(1000000, 5.0, 25, 1.0)
    summary = {
        "daily_rows": len(daily),
        "daily_first": daily[0]["date"],
        "daily_last": daily[-1]["date"],
        "monthly_rows": len(monthly),
        "monthly_first": monthly[0]["month"],
        "monthly_last": monthly[-1]["month"],
        "monthly_rows_from_central_bank_files": sum(1 for m in monthly if m["source"] == SRC_BANK),
        "tenor_first_day": {t: next(r["date"] for r in daily if r[t] is not None) for t in T},
        "tenor_last_day": {t: [r["date"] for r in daily if r[t] is not None][-1] for t in T},
        "month_3_low": {"date": lo[0], "rate_pct": lo[1]},
        "month_3_high": {"date": hi[0], "rate_pct": hi[1]},
        "reported_rows": len(rep_rows),
        "reported_first": min(r["period"] for r in rep_rows if "Q" not in r["period"]),
        "reported_last": max(r["period"] for r in rep_rows if "Q" not in r["period"]),
        "reported_reports": len(reported_doc["reports"]),
        "base_rate_changes": len(base),
        "base_rate_latest": {"effective_date": base[-1]["effective_date"], "rate_pct": base[-1]["rate_pct"]},
        "example_one_point": {"loan_aed": 1000000, "term_years": 25, "from_pct": 5.0, "to_pct": 6.0,
                              "payment_before": ex["payment_before"], "payment_after": ex["payment_after"],
                              "difference_per_month": ex["difference_per_month"],
                              "difference_pct": ex["difference_pct"]},
    }
    out["data/summary.json"] = json.dumps(summary, indent=1) + "\n"

    # 8. the data the calculator page loads
    with open(os.path.join(ROOT, "data", "reference_fixing.json"), encoding="utf-8") as f:
        ref = json.load(f)
    page = {
        "monthly": [[m["month"]] + [m[t] for t in T] for m in monthly],
        "tenors": T,
        "reported_3m": [list(period_span(r["period"], r["measure"])) + [float(r["rate_pct"])]
                        for r in rep_rows if r["preferred"]],
        "base_rate": [[b["effective_date"], b["rate_pct"]] for b in base],
        "rules": {r["id"]: r["value"] for r in rules_doc["rules"]},
        "rules_source": rules_doc["source"]["url"],
        "reference_fixing": ref,
        "summary": summary,
    }
    out["docs/data.js"] = "// Generated by tools/build.py. Do not edit.\nwindow.EIBOR_DATA = " + \
        json.dumps(page, separators=(",", ":")) + ";\n"
    with open(os.path.join(ROOT, "js", "eibor.js"), encoding="utf-8") as f:
        out["docs/eibor.js"] = f.read()  # the page uses the same functions as the library

    # 9. the charts and the quotable facts
    rules_by_id = {r["id"]: r for r in rules_doc["rules"]}
    out["figures/eibor-and-base-rate.svg"] = report.chart_history(monthly, base, ref, page["reported_3m"])
    out["figures/one-point-move.svg"] = report.chart_move(rows)
    out["FACTS.md"] = report.facts(summary, daily, monthly, base, rules_by_id, ref, rows, rep_rows)
    return out


def main():
    check = "--check" in sys.argv[1:]
    out = build()
    stale = []
    for rel, text in out.items():
        path = os.path.join(ROOT, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old == text:
            continue
        if check:
            stale.append(rel)
        else:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            print("wrote", rel)
    if check and stale:
        raise SystemExit("out of date, run tools/build.py: " + ", ".join(stale))
    print("ok: %d files" % len(out))


if __name__ == "__main__":
    main()
