# Changelog

## 1.0.2

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.0.1

Monthly averages corrected in the last digit.

- `data/eibor_monthly.csv`: 22 averages are 0.0001 of a percentage point higher, in 13 months between December 2009
  and January 2013 (example: the 3-month average of December 2010 is 2.1438, not 2.1437). They fell exactly halfway
  between two values and binary arithmetic rounded them down.
- `tools/fixings.py` now averages in exact decimal arithmetic and rounds a half up, so every Python version gives the
  same file; `DATA-DICTIONARY.md` states the rule and a test holds four averages that end in a half.
- `docs/data.js` and `figures/eibor-and-base-rate.svg` rebuilt from the corrected table.
- Daily fixings, the Base Rate, the mortgage rules and the payment functions are unchanged.

## 1.0.0

First release.

- EIBOR daily fixings, October 2009 to December 2016, from the UAE open data portal, with monthly averages.
- The Central Bank of the UAE's Base Rate: the launch and every announced change, each linked to its announcement.
- Five mortgage rules by reference to the cited records of dubai-property-rules.
- Payment functions in Python and JavaScript with shared test vectors; a table of what one point does by term and rate.
- A static calculator in `docs/`.
- A monthly check of the open data portal and of new Base Rate announcements.
