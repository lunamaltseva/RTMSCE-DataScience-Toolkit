# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ARIMA / SARIMA FORECASTING

A classic statistical forecaster.
  * ARIMA(p, d, q)             handles trend.
  * SARIMA(p, d, q)(P, D, Q, m) handles trend AND a seasonal cycle of length m.

Forecast comes with a 95% confidence band so you can see how uncertain it is.

USAGE:
    python time_series/arima_forecast.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --forecast 12

    python time_series/arima_forecast.py data.xlsx --date Date --value Sales \\
        --order 1 1 1 --seasonal-order 1 1 1 12 --forecast 12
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


def run_arima(file, date, value, order=(1, 1, 1), seasonal_order=None,
              forecast=12, sheet=None, title=None, save_to=None):
    apply_swd_style()
    try:
        from statsmodels.tsa.statespace.sarimax import SARIMAX
    except ImportError:
        sys.exit("ERROR: this script needs statsmodels.\n"
                 "       Run:  pip install statsmodels")

    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date).set_index(date)
    y = df[value].astype(float)

    sarimax_kwargs = dict(order=order)
    if seasonal_order:
        sarimax_kwargs["seasonal_order"] = seasonal_order
    model = SARIMAX(y, **sarimax_kwargs,
                    enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)

    fcast_res = model.get_forecast(steps=forecast)
    mean = fcast_res.predicted_mean
    conf = fcast_res.conf_int(alpha=0.05)

    banner(f"ARIMA forecast for {value}")
    print(f"Model:            ARIMA{order}"
          + (f" x SARIMA{seasonal_order}" if seasonal_order else ""))
    print(f"AIC (lower=better): {model.aic:.1f}")
    print(f"Last observed:    {y.index[-1].date()}   {y.iloc[-1]:.2f}")
    print(f"First forecast:   {mean.index[0].date()}   {mean.iloc[0]:.2f}")
    print(f"Last forecast:    {mean.index[-1].date()}   {mean.iloc[-1]:.2f}")

    fig, ax = plt.subplots()
    ax.plot(y.index, y.values, color=SWD_GRAY_LIGHT, linewidth=1.5,
            marker="o", markersize=3, label="actual")
    ax.plot(mean.index, mean.values, color=SWD_ACCENT, linewidth=2.5,
            label=f"forecast (+{forecast})")
    ax.fill_between(mean.index, conf.iloc[:, 0], conf.iloc[:, 1],
                    color=SWD_ACCENT, alpha=0.15, label="95% interval")
    ax.axvline(y.index[-1], color=SWD_GRAY_LIGHT, linewidth=0.8, linestyle=":")
    ax.set_title(title or f"ARIMA forecast: next {forecast} periods", loc="left")
    ax.set_xlabel("")
    ax.set_ylabel(value)
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_arima")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="ARIMA / SARIMA forecasting.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--order", nargs=3, type=int, default=[1, 1, 1],
                   metavar=("p", "d", "q"))
    p.add_argument("--seasonal-order", nargs=4, type=int, default=None,
                   metavar=("P", "D", "Q", "m"),
                   help="Seasonal terms, e.g. 1 1 1 12 for monthly+yearly seasonality")
    p.add_argument("--forecast", type=int, default=12)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_arima(args.file, args.date, args.value, tuple(args.order),
              tuple(args.seasonal_order) if args.seasonal_order else None,
              args.forecast, args.sheet, args.title, args.save_to)
