# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
PIVOT  (long -> wide)

Turn a long table (one row per event) into a wide summary table.
Equivalent to Excel's Pivot Table.

USAGE:
    python merge/pivot.py data/sample_sales.xlsx \\
        --rows Region --cols Product --values Revenue --agg sum
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_pivot(file, rows, cols=None, values=None, agg="sum", sheet=None,
              save=None, totals=False):
    df = load_table(file, sheet=sheet)
    require_columns(df, rows)
    if cols:
        require_columns(df, cols)
    if values is None:
        # Just count rows
        if cols:
            pivot = df.groupby([rows, cols]).size().unstack(fill_value=0)
        else:
            pivot = df[rows].value_counts().to_frame("count")
    else:
        require_columns(df, values)
        pivot = df.pivot_table(index=rows, columns=cols, values=values,
                               aggfunc=agg, fill_value=0)

    if totals:
        if isinstance(pivot, pd.DataFrame):
            pivot["Total"] = pivot.sum(axis=1)
            pivot.loc["Total"] = pivot.sum(axis=0)

    banner(f"Pivot: rows={rows}"
           + (f", cols={cols}" if cols else "")
           + (f", values={values} ({agg})" if values else ", values=count"))
    print(pivot.round(2).to_string())

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_pivot.xlsx")
    pivot.to_excel(out)
    print(f"\nWrote pivot file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Pivot a long table into a wide one.")
    p.add_argument("file")
    p.add_argument("--rows", required=True, help="Column that becomes the row labels")
    p.add_argument("--cols", default=None, help="Column that becomes the column labels")
    p.add_argument("--values", default=None,
                   help="Numeric column to aggregate. Omit to count rows.")
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count", "nunique"])
    p.add_argument("--totals", action="store_true",
                   help="Add a Total row and Total column")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_pivot(args.file, args.rows, args.cols, args.values, args.agg,
              args.sheet, args.save, args.totals)
