# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
MOVING AVERAGE

Smooths out noise to reveal underlying trends. Compares three window sizes
so you can see how smoothing changes the picture.

USAGE:
    python time_series/moving_average.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --windows 3 6 12
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_moving_average(file, date, value, windows=(3, 6, 12),
                       sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date)

    banner(f"Moving averages of {value}")
    for w in windows:
        print(f"  window = {w:>3}   typical smoothed value: "
              f"{df[value].rolling(window=w, center=True).mean().mean():.2f}")

    fig, ax = plt.subplots()
    ax.plot(df[date], df[value], color=SWD_GRAY_LIGHT, linewidth=1.2,
            marker="o", markersize=2.5, label="actual")
    colors = (SWD_MULTI * 3)[:len(windows)]
    for w, c in zip(windows, colors):
        ma = df[value].rolling(window=w, center=True).mean()
        ax.plot(df[date], ma, color=c, linewidth=2, label=f"{w}-period MA")
    ax.set_title(title or f"Moving averages of {value}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(value)
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ma")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Moving average smoothing.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--windows", nargs="+", type=int, default=[3, 6, 12])
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_moving_average(args.file, args.date, args.value, tuple(args.windows),
                       args.sheet, args.title, args.save_to)
