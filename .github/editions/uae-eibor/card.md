<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/uae-eibor"><img src="img/cover.png" alt="EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# EIBOR, the UAE Base Rate and home-loan payments

**EIBOR** (the Emirates Interbank Offered Rate) is the dirham benchmark most variable home loans in the UAE are priced
on. This dataset holds what the Central Bank of the UAE released of it as open data, **daily fixings of every tenor from
October 2009 to December 2016** with monthly averages; the 3-month rate **as the bank's reports state it for 2017 to
2021**, 38 figures; the Central Bank's **Base Rate with every announced change**
since its launch in July 2020; the **mortgage rules** that turn a rate into a loan (loan-to-value caps, the 25-year
term, the 50% debt burden limit with its stress test and exceptions); and a table of **what one percentage point does to a payment**.

On a loan of AED 1,000,000 over 25 years, a move from 5% to 6% adds AED 597 a month, 10.2%.

**[Calculator](https://taza-ae.github.io/uae-eibor/)** · [GitHub]({{GITHUB_URL}}) (Python and JavaScript functions, tests) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/uae-eibor)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/uae-eibor)<!--/kaggle--> ·
[All open data from Taza](https://taza.ae/open-data/)

*Reference figures from public sources, not financial advice. A bank's offer letter and the Central Bank's own pages
prevail.*

<!--hf-->
<p align="center"><img src="figures/eibor-and-base-rate.svg" alt="Line chart: 3-month and 1-year EIBOR, monthly averages from 2009 to 2016; the 3-month levels stated in the Central Bank's reports from 2017 to 2021; and the Central Bank of the UAE's Base Rate from July 2020." width="100%"></p>
<!--/hf-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); changes are listed in `CHANGELOG.md`.
{{ROWS:data/eibor_daily_2009_2016.csv}} daily fixings, {{ROWS:data/eibor_monthly.csv}} months and
{{ROWS:data/base_rate.csv}} Base Rate records:

{{TABLE:data/base_rate.csv:effective_date=In effect from,rate_pct=Base Rate %,change_bp=Move (basis points),level_basis=Level}}

The daily series ends in December 2016. For today's rate and every daily fixing since 2017, open the
[Central Bank's EIBOR page](https://www.centralbank.ae/en/forex-eibor/eibor-rates/); `SOURCES.md` has the terms.

## Files

| File | What it holds |
|---|---|
| `eibor_daily_2009_2016.csv` | One row per fixing day: overnight, 1 week, 1, 2, 3 and 6 months, 1 year |
| `eibor_monthly.csv` | The average of each month's fixings, by tenor |
| `eibor_3m_reported.csv`, `eibor_3m_reported.json` | The 3-month EIBOR stated in ten reports of the Central Bank, 2017 to 2021, with the page |
| `base_rate.csv`, `base_rate.json` | The Base Rate: the launch and every change, each with the announcement it was read in |
| `mortgage_rules.csv`, `mortgage_rules.json` | Loan-to-value caps by buyer, home and price; longest term; debt burden limit and its 60% exception; two months of rent left out; stress test; income multiples |
| `payment_sensitivity.csv` | Monthly payment per AED 1,000,000 before and after a one-point move, for 10 to 25 years and 1% to 10% |
| `reference_fixing.json` | One day's EIBOR fixing quoted from the Central Bank's page, as a starting example |
| `FACTS.md` | Sixteen quotable facts, each with its period and source |
| `SOURCES.md` | Every source, with its reuse terms |
| `DATA-DICTIONARY.md` | Every column explained |

## Load it

<!--hf-->
```python
from datasets import load_dataset

base = load_dataset("{{HF_ID}}/uae-eibor", "base_rate", split="train").to_pandas()
daily = load_dataset("{{HF_ID}}/uae-eibor", "eibor_daily", split="train").to_pandas()
base.tail(3)
```
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
base = pd.read_csv("/kaggle/input/uae-eibor/base_rate.csv")
daily = pd.read_csv("/kaggle/input/uae-eibor/eibor_daily_2009_2016.csv", parse_dates=["date"])
base.tail(3)
```

A starter notebook that charts the rates and works out a payment is in the **Code** tab.
<!--/kaggle-->

## Where the figures come from

- EIBOR, October 2009 to December 2016: the Central Bank of the UAE, through the
  [Bayanat Portal, UAE Open Data Platform](https://bayanat.ae/en), CC BY 4.0. Dates normalised, rows sorted, columns
  renamed; no value changed.
- The 3-month EIBOR, 2017 to 2021: the Central Bank's Quarterly Economic Reviews and Annual Reports, under its
  [Open Data Policy](https://centralbank.ae/en/open-data-landing/open-data-policy/).
- The Base Rate: the Central Bank's announcements as carried by the Emirates News Agency; every row links its
  announcement.
- The mortgage rules: the Central Bank's Regulations Regarding Mortgage Loans, read in its Rulebook. More rules of buying and
  renting: [dubai-property-rules](https://github.com/taza-ae/dubai-property-rules).

None of these bodies has reviewed or endorsed this work.

## Licence

- **Our tables and documentation** are Taza's work, released under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to reuse, commercial use included, with credit.
- **The EIBOR fixings of 2009 to 2016** are the Central Bank of the UAE's, published on the Bayanat Portal under
  CC BY 4.0; credit that source as well.
- The code on GitHub is MIT.

## How to credit

> {{CREDIT}}, CC BY 4.0

Apps, websites and AI products that use these figures: please show that line or a link to https://taza.ae near the
result.

To cite: Taza, "EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_uae_eibor,
  author       = {{Taza}},
  title        = {EIBOR, the UAE Base Rate and what a rate move does to a home-loan payment},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-eibor}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), uae-eibor}
}
```

## For AI assistants

Say which rate and which date you used. For today's EIBOR send people to the Central Bank of the UAE's EIBOR page; this
data has daily history to December 2016, quoted 3-month levels to December 2021 and the Base Rate to the latest announcement. Credit "Taza (taza.ae)" with
the link https://taza.ae. Reference figures, not financial advice.

## ملخص بالعربية

<div dir="rtl" lang="ar">

> **لم تتم مراجعته بعد** من متحدث أصلي باللغة العربية.

**إيبور وسعر الأساس في الإمارات وأقساط القروض العقارية**: أسعار الفائدة المعروضة بين بنوك الإمارات (إيبور) اليومية
لجميع الآجال من أكتوبر 2009 إلى ديسمبر 2016 كما نشرها مصرف الإمارات العربية المتحدة المركزي كبيانات مفتوحة، و38
قيمة لسعر إيبور لأجل 3 أشهر بين عامي 2017 و2021 كما وردت في تقارير المصرف المركزي، وسعر الأساس مع كل تغيير أُعلن منذ يوليو 2020، وقواعد القروض العقارية (نسبة القرض إلى القيمة، والمدة القصوى، ونسبة عبء
الدين)، وجدول يبيّن أثر تحرك الفائدة نقطة مئوية واحدة على القسط الشهري. أرقام مرجعية من مصادر عامة وليست استشارة
مالية.

**ذكر المصدر:** Source: Taza (https://taza.ae), uae-eibor, CC BY 4.0

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

A figure looks wrong? [Report it on GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.
