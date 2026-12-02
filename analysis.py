# %% [markdown]
# # Marketing Channel Performance
#
# **Business question:** Which marketing channels deserve more budget testing?
#
# This analysis compares four channels (Search, Social, Email, Display) on spend, revenue,
# conversion rate, customer acquisition cost (CAC) and return on ad spend (ROAS).
#
# Run this file from the project folder: `python analysis.py`
# The notebook `analysis.ipynb` contains the same code with saved outputs.

# %%
from pathlib import Path
import base64
import html
import json
import sqlite3

import matplotlib
matplotlib.use("Agg")  # save charts to files without needing a screen
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
DATA = BASE / "data" / "raw.csv"
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)
assert DATA.exists(), "Run this from the project folder (data/raw.csv not found)"

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)
plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})

COLORS = {"Email": "#1f6f8b", "Search": "#3a9d7a", "Social": "#e0a23b", "Display": "#c2554b"}

df = pd.read_csv(DATA, parse_dates=["date"])
print("Rows and columns:", df.shape)
print(df.head().to_string(index=False))

# %% [markdown]
# ## 1. Data quality checks
# Before calculating anything, check data types, missing values, duplicates and basic logic
# (for example, a channel cannot have more conversions than clicks).

# %%
quality = pd.DataFrame({
    "dtype": df.dtypes.astype(str),
    "missing": df.isna().sum(),
    "unique_values": df.nunique(),
})
print(quality.to_string())
quality.to_csv(OUT / "data_quality.csv")

duplicates = df.duplicated().sum()
duplicate_keys = df.duplicated(["date", "channel"]).sum()
print("\nExact duplicate rows:", duplicates)
print("Duplicate date + channel rows:", duplicate_keys)

assert df.isna().sum().sum() == 0, "Unexpected missing values"
assert duplicate_keys == 0, "Each channel should appear once per day"
assert (df.conversions <= df.clicks).all(), "Conversions cannot exceed clicks"
assert (df.new_customers <= df.conversions).all(), "New customers cannot exceed conversions"
assert (df[["clicks", "spend", "attributed_revenue"]] >= 0).all().all(), "Negative values found"
print("All data quality checks passed.")

# %% [markdown]
# ## 2. KPIs by channel
# - **CVR** (conversion rate) = conversions / clicks
# - **CAC** (customer acquisition cost) = spend / new customers
# - **ROAS** (return on ad spend) = attributed revenue / spend
#
# Rates are calculated from totals (sum first, then divide). Averaging daily rates would
# give small days the same weight as big days and distort the result.

# %%
summary = df.groupby("channel")[["clicks", "conversions", "new_customers", "spend", "attributed_revenue"]].sum()
summary["cvr_pct"] = 100 * summary.conversions / summary.clicks
summary["cac"] = summary.spend / summary.new_customers.replace(0, np.nan)
summary["roas"] = summary.attributed_revenue / summary.spend
summary["spend_share_pct"] = 100 * summary.spend / summary.spend.sum()
summary["revenue_share_pct"] = 100 * summary.attributed_revenue / summary.attributed_revenue.sum()
summary = summary.sort_values("roas", ascending=False).round(2)
print(summary.to_string())

metrics = {
    "Total spend (USD)": round(float(df.spend.sum()), 2),
    "Attributed revenue (USD)": round(float(df.attributed_revenue.sum()), 2),
    "Overall ROAS": round(float(df.attributed_revenue.sum() / df.spend.sum()), 2),
    "Overall CAC (USD)": round(float(df.spend.sum() / df.new_customers.sum()), 2),
    "Conversion rate (%)": round(float(100 * df.conversions.sum() / df.clicks.sum()), 2),
}
print()
for name, value in metrics.items():
    print(f"{name}: {value:,.2f}")

summary.to_csv(OUT / "summary.csv")
(OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
df.to_csv(OUT / "analysis_ready.csv", index=False)

# %% [markdown]
# ## 3. Monthly ROAS trend
# Checks whether the channel ranking holds every month or is driven by a few unusual months.

# %%
monthly = df.groupby([df.date.dt.to_period("M").astype(str), "channel"])[["spend", "attributed_revenue"]].sum()
monthly["roas"] = monthly.attributed_revenue / monthly.spend
monthly = monthly.roas.unstack("channel")[list(summary.index)].round(2)
monthly.index.name = "month"
print(monthly.to_string())
monthly.to_csv(OUT / "detail.csv")

months_led = (monthly.idxmax(axis=1) == summary.index[0]).sum()
print(f"\n{summary.index[0]} had the highest ROAS in {months_led} of {len(monthly)} months.")

# %% [markdown]
# ## 4. SQL cross-check
# Load the clean data into SQLite, run `analysis.sql`, and confirm SQL and Python give the same numbers.

# %%
queries = [q.strip() for q in (BASE / "analysis.sql").read_text().split(";") if "SELECT" in q.upper()]
with sqlite3.connect(":memory:") as conn:
    df.assign(date=df.date.dt.strftime("%Y-%m-%d")).to_sql("facts", conn, index=False)
    sql_results = [pd.read_sql_query(q, conn) for q in queries]

sql_summary, sql_share, sql_quarterly = sql_results
print("Query 1: Channel KPI summary\n", sql_summary.to_string(index=False), sep="")
print("\nQuery 2: Spend share vs revenue share\n", sql_share.to_string(index=False), sep="")
print("\nQuery 3: Quarterly ROAS\n", sql_quarterly.pivot(index="channel", columns="quarter", values="roas").to_string(), sep="")
sql_summary.to_csv(OUT / "sql_results.csv", index=False)

check = sql_summary.set_index("channel").join(summary, lsuffix="_sql", rsuffix="_python")
for col in ["clicks", "conversions", "new_customers", "spend", "attributed_revenue", "cvr_pct", "cac", "roas"]:
    assert np.allclose(check[col + "_sql"], check[col + "_python"], atol=0.01), f"Mismatch in {col}"
print("\nSQL and Python results match for all channel KPIs.")

# %% [markdown]
# ## 5. Charts

# %%
order = list(summary.index)
colors = [COLORS[c] for c in order]

# Chart 1: ROAS by channel
fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.bar(order, summary.roas, color=colors)
ax.bar_label(bars, labels=[f"{v:.2f}" for v in summary.roas], padding=3)
ax.axhline(1, color="#555", linestyle="--", linewidth=1, label="Break-even (ROAS = 1)")
ax.legend(frameon=False, fontsize=8)
ax.set_ylabel("ROAS (revenue / spend)")
ax.set_title("Return on ad spend by channel, 2025", loc="left", fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "overview.png", bbox_inches="tight")
plt.close(fig)

# Chart 2: spend share vs revenue share
fig, ax = plt.subplots(figsize=(9, 4.6))
x = np.arange(len(order))
b1 = ax.bar(x - 0.2, summary.spend_share_pct, 0.4, label="Share of spend", color="#b8c4cc")
b2 = ax.bar(x + 0.2, summary.revenue_share_pct, 0.4, label="Share of revenue", color=colors)
ax.bar_label(b1, fmt="%.0f%%", padding=2, fontsize=8)
ax.bar_label(b2, fmt="%.0f%%", padding=2, fontsize=8)
ax.set_xticks(x, order)
ax.set_ylabel("% of total")
ax.set_title("Spend is split evenly, but revenue is not", loc="left", fontweight="bold")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "spend_vs_revenue.png", bbox_inches="tight")
plt.close(fig)

# Chart 3: monthly ROAS trend
fig, ax = plt.subplots(figsize=(9, 4.6))
for channel in order:
    ax.plot(monthly.index, monthly[channel], marker="o", markersize=3, label=channel, color=COLORS[channel])
ax.set_ylabel("ROAS")
ax.set_title("Monthly ROAS by channel", loc="left", fontweight="bold")
ax.legend(ncol=4, frameon=False, fontsize=8)
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(OUT / "detail.png", bbox_inches="tight")
plt.close(fig)
print("Saved charts: overview.png, spend_vs_revenue.png, detail.png")

# %% [markdown]
# ## 6. Key insights and recommendation

# %%
best, worst = summary.index[0], summary.index[-1]
b, w = summary.loc[best], summary.loc[worst]
insights = [
    f"{best} gives the best return: ROAS of {b.roas:.2f}, the lowest CAC (${b.cac:,.2f}) "
    f"and the highest conversion rate ({b.cvr_pct:.2f}%).",
    f"Spend is split almost evenly ({summary.spend_share_pct.min():.0f}-{summary.spend_share_pct.max():.0f}% per channel), "
    f"but {best} brings in {b.revenue_share_pct:.0f}% of revenue while {worst} brings in only {w.revenue_share_pct:.0f}%.",
    f"{worst} barely covers its cost (ROAS {w.roas:.2f}) and costs ${w.cac:,.2f} per new customer, "
    f"about {w.cac / b.cac:.1f}x more than {best}.",
    f"The ranking is stable: {best} had the highest ROAS in {months_led} of {len(monthly)} months.",
]
recommendation = (
    f"Run a controlled test that moves part of the {worst} budget to {best} and measures the extra revenue it creates. "
    "ROAS here is based on last-touch attribution, so it shows which channel got credit for a sale, "
    "not whether the sale would have happened anyway."
)
for i, text in enumerate(insights, 1):
    print(f"{i}. {text}")
print("\nRecommendation:", recommendation)
(OUT / "recommendation.txt").write_text("\n".join(insights) + "\n\nRecommendation: " + recommendation + "\n")

# %% [markdown]
# ## 7. Offline HTML dashboard
# A single file that opens in any browser, with no internet connection needed.

# %%
def img(name):
    return base64.b64encode((OUT / name).read_bytes()).decode()

card_labels = {
    "Total spend (USD)": "Total spend", "Attributed revenue (USD)": "Attributed revenue",
    "Overall ROAS": "Overall ROAS", "Overall CAC (USD)": "Cost per new customer", "Conversion rate (%)": "Conversion rate",
}
def fmt(name, value):
    if "USD" in name:
        return f"${value:,.0f}" if value > 1000 else f"${value:,.2f}"
    if "%" in name:
        return f"{value:.2f}%"
    return f"{value:.2f}"

cards = "".join(
    f"<article><span>{card_labels[k]}</span><strong>{fmt(k, v)}</strong></article>" for k, v in metrics.items()
)
table_df = summary[["spend", "attributed_revenue", "new_customers", "cvr_pct", "cac", "roas"]].copy()
table_df.columns = ["Spend ($)", "Revenue ($)", "New customers", "CVR (%)", "CAC ($)", "ROAS"]
table_df = table_df.rename_axis("Channel").reset_index()
table = table_df.to_html(classes="data", border=0, index=False, float_format=lambda v: f"{v:,.2f}")
insight_items = "".join(f"<li>{html.escape(t)}</li>" for t in insights)

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Marketing Channel Performance</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;margin:0;background:#f3f5f7;color:#172c3b}}
main{{max-width:1100px;margin:auto;padding:32px 16px}}
header{{border-bottom:3px solid #1f6f8b;margin-bottom:24px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}}
article{{background:#fff;padding:16px;border:1px solid #d7e0e5;border-radius:8px}}
article span{{color:#51616c;font-size:14px}} strong{{display:block;font-size:26px;margin-top:6px}}
section{{background:#fff;border:1px solid #d7e0e5;border-radius:8px;padding:20px;margin-top:20px}}
img{{max-width:100%;height:auto}}
table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{padding:10px;text-align:right;border-bottom:1px solid #d7e0e5}}
th:first-child,td:first-child{{text-align:left}} .scroll{{overflow-x:auto}}
input{{padding:10px;margin:8px 0 14px;width:260px;max-width:100%;border:1px solid #b8c4cc;border-radius:6px}}
.note{{color:#51616c;font-size:14px}}
</style></head><body><main>
<header><h1>Marketing Channel Performance</h1>
<p>Which marketing channels deserve more budget testing? &middot; Synthetic dataset, 2025</p></header>
<div class="cards">{cards}</div>
<section><h2>Key insights</h2><ol>{insight_items}</ol>
<p><b>Recommendation:</b> {html.escape(recommendation)}</p></section>
<section><img alt="ROAS by channel" src="data:image/png;base64,{img('overview.png')}"></section>
<section><img alt="Spend share vs revenue share" src="data:image/png;base64,{img('spend_vs_revenue.png')}"></section>
<section><img alt="Monthly ROAS by channel" src="data:image/png;base64,{img('detail.png')}"></section>
<section><h2>Channel summary</h2><label for="filter">Filter channels</label><br>
<input id="filter" placeholder="Type a channel name"><div class="scroll">{table}</div></section>
<p class="note">Limitations: revenue uses last-touch attribution, ROAS does not include profit margin,
and new customers are counted per channel per day, so one customer could be counted in more than one channel.</p>
<p class="note">Created by Jai Jadhav &middot; github.com/JaiJadhav16</p>
</main>
<script>document.getElementById('filter').addEventListener('input',function(){{const q=this.value.toLowerCase();
document.querySelectorAll('tbody tr').forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(q))}});</script>
</body></html>"""
(OUT / "dashboard.html").write_text(page)
print("Saved outputs/dashboard.html")
