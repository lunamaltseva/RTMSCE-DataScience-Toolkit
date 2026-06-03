# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ONE-HOT ENCODE  (turn a text column into 0/1 columns)

A "Country" column with values "USA", "UK", "Japan" becomes three columns:
"Country_USA", "Country_UK", "Country_Japan", each containing 0 or 1.
This is how most machine-learning models read categorical data.

USAGE:
    python feature_engineering/one_hot_encode.py data.xlsx --columns Region Product
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_one_hot(file, columns, drop_first=False, sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *columns)

    encoded = pd.get_dummies(df, columns=list(columns), drop_first=drop_first,
                             dtype=int)
    banner(f"One-hot encoding {len(columns)} column(s)")
    for col in columns:
        n_categories = df[col].nunique()
        kept = n_categories - 1 if drop_first else n_categories
        print(f"  {col}:  {n_categories} unique values  -> {kept} new columns")
    print(f"\nBefore: {df.shape[1]} columns    After: {encoded.shape[1]} columns")

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_onehot.xlsx")
    encoded.to_excel(out, index=False)
    print(f"\nWrote encoded file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="One-hot encode categorical columns.")
    p.add_argument("file")
    p.add_argument("--columns", nargs="+", required=True)
    p.add_argument("--drop-first", action="store_true",
                   help="Drop one column per group (avoids redundancy for some models)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_one_hot(args.file, args.columns, args.drop_first, args.sheet, args.save)
