# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
TIME SERIES DECOMPOSITION

Breaks a time series into three pieces:
  * trend       -- the long-term direction
  * seasonal    -- the repeating pattern (e.g., yearly, weekly)
  * residual    -- everything else (noise, surprises)

USAGE:
    python time_series/decomposition.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --period 12

  --period is how long one cycle is. For monthly data with yearly seasonality
  use 12. For daily data with weekly seasonality use 7.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _statsmodels_or_die():
    try:
        from statsmodels.tsa.seasonal import seasonal_decompose  # noqa: F401
        return seasonal_decompose
    except ImportError:
        sys.exit("ERROR: this script needs statsmodels.\n"
                 "       Run:  pip install statsmodels")


def run_decomposition(file, date, value, period=12, model="additive",
                      sheet=None, title=None, save_to=None):
    apply_swd_style()
    seasonal_decompose = _statsmodels_or_die()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date).set_index(date)

    if len(df) < 2 * period:
        sys.exit(f"ERROR: need at least {2 * period} points for period = {period}; "
                 f"have {len(df)}.")

    result = seasonal_decompose(df[value], period=period, model=model)

    banner(f"Decomposition of {value} (period = {period}, model = {model})")
    print(f"Overall mean:        {df[value].mean():.2f}")
    print(f"Trend change (last - first non-NaN): "
          f"{(result.trend.dropna().iloc[-1] - result.trend.dropna().iloc[0]):+.2f}")
    season_amp = result.seasonal.max() - result.seasonal.min()
    print(f"Seasonal amplitude:  {season_amp:.2f}")
    print(f"Residual std-dev:    {result.resid.std():.2f}")

    fig, axes = plt.subplots(4, 1, figsize=(11, 9), sharex=True)
    for ax, series, label, color in zip(
        axes,
        [df[value], result.trend, result.seasonal, result.resid],
        ["observed", "trend", "seasonal", "residual"],
        [SWD_GRAY_DARK, SWD_ACCENT, SWD_GRAY_DARK, SWD_GRAY],
    ):
        ax.plot(series.index, series.values, color=color, linewidth=1.8)
        ax.set_ylabel(label, fontsize=10)
        strip_chart_junk(ax)

    axes[-1].axhline(0, color=SWD_GRAY, linewidth=0.8, linestyle="--")
    fig.suptitle(title or f"Decomposition of {value}", x=0.06, ha="left",
                 fontsize=14, fontweight="bold")
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_decomp")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Time series decomposition.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--period", type=int, default=12,
                   help="Length of one seasonal cycle (default: 12, for monthly data)")
    p.add_argument("--model", default="additive", choices=["additive", "multiplicative"])
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_decomposition(args.file, args.date, args.value, args.period, args.model,
                      args.sheet, args.title, args.save_to)
