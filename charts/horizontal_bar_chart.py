# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
HORIZONTAL BAR CHART

Use this instead of a vertical bar chart when:
  * Category labels are long (no need to tilt them).
  * You have many categories.
  * You are comparing a single number per category.

The biggest bar is at the top and shown in the accent color.

USAGE:
    python charts/horizontal_bar_chart.py data/sample_sales.xlsx --x Product --y Revenue
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_hbar_chart(file, x, y=None, agg="sum", sheet=None,
                    title=None, highlight=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x)

    if y is None:
        series = df[x].value_counts()
        x_label = "Count"
    else:
        require_columns(df, y)
        series = df.groupby(x)[y].agg(agg)
        x_label = f"{agg.title()} of {y}"

    series = series.sort_values(ascending=True)   # ascending so largest ends on top
    if highlight is not None and highlight in series.index:
        h_idx = list(series.index).index(highlight)
    else:
        h_idx = len(series) - 1

    banner(f"{x_label} by {x}")
    print(series.sort_values(ascending=False).to_string())

    fig, ax = plt.subplots(figsize=(9, max(4, 0.45 * len(series) + 1.5)))
    colors = gray_with_one_highlight(len(series), h_idx,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(series.index.astype(str), series.values, color=colors,
            edgecolor="white", linewidth=0.5)

    for i, v in enumerate(series.values):
        ax.text(v, i, f"  {v:,.0f}", va="center", fontsize=9, color=SWD_GRAY_DARK)

    leader = series.index[h_idx]
    ax.set_title(title or f"{leader} stands out", loc="left")
    ax.set_xlabel(x_label)
    ax.set_ylabel("")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    strip_chart_junk(ax)
    ax.spines["left"].set_visible(False)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_hbar")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Horizontal bar chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", default=None)
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"])
    p.add_argument("--highlight", default=None)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_hbar_chart(args.file, args.x, args.y, args.agg, args.sheet,
                    args.title, args.highlight, args.save_to)
