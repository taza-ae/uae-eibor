# Data dictionary

Rates are in percent a year. Money is in UAE dirhams (AED). Dates are `YYYY-MM-DD`, months `YYYY-MM`. An empty cell
means the source has no value there.

## data/eibor_daily_2009_2016.csv

One row per fixing day, 1 October 2009 to 29 December 2016. Source: Central Bank of the UAE through the Bayanat Portal,
CC BY 4.0. Early years include fixings on Saturdays.

| Column | What it holds |
|---|---|
| `date` | Day of the fixing |
| `value_date` | Value date the source gives for that fixing |
| `overnight` | Overnight EIBOR. In the series from 25 June 2013 |
| `week_1` | 1-week EIBOR |
| `month_1` | 1-month EIBOR |
| `month_2` | 2-month EIBOR. Last published on 9 December 2013 |
| `month_3` | 3-month EIBOR |
| `month_6` | 6-month EIBOR |
| `year_1` | 1-year EIBOR |

Rates keep the five decimals of the source.

## data/eibor_monthly.csv

One row per calendar month: the plain average of that month's daily fixings, four decimals, a half rounded up.

| Column | What it holds |
|---|---|
| `month` | Calendar month |
| `fixing_days` | Number of fixing days in the month |
| `overnight` … `year_1` | Average of the tenor's fixings in the month. Empty when the tenor was published on fewer than half of the month's fixing days |
| `source` | `open_data_portal_daily`: averaged from the open daily file. `central_bank_yearly_file`: averaged from a yearly workbook a person downloaded from the Central Bank's page (none in the published file; see [SOURCES.md](SOURCES.md)) |

## data/eibor_3m_reported.csv and data/eibor_3m_reported.json

The 3-month EIBOR as the Central Bank of the UAE states it in the text of its reports, October 2017 to December 2021:
38 figures from ten reports. It is a list of quoted levels, not a daily or monthly series.

| Column | What it holds |
|---|---|
| `period` | Month (`2019-06`) or quarter (`2019-Q2`) the figure is for |
| `measure` | `start of month`, `middle of month`, `end of month`, `month` (the report names only the month) or `quarter average` |
| `rate_pct` | The rate, with the decimals the report prints |
| `preferred` | `yes` for one figure per period and measure: the one with more decimals, then the one from the later report. `no` for the other |
| `report` | Title of the report |
| `where` | Printed page and section |
| `source_url` | The report on the Central Bank's site |
| `read` | Day the report was read |

The JSON groups the same figures by report.

## data/base_rate.csv and data/base_rate.json

One row per announced change of the Central Bank of the UAE's Base Rate, the rate of its Overnight Deposit Facility,
from the launch on 12 July 2020.

| Column | What it holds |
|---|---|
| `effective_date` | First day the level applies |
| `rate_pct` | The Base Rate from that day |
| `previous_rate_pct` | The level before; empty for the launch |
| `change_bp` | The move in basis points (100 basis points = 1 percentage point); empty for the launch |
| `announced` | Date in the announcement's dateline |
| `level_basis` | `stated`: the announcement gives the level. `derived from the previous level`: it gives the move only. `derived from the next level`: the launch, worked back from the first change |
| `source_url` | The announcement as carried by the Emirates News Agency |

The JSON adds `source_title` and `where`, the phrase of the announcement that states the change, and notes on how the
table was put together.

## data/mortgage_rules.csv and data/mortgage_rules.json

Seven rules of the Central Bank of the UAE's Regulations Regarding Mortgage Loans. Five are also in
[dubai-property-rules](https://github.com/taza-ae/dubai-property-rules) under the same ids.

| Column | What it holds |
|---|---|
| `id` | `cbuae.ltv`, `cbuae.tenor_max`, `cbuae.dbr_max`, `cbuae.dbr_stress_test`, `cbuae.income_multiple_max`, `cbuae.dbr_rent_deduction`, `cbuae.dbr_housing_programme` |
| `title`, `summary` | The rule in our own words |
| `value` | The rule as data: a number, or JSON with the bands (buyer, home, price limit, cap) |
| `unit` | Unit of `value` |
| `effective_from` | First day the rule applies in this form; for the housing programme rule, the date of the consolidated version that was read |
| `where` | Article and item of the regulations |
| `source_title`, `source_url` | The official text |
| `reference` | The repository that holds the same record; empty for the two rules that are only here |
| `checked` | Day the official text was last read |

The JSON adds `applies_to` and, where needed, a `note`.

## data/payment_sensitivity.csv

What a move of one percentage point does to the level monthly payment of a loan of AED 1,000,000, for terms of 10, 15,
20 and 25 years and starting rates from 1.00% to 10.00% in steps of 0.25. For another amount, scale in proportion.

| Column | What it holds |
|---|---|
| `term_years` | Term of the loan |
| `rate_pct` | Rate before the move |
| `payment_aed` | Monthly payment at that rate |
| `payment_one_point_higher_aed` | Monthly payment at one point more, same balance and term |
| `difference_aed` | The second minus the first |
| `difference_pct` | The difference as a percentage of the first |

## data/reference_fixing.json

One day's EIBOR fixing (six tenors), quoted from the Central Bank's EIBOR page with the date it was read. It is the
calculator's starting value and the dot on the charts. It is not a series.

## data/last_check.json

Written by the monthly look at the sources: `looked_on` is the day of the last run; for the open data portal and the
news sitemap, `answered_on` is the last day the source answered and `result` what it showed. When a source does not
answer, its earlier date stays.

## data/summary.json

The headline numbers of the build (row counts, first and last days, extremes of the 3-month tenor, the latest Base Rate,
the worked example), from which `FACTS.md` is written.

## tests/vectors.json

Inputs and expected results for the payment functions, shared by the Python and JavaScript tests.
