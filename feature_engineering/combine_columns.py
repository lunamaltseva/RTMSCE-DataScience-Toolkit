# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
COMBINE COLUMNS  (make a new column from existing ones)

Operations:
  * --op sum            new = a + b (+ ...)
  * --op diff           new = a - b
  * --op product        new = a * b * ...
  * --op ratio          new = a / b
  * --op percent        new = 100 * a / b
  * --op concat         new = a + sep + b + sep + ...   (text)

USAGE:
    python feature_engineering/combine_columns.py data.xlsx \\
        --op percent --columns Revenue Budget --new BudgetUsedPct

    python feature_engineering/combine_columns.py data.xlsx \\
        --op concat --columns FirstName LastName --new FullName --sep " "
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_combine(file, op, columns, new, sep=" ", sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *columns)

    if op == "sum":
        result = df[list(columns)].sum(axis=1)
    elif op == "diff":
        if len(columns) != 2:
            sys.exit("ERROR: --op diff needs exactly 2 columns")
        result = df[columns[0]] - df[columns[1]]
    elif op == "product":
        result = df[list(columns)].prod(axis=1)
    elif op == "ratio":
        if len(columns) != 2:
            sys.exit("ERROR: --op ratio needs exactly 2 columns")
        result = df[columns[0]] / df[columns[1]]
    elif op == "percent":
        if len(columns) != 2:
            sys.exit("ERROR: --op percent needs exactly 2 columns")
        result = 100 * df[columns[0]] / df[columns[1]]
    elif op == "concat":
        result = df[columns[0]].astype(str)
        for c in columns[1:]:
            result = result + sep + df[c].astype(str)
    else:
        sys.exit(f"ERROR: unknown op '{op}'")

    df = df.copy()
    df[new] = result
    banner(f"{new}  =  {op} of  {', '.join(columns)}")
    print("Preview:")
    print(df[list(columns) + [new]].head(8).to_string(index=False))

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_combined.xlsx")
    df.to_excel(out, index=False)
    print(f"\nWrote file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Combine columns into a new one.")
    p.add_argument("file")
    p.add_argument("--op", required=True,
                   choices=["sum", "diff", "product", "ratio", "percent", "concat"])
    p.add_argument("--columns", nargs="+", required=True)
    p.add_argument("--new", required=True, help="Name of the new column")
    p.add_argument("--sep", default=" ", help="Separator (for --op concat)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_combine(args.file, args.op, args.columns, args.new, args.sep,
                args.sheet, args.save)
