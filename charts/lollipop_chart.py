# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LOLLIPOP CHART

A decluttered alternative to the bar chart -- a thin line ending in a dot.
Same data, less ink. Especially elegant for ranked lists.

USAGE:
    python charts/lollipop_chart.py data/sample_sales.xlsx --x Region --y Revenue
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


def make_lollipop(file, x, y=None, agg="sum", sheet=None, highlight=None,
                  title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x)
    if y is None:
        series = df[x].value_counts()
        label = "Count"
    else:
        require_columns(df, y)
        series = df.groupby(x)[y].agg(agg)
        label = f"{agg.title()} of {y}"
    series = series.sort_values(ascending=True)

    if highlight and highlight in series.index:
        h_idx = list(series.index).index(highlight)
    else:
        h_idx = len(series) - 1   # the biggest

    banner(f"{label} by {x}")
    print(series.sort_values(ascending=False).to_string())

    colors = gray_with_one_highlight(len(series), h_idx,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    fig, ax = plt.subplots(figsize=(9, max(4, 0.45 * len(series) + 1.5)))
    for i, (name, v) in enumerate(series.items()):
        ax.plot([0, v], [i, i], color=colors[i], linewidth=2, alpha=0.85)
        ax.scatter([v], [i], color=colors[i], s=120, zorder=5)
        ax.text(v, i, f"  {v:,.0f}", va="center", fontsize=10, color=SWD_GRAY_DARK)

    ax.set_yticks(range(len(series)))
    ax.set_yticklabels(series.index)
    ax.set_xlabel(label)
    ax.set_title(title or f"{label} by {x}", loc="left")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_lollipop")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Lollipop chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", default=None)
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"])
    p.add_argument("--highlight", default=None)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_lollipop(args.file, args.x, args.y, args.agg, args.sheet,
                  args.highlight, args.title, args.save_to)
