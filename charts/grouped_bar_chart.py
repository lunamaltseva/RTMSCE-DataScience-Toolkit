# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GROUPED BAR CHART (a.k.a. clustered bar chart)

Bars for the same sub-category are placed side by side. Use when you want
to compare sub-categories *within* each main category — for example
revenue per Product, broken out by Region.

USAGE:
    python charts/grouped_bar_chart.py data/sample_sales.xlsx \\
        --x Region --group Product --y Revenue
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def make_grouped_bar(file, x, group, y=None, agg="sum", sheet=None,
                     title=None, save_to=None, show_ticks=True):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, group)

    if y is None:
        pivot = df.groupby([x, group]).size().unstack(fill_value=0)
        label = "Count"
    else:
        require_columns(df, y)
        pivot = df.groupby([x, group])[y].agg(agg).unstack(fill_value=0)
        label = f"{agg.title()} of {y}"

    banner(f"{label} by {x}, grouped by {group}")
    print(pivot.round(1).to_string())

    categories = list(pivot.index)
    groups = list(pivot.columns)
    n_groups = len(groups)
    width = 0.8 / n_groups
    positions = np.arange(len(categories))

    fig, ax = plt.subplots(figsize=(max(9, len(categories) * 1.2), 5.5))
    colors = (SWD_MULTI * 3)[:n_groups]
    for i, (g, color) in enumerate(zip(groups, colors)):
        offsets = positions - 0.4 + width * (i + 0.5)
        ax.bar(offsets, pivot[g].values, width=width, color=color,
               edgecolor="white", linewidth=0.5, label=str(g))

    ax.set_xticks(positions)
    ax.set_xticklabels([str(c) for c in categories])
    ax.set_title(title or f"{label} by {x}, grouped by {group}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(label)
    ax.legend(title=group, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.tick_params(axis="x", length=0)
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_grouped_bar")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Grouped bar chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--group", required=True)
    p.add_argument("--y", default=None)
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"])
    add_common_args(p)
    args = p.parse_args()
    make_grouped_bar(args.file, args.x, args.group, args.y, args.agg,
                     args.sheet, args.title, args.save_to,
                     show_ticks=args.show_ticks)
