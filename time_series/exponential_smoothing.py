# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
EXPONENTIAL SMOOTHING (Holt-Winters)

Forecasts the future by giving more weight to recent observations. Handles
trend and seasonality automatically.

USAGE:
    python time_series/exponential_smoothing.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --period 12 --forecast 12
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


def run_holt_winters(file, date, value, period=12, forecast=12,
                     sheet=None, title=None, save_to=None):
    apply_swd_style()
    try:
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
    except ImportError:
        sys.exit("ERROR: this script needs statsmodels.\n"
                 "       Run:  pip install statsmodels")

    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date).set_index(date)
    y = df[value].astype(float)

    if len(y) < 2 * period:
        sys.exit(f"ERROR: need at least {2 * period} points; have {len(y)}.")

    model = ExponentialSmoothing(y, trend="add", seasonal="add",
                                 seasonal_periods=period).fit(optimized=True)
    fcast = model.forecast(forecast)

    banner(f"Holt-Winters forecast for {value}")
    print(f"Last observed:  {y.index[-1].date()}   {y.iloc[-1]:.2f}")
    print(f"First forecast: {fcast.index[0].date()}   {fcast.iloc[0]:.2f}")
    print(f"Last forecast:  {fcast.index[-1].date()}   {fcast.iloc[-1]:.2f}")

    fig, ax = plt.subplots()
    ax.plot(y.index, y.values, color=SWD_GRAY_LIGHT, linewidth=1.5,
            marker="o", markersize=3, label="actual")
    ax.plot(model.fittedvalues.index, model.fittedvalues.values,
            color=SWD_GRAY_DARK, linewidth=1.5, linestyle="--", label="fitted")
    ax.plot(fcast.index, fcast.values, color=SWD_ACCENT, linewidth=2.5,
            label=f"forecast (+{forecast})")
    ax.axvline(y.index[-1], color=SWD_GRAY_LIGHT, linewidth=0.8, linestyle=":")
    ax.set_title(title or f"Forecast: next {forecast} periods of {value}",
                 loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(value)
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_holtwinters")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Holt-Winters exponential smoothing forecast.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--period", type=int, default=12,
                   help="Seasonal cycle length (default: 12)")
    p.add_argument("--forecast", type=int, default=12,
                   help="How many periods into the future to forecast")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_holt_winters(args.file, args.date, args.value, args.period,
                     args.forecast, args.sheet, args.title, args.save_to)
