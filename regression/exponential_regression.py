# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
EXPONENTIAL REGRESSION  (one input -> one number, growth/decay curve)

Fits a curve of the shape  y = a * exp(b * x).
  * b > 0  means y grows faster as x grows.
  * b < 0  means y shrinks as x grows.

Common uses: population growth, viral counts, radioactive decay, learning curves.

USAGE:
    python regression/exponential_regression.py data.xlsx --x Day --y Cases --predict 30
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_exponential_regression(file, x, y, sheet=None, predict=None,
                               title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)
    data = df[[x, y]].dropna()
    if (data[y] <= 0).any():
        sys.exit("ERROR: exponential regression needs all y values > 0.")

    xv = data[x].astype(float).values
    yv = data[y].astype(float).values
    ln_y = np.log(yv)
    # log-linear fit
    b, ln_a = np.polyfit(xv, ln_y, 1)
    a = float(np.exp(ln_a))

    pred = a * np.exp(b * xv)
    ss_res = np.sum((yv - pred) ** 2)
    ss_tot = np.sum((yv - yv.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0

    doubling = (np.log(2) / b) if b > 0 else None
    halving = (np.log(2) / -b) if b < 0 else None

    banner(f"Exponential fit: {y} = {a:.4f} * exp({b:+.4f} * {x})")
    print(f"R-squared (vs the curve): {r2:.3f}")
    if doubling is not None:
        print(f"Doubling time: every {doubling:.2f} units of {x}")
    if halving is not None:
        print(f"Half-life: every {halving:.2f} units of {x}")

    if predict is not None:
        yhat = a * np.exp(b * predict)
        print(f"\nPrediction: at {x} = {predict}, {y} ~= {yhat:.2f}")

    fig, ax = plt.subplots()
    ax.scatter(xv, yv, color=SWD_ACCENT, alpha=0.7, s=40,
               edgecolor="white", linewidth=0.5)
    xs = np.linspace(xv.min(), xv.max(), 200)
    ax.plot(xs, a * np.exp(b * xs), color=SWD_GRAY_DARK, linewidth=2)
    if predict is not None:
        ax.scatter([predict], [a * np.exp(b * predict)],
                   color="#D1495B", s=80, zorder=5)
    ax.set_title(title or f"Exponential fit  (R^2 = {r2:.2f})", loc="left")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_expreg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Exponential regression.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True, help="Must be strictly positive")
    p.add_argument("--predict", type=float, default=None)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_exponential_regression(args.file, args.x, args.y, args.sheet,
                               args.predict, args.title, args.save_to)
