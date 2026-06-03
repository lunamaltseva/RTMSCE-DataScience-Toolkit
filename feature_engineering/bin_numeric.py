# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
BIN NUMERIC  (turn a number column into categories)

Example: turn Age = 27 into AgeGroup = "20-29".
Two ways to slice the data:
  * --method width    equal-width buckets (e.g., 0-10, 10-20, 20-30, ...)
  * --method quantile equal-COUNT buckets (each bucket gets the same # of rows)
  * --method custom   you provide the cut points with --edges

USAGE:
    python feature_engineering/bin_numeric.py data.xlsx --column Age --bins 4
    python feature_engineering/bin_numeric.py data.xlsx --column Income --method quantile --bins 4
    python feature_engineering/bin_numeric.py data.xlsx --column Score --method custom --edges 0 60 80 100
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_bin(file, column, method="width", bins=4, edges=None, labels=None,
            sheet=None, save=None, suffix="_bin"):
    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    values = df[column]

    if method == "custom":
        if not edges or len(edges) < 2:
            sys.exit("ERROR: --method custom needs at least 2 values in --edges")
        binned = pd.cut(values, bins=edges, labels=labels, include_lowest=True)
    elif method == "quantile":
        binned, edges_out = pd.qcut(values, q=bins, labels=labels, retbins=True,
                                    duplicates="drop")
        edges = list(edges_out)
    else:
        binned, edges_out = pd.cut(values, bins=bins, labels=labels, retbins=True,
                                   include_lowest=True)
        edges = list(edges_out)

    new_col = column + suffix
    df[new_col] = binned

    banner(f"Binned {column} -> {new_col}  ({method})")
    print("Bin edges:", [round(e, 4) for e in edges])
    print("\nCounts per bin:")
    print(df[new_col].value_counts().sort_index().to_string())

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_binned.xlsx")
    df.to_excel(out, index=False)
    print(f"\nWrote binned file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bin a numeric column into categories.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--method", default="width",
                   choices=["width", "quantile", "custom"])
    p.add_argument("--bins", type=int, default=4)
    p.add_argument("--edges", nargs="+", type=float, default=None,
                   help="Custom cut points (use with --method custom)")
    p.add_argument("--labels", nargs="+", default=None,
                   help="Optional labels for each bucket")
    p.add_argument("--suffix", default="_bin", help="Suffix for the new column")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_bin(args.file, args.column, args.method, args.bins, args.edges,
            args.labels, args.sheet, args.save, args.suffix)
