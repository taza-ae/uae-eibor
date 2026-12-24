"""The charts in figures/ and FACTS.md, written from the data files by tools/build.py."""
from xml.sax.saxutils import escape

NAVY, TEAL, MINT, ORANGE, INK, MUTE, LINE = "#102a52", "#0a6a7e", "#3fae97", "#e8643a", "#102a3e", "#5b7183", "#dfe6ec"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
CREDIT = "Source: Taza (taza.ae), uae-eibor"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def day(iso):
    return "%d %s %s" % (int(iso[8:10]), MONTHS[int(iso[5:7]) - 1], iso[:4])


def month(iso):
    return "%s %s" % (MONTHS[int(iso[5:7]) - 1], iso[:4])


def money(x, digits=2):
    return "{:,.{d}f}".format(x, d=digits)


def _head(w, h, title, sub):
    return [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s">' % (w, h, w, h, FONT),
        '<rect width="%d" height="%d" fill="#ffffff"/>' % (w, h),
        '<text x="40" y="52" font-size="28" font-weight="700" fill="%s">%s</text>' % (INK, escape(title)),
        '<text x="40" y="82" font-size="17" fill="%s">%s</text>' % (MUTE, escape(sub)),
    ]


def _foot(w, h, note):
    return [
        '<text x="40" y="%d" font-size="14" fill="%s">%s</text>' % (h - 22, MUTE, escape(note)),
        '<text x="%d" y="%d" font-size="14" font-weight="700" text-anchor="end" fill="%s">%s</text>' % (w - 40, h - 22, NAVY, escape(CREDIT)),
        '</svg>', '']


def chart_history(monthly, base, ref, reported):
    """3-month and 1-year EIBOR (monthly averages) and the Base Rate on one time axis."""
    w, h, left, right, top, bottom = 1200, 630, 70, 40, 120, 80

    def mi(m):
        return int(m[:4]) * 12 + int(m[5:7]) - 1

    m0 = mi(monthly[0]["month"])
    m1 = max(mi(monthly[-1]["month"]), mi(base[-1]["effective_date"][:7])) + 1
    ymax = 6.0

    def x(m):
        return left + (m - m0) / float(m1 - m0) * (w - left - right)

    def y(v):
        return top + (1 - v / ymax) * (h - top - bottom)

    out = _head(w, h, "EIBOR and the Central Bank of the UAE's Base Rate",
                "Percent a year. Lines: monthly averages of the daily fixings. Dots and bars: levels stated in the bank's reports.")
    for v in range(0, 7):
        out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (left, w - right, y(v), y(v), LINE))
        out.append('<text x="%d" y="%.1f" font-size="14" text-anchor="end" fill="%s">%d%%</text>' % (left - 10, y(v) + 5, MUTE, v))
    for yr in range(int(monthly[0]["month"][:4]) + 1, int(base[-1]["effective_date"][:4]) + 1, 2):
        out.append('<text x="%.1f" y="%d" font-size="14" text-anchor="middle" fill="%s">%d</text>' % (x(yr * 12), h - bottom + 24, MUTE, yr))
    for tenor, colour, width in (("year_1", MINT, 2.5), ("month_3", TEAL, 3)):
        pts = ["%.1f,%.1f" % (x(mi(r["month"]) + 0.5), y(r[tenor])) for r in monthly if r[tenor] is not None]
        out.append('<polyline fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" points="%s"/>' % (colour, width, " ".join(pts)))

    def bx(d):
        return x(mi(d[:7]) + (int(d[8:10]) - 1) / 31.0)

    d = "M%.1f %.1f" % (bx(base[0]["effective_date"]), y(base[0]["rate_pct"]))
    for prev, b in zip(base, base[1:]):
        d += "L%.1f %.1f" % (bx(b["effective_date"]), y(prev["rate_pct"]))
        d += "L%.1f %.1f" % (bx(b["effective_date"]), y(b["rate_pct"]))
    d += "L%.1f %.1f" % (x(m1), y(base[-1]["rate_pct"]))
    out.append('<path fill="none" stroke="%s" stroke-width="3" d="%s"/>' % (ORANGE, d))
    for a, b, at, v in reported:
        if at is None:
            out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="7" stroke-opacity=".32"/>'
                       % (x(a), x(b), y(v), y(v), TEAL))
        else:
            out.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (x(a + at), y(v), TEAL))
    rv = ref["rates_pct"]["month_3"]
    out.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="#fff" stroke-width="2"/>' % (bx(ref["date"]), y(rv), TEAL))
    labels = [
        (x(mi("2011-06")), y(2.85), "start", MINT, "1-year EIBOR"),
        (x(mi("2012-03")), y(0.55), "start", TEAL, "3-month EIBOR"),
        (bx("2023-07-27") - 12, y(5.4) - 10, "end", ORANGE, "Base Rate"),
        (x(mi("2018-10")), y(3.35) - 20, "middle", TEAL, "3-month EIBOR stated"),
        (x(mi("2018-10")), y(3.35), "middle", TEAL, "in the bank's reports"),
        (w - right, y(rv) - 34, "end", TEAL, "3-month EIBOR"),
        (w - right, y(rv) - 14, "end", TEAL, "%.2f%%, one fixing" % rv),
    ]
    for lx, ly, anchor, colour, text in labels:
        out.append('<text x="%.1f" y="%.1f" font-size="15" font-weight="%s" text-anchor="%s" fill="%s">%s</text>'
                   % (lx, ly, "400" if colour == MUTE else "700", anchor, colour, escape(text)))
    out += _foot(w, h, "Data: Central Bank of the UAE: Bayanat Portal (CC BY 4.0), published reports, announcements.")
    return "\n".join(out)


def chart_move(sensitivity):
    """Extra monthly payment per AED 1,000,000 when the rate goes from 5% to 6%, by term."""
    w, h, left, top = 1200, 630, 40, 130
    rows = [r for r in sensitivity if r[1] == "5.00"]
    biggest = max(float(r[4]) for r in rows)
    out = _head(w, h, "What one point does to a home-loan payment",
                "A loan of AED 1,000,000 when its rate goes from 5% to 6%: the monthly payment before, and what is added.")
    bar_h, gap, scale = 62, 34, (w - left - 440) / 12000.0
    for i, r in enumerate(rows):
        years, before, after, diff, pct = r[0], float(r[2]), float(r[3]), float(r[4]), float(r[5])
        yy = top + i * (bar_h + gap)
        out.append('<text x="%d" y="%d" font-size="19" font-weight="700" fill="%s">%s years</text>' % (left, yy + 38, INK, years))
        x0 = left + 110
        out.append('<rect x="%d" y="%d" width="%.1f" height="%d" rx="6" fill="%s"/>' % (x0, yy, before * scale, bar_h, TEAL))
        out.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" rx="6" fill="%s"/>' % (x0 + before * scale + 3, yy, diff * scale, bar_h, ORANGE))
        out.append('<text x="%d" y="%d" font-size="17" fill="#ffffff">AED %s</text>' % (x0 + 14, yy + 38, money(before, 0)))
        out.append('<text x="%.1f" y="%d" font-size="19" font-weight="700" fill="%s">+ AED %s a month (+%.1f%%)</text>'
                   % (x0 + after * scale + 16, yy + 38, ORANGE, money(diff, 0), pct))
    out += _foot(w, h, "Level monthly payments on the reducing balance; the loan is re-priced on the same balance and term.")
    return "\n".join(out)


def facts(summary, daily, monthly, base, rules, ref, sensitivity, reported):
    """FACTS.md: short statements, each with its period and source, every number from the files."""
    ex = summary["example_one_point"]
    by_term = {str(r[0]): r for r in sensitivity if r[1] == "5.00"}
    peak = max(base, key=lambda b: b["rate_pct"])
    rises = [b for b in base if b.get("change_bp") and b["change_bp"] > 0 and "2022-03-17" <= b["effective_date"] <= peak["effective_date"]]
    cuts = [b for b in base if b.get("change_bp") and b["change_bp"] < 0]
    lo, hi = summary["month_3_low"], summary["month_3_high"]
    y1 = [(r["date"], r["year_1"]) for r in daily if r["year_1"] is not None]
    ltv = {(v["buyer"], v["home"], "gt" if "property_value_gt" in v else "le"): v["ltv_max"] for v in rules["cbuae.ltv"]["value"]}
    latest = base[-1]

    def pick(period, measure):
        return next(r["rate_pct"] for r in reported if r["preferred"] and r["period"] == period and r["measure"] == measure)

    avg = {r["period"]: r["rate_pct"] for r in reported if r["preferred"] and r["measure"] == "quarter average"}
    spread = ref["rates_pct"]["month_3"] - latest["rate_pct"]
    lines = [
        "# Facts you can quote",
        "",
        "Every number below is written by `tools/build.py` from the files in `data/`. Credit: `Source: Taza (https://taza.ae), uae-eibor`.",
        "Reference figures from public sources, not financial advice.",
        "",
        "## What a rate move does",
        "",
        "1. On a loan of AED 1,000,000 over 25 years, a move from 5%% to 6%% raises the monthly payment from AED %s to AED %s: **AED %s more a month, %.1f%%**. (Level-payment formula; `data/payment_sensitivity.csv`.)"
        % (money(ex["payment_before"]), money(ex["payment_after"]), money(ex["difference_per_month"]), ex["difference_pct"]),
        "2. The longer the loan, the harder one point lands: the same move adds %s%% to the payment of a 10-year loan, %s%% at 15 years, %s%% at 20 and %s%% at 25. (`data/payment_sensitivity.csv`.)"
        % tuple("%.1f" % float(by_term[t][5]) for t in ("10", "15", "20", "25")),
        "",
        "## The Base Rate",
        "",
        "3. The Central Bank of the UAE's Base Rate is %.2f%% since %s. (Announcement carried by the Emirates News Agency; `data/base_rate.csv`.)"
        % (latest["rate_pct"], day(latest["effective_date"])),
        "4. Between %s and %s the Base Rate rose %d times, from %.2f%% to %.2f%%, its highest level since the rate was introduced in July 2020. (`data/base_rate.csv`.)"
        % (day(rises[0]["effective_date"]), day(peak["effective_date"]), len(rises), rises[0]["previous_rate_pct"], peak["rate_pct"]),
        "5. The table holds %d records: the launch on %s and %d changes, of which %d are cuts. Each links the announcement it was read in. (`data/base_rate.csv`.)"
        % (len(base), day(base[0]["effective_date"]), len(base) - 1, len(cuts)),
        "6. On %s the 3-month EIBOR was %.5f%%, %.2f points above the Base Rate of %.2f%%. (One fixing quoted from the Central Bank's EIBOR page; `data/reference_fixing.json`.)"
        % (day(ref["date"]), ref["rates_pct"]["month_3"], spread, latest["rate_pct"]),
        "",
        "## EIBOR, October 2009 to December 2016",
        "",
        "7. The open daily series has %s fixings from %s to %s. (Central Bank of the UAE through the Bayanat Portal, CC BY 4.0; `data/eibor_daily_2009_2016.csv`.)"
        % (money(summary["daily_rows"], 0), day(summary["daily_first"]), day(summary["daily_last"])),
        "8. In those years the highest 3-month fixing was %.5f%% (first on %s) and the lowest %.5f%% (first on %s). (`data/eibor_daily_2009_2016.csv`.)"
        % (hi["rate_pct"], day(hi["date"]), lo["rate_pct"], day(lo["date"])),
        "9. The 1-year EIBOR ranged from %.5f%% to %.5f%% over the same period. (`data/eibor_daily_2009_2016.csv`.)"
        % (min(v for _, v in y1), max(v for _, v in y1)),
        "10. The overnight tenor appears in the series from %s; the 2-month tenor was last published on %s. (`data/eibor_daily_2009_2016.csv`.)"
        % (day(summary["tenor_first_day"]["overnight"]), day(summary["tenor_last_day"]["month_2"])),
        "",
        "## EIBOR, October 2017 to December 2021, as the Central Bank's reports state it",
        "",
        "11. The 3-month EIBOR averaged %s%% in the first quarter of 2019, %s%% in the last quarter of 2019 and %s%% in the third quarter of 2020. (Central Bank of the UAE, Quarterly Economic Reviews; `data/eibor_3m_reported.csv`.)"
        % (avg["2019-Q1"], avg["2019-Q4"], avg["2020-Q3"]),
        "12. The 3-month EIBOR was %s%% at the end of December 2017 and %s%% in December 2021. (Quarterly Economic Review, fourth quarter 2017; Annual Report 2021; `data/eibor_3m_reported.csv`.)"
        % (pick("2017-12", "end of month"), pick("2021-12", "month")),
        "",
        "## The rules that turn a rate into a loan",
        "",
        "13. For a first home an expatriate may borrow up to %d%% of the value under AED 5 million and %d%% above it; a UAE national %d%% and %d%%. A second home or investment: %d%% and %d%%. Off-plan: %d%% for everyone. (Regulations Regarding Mortgage Loans, Article 3; `data/mortgage_rules.csv`.)"
        % (ltv[("expatriate", "first", "le")] * 100, ltv[("expatriate", "first", "gt")] * 100,
           ltv[("uae_national", "first", "le")] * 100, ltv[("uae_national", "first", "gt")] * 100,
           ltv[("expatriate", "second_or_investment", "le")] * 100, ltv[("uae_national", "second_or_investment", "le")] * 100,
           ltv[("any", "off_plan", "le")] * 100),
        "14. A mortgage loan may run for at most %d years, and all debt payments together may take at most %d%% of gross salary and regular income, tested at %d to %d points above the loan's rate. (Same regulations; `data/mortgage_rules.csv`.)"
        % (rules["cbuae.tenor_max"]["value"], rules["cbuae.dbr_max"]["value"] * 100,
           rules["cbuae.dbr_stress_test"]["value"]["min_pp"], rules["cbuae.dbr_stress_test"]["value"]["max_pp"]),
        "15. When the home is an investment, the lender must leave at least %d months' rent a year out of the debt burden calculation. (Same regulations, Article 3; `data/mortgage_rules.csv`.)"
        % rules["cbuae.dbr_rent_deduction"]["value"],
        "16. A UAE national who builds or buys a home to live in under a guaranteed local housing programme may carry debt payments of up to %d%% of income instead of %d%%. (Same regulations, Article 5; `data/mortgage_rules.csv`.)"
        % (rules["cbuae.dbr_housing_programme"]["value"]["dbr_max"] * 100, rules["cbuae.dbr_max"]["value"] * 100),
        "",
    ]
    return "\n".join(lines)
