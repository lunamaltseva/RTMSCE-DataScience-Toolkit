> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# anonymization/

Strip or obscure personal information before you share, publish, or feed data
into AI tools. Every script reads an `.xlsx` (or `.csv`) and writes a NEW file
with the cleaned version. **Originals are never modified.**

| Script | What it does |
|---|---|
| `hash_ids.py` | Replace a real identifier (name, email, student-ID) with a salted hash. Same input always maps to the same hash, so you can still join across files. |
| `pseudonymize_names.py` | Swap real names for stable fake names ("Person 0001", "Person 0002", ...). Useful when readers need to see *something* in the column. |
| `redact_pii.py` | Mask emails, phone numbers, and ID-shaped strings inside free-text columns. |
| `generalize.py` | Bucket numeric values (e.g. ages -> 20-29, 30-39) and truncate dates (e.g. day -> month, month -> year). The standard k-anonymity trick. |
| `shuffle_column.py` | Randomly reorder one column so it can no longer be linked to the other columns in the same row. |
| `k_anonymity_check.py` | Report combinations of quasi-identifier columns that uniquely (or near-uniquely) identify rows — warns when k < 5. |

## Why these specific tools

The toolkit is used by civic-engagement researchers and student leaders who
often work with survey data containing names, emails, regions, or school
affiliations. The scripts above cover the three things you usually need:

1. **Direct identifiers** (`hash_ids`, `pseudonymize_names`, `redact_pii`) —
   the obviously-sensitive fields.
2. **Quasi-identifiers** (`generalize`, `k_anonymity_check`) — the
   combinations like "region + age + gender" that re-identify someone even
   after names are gone.
3. **Linkage** (`shuffle_column`) — breaking the row-level connection when
   you only need column-level statistics.

## Typical workflow

```bash
# 1.  Replace student IDs with hashes
python anonymization/hash_ids.py raw.xlsx --column StudentID

# 2.  Bucket ages and truncate dates
python anonymization/generalize.py raw_hashed.xlsx \
    --bin-numeric Age --bin-width 10 --truncate-date Birthday --to month

# 3.  Check that no combination of remaining columns uniquely identifies a row
python anonymization/k_anonymity_check.py raw_hashed_generalized.xlsx \
    --quasi-identifiers Region Age Gender
```

Each script writes `<original>_<step>.xlsx` next to the input file.
