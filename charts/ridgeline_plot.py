# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
RIDGELINE PLOT (a.k.a. joyplot)

Stacks one density curve per group, like a mountain range. Excellent for
comparing the shape and shift of many distributions at once.

USAGE:
    python charts/ridgeline_plot.py data.xlsx --column Score --group Department
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _kde(x, grid, bw=None):
    """Tiny gaussian KDE so we don't need scipy."""
    x = np.asarray(x, dtype=float)
    if bw is None:
        sd = np.std(x, ddof=1) if len(x) > 1 else 1.0
        bw = 1.06 * sd * len(x) ** (-1 / 5) if sd > 0 else 1.0
    diffs = (grid[:, None] - x[None, :]) / bw
    return np.exp(-0.5 * diffs ** 2).sum(axis=1) / (len(x) * bw * np.sqrt(2 * np.pi))


def make_ridgeline(file, column, group, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, column, group)
    df = df[[column, group]].dropna()

    banner(f"Ridgeline: {column} by {group}")
    print(df.groupby(group)[column].describe().round(2).to_string())

    groups = list(df.groupby(group)[column])
    groups.sort(key=lambda gx: gx[1].mean())  # bottom = smallest mean
    n = len(groups)
    lo, hi = df[column].min(), df[column].max()
    pad = (hi - lo) * 0.05
    grid = np.linspace(lo - pad, hi + pad, 300)

    fig, ax = plt.subplots(figsize=(9, max(4, 0.7 * n + 2)))
    max_density = 0.0
    curves = []
    for name, values in groups:
        d = _kde(values.values, grid)
        max_density = max(max_density, d.max())
        curves.append((name, d))

    step = 0.9  # overlap between rows
    for i, (name, d) in enumerate(curves):
        scaled = d / max_density
        baseline = i * step
        ax.fill_between(grid, baseline, baseline + scaled,
                        color=SWD_ACCENT, alpha=0.55, linewidth=0)
        ax.plot(grid, baseline + scaled, color=SWD_GRAY_DARK, linewidth=0.8)
        ax.text(grid[0], baseline + 0.2, str(name),
                ha="left", va="bottom", color=SWD_GRAY_DARK, fontsize=10)

    ax.set_yticks([])
    ax.set_xlabel(column)
    ax.set_title(title or f"Distribution of {column} by {group}", loc="left")
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ridgeline")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Ridgeline plot from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--group", required=True)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_ridgeline(args.file, args.column, args.group, args.sheet,
                   args.title, args.save_to)
