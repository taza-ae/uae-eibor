# %% [markdown]
# # EIBOR, the UAE Base Rate and a home-loan payment: starter notebook
#
# The open history of EIBOR, every change of the Central Bank of the UAE's Base Rate, and what a move of one
# percentage point does to a monthly payment. Made by [Taza](https://taza.ae/).
# GitHub: [taza-ae/uae-eibor](https://github.com/taza-ae/uae-eibor) ·
# [calculator](https://taza-ae.github.io/uae-eibor/)
#
# *Reference figures from public sources, not financial advice. For today's EIBOR open the Central Bank's page.*

# %%
import glob
import json

import matplotlib.pyplot as plt
import pandas as pd


def find(name):
    """Path of a file of the dataset on Kaggle; elsewhere its GitHub address."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return hits[0]
    return f"https://raw.githubusercontent.com/taza-ae/uae-eibor/main/data/{name}"


daily = pd.read_csv(find("eibor_daily_2009_2016.csv"), parse_dates=["date"])
monthly = pd.read_csv(find("eibor_monthly.csv"))
reported = pd.read_csv(find("eibor_3m_reported.csv"))
base = pd.read_csv(find("base_rate.csv"), parse_dates=["effective_date"])
print(len(daily), "daily fixings,", len(monthly), "months,", len(base), "Base Rate records")
daily.tail(3)

# %% [markdown]
# ## EIBOR by tenor, 2009 to 2016
#
# The longer the tenor, the higher the rate. The overnight tenor joins the series in June 2013.

# %%
ax = daily.set_index("date")[["overnight", "month_1", "month_3", "month_6", "year_1"]].plot(figsize=(10, 4.5))
ax.set_ylabel("percent a year")
ax.set_xlabel("")
ax.set_title("EIBOR daily fixings (Central Bank of the UAE through the Bayanat Portal, CC BY 4.0)")
plt.show()

# %% [markdown]
# ## The 3-month EIBOR, 2017 to 2021, as the Central Bank's reports state it
#
# Quoted levels, not a daily series: each row names its report and page.

# %%
quarters = reported[(reported.measure == "quarter average") & (reported.preferred == "yes")]
quarters[["period", "rate_pct", "report", "where"]]

# %% [markdown]
# ## The Base Rate since its launch
#
# One row per announced change. The dirham is pegged to the US dollar, so the moves follow the US Federal Reserve.

# %%
base[["effective_date", "rate_pct", "change_bp", "level_basis"]].tail(8)

# %%
steps = pd.concat([base[["effective_date", "rate_pct"]],
                   pd.DataFrame({"effective_date": [pd.Timestamp.today().normalize()], "rate_pct": [base.rate_pct.iloc[-1]]})])
ax = steps.plot(x="effective_date", y="rate_pct", drawstyle="steps-post", figsize=(10, 4), legend=False, color="#e8643a")
ax.set_ylabel("percent a year")
ax.set_xlabel("")
ax.set_title("Central Bank of the UAE Base Rate")
plt.show()

# %% [markdown]
# ## What one point does to a payment
#
# The level monthly payment of a loan, and the same loan one point higher.


# %%
def monthly_payment(principal, rate_pct, years):
    n, r = int(round(years * 12)), rate_pct / 100 / 12
    return principal / n if r == 0 else principal * r / (1 - (1 + r) ** -n)


loan, years, eibor, margin = 1_600_000, 25, 4.60, 1.50  # an example: type your own
now = monthly_payment(loan, eibor + margin, years)
higher = monthly_payment(loan, eibor + margin + 1, years)
print(f"At {eibor + margin:.2f}%: AED {now:,.0f} a month")
print(f"One point higher: AED {higher:,.0f} a month, AED {higher - now:,.0f} more ({(higher / now - 1) * 100:.1f}%)")

# %% [markdown]
# The same from the ready table, per AED 1,000,000 borrowed: the longer the term, the harder one point lands.

# %%
table = pd.read_csv(find("payment_sensitivity.csv"))
table[table.rate_pct == 5.0]

# %% [markdown]
# ## The caps a lender must keep
#
# From the Central Bank's Regulations Regarding Mortgage Loans.

# %%
rules = pd.read_csv(find("mortgage_rules.csv"))
for band in json.loads(rules.set_index("id").loc["cbuae.ltv", "value"]):
    print(band)
rules[["id", "summary", "where"]]
