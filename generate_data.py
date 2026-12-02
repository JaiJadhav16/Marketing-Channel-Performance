"""Create the synthetic marketing dataset in data/raw.csv.

Each row is one channel on one day of 2025. The conversion rates per channel are set
below, and the random seed keeps the data the same every time the script runs.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 202603
CONVERSION_RATES = {"Search": 0.045, "Social": 0.025, "Email": 0.06, "Display": 0.015}

rng = np.random.default_rng(SEED)
rows = []
for day in pd.date_range("2025-01-01", "2025-12-31", freq="D"):
    for channel, rate in CONVERSION_RATES.items():
        clicks = int(rng.integers(100, 500))
        conversions = int(rng.binomial(clicks, rate))
        spend = round(clicks * rng.uniform(0.3, 1.5), 2)
        new_customers = int(rng.binomial(conversions, 0.65))
        revenue = round(conversions * rng.uniform(45, 95), 2)
        rows.append([day.date(), channel, clicks, conversions, new_customers, spend, revenue])

df = pd.DataFrame(rows, columns=["date", "channel", "clicks", "conversions", "new_customers", "spend", "attributed_revenue"])

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "data" / "raw.csv"
    df.to_csv(out, index=False)
    print("Generated", len(df), "rows in", out)
