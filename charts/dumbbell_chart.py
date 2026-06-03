# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DUMBBELL CHART

Two dots per category joined by a thin line. Each dot is a value (before/after,
group A vs group B, target vs actual). The line's length IS the gap.

USAGE:
    python charts/dumbbell_chart.py data.xlsx --category Region \\
        --left Revenue2024 --right Revenue2025

(Both --left and --right must be column names in the file.)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_dumbbell(file, category, left, right, sheet=None,
                  sort_by_gap=True, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category, left, right)
    data = df[[category, left, right]].dropna().groupby(category).mean()
    data["_gap"] = data[right] - data[left]
    if sort_by_gap:
        data = data.sort_values("_gap", ascending=True)

    banner(f"Gap between '{left}' and '{right}' by {category}")
    print(data.round(2).to_string())

    fig, ax = plt.subplots(figsize=(9, max(4, 0.45 * len(data) + 2)))
    y = range(len(data))
    for yi, cat in zip(y, data.index):
        lv, rv = data.loc[cat, left], data.loc[cat, right]
        ax.plot([lv, rv], [yi, yi], color=SWD_GRAY_LIGHT, linewidth=3, zorder=2)
        ax.scatter([lv], [yi], color=SWD_GRAY, s=80, zorder=3, label=left if yi == 0 else "")
        ax.scatter([rv], [yi], color=SWD_ACCENT, s=80, zorder=3, label=right if yi == 0 else "")
        # Right-side numbers
        ax.text(max(lv, rv), yi, f"   {rv-lv:+.1f}", va="center",
                color=SWD_GRAY_DARK, fontsize=9)

    ax.set_yticks(list(y))
    ax.set_yticklabels(data.index)
    ax.set_xlabel("")
    ax.legend(loc="lower right", frameon=False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    strip_chart_junk(ax)
    ax.set_title(title or f"{right} vs {left} by {category}", loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_dumbbell")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Dumbbell chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--category", required=True)
    p.add_argument("--left", required=True, help="First numeric column")
    p.add_argument("--right", required=True, help="Second numeric column")
    p.add_argument("--no-sort", dest="sort_by_gap", action="store_false")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_dumbbell(args.file, args.category, args.left, args.right,
                  args.sheet, args.sort_by_gap, args.title, args.save_to)
