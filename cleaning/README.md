> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# cleaning/

Get a messy `.xlsx` ready for analysis. Each script writes a cleaned copy out (originals are never touched).

| Script | What it does |
|---|---|
| `missing_values.py` | Report blanks, then `--action drop` / `fill` / `zero`. |
| `outliers.py` | Flag values far from the rest. `--action drop` removes them; `--action cap` clips them. |
| `scaling.py` | Put numeric columns on the same scale (standard / minmax / robust). |
| `deduplicate.py` | Find and (optionally) drop duplicate rows. |

Typical flow:

```bash
python cleaning/missing_values.py raw.xlsx --action fill --save step1.xlsx
python cleaning/outliers.py       step1.xlsx --column Revenue --action cap --save step2.xlsx
python cleaning/scaling.py        step2.xlsx --columns Revenue Units --save ready.xlsx
```
