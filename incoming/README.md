# incoming/

Put here the yearly workbooks from the Central Bank of the UAE's EIBOR page
(<https://www.centralbank.ae/en/forex-eibor/eibor-rates/>, "EIBOR History", one file per year), downloaded by a
person in a browser. Then run:

```
python tools/build.py
```

The script reads them for **monthly averages only** and adds the new months to `data/eibor_monthly.csv`. The
workbooks themselves and the daily fixings in them are not committed: `.gitignore` keeps everything in this folder
out except this note, and a test fails if a workbook is ever tracked. The bank's terms: [SOURCES.md](../SOURCES.md).

The 2017 file and older ones are `.xls`; reading those needs `pip install xlrd`. Files from 2018 on are `.xlsx` and
need nothing.
