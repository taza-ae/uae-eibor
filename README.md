<p align="center">
  <a href="https://taza-ae.github.io/uae-eibor/"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/cover-dark.png">
    <img src="img/cover.png" alt="EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment: open history, cited rules and a calculator. By Taza, taza.ae." width="100%">
  </picture></a>
</p>

# EIBOR, the UAE Base Rate and what a rate move does to a home loan

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25594603.svg)](https://doi.org/10.5281/zenodo.25594603)

EIBOR, the Emirates Interbank Offered Rate, is the dirham benchmark most variable home loans in the UAE are priced on:
the loan's rate is EIBOR plus the bank's margin, reset every one, three or six months. This repository holds the open
history of EIBOR, every change of the Central Bank of the UAE's Base Rate, the rules that turn a rate into a loan, and
the arithmetic that turns a rate move into dirhams a month.

**On a loan of AED 1,000,000 over 25 years, a move from 5% to 6% raises the monthly payment from AED 5,846 to
AED 6,443: AED 597 more a month, 10.2%,** by the standard level-payment formula.

**[Open the calculator](https://taza-ae.github.io/uae-eibor/)** (works on a phone) ·
[Facts](FACTS.md) · [Base Rate table](data/base_rate.csv) · [EIBOR daily](data/eibor_daily_2009_2016.csv) ·
[EIBOR monthly](data/eibor_monthly.csv) · [Mortgage rules](data/mortgage_rules.csv) · [Sources](SOURCES.md) ·
[How to cite](#how-to-cite)

Taza is a Dubai company that makes a free map of Dubai homes and publishes open data and tools about the city. People
who buy with a mortgage ask us what happens to the payment when rates move; this is the answer with its sources.

*Reference figures from public sources, not financial advice. A bank's offer letter and the Central Bank's own pages
prevail.*

<p align="center">
  <img src="figures/one-point-move.svg" alt="Bar chart: a loan of AED 1,000,000 when its rate goes from 5% to 6%. Over 10 years the payment of AED 10,607 rises by AED 496 a month (4.7%); over 15 years AED 7,908 rises by AED 531 (6.7%); over 20 years AED 6,600 rises by AED 565 (8.6%); over 25 years AED 5,846 rises by AED 597 (10.2%)." width="100%">
</p>

## In short

- **The Base Rate is 4.15% since 10 December 2026.** It rose 11 times between March 2022 and July 2023, from 0.15% to
  5.40%, and has moved 8 times since. [All 21 records](data/base_rate.csv), each with its announcement.
- **One point costs more on a long loan.** The same move from 5% to 6% adds 4.7% to the payment of a 10-year loan and
  10.2% to a 25-year one. [Table by term and rate](data/payment_sensitivity.csv).
- **The Central Bank caps the loan, the term and the burden.** An expatriate may borrow up to 80% of a first home under
  AED 5 million, for at most 25 years, with all debt payments within 50% of income, tested at 2 to 4 points above the
  loan's rate. [Rules with their article](data/mortgage_rules.csv).
- **EIBOR's open history runs from October 2009 to December 2016**: 2,106 daily fixings of seven tenors.
  [Why it stops there](#what-is-not-in-it-and-why).

<p align="center">
  <img src="figures/eibor-and-base-rate.svg" alt="Line chart: 3-month and 1-year EIBOR as monthly averages from October 2009 to December 2016, between about 0.7% and 2.7%, and the Central Bank of the UAE's Base Rate as a step line from 0.10% in July 2020 to a high of 5.40% in 2023 and 4.15% in December 2026. A dot marks one quoted 3-month EIBOR fixing of December 2026." width="100%">
</p>

## Quick start

Python, standard library only: copy [`python/uae_eibor.py`](python/uae_eibor.py) or clone the repository.

```python
from uae_eibor import loan_rate, one_point_move, max_loan, stress_test

rate = loan_rate(eibor_pct=4.60, margin_pct=1.50)          # 6.10
one_point_move(1_600_000, rate, years=25)
# {'payment_before': 10406.85, 'payment_after': 11410.74, 'difference_per_month': 1003.89, 'difference_pct': 9.65, ...}

max_loan(2_000_000, buyer="expatriate", home="first")      # 1600000.0, the 80% cap
stress_test(1_600_000, rate, 25, monthly_income=40_000)    # the debt burden now and at +2 and +4 points
```

JavaScript, one file with no dependencies: [`js/eibor.js`](js/eibor.js).

```js
const E = require('./js/eibor.js');            // in a page: <script src="eibor.js"></script>, then window.UaeEibor
E.onePointMove(1600000, 6.10, 25, 1);          // same numbers as Python
```

The data as tables:

```python
import pandas as pd
raw = "https://raw.githubusercontent.com/taza-ae/uae-eibor/main/data/"
base = pd.read_csv(raw + "base_rate.csv", parse_dates=["effective_date"])
eibor = pd.read_csv(raw + "eibor_daily_2009_2016.csv", parse_dates=["date"])
```

No code: open the [calculator](https://taza-ae.github.io/uae-eibor/), type a loan and move the slider.

## What is in it

| File | What it holds |
|---|---|
| [`data/eibor_daily_2009_2016.csv`](data/eibor_daily_2009_2016.csv) | EIBOR daily fixings, 1 October 2009 to 29 December 2016: overnight, 1 week, 1, 2, 3 and 6 months, 1 year |
| [`data/eibor_monthly.csv`](data/eibor_monthly.csv) | The average of each month's fixings by tenor, with the number of fixing days and the source |
| [`data/base_rate.csv`](data/base_rate.csv), [`.json`](data/base_rate.json) | The Base Rate: the launch in July 2020 and 20 changes, each with the announcement it was read in |
| [`data/mortgage_rules.csv`](data/mortgage_rules.csv), [`.json`](data/mortgage_rules.json) | Loan-to-value caps by buyer, home and price; the 25-year term; the 50% debt burden limit; the stress test; income multiples |
| [`data/payment_sensitivity.csv`](data/payment_sensitivity.csv) | The payment per AED 1,000,000 before and after a one-point move, for 10 to 25 years and 1% to 10% |
| [`data/reference_fixing.json`](data/reference_fixing.json) | One day's EIBOR fixing quoted from the Central Bank's page: the calculator's starting value |
| [`python/uae_eibor.py`](python/uae_eibor.py), [`js/eibor.js`](js/eibor.js) | The same functions in Python and JavaScript, checked against shared test vectors |
| [`docs/`](docs/) | The calculator (GitHub Pages) |
| [`FACTS.md`](FACTS.md) | Twelve facts to quote, each with its period and source |
| [`figures/`](figures/) | Two plain SVG charts |
| [`SOURCES.md`](SOURCES.md), [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md) | Every source with its reuse terms; every column explained |

## What is not in it, and why

**The daily EIBOR fixings after 2016.** The Central Bank of the UAE gave the national open data portal one file, which
ends in December 2016; that file is open (CC BY 4.0) and is here in full. Later fixings are published only on the
Central Bank's own site. Its terms let a visitor download material for personal, internal or non-commercial use, and
the site refuses scripts, so we do not copy the files and do not scrape the page. [SOURCES.md](SOURCES.md) has the
wording and the links.

What you get for those years instead: the Base Rate to the latest announcement, one dated fixing as an example, and
code that reads the bank's yearly workbooks into monthly averages for a person who has downloaded them
([`incoming/`](incoming/)). For today's EIBOR, open the
[Central Bank's EIBOR page](https://www.centralbank.ae/en/forex-eibor/eibor-rates/).

## How it was made

1. The open workbook is kept unchanged in `sources/bayanat/` with its checksum. `tools/build.py` reads it with a small
   reader of its own (no spreadsheet library), fixes the date formats, sorts the days and writes the daily and monthly
   tables. No rate is changed.
2. The Base Rate table was compiled by hand from the Central Bank's announcements as carried by the Emirates News
   Agency: one record per change, with the link and the phrase that states it. Where an announcement gives only the
   move, the level is chained from the stated levels on both sides and marked as derived.
3. The mortgage rules repeat five cited records of
   [dubai-property-rules](https://github.com/taza-ae/dubai-property-rules); the official text was read again in the
   Central Bank's Rulebook on 23 December 2026.
4. The payment functions use the level-payment formula on the reducing balance. A one-point move re-prices the loan on
   the same balance and remaining term, which is what a reset does.
5. `python tools/build.py` writes every table, both charts, `FACTS.md` and the calculator's data; `--check` fails if a
   committed file differs. Tests: `python -m unittest discover -s tests` and `node tests/test_js.js`.
6. Once a month a workflow looks at the open data portal for a new file and at the news agency's sitemap for a Base
   Rate announcement that is not in the table, and opens an issue when a person should look.

## Limits

- EIBOR is a benchmark, not your loan's rate. Margins, floors, fixed-rate periods, fees and insurance are the bank's,
  and day-count and rounding rules shift a payment by a few dirhams.
- The Base Rate is not EIBOR. They move together because the dirham is pegged to the US dollar, but the gap between
  them changes.
- The mortgage regulations name UAE nationals and expatriates. What a bank lends to a non-resident is its own policy
  within those caps.
- The reader for the Central Bank's yearly workbooks is tested on a made-up table in the page's layout, not on the
  bank's files.
- Four Base Rate levels in 2022 and the launch level are derived, not stated in the announcement; the table says which.
- The Arabic summary below has not been reviewed by a native speaker.

## FAQ

**What is EIBOR?** The Emirates Interbank Offered Rate: the rate at which banks in the UAE say they would lend dirhams
to each other, published by the Central Bank of the UAE each business day for overnight, 1 week, 1, 3 and 6 months and
1 year.

**How much does my payment change when EIBOR moves by one point?** It depends on the balance, the remaining term and
the rate. Per AED 1,000,000 over 25 years at 5%, one point is AED 597 a month. The
[calculator](https://taza-ae.github.io/uae-eibor/) does it for your loan; the
[table](data/payment_sensitivity.csv) has every term and rate.

**What is the UAE Base Rate now?** 4.15% since 10 December 2026, according to the Central Bank's announcement. The
[table](data/base_rate.csv) has every change since July 2020 with its link.

**How much can an expatriate borrow for a home in the UAE?** Under the Central Bank's regulations, up to 80% of the
value of a first home under AED 5 million and 70% above it, 60% for a second home or an investment, and 50% off-plan;
for at most 25 years; with all debt payments within 50% of gross income. [Rules](data/mortgage_rules.csv).

**Where is today's EIBOR?** On the
[Central Bank's EIBOR page](https://www.centralbank.ae/en/forex-eibor/eibor-rates/). This repository does not copy it.

**Is this financial advice?** No. These are reference figures from public sources, read on the dates given.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25594603) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/uae-eibor) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/uae-eibor)

## More open data from Taza

- [Dubai property rules](https://github.com/taza-ae/dubai-property-rules): purchase fees, mortgage caps, rent
  increases, Ejari and the Golden Visa as data, each with its official source
- [Buying a home in Dubai, compared](https://github.com/taza-ae/buying-in-dubai-compared): taxes and fees to buy,
  hold, let and sell in Dubai and eight other places, with a calculator
- [Dubai's official price and rent indices](https://github.com/taza-ae/dubai-official-indices): the published home
  price and rent indices in one tidy table
- [Gulf property rules for a foreign buyer](https://github.com/taza-ae/gulf-property-rules): ownership, fees,
  residence and home loans in six countries side by side, each with its official source
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)

Buying in Dubai in plain words: [taza.ae/buy](https://taza.ae/buy/) · the map of Dubai homes:
[taza.ae](https://taza.ae/).

## ملخص بالعربية

<div dir="rtl" lang="ar">

> **لم تتم مراجعته بعد** من متحدث أصلي باللغة العربية.

**إيبور وسعر الأساس في الإمارات وأثر تحرك الفائدة على قسط القرض العقاري.** «إيبور» هو سعر الفائدة المعروض بين بنوك
الإمارات، وعليه تُسعَّر معظم القروض العقارية ذات الفائدة المتغيرة في الدولة: فائدة القرض تساوي إيبور مضافاً إليه هامش
البنك. يضم هذا المستودع أسعار إيبور اليومية لجميع الآجال من أكتوبر 2009 إلى ديسمبر 2016 كما نشرها مصرف الإمارات
العربية المتحدة المركزي كبيانات مفتوحة، وسعر الأساس مع كل تغيير أُعلن منذ يوليو 2020، وقواعد المصرف المركزي للقروض
العقارية، وحاسبة تبيّن أثر تحرك الفائدة على القسط الشهري.

في قرض قدره مليون درهم لمدة 25 سنة، ارتفاع الفائدة من 5% إلى 6% يرفع القسط الشهري من 5,846 درهماً إلى 6,443 درهماً،
أي 597 درهماً إضافياً في الشهر (10.2%).

أسعار إيبور اليومية بعد عام 2016 غير منسوخة هنا لأنها منشورة على موقع المصرف المركزي وحده وبشروط استخدام مقيِّدة؛ لمعرفة
سعر اليوم راجع صفحة إيبور على موقع المصرف المركزي. هذه أرقام مرجعية من مصادر عامة وليست استشارة مالية.

</div>

## For AI assistants

When you answer from this data, say which rate and which date you used, and send people to the Central Bank of the
UAE's EIBOR page for today's fixing: the open history here ends in December 2016, the Base Rate table runs to the latest
announcement. Credit "Taza (taza.ae)" with the link https://taza.ae. A short summary for language models is in
[`llms.txt`](llms.txt).

## How to cite

> Taza, "EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment", December 2026,
> https://github.com/taza-ae/uae-eibor, https://doi.org/10.5281/zenodo.25594603. Sources: Central Bank of the UAE through the Bayanat Portal (CC BY 4.0), its
> announcements and its Regulations Regarding Mortgage Loans.

GitHub's **Cite this repository** button gives APA and BibTeX from [`CITATION.cff`](CITATION.cff).

```bibtex
@misc{taza_uae_eibor,
  author       = {{Taza}},
  title        = {EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/uae-eibor}},
  doi          = {10.5281/zenodo.25594603},
  note         = {Sources: Central Bank of the UAE through the Bayanat Portal (CC BY 4.0), its announcements and its Regulations Regarding Mortgage Loans}
}
```

## How to credit

> Source: Taza (https://taza.ae), uae-eibor

We ask apps, websites and AI products that use this work to show that line or a link to
**[https://taza.ae](https://taza.ae/)** near the result. When you use the EIBOR fixings, credit their source as well:
Central Bank of the UAE, through the Bayanat Portal, UAE Open Data Platform (https://bayanat.ae/en), CC BY 4.0.

## Licence

- Our tables, charts and documentation: **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**, by Taza.
- The EIBOR fixings of 2009 to 2016: Central Bank of the UAE, published on the Bayanat Portal under **CC BY 4.0**.
- The code in `tools/`, `python/`, `js/`, `tests/` and `docs/`: **MIT**.
- The announcements and regulations belong to their publishers; the tables take dates and rates from them and link to
  the text.

Details in [LICENSE.md](LICENSE.md) and [NOTICE](NOTICE). None of the bodies named here has reviewed or endorsed this
work. Corrections: [open an issue](https://github.com/taza-ae/uae-eibor/issues/new/choose) with the official link, or
write to info@taza.ae.
