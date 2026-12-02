# Marketing Channel Performance Analysis

Which marketing channels give the best return, and where should the budget be tested next?

I analyzed a year of daily marketing data across four channels (Search, Social, Email and Display) to compare how much each one costs and how much revenue it brings in. I used Python for the analysis, SQL to cross-check the numbers, and built an offline HTML dashboard to present the results.

![ROAS by channel](outputs/overview.png)

## Key results

| Metric | Value |
|---|---|
| Total spend | $388,308 |
| Attributed revenue | $1,114,636 |
| Overall ROAS | 2.87 |
| Cost per new customer (CAC) | $37.40 |
| Conversion rate | 3.62% |

### Channel comparison

| Channel | Spend | Revenue | Conversion rate | CAC | ROAS |
|---|---|---|---|---|---|
| Email | $93,798 | $461,225 | 6.04% | $21.99 | **4.92** |
| Search | $103,348 | $348,485 | 4.38% | $32.13 | 3.37 |
| Social | $97,083 | $195,933 | 2.55% | $52.20 | 2.02 |
| Display | $94,078 | $108,993 | 1.46% | $90.46 | 1.16 |

## What I found

1. **Email gives the best return.** It has the highest ROAS (4.92), the lowest cost per new customer ($21.99) and the highest conversion rate (6.04%).
2. **Spend is split evenly, but revenue is not.** Each channel gets 24–27% of the budget, yet Email brings in 41% of revenue while Display brings in only 10%.
3. **Display barely covers its cost.** Its ROAS is 1.16, and each new customer costs $90.46, about 4x more than Email.
4. **The pattern holds all year.** Email had the highest ROAS in all 12 months, so the result isn't driven by one unusual month.

![Spend share vs revenue share](outputs/spend_vs_revenue.png)

## Recommendation

Run a controlled test that moves part of the Display budget to Email, and measure how much extra revenue it actually creates.

I'd test before moving the budget outright, because the revenue here is based on last-touch attribution. It shows which channel got credit for a sale, not whether the sale would have happened anyway.

![Monthly ROAS by channel](outputs/detail.png)

## How I did it

1. **Checked the data quality:** data types, missing values, duplicates, and logic checks (for example, conversions can't be higher than clicks).
2. **Calculated the KPIs** for each channel in Python with Pandas.
3. **Looked at the monthly trend** to see whether the ranking was stable over the year.
4. **Cross-checked with SQL:** loaded the data into SQLite, ran the same calculations in `analysis.sql`, and confirmed the SQL and Python numbers match.
5. **Built the charts and an offline HTML dashboard** with KPI cards, insights and a filterable channel table.

### KPI definitions

- **Conversion rate (CVR)** = conversions ÷ clicks
- **Customer acquisition cost (CAC)** = spend ÷ new customers
- **Return on ad spend (ROAS)** = attributed revenue ÷ spend

All rates are calculated from totals (add everything up first, then divide). Averaging daily rates would give a quiet day the same weight as a busy one and distort the result.

## Dataset

- **File:** [`data/raw.csv`](data/raw.csv), 1,460 rows (4 channels × 365 days of 2025)
- **Columns:** date, channel, clicks, conversions, new_customers, spend, attributed_revenue
- **Source:** synthetic data created with [`generate_data.py`](generate_data.py), so the numbers are for practice and don't describe a real company
- Full column details are in [`data/README.md`](data/README.md)

## Project files

| File | What it contains |
|---|---|
| `analysis.ipynb` | Full analysis with code, tables and charts |
| `analysis.py` | The same analysis as a Python script |
| `analysis.sql` | SQL queries for channel KPIs, spend vs revenue share and quarterly ROAS |
| `generate_data.py` | Script that creates the dataset |
| `outputs/dashboard.html` | Offline dashboard (download and open in a browser) |
| `outputs/summary.csv` | KPI summary by channel |
| `outputs/detail.csv` | Monthly ROAS by channel |
| `outputs/sql_results.csv` | SQL query results |
| `outputs/data_quality.csv` | Data quality check results |
| `outputs/metrics.json` | Overall KPIs |

## How to run

```bash
git clone https://github.com/JaiJadhav16/Marketing-Channel-Performance.git
cd Marketing-Channel-Performance
pip install -r requirements.txt
python analysis.py
```

This recreates every file in `outputs/`. To open the notebook instead, run `jupyter notebook analysis.ipynb`.

The dashboard is in `outputs/dashboard.html`. GitHub doesn't run HTML files, so download it and open it in your browser.

## Limitations

- Revenue uses **last-touch attribution**, so a channel gets full credit for a sale even if other channels helped.
- **ROAS doesn't include profit margin**, so a ROAS above 1 doesn't automatically mean the channel is profitable.
- New customers are counted per channel per day, so the same customer could be counted in more than one channel.
- The data is synthetic, so the results show the method rather than real-world benchmarks.

## Next steps

- Build a Power BI dashboard using `outputs/analysis_ready.csv`
- Repeat the analysis on a real marketing dataset
- Design a budget-shift experiment to measure the true extra revenue from Email

## Tools

Python (Pandas, NumPy, Matplotlib), SQL (SQLite), Jupyter Notebook, HTML

---

Created by Jai Jadhav · [GitHub](https://github.com/JaiJadhav16)
