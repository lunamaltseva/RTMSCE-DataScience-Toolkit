# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
BULLET CHART

Stephen Few's compact replacement for a speedometer. Per row:
  * gray bands         the "performance ranges" (poor / ok / good)
  * dark bar           the actual value
  * vertical tick      the target (optional)

Use to show 'actual vs target' across many categories on one screen.

USAGE:
    python charts/bullet_chart.py data.xlsx \\
        --category Region --actual Revenue --target Goal \\
        --bands 5000 8000 12000
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_LIGHT, SWD_GRAY_DARK, SWD_GRAY_PALE,
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_bullet(file, category, actual, target=None, bands=None, sheet=None,
                title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category, actual)
    if target:
        require_columns(df, target)
    data = df[[category, actual] + ([target] if target else [])].copy()
    data = data.groupby(category, sort=False).mean(numeric_only=True)
    if target:
        data = data.sort_values(actual, ascending=True)

    max_value = max(data[actual].max(),
                    data[target].max() if target else 0,
                    bands[-1] if bands else 0)

    banner(f"Bullet chart: {actual} vs target by {category}")
    if bands:
        print(f"Bands: {bands}")
    print(data.round(2).to_string())

    n = len(data)
    fig, ax = plt.subplots(figsize=(9, max(3.5, 0.5 * n + 1.5)))
    if bands:
        band_colors = [SWD_GRAY_PALE, SWD_GRAY_LIGHT, SWD_GRAY]
        prev = 0
        for b, c in zip(bands, band_colors):
            ax.barh(range(n), [b - prev] * n, left=prev, height=0.8,
                    color=c, edgecolor="white", linewidth=0.6, alpha=0.95)
            prev = b
    ax.barh(range(n), data[actual].values, height=0.35,
            color=SWD_ACCENT, edgecolor="white", linewidth=0.5)
    if target:
        for i, t in enumerate(data[target].values):
            ax.plot([t, t], [i - 0.35, i + 0.35], color=SWD_GRAY_DARK,
                    linewidth=2.5)

    for i, v in enumerate(data[actual].values):
        ax.text(v, i, f"  {v:,.0f}", va="center", fontsize=9,
                color=SWD_GRAY_DARK)

    ax.set_yticks(range(n))
    ax.set_yticklabels(data.index)
    ax.set_xlim(0, max_value * 1.1)
    ax.set_xlabel(actual)
    ax.set_title(title or f"{actual} vs target by {category}", loc="left")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_bullet")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bullet chart (actual vs target).")
    p.add_argument("file")
    p.add_argument("--category", required=True)
    p.add_argument("--actual", required=True, help="Numeric column with the actual value")
    p.add_argument("--target", default=None, help="Numeric column with the target")
    p.add_argument("--bands", nargs="+", type=float, default=None,
                   help="Up to 3 thresholds (e.g. poor/ok/good upper bounds)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_bullet(args.file, args.category, args.actual, args.target,
                args.bands, args.sheet, args.title, args.save_to)
