# Licence

## Our tables, charts and documentation

The Base Rate table, the mortgage rule summaries, the payment tables, the monthly averages, the charts in `figures/`,
the pictures in `img/` and this documentation are the work of Taza (https://taza.ae/) and are released under the
**Creative Commons Attribution 4.0 International licence (CC BY 4.0)**: https://creativecommons.org/licenses/by/4.0/

You may copy, share and adapt them for any purpose, including commercial use, if you give credit:

> Source: Taza (https://taza.ae), uae-eibor, CC BY 4.0

and say if you changed them.

## The EIBOR fixings of 2009 to 2016

`sources/bayanat/emirates-interbank-offered-rates-2009-2016.xlsx` is a file of the Central Bank of the UAE, published
on the Bayanat Portal, UAE Open Data Platform (https://bayanat.ae/en), under **CC BY 4.0**. It is kept here unchanged.
`data/eibor_daily_2009_2016.csv` is the same data with dates normalised, rows sorted and columns renamed; no value was
changed. `data/eibor_monthly.csv` is derived from it. When you use them, credit the source as well:

> Central Bank of the UAE, Emirates Interbank Offered Rates, through the Bayanat Portal, UAE Open Data Platform
> (https://bayanat.ae/en), CC BY 4.0

## The code

The code in `tools/`, `python/`, `js/`, `tests/`, `.github/` and `docs/` is released under the MIT licence:

```
MIT License

Copyright (c) 2026 Taza (https://taza.ae/)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## What belongs to others

- The fixing quoted in `data/reference_fixing.json` is © Central Bank of the UAE, read on its EIBOR page and quoted as
  one dated example. The Central Bank's daily fixings after 2016 are not in this repository; its site's own terms apply
  to them.
- The 3-month EIBOR levels in `data/eibor_3m_reported.csv` are quoted from the Central Bank of the UAE's published
  reports, which its Open Data Policy lets anyone reuse with the source named and linked:
  https://centralbank.ae/en/open-data-landing/open-data-policy/
- The announcements linked from the Base Rate table belong to the Central Bank of the UAE and the Emirates News Agency;
  the table takes dates and rates from them and links to the text.
- The Regulations Regarding Mortgage Loans belong to the Central Bank of the UAE; the rule summaries are our own words.

None of these bodies has reviewed or endorsed this work, and their names are used only to state the source.

## What this licence does not cover

This licence applies to the files of this repository only. The website taza.ae, its pages, its data files, its design,
the name Taza and its pictures are not covered by it; the site's own terms apply there: https://taza.ae/terms/

## No warranty

The figures are given as they are, without warranty. They are reference figures from public sources, not financial
advice. A bank's offer letter and the Central Bank's own pages prevail.
