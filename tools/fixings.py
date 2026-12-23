"""Turn a published table of EIBOR fixings into clean rows.

One parser for two layouts: the consolidated workbook on the UAE open data portal
(Year, Month, Date, Value Date, Overnight, 1 Week ... 1 Year) and the yearly workbooks the
Central Bank of the UAE offers on its EIBOR page (Date, O/N, 1W, 1M, 3M, 6M, 1Y, Value Date).
The header row is found by its labels, so extra title rows above it do not matter.
"""
import datetime
import re
from decimal import ROUND_HALF_UP, Decimal

TENORS = ["overnight", "week_1", "month_1", "month_2", "month_3", "month_6", "year_1"]

# header label (lower case, spaces and punctuation removed) -> column name
LABELS = {
    "date": "date", "fixingdate": "date",
    "valuedate": "value_date",
    "overnight": "overnight", "on": "overnight", "o/n": "overnight",
    "1week": "week_1", "1w": "week_1", "1wk": "week_1",
    "1month": "month_1", "1m": "month_1", "1mth": "month_1",
    "2months": "month_2", "2month": "month_2", "2m": "month_2",
    "3months": "month_3", "3month": "month_3", "3m": "month_3",
    "6months": "month_6", "6month": "month_6", "6m": "month_6",
    "1year": "year_1", "1y": "year_1", "1yr": "year_1", "12months": "year_1", "12m": "year_1",
}

EXCEL_EPOCH = datetime.date(1899, 12, 30)
TEXT_FORMATS = ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d %B %Y", "%d-%b-%Y", "%d %b %Y", "%d-%b-%y")


def _key(label):
    s = str(label).strip().lower()
    if s in ("o/n",):
        return s
    return re.sub(r"[\s._\-()]+", "", s)


def parse_date(value):
    """A date cell: an Excel serial number or a text date. None for an empty cell."""
    s = str(value).strip()
    if not s:
        return None
    if re.fullmatch(r"\d{5}(\.0+)?", s):
        return EXCEL_EPOCH + datetime.timedelta(days=int(float(s)))
    s = re.sub(r"\s+", " ", s)
    for fmt in TEXT_FORMATS:
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}", s):
        return datetime.date.fromisoformat(s[:10])
    raise ValueError("cannot read the date %r" % value)


def parse_rate(value):
    """A rate cell in percent a year, rounded to the five decimals the source publishes."""
    s = str(value).strip().replace("%", "")
    if s in ("", "-", "N/A", "n/a", "NA"):
        return None
    rate = round(float(s), 5)
    if not -1.0 < rate < 25.0:
        raise ValueError("rate out of range: %r" % value)
    return rate


def find_header(rows):
    """Index of the header row and a map column name -> position."""
    for i, row in enumerate(rows[:40]):
        cols = {}
        for pos, cell in enumerate(row):
            name = LABELS.get(_key(cell))
            if name and name not in cols:
                cols[name] = pos
        if "date" in cols and sum(1 for t in TENORS if t in cols) >= 3:
            return i, cols
    raise ValueError("no header row with a Date column and tenor columns was found")


def parse_table(rows):
    """Rows of a published table -> list of dicts sorted by date, one per fixing day."""
    start, cols = find_header(rows)
    out = {}
    for row in rows[start + 1:]:
        def cell(name):
            pos = cols.get(name)
            return row[pos] if pos is not None and pos < len(row) else ""
        try:
            day = parse_date(cell("date"))
        except ValueError:
            continue  # a note or a second title inside the sheet
        if day is None:
            continue
        rec = {"date": day.isoformat(), "value_date": ""}
        try:
            vd = parse_date(cell("value_date"))
            rec["value_date"] = vd.isoformat() if vd else ""
        except ValueError:
            pass
        for t in TENORS:
            rec[t] = parse_rate(cell(t))
        if all(rec[t] is None for t in TENORS):
            continue
        if rec["date"] in out and out[rec["date"]] != rec:
            raise ValueError("two different rows for %s" % rec["date"])
        out[rec["date"]] = rec
    return [out[d] for d in sorted(out)]


def average(values):
    """Plain average to four decimals, a half rounded up, or None for an empty list.

    Decimal arithmetic on the published figures: the built-in sum() of floats gives a different
    last digit in different Python versions, so a rebuild would not match the committed file.
    """
    if not values:
        return None
    total = sum((Decimal(repr(v)) for v in values), Decimal(0))
    return float((total / len(values)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def monthly_averages(daily, source):
    """Average of the daily fixings of each calendar month, per tenor, four decimals."""
    months = {}
    for rec in daily:
        months.setdefault(rec["date"][:7], []).append(rec)
    out = []
    for month in sorted(months):
        recs = months[month]
        row = {"month": month, "fixing_days": len(recs)}
        for t in TENORS:
            row[t] = average([r[t] for r in recs if r[t] is not None])
        row["source"] = source
        out.append(row)
    return out
