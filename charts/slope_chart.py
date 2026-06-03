# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SLOPE CHART

Connects two points in time per category with a straight line. Reading goes
from left to right: who went up, who went down, by how much. A favorite of
Storytelling-with-Data because it strips a comparison down to its essentials.

USAGE — two columns in the same row (one per time period):
    python charts/slope_chart.py data.xlsx --category Region \\
        --before 2024 --after 2025

USAGE — long form (one row per category/time pair):
    python charts/slope_chart.py data.xlsx --category Region \\
        --time Year --value Revenue --before 2024 --after 2025
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_LIGHT, SWD_GRAY_DARK, SWD_ACCENT_ALT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_slope_chart(file, category, before, after, time=None, value=None,
                     sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category)

    if time and value:
        require_columns(df, time, value)
        wide = df.pivot_table(index=category, columns=time, values=value, aggfunc="sum")
        if str(before) in wide.columns: b_col = str(before)
        elif before in wide.columns:    b_col = before
        else: sys.exit(f"ERROR: '{before}' not found in {time} column.")
        if str(after) in wide.columns:  a_col = str(after)
        elif after in wide.columns:     a_col = after
        else: sys.exit(f"ERROR: '{after}' not found in {time} column.")
        data = wide[[b_col, a_col]].dropna().copy()
        data.columns = [str(before), str(after)]
    else:
        require_columns(df, before, after)
        data = df[[category, before, after]].dropna().groupby(category).mean()

    banner(f"Slope: {data.columns[0]}  ->  {data.columns[1]}")
    print(data.round(2).to_string())
    deltas = data.iloc[:, 1] - data.iloc[:, 0]
    print(f"\nLargest increase: {deltas.idxmax()}  (+{deltas.max():.1f})")
    print(f"Largest decrease: {deltas.idxmin()}  ({deltas.min():+.1f})")

    fig, ax = plt.subplots(figsize=(7, max(4.5, 0.4 * len(data) + 2)))
    x_left, x_right = 0, 1
    for cat in data.index:
        y0, y1 = data.loc[cat, data.columns[0]], data.loc[cat, data.columns[1]]
        color = SWD_ACCENT if y1 > y0 else SWD_ACCENT_ALT
        ax.plot([x_left, x_right], [y0, y1], color=color, linewidth=2, alpha=0.85)
        ax.scatter([x_left, x_right], [y0, y1], color=color, s=45, zorder=5)
        ax.text(x_left - 0.02, y0, f"{cat}  {y0:,.0f}",
                ha="right", va="center", color=SWD_GRAY_DARK, fontsize=10)
        ax.text(x_right + 0.02, y1, f"{y1:,.0f}  {cat}",
                ha="left", va="center", color=SWD_GRAY_DARK, fontsize=10)

    ax.set_xlim(-0.5, 1.5)
    ax.set_xticks([0, 1])
    ax.set_xticklabels([str(data.columns[0]), str(data.columns[1])], fontweight="bold")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.grid(False)
    ax.set_title(title or f"Change from {data.columns[0]} to {data.columns[1]}",
                 loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_slope")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Slope chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--category", required=True, help="The thing being compared (e.g. Region)")
    p.add_argument("--before", required=True,
                   help="Either a column name (wide form) or a value of --time (long form)")
    p.add_argument("--after", required=True,
                   help="Either a column name (wide form) or a value of --time (long form)")
    p.add_argument("--time", default=None, help="Long-form: column that holds time periods")
    p.add_argument("--value", default=None, help="Long-form: numeric column to compare")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_slope_chart(args.file, args.category, args.before, args.after,
                     args.time, args.value, args.sheet, args.title, args.save_to)
