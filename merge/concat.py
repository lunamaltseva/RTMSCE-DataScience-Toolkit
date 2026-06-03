# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CONCAT  (stack many .xlsx files into one)

Combines several files into a single table -- assumes they all have the
same columns. Adds a "_source" column so you can see which file each row
came from.

USAGE:
    python merge/concat.py jan.xlsx feb.xlsx mar.xlsx --save Q1.xlsx
    python merge/concat.py *.xlsx --save all.xlsx
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, banner  # noqa: E402


def run_concat(files, save=None, sheet=None, ignore_index=True):
    if len(files) < 2:
        sys.exit("ERROR: need at least 2 files to concatenate.")

    parts = []
    schemas = []
    for f in files:
        df = load_table(f, sheet=sheet)
        df = df.copy()
        df["_source"] = Path(f).name
        parts.append(df)
        schemas.append(set(df.columns))

    banner(f"Stacking {len(files)} files")
    for f, p in zip(files, parts):
        print(f"  {Path(f).name:<40} {len(p):>7} rows   "
              f"{len(p.columns) - 1:>3} columns")

    common = set.intersection(*schemas)
    only_somewhere = set.union(*schemas) - common
    if only_somewhere:
        print(f"\nNote: these columns are not in every file (will have blanks):")
        for c in sorted(only_somewhere):
            print(f"  {c}")

    combined = pd.concat(parts, ignore_index=ignore_index, sort=False)
    print(f"\nResult: {len(combined)} rows, {len(combined.columns)} columns")

    if not save:
        save = str(Path(files[0]).with_name("combined.xlsx"))
    combined.to_excel(save, index=False)
    print(f"Wrote combined file: {save}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Stack multiple .xlsx files together.")
    p.add_argument("files", nargs="+")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_concat(args.files, args.save, args.sheet)
