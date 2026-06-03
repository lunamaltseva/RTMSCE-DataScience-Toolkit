# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
AREA CHART

Like a line chart, but with the space under the line filled in. Best when
the total value matters, not just the shape.

USAGE:
    python charts/area_chart.py data/sample_timeseries.xlsx --x Date --y Sales
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_area_chart(file, x, y, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)
    df = df[[x, y]].dropna().copy()
    try:
        df[x] = pd.to_datetime(df[x])
    except (ValueError, TypeError):
        pass
    df = df.sort_values(x)

    banner(f"Area chart: {y} over {x}")
    print(f"total area-under-curve (sum of {y}): {df[y].sum():,.1f}")

    fig, ax = plt.subplots()
    ax.fill_between(df[x], df[y], color=SWD_ACCENT, alpha=0.35)
    ax.plot(df[x], df[y], color=SWD_ACCENT, linewidth=2)
    ax.set_title(title or f"{y} over time", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(y)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_area")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Area chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_area_chart(args.file, args.x, args.y, args.sheet, args.title, args.save_to)
