# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
TIME SERIES PLOT

Plots a numeric column over time, with a smoothed rolling-average line on top.

USAGE:
    python time_series/time_series_plot.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --window 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_ts_plot(file, date, value, window=3, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date)

    banner(f"{value} over time")
    print(f"From {df[date].min().date()} to {df[date].max().date()}  "
          f"({len(df)} points)")
    print(f"Min:  {df[value].min():.2f}    Max:  {df[value].max():.2f}    "
          f"Mean: {df[value].mean():.2f}")

    fig, ax = plt.subplots()
    ax.plot(df[date], df[value], color=SWD_GRAY_LIGHT, linewidth=1.4,
            marker="o", markersize=3, label="actual")
    if window and window > 1:
        ma = df[value].rolling(window=window, center=True).mean()
        ax.plot(df[date], ma, color=SWD_ACCENT, linewidth=2.5,
                label=f"{window}-point rolling average")
        ax.legend(loc="best", frameon=False)
    ax.set_title(title or f"{value} over time", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(value)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ts")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Time series line plot.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--window", type=int, default=3,
                   help="Rolling average window. 1 = no smoothing.")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_ts_plot(args.file, args.date, args.value, args.window,
                args.sheet, args.title, args.save_to)
