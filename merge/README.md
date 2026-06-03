> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# merge/

Combine, reshape, and split `.xlsx` files.

| Script | What it does |
|---|---|
| `vlookup.py` | Join two files on a key column. Reports how many rows matched. |
| `concat.py` | Stack many files into one. Adds a `_source` column showing which file each row came from. |
| `pivot.py` | Long table -> wide summary. (Excel Pivot Table.) |
| `unpivot.py` | Wide table -> long format. Most charts/models want this shape. |
| `split_by.py` | Split one file into many, one per category value. |

Every script writes a new file; originals are untouched.
