-- Marketing Channel Performance: SQL analysis (SQLite)
-- The table `facts` is created by analysis.py / analysis.ipynb from data/raw.csv
-- after the data quality checks pass.
-- Rates are calculated from totals (sum first, then divide), never by averaging daily rates.

-- Query 1: Channel KPI summary (used to cross-check the Python results)
SELECT
    channel,
    SUM(clicks)                                            AS clicks,
    SUM(conversions)                                       AS conversions,
    SUM(new_customers)                                     AS new_customers,
    ROUND(SUM(spend), 2)                                   AS spend,
    ROUND(SUM(attributed_revenue), 2)                      AS attributed_revenue,
    ROUND(100.0 * SUM(conversions) / SUM(clicks), 2)       AS cvr_pct,
    ROUND(SUM(spend) / SUM(new_customers), 2)              AS cac,
    ROUND(SUM(attributed_revenue) / SUM(spend), 2)         AS roas
FROM facts
GROUP BY channel
ORDER BY roas DESC;

-- Query 2: Each channel's share of total spend vs share of total revenue
SELECT
    channel,
    ROUND(100.0 * SUM(spend) / (SELECT SUM(spend) FROM facts), 1)                           AS spend_share_pct,
    ROUND(100.0 * SUM(attributed_revenue) / (SELECT SUM(attributed_revenue) FROM facts), 1) AS revenue_share_pct
FROM facts
GROUP BY channel
ORDER BY revenue_share_pct DESC;

-- Query 3: Quarterly ROAS by channel (checks whether the ranking is stable over the year)
SELECT
    channel,
    'Q' || ((CAST(strftime('%m', date) AS INTEGER) + 2) / 3) AS quarter,
    ROUND(SUM(attributed_revenue) / SUM(spend), 2)          AS roas
FROM facts
GROUP BY channel, quarter
ORDER BY channel, quarter;
