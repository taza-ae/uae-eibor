# Sources and what each one lets us publish

Read on 23 December 2026. This file says where every number comes from, under which terms, and why the daily EIBOR
fixings after 2016 are not in the repository.

## 1. EIBOR daily fixings, October 2009 to December 2016: open, republished

| | |
|---|---|
| Publisher | Central Bank of the UAE |
| Where | [Bayanat Portal, UAE Open Data Platform](https://bayanat.ae/en), dataset [Emirates Interbank Offered Rates](https://bayanat.ae/en/Datasets/Dataset-info?id=KtJDCeyeZfa_Gvt0Z-BgpHjS_vASl420uxkLEd48TGo) |
| File | `EMIRATES INTERBANK OFFERED RATES 2009-2016` (xlsx, 136,858 bytes), kept unchanged in [`sources/bayanat/`](sources/bayanat/) with its SHA-256 in `manifest.json` |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), as stated on the portal's [Copyright page](https://bayanat.ae/en/Copyright) (updated 14 May 2026) |
| Credit the portal asks for | Bayanat Portal, UAE Open Data Platform (https://bayanat.ae/en), with a link to the dataset and a note of changes |

What we changed to make [`data/eibor_daily_2009_2016.csv`](data/eibor_daily_2009_2016.csv): dates written as
`YYYY-MM-DD` (some cells of the workbook hold spreadsheet day numbers), rows sorted by date, the Year and Month columns
dropped, tenor columns renamed. No value was changed: every rate keeps its five decimals.
[`data/eibor_monthly.csv`](data/eibor_monthly.csv) is the plain average of those fixings in each month.

The portal lists one file for this dataset. A scheduled check looks for a new or changed one every month.

## 2. EIBOR from 2017 on: on the Central Bank's site, not copied here

The Central Bank of the UAE publishes each day's fixing, a yearly history file for every year since 2009 and the
bank-by-bank submissions on its
[EIBOR Rates page](https://www.centralbank.ae/en/forex-eibor/eibor-rates/). We do not republish those files or the
fixings in them, for two reasons:

- **The site's terms.** Its [Terms and Conditions](https://www.centralbank.ae/en/footer/terms-and-conditions/)
  (updated 2 March 2026) let a visitor download or print material "for personal use, use within an organisation or
  non-commercial use", ask that "© Central Bank of the UAE" stays on anything reproduced, and prohibit other
  reproduction. A public dataset published by a company is none of the three.
- **The site refuses scripts.** Requests that are not a browser get HTTP 403. We do not work around that.

The Central Bank also has an [Open Data Policy](https://www.centralbank.ae/en/open-data/) (updated 20 May 2026) that
lets visitors use and re-use "open data and files on our data pages" with the source named. Its open-data page points to
the statistics section; the EIBOR pages are not listed there, and the file the bank itself gave to the national open
data portal stops at 2016. So we treat the later fixings as covered by the site's general terms until the bank says
otherwise.

What the repository does offer for those years:

- the **Base Rate** to today (section 3), which EIBOR follows;
- **one quoted fixing** as the calculator's starting example
  ([`data/reference_fixing.json`](data/reference_fixing.json): the six tenors of 23 December 2026, © Central Bank of the
  UAE, read on its EIBOR page);
- **code that reads the yearly workbooks** once a person has downloaded them in a browser under the bank's terms:
  put them in [`incoming/`](incoming/) and run `python tools/build.py`. The script takes monthly averages only; the
  workbooks are never committed (`.gitignore`, and a test that fails if one is tracked). The reader is tested on a
  made-up table in the page's layout, not on the bank's real files.

As published, `data/eibor_monthly.csv` holds no month after December 2016; its `source` column would mark any that came
from the bank's files. If you have the Central Bank's permission to republish the series, or know of an open copy,
[open an issue](https://github.com/taza-ae/uae-eibor/issues/new/choose).

## 3. The Base Rate, July 2020 to today: compiled from the announcements

The Base Rate is the interest rate of the Central Bank's Overnight Deposit Facility, in place since 12 July 2020. Each
change is announced by the Central Bank and carried by the Emirates News Agency (WAM, [wam.ae](https://www.wam.ae/en)).
[`data/base_rate.json`](data/base_rate.json) has one record per change with the link to the announcement and the phrase
that states it; [`data/base_rate.csv`](data/base_rate.csv) is the same as a table. Only facts are taken: dates, levels
and moves.

- Four announcements (March to July 2022) give the move without the level. Those levels are chained from the stated
  0.15% and close at 2.40%, which the next announcement states as its starting point. The `level_basis` column says
  which levels are stated and which are derived.
- The launch announcement names the rate but not its level; 0.10% is worked back from the first change.
- From September 2024 the announcements give the effective date without a year; the year is the announcement's.
- The scheduled check reads the agency's monthly news sitemap and lists any Base Rate announcement that is not in the
  table yet.

## 4. The mortgage rules: by reference

The loan-to-value caps, the 25-year term, the 50% debt burden limit with its stress test and the income multiples come
from the Central Bank of the UAE's
[Regulations Regarding Mortgage Loans](https://rulebook.centralbank.ae/en/rulebook/regulations-regarding-mortgage-loans)
(Circular 31/2013, consolidated version of 8 April 2020, status In-Force when read). They are not researched again
here: [`data/mortgage_rules.json`](data/mortgage_rules.json) repeats five cited records of
[dubai-property-rules](https://github.com/taza-ae/dubai-property-rules) under the same ids, with the article each one
stands on. The summaries are our own words. The text of the regulations was read again in the CBUAE Rulebook on
23 December 2026.

## 5. The payment arithmetic

The standard level-payment (annuity) formula with monthly payments and interest on the reducing balance. The Python and
JavaScript functions are checked against the same test vectors ([`tests/vectors.json`](tests/vectors.json)), whose
expected values were worked out with 40-digit decimal arithmetic.

## What we looked at and did not use

- International Monetary Fund data service: no interest-rate series for the UAE in its monetary statistics.
- The federal statistics portals: refused our script (HTTP 403) or did not answer.
- Bank and broker pages that reprint EIBOR tables: not open data.

None of the bodies named here has reviewed or endorsed this work.
