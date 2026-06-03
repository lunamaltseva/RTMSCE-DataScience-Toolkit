# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SCATTER PLOT

Each dot is one row. Use to see whether two numbers are related.

This script also prints the linear correlation (-1 to +1):
    +1  perfectly increases together
     0  no linear relationship
    -1  perfectly opposite

USAGE:
    python charts/scatter_plot.py data/sample_students.xlsx --x HoursStudied --y FinalScore
    python charts/scatter_plot.py data.xlsx --x A --y B --color Group   (colors dots by category)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_scatter(file, x, y, color=None, sheet=None, trend=False,
                 title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)
    keep = [x, y] + ([color] if color else [])
    df = df[keep].dropna()

    corr = df[[x, y]].corr().iloc[0, 1]
    banner(f"Scatter: {y} vs {x}")
    print(f"correlation (Pearson r) = {corr:+.2f}")
    if abs(corr) < 0.2:
        story = "no clear linear relationship"
    elif abs(corr) < 0.5:
        story = "a weak relationship"
    elif abs(corr) < 0.8:
        story = "a moderate relationship"
    else:
        story = "a strong relationship"
    direction = "positive" if corr >= 0 else "negative"
    print(f"That's {story}, in a {direction} direction.")

    fig, ax = plt.subplots()
    if color and color in df.columns:
        groups = df[color].unique()
        colors = (SWD_MULTI * 3)[:len(groups)]
        for g, c in zip(groups, colors):
            sub = df[df[color] == g]
            ax.scatter(sub[x], sub[y], color=c, alpha=0.75, s=40,
                       edgecolor="white", linewidth=0.4, label=str(g))
        ax.legend(title=color, loc="best")
    else:
        ax.scatter(df[x], df[y], color=SWD_ACCENT, alpha=0.7, s=40,
                   edgecolor="white", linewidth=0.4)

    if trend and not color:
        # add a least-squares line
        m, b = np.polyfit(df[x], df[y], 1)
        xs = np.linspace(df[x].min(), df[x].max(), 50)
        ax.plot(xs, m * xs + b, color=SWD_GRAY_DARK, linewidth=1.5, linestyle="--")

    ax.set_title(title or f"{y} vs {x}  (r = {corr:+.2f})", loc="left")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_scatter")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Scatter plot from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--color", default=None, help="Optional categorical column to color dots by")
    p.add_argument("--trend", action="store_true", help="Add a best-fit straight line")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_scatter(args.file, args.x, args.y, args.color, args.sheet,
                 args.trend, args.title, args.save_to)
