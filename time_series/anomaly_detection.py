# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ANOMALY DETECTION

Flags time-series points that are unusually high or low for their neighborhood.

Two methods:
  * --method zscore  flags points more than --threshold rolling std-devs
                     from the rolling mean (default: 3)
  * --method iqr     flags points outside [Q1 - k*IQR, Q3 + k*IQR]
                     over a rolling window (k = --threshold, default: 1.5)

USAGE:
    python time_series/anomaly_detection.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --window 7
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_anomalies(file, date, value, method="zscore", window=7,
                  threshold=3.0, sheet=None, save_flagged=False,
                  title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date).reset_index(drop=True)
    y = df[value].astype(float)

    if method == "zscore":
        rolling_mean = y.rolling(window, center=True, min_periods=2).mean()
        rolling_std = y.rolling(window, center=True, min_periods=2).std()
        score = (y - rolling_mean) / rolling_std
        flag = score.abs() > threshold
    else:
        q1 = y.rolling(window, center=True, min_periods=2).quantile(0.25)
        q3 = y.rolling(window, center=True, min_periods=2).quantile(0.75)
        iqr = q3 - q1
        lo = q1 - threshold * iqr
        hi = q3 + threshold * iqr
        flag = (y < lo) | (y > hi)

    n_flagged = int(flag.sum())
    banner(f"Anomalies in {value}  ({method}, window = {window}, threshold = {threshold})")
    print(f"Flagged: {n_flagged} of {len(y)} points  ({n_flagged / len(y):.1%})")
    if n_flagged > 0:
        flagged = df.loc[flag, [date, value]].copy()
        print("\nFlagged rows:")
        print(flagged.to_string(index=False))

    if save_flagged and n_flagged > 0:
        out = Path(file).with_name(Path(file).stem + "_anomalies.xlsx")
        df.assign(IsAnomaly=flag).to_excel(out, index=False)
        print(f"\nWrote labeled data to: {out}")

    fig, ax = plt.subplots()
    ax.plot(df[date], y, color=SWD_GRAY_LIGHT, linewidth=1.4,
            marker="o", markersize=3)
    if n_flagged:
        ax.scatter(df.loc[flag, date], y[flag],
                   color=SWD_ACCENT, s=70, edgecolor="white", linewidth=1,
                   zorder=5, label=f"{n_flagged} anomalies")
        ax.legend(loc="best", frameon=False)
    ax.set_title(title or f"Anomalies in {value}", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(value)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_anomalies")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Time series anomaly detection.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--method", default="zscore", choices=["zscore", "iqr"])
    p.add_argument("--window", type=int, default=7)
    p.add_argument("--threshold", type=float, default=3.0,
                   help="3.0 for zscore, 1.5 for iqr (defaults)")
    p.add_argument("--save-flagged", action="store_true")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_anomalies(args.file, args.date, args.value, args.method,
                  args.window, args.threshold, args.sheet,
                  args.save_flagged, args.title, args.save_to)
