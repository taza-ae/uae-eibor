# Sources and what each one lets us publish

Read on 23 and 24 December 2026. This file says where every number comes from and under which terms.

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

## 2. The 3-month EIBOR, 2017 to 2021: quoted from the Central Bank's reports

| | |
|---|---|
| Publisher | Central Bank of the UAE |
| Where | Eight Quarterly Economic Reviews (2017 Q4, 2018 Q2, 2019 Q1 to Q4, 2020 Q2 and Q3) and the Annual Reports 2020 and 2021. Each row of [`data/eibor_3m_reported.csv`](data/eibor_3m_reported.csv) links its report and names the page |
| Reuse | The bank's [open data page](https://centralbank.ae/en/open-data-landing/) (updated 25 February 2026) counts reports among the open data that may be shared and republished; its [Open Data Policy](https://centralbank.ae/en/open-data-landing/open-data-policy/) (updated 20 May 2026) lets anyone reuse it with the source named and linked |
| Credit | Central Bank of the UAE, with a link to the report |

- Only figures written in a sentence are taken, 38 in all. The charts in the reports are not read off.
- Decimals are kept as printed: some reports give two, some one.
- The bank gives five periods twice and the figures differ by up to 0.06 of a point (the third quarter of 2019 is 2.41%
  in one review and 2.43% in the next). Both are kept; `preferred` marks the one with more decimals, then the later one.
- The review of 2018 Q2 writes "EIBOR" without the tenor in that sentence; its chart shows the 3-month rate.
- The review of 2021 Q4 speaks of a peak of 0.46% reached by the end of 2021, while the Annual Report gives 0.39% for
  December 2021. A peak is not a month's level, so only the Annual Report's figure is in the table.
- The later reviews we opened give the move in basis points, not the level.

## 3. Daily fixings from 2017 on: on the Central Bank's page

The Central Bank publishes each day's fixing, a yearly file for every year since 2009 and the bank-by-bank submissions
on its [EIBOR Rates page](https://www.centralbank.ae/en/forex-eibor/eibor-rates/). Those files are not copied here:

- The site's [Terms and Conditions](https://www.centralbank.ae/en/footer/terms-and-conditions/) (updated 2 March 2026)
  let a visitor download material "for personal use, use within an organisation or non-commercial use" and prohibit
  other reproduction. The open data pages do not list the EIBOR files.
- The site answers scripts with HTTP 403, and we do not work around that.

To use them yourself: download the yearly workbooks in a browser, put them in [`incoming/`](incoming/) and run
`python tools/build.py`. It adds monthly averages to `data/eibor_monthly.csv`; the `source` column marks those months.
The workbooks are never committed. The reader is tested on a made-up table in the page's layout, not on the bank's
files.

[`data/reference_fixing.json`](data/reference_fixing.json) quotes one fixing, the six tenors of 23 December 2026
(© Central Bank of the UAE), as the calculator's starting example. If you know of an open copy of the later series,
[open an issue](https://github.com/taza-ae/uae-eibor/issues/new/choose).

## 4. The Base Rate, July 2020 to today: compiled from the announcements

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

## 5. The mortgage rules: read in the Rulebook

The loan-to-value caps, the 25-year term, the 50% debt burden limit with its stress test, the income multiples, the two
months of rent left out for an investment home (Article 3) and the 60% limit under a guaranteed government housing
programme (Article 5) come from the Central Bank of the UAE's
[Regulations Regarding Mortgage Loans](https://rulebook.centralbank.ae/en/rulebook/regulations-regarding-mortgage-loans)
(Circular 31/2013, consolidated version of 8 April 2020, status In-Force when read). The text was read in the CBUAE
Rulebook on 23 and 24 December 2026; the summaries are our own words.

Five of the seven records are also in [dubai-property-rules](https://github.com/taza-ae/dubai-property-rules) under the
same ids; the `reference` column says which.

## 6. The payment arithmetic

The standard level-payment (annuity) formula with monthly payments and interest on the reducing balance. The Python and
JavaScript functions are checked against the same test vectors ([`tests/vectors.json`](tests/vectors.json)), whose
expected values were worked out with 40-digit decimal arithmetic.

## What we looked at and did not use

- International Monetary Fund data service: no interest-rate series for the UAE in its monetary statistics.
- The federal statistics portals: refused our script (HTTP 403) or did not answer.
- Bank and broker pages that reprint EIBOR tables: not open data.

None of the bodies named here has reviewed or endorsed this work.
