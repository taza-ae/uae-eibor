# Facts you can quote

Every number below is written by `tools/build.py` from the files in `data/`. Credit: `Source: Taza (https://taza.ae), uae-eibor`.
Reference figures from public sources, not financial advice.

## What a rate move does

1. On a loan of AED 1,000,000 over 25 years, a move from 5% to 6% raises the monthly payment from AED 5,845.90 to AED 6,443.01: **AED 597.11 more a month, 10.2%**. (Level-payment formula; `data/payment_sensitivity.csv`.)
2. The longer the loan, the harder one point lands: the same move adds 4.7% to the payment of a 10-year loan, 6.7% at 15 years, 8.6% at 20 and 10.2% at 25. (`data/payment_sensitivity.csv`.)

## The Base Rate

3. The Central Bank of the UAE's Base Rate is 4.15% since 10 December 2026. (Announcement carried by the Emirates News Agency; `data/base_rate.csv`.)
4. Between 17 March 2022 and 27 July 2023 the Base Rate rose 11 times, from 0.15% to 5.40%, its highest level since the rate was introduced in July 2020. (`data/base_rate.csv`.)
5. The table holds 21 records: the launch on 12 July 2020 and 20 changes, of which 6 are cuts. Each links the announcement it was read in. (`data/base_rate.csv`.)
6. On 23 December 2026 the 3-month EIBOR was 4.60428%, 0.45 points above the Base Rate of 4.15%. (One fixing quoted from the Central Bank's EIBOR page; `data/reference_fixing.json`.)

## EIBOR, October 2009 to December 2016

7. The open daily series has 2,106 fixings from 1 October 2009 to 29 December 2016. (Central Bank of the UAE through the Bayanat Portal, CC BY 4.0; `data/eibor_daily_2009_2016.csv`.)
8. In those years the highest 3-month fixing was 2.36250% (first on 28 July 2010) and the lowest 0.67714% (first on 22 December 2014). (`data/eibor_daily_2009_2016.csv`.)
9. The 1-year EIBOR ranged from 1.00571% to 2.72000% over the same period. (`data/eibor_daily_2009_2016.csv`.)
10. The overnight tenor appears in the series from 25 June 2013; the 2-month tenor was last published on 9 December 2013. (`data/eibor_daily_2009_2016.csv`.)

## EIBOR, October 2017 to December 2021, as the Central Bank's reports state it

11. The 3-month EIBOR averaged 2.81% in the first quarter of 2019, 2.17% in the last quarter of 2019 and 0.5% in the third quarter of 2020. (Central Bank of the UAE, Quarterly Economic Reviews; `data/eibor_3m_reported.csv`.)
12. The 3-month EIBOR was 1.80% at the end of December 2017 and 0.39% in December 2021. (Quarterly Economic Review, fourth quarter 2017; Annual Report 2021; `data/eibor_3m_reported.csv`.)

## The rules that turn a rate into a loan

13. For a first home an expatriate may borrow up to 80% of the value under AED 5 million and 70% above it; a UAE national 85% and 75%. A second home or investment: 60% and 65%. Off-plan: 50% for everyone. (Regulations Regarding Mortgage Loans, Article 3; `data/mortgage_rules.csv`.)
14. A mortgage loan may run for at most 25 years, and all debt payments together may take at most 50% of gross salary and regular income, tested at 2 to 4 points above the loan's rate. (Same regulations; `data/mortgage_rules.csv`.)
15. When the home is an investment, the lender must leave at least 2 months' rent a year out of the debt burden calculation. (Same regulations, Article 3; `data/mortgage_rules.csv`.)
16. A UAE national who builds or buys a home to live in under a guaranteed local housing programme may carry debt payments of up to 60% of income instead of 50%. (Same regulations, Article 5; `data/mortgage_rules.csv`.)
