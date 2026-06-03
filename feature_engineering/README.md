> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# feature_engineering/

Reshape columns into formats that models can use.

| Script | What it does |
|---|---|
| `one_hot_encode.py` | "Country" column with values USA/UK/JP becomes three 0/1 columns. |
| `bin_numeric.py` | Bucket a numeric column. Use equal-width, equal-count (quantile), or custom edges. |
| `extract_date_parts.py` | Year/Quarter/Month/DayOfWeek/IsWeekend columns from a date. |
| `combine_columns.py` | New column = sum / diff / ratio / percent / concat of existing ones. |

All scripts write a new `.xlsx` next to the original; the source file is never modified.

Typical workflow:

```bash
python feature_engineering/extract_date_parts.py orders.xlsx --column OrderDate
python feature_engineering/one_hot_encode.py     orders_dates.xlsx --columns Region Channel
python feature_engineering/bin_numeric.py        orders_dates_onehot.xlsx --column Age --bins 4
```
