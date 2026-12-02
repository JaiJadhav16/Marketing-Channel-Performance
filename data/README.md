# Dataset dictionary

**Source:** Synthetic dataset created by `generate_data.py` (random seed 202603). It contains no real company or personal data.

**Rows:** 1,460, one row per channel per day (4 channels × 365 days of 2025). All money is in USD.

| Column | Type | Description | Example |
|---|---|---|---|
| `date` | date | Day of activity | `2025-01-01` |
| `channel` | text | Marketing channel: Search, Social, Email or Display | `Search` |
| `clicks` | integer | Ad or link clicks that day | `374` |
| `conversions` | integer | Purchases from those clicks | `17` |
| `new_customers` | integer | First-time customers among the conversions | `13` |
| `spend` | decimal | Money spent on the channel that day | `469.59` |
| `attributed_revenue` | decimal | Revenue credited to the channel (last-touch) | `1212.59` |

## Data quality

- No missing values
- No duplicate rows, and each channel appears exactly once per day
- Conversions are never higher than clicks, and new customers are never higher than conversions

These checks run automatically at the start of `analysis.py`, and the results are saved in `outputs/data_quality.csv`.

## Note

The relationships in this data were simulated for practice and shouldn't be treated as facts about any real business or industry.
