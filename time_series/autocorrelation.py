# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
AUTOCORRELATION PLOT (ACF + PACF)

How much does today's value depend on yesterday's? Or last week's?
  * ACF  (autocorrelation):       overall similarity at each lag
  * PACF (partial autocorrelation): similarity at lag k after stripping out the
                                    effect of shorter lags

Spikes outside the blue band are statistically meaningful. Use these plots
to pick the (p, q) parameters of an ARIMA model.

USAGE:
    python time_series/autocorrelation.py data/sample_timeseries.xlsx \\
        --date Date --value Sales --lags 24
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


def run_acf_pacf(file, date, value, lags=24, sheet=None,
                 title=None, save_to=None):
    apply_swd_style()
    try:
        from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
    except ImportError:
        sys.exit("ERROR: this script needs statsmodels.\n"
                 "       Run:  pip install statsmodels")

    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date).set_index(date)
    y = df[value].astype(float)
    lags = min(lags, len(y) // 2 - 1)

    banner(f"Autocorrelation of {value}  (up to lag {lags})")
    print(f"Lag 1 correlation: {y.autocorr(1):+.3f}")
    if len(y) > 7:
        print(f"Lag 7 correlation: {y.autocorr(7):+.3f}")
    if len(y) > 12:
        print(f"Lag 12 correlation: {y.autocorr(12):+.3f}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    plot_acf(y, lags=lags, ax=axes[0], color=SWD_ACCENT, vlines_kwargs={"colors": SWD_ACCENT})
    axes[0].set_title("ACF -- overall correlation at each lag", loc="left")
    plot_pacf(y, lags=lags, ax=axes[1], method="ywm", color=SWD_ACCENT,
              vlines_kwargs={"colors": SWD_ACCENT})
    axes[1].set_title("PACF -- correlation after removing shorter-lag effects", loc="left")
    for ax in axes:
        strip_chart_junk(ax)

    fig.suptitle(title or f"Autocorrelation of {value}",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_acf")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="ACF / PACF autocorrelation plot.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--lags", type=int, default=24)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_acf_pacf(args.file, args.date, args.value, args.lags, args.sheet,
                 args.title, args.save_to)
