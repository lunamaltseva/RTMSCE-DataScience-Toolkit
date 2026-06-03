# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DEDUPLICATE

Find and (optionally) remove duplicate rows.

USAGE:
    python cleaning/deduplicate.py data.xlsx                     # just report
    python cleaning/deduplicate.py data.xlsx --action drop       # write deduped file
    python cleaning/deduplicate.py data.xlsx --columns Email     # dedupe only by Email
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
    add_common_args, apply_common_args,
)


def run_dedupe(file, columns=None, action="report", keep="first",
               sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    if columns:
        require_columns(df, *columns)
        subset = columns
    else:
        subset = None

    dups_mask = df.duplicated(subset=subset, keep=False)
    n_dup_rows = int(dups_mask.sum())
    n_unique_dups = (df[dups_mask].drop_duplicates(subset=subset).shape[0]
                     if n_dup_rows else 0)

    banner(f"Duplicates in {Path(file).name}")
    print(f"Rows total:                  {len(df)}")
    print(f"Rows involved in duplicates: {n_dup_rows}")
    print(f"Distinct duplicated rows:    {n_unique_dups}")
    if columns:
        print(f"(checking only columns: {', '.join(columns)})")

    if n_dup_rows and action == "report":
        print("\nFirst 10 duplicate rows:")
        print(df[dups_mask].head(10).to_string())

    if action == "drop":
        if n_dup_rows == 0:
            print("\nNothing to drop.")
            return
        cleaned = df.drop_duplicates(subset=subset, keep=keep)
        out = Path(save) if save else Path(file).with_name(
            Path(file).stem + "_dedup.xlsx")
        cleaned.to_excel(out, index=False)
        print(f"\nDropped {len(df) - len(cleaned)} duplicate rows.")
        print(f"Wrote deduplicated file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Find and remove duplicate rows.")
    p.add_argument("file")
    p.add_argument("--columns", nargs="+", default=None,
                   help="Only consider these columns when matching duplicates")
    p.add_argument("--action", default="report", choices=["report", "drop"])
    p.add_argument("--keep", default="first", choices=["first", "last"],
                   help="Which copy to keep when dropping")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_dedupe(args.file, args.columns, args.action, args.keep,
               args.sheet, args.save)
