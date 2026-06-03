# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
HEATMAP

A grid where each cell's color shows a value. Use to compare a number across
two categorical dimensions at once (e.g., Revenue by Region and Quarter).

USAGE:
    python charts/heatmap.py data/sample_sales.xlsx \\
        --rows Region --cols Quarter --values Revenue --agg sum
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_heatmap(file, rows, cols, values=None, agg="sum",
                 sheet=None, title=None, save_to=None, cmap="Blues"):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, rows, cols)
    if values is None:
        pivot = df.groupby([rows, cols]).size().unstack(fill_value=0)
        label = "Count"
    else:
        require_columns(df, values)
        pivot = df.groupby([rows, cols])[values].agg(agg).unstack(fill_value=0)
        label = f"{agg.title()} of {values}"

    banner(f"Heatmap: {label} by {rows} x {cols}")
    print(pivot.round(1).to_string())

    fig, ax = plt.subplots(figsize=(max(7, len(pivot.columns) * 0.9),
                                    max(4, len(pivot) * 0.5 + 2)))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap=cmap, ax=ax,
                linewidths=0.5, linecolor="white",
                cbar_kws={"label": label, "shrink": 0.7})
    ax.set_title(title or f"{label} by {rows} and {cols}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_heatmap")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Heatmap from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--rows", required=True)
    p.add_argument("--cols", required=True)
    p.add_argument("--values", default=None, help="Numeric column. Omit to count rows.")
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"])
    p.add_argument("--cmap", default="Blues",
                   help="Color scale (Blues, Greens, viridis, Reds, ...)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_heatmap(args.file, args.rows, args.cols, args.values, args.agg,
                 args.sheet, args.title, args.save_to, args.cmap)
