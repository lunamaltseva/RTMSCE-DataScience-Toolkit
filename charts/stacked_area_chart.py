# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
STACKED AREA CHART

Multiple area series piled on top of one another. Good for showing how the
*composition* of a total changes over time. Hard to read if you have many
series; consider a multi-line chart instead.

USAGE:
    python charts/stacked_area_chart.py data/sample_timeseries.xlsx \\
        --x Date --y Sales Visitors
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_stacked_area(file, x, ys, sheet=None, percent=False,
                      title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, *ys)
    df = df[[x] + list(ys)].dropna().copy()
    try:
        df[x] = pd.to_datetime(df[x])
    except (ValueError, TypeError):
        pass
    df = df.sort_values(x)

    data = df[ys].values
    if percent:
        totals = data.sum(axis=1, keepdims=True)
        data = data / totals * 100

    banner(f"Stacked area: {', '.join(ys)} over {x}")
    if percent:
        print("(values shown as percentages of the row total)")
    print(df[ys].describe().round(2).to_string())

    fig, ax = plt.subplots()
    colors = (SWD_MULTI * 3)[:len(ys)]
    ax.stackplot(df[x], data.T, labels=ys, colors=colors, alpha=0.9, edgecolor="white")
    ax.set_title(title or f"Composition over {x}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel("% of total" if percent else "")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0))
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_stacked_area")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Stacked area chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", nargs="+", required=True, dest="ys")
    p.add_argument("--percent", action="store_true",
                   help="Scale each column to 100%% to show share of total")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_stacked_area(args.file, args.x, args.ys, args.sheet, args.percent,
                      args.title, args.save_to)
