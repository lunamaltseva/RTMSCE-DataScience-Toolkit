# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
STACKED BAR CHART

Each bar is split into colored segments. Use when:
  * You want to show parts-of-a-whole across multiple groups.
  * The TOTALS matter as much as the parts.

Note: stacked bars make it easy to compare the bottom segment and the totals,
but hard to compare the middle segments. If middle segments matter, use a
grouped bar chart instead.

USAGE:
    python charts/stacked_bar_chart.py data/sample_sales.xlsx \\
        --x Region --stack Product --y Revenue
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def make_stacked_bar(file, x, stack, y=None, agg="sum", sheet=None,
                     percent=False, title=None, save_to=None,
                     show_ticks=True):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, stack)

    if y is None:
        pivot = df.groupby([x, stack]).size().unstack(fill_value=0)
        label = "Count"
    else:
        require_columns(df, y)
        pivot = df.groupby([x, stack])[y].agg(agg).unstack(fill_value=0)
        label = f"{agg.title()} of {y}"

    pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
    if percent:
        pivot = pivot.div(pivot.sum(axis=1), axis=0) * 100
        label = "% share"

    banner(f"{label} by {x}, split by {stack}")
    print(pivot.round(1).to_string())

    fig, ax = plt.subplots(figsize=(max(9, 1.0 * len(pivot) + 2), 5.5))
    bottom = np.zeros(len(pivot))
    colors = (SWD_MULTI * 3)[:len(pivot.columns)]
    for col, color in zip(pivot.columns, colors):
        ax.bar(pivot.index.astype(str), pivot[col].values, bottom=bottom,
               color=color, edgecolor="white", linewidth=0.6, label=str(col))
        bottom = bottom + pivot[col].values

    ax.set_title(title or f"{label} by {x}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(label)
    ax.legend(title=stack, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.tick_params(axis="x", length=0)
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_stacked_bar")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Stacked bar chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True, help="Categorical column on the X axis")
    p.add_argument("--stack", required=True, help="Categorical column to split each bar by")
    p.add_argument("--y", default=None, help="Numeric column. Omit to count rows.")
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"])
    p.add_argument("--percent", action="store_true",
                   help="Scale each bar to 100% (show shares, not totals)")
    add_common_args(p)
    args = p.parse_args()
    make_stacked_bar(args.file, args.x, args.stack, args.y, args.agg,
                     args.sheet, args.percent, args.title, args.save_to,
                     show_ticks=args.show_ticks)
