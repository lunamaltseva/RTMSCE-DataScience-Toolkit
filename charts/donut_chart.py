# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DONUT CHART

A pie chart with a hole in the middle. The hole lets you put the total (or
another headline number) right in the center, which can make donuts more
useful than pies for "X out of Y" stories.

USAGE:
    python charts/donut_chart.py data/sample_sales.xlsx --column Region
    python charts/donut_chart.py data.xlsx --column Status --values Amount \\
        --center "Total: $42,000"
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_donut_chart(file, category, values=None, sheet=None,
                     title=None, center=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category)

    if values is None:
        counts = df[category].value_counts()
    else:
        require_columns(df, values)
        counts = df.groupby(category)[values].sum()
    counts = counts.sort_values(ascending=False)

    total = counts.sum()
    banner(f"Donut chart of {category}")
    print(counts.to_string())
    print(f"\nTotal: {total:,.0f}")

    fig, ax = plt.subplots(figsize=(8, 7))
    colors = gray_with_one_highlight(len(counts), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.pie(
        counts.values,
        labels=counts.index,
        startangle=90, counterclock=False,
        colors=colors,
        wedgeprops={"width": 0.38, "edgecolor": "white", "linewidth": 2},
        textprops={"color": SWD_GRAY_DARK},
    )
    center_text = center if center else f"{total:,.0f}\n{category} total"
    ax.text(0, 0, center_text, ha="center", va="center",
            fontsize=16, fontweight="bold", color=SWD_GRAY_DARK)

    ax.set_title(title or f"{counts.index[0]} leads with "
                          f"{counts.iloc[0] / total:.0%} of the total",
                 loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_donut")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Donut chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--column", "--category", dest="category", required=True)
    p.add_argument("--values", default=None)
    add_common_args(p)
    p.add_argument("--center", default=None,
                   help="Text to show in the donut hole (default: the total)")
    args = p.parse_args()
    apply_common_args(args)
    make_donut_chart(args.file, args.category, args.values, args.sheet,
                     args.title, args.center, args.save_to)
