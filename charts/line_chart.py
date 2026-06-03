# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LINE CHART

Shows how a number changes across an ordered axis — usually time.

USAGE:
    python charts/line_chart.py data/sample_timeseries.xlsx --x Date --y Sales
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_line_chart(file, x, y, sheet=None, title=None, save_to=None, marker=False):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)

    df = df[[x, y]].dropna().copy()
    try:
        df[x] = pd.to_datetime(df[x])
    except (ValueError, TypeError):
        pass
    df = df.sort_values(x)

    first, last = df[y].iloc[0], df[y].iloc[-1]
    change = (last - first) / first * 100 if first else 0
    banner(f"{y} over {x}")
    print(f"start: {df[x].iloc[0]}   {y} = {first:.2f}")
    print(f"end:   {df[x].iloc[-1]}   {y} = {last:.2f}")
    print(f"change: {change:+.1f}%   min: {df[y].min():.2f}   max: {df[y].max():.2f}")

    fig, ax = plt.subplots()
    ax.plot(df[x], df[y], color=SWD_ACCENT, linewidth=2.5,
            marker="o" if marker else None, markersize=5)
    ax.scatter([df[x].iloc[-1]], [last], color=SWD_ACCENT, zorder=5, s=40)
    ax.annotate(f"{last:,.1f}", xy=(df[x].iloc[-1], last),
                xytext=(8, 0), textcoords="offset points",
                color=SWD_ACCENT, fontweight="bold", va="center")

    arrow = "up" if change >= 0 else "down"
    auto_title = f"{y} is {arrow} {abs(change):.1f}% from start to end"
    ax.set_title(title or auto_title, loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(y)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_line")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Line chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True, help="X-axis column (often a date)")
    p.add_argument("--y", required=True, help="Numeric column to plot")
    add_common_args(p)
    p.add_argument("--markers", action="store_true", help="Add dots at each data point")
    args = p.parse_args()
    apply_common_args(args)
    make_line_chart(args.file, args.x, args.y, args.sheet, args.title,
                    args.save_to, marker=args.markers)
