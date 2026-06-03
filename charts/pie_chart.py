# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
PIE CHART

A pie chart shows how a whole is divided into parts.

  Pro tip: a bar chart almost always communicates the same information more
  clearly. Use a pie only when you have 3-5 categories AND the "parts of a
  whole" idea really is the point.

USAGE (command line):
    python charts/pie_chart.py data/sample_sales.xlsx --column Region
    python charts/pie_chart.py mydata.xlsx --column Department --values Headcount

USAGE (Python):
    from charts.pie_chart import make_pie_chart
    make_pie_chart("data/sample_sales.xlsx", category="Region")
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT,
    apply_swd_style, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_pie_chart(file, category, values=None, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category)

    if values is None:
        counts = df[category].value_counts()
    else:
        require_columns(df, values)
        counts = df.groupby(category)[values].sum().sort_values(ascending=False)

    counts = counts.sort_values(ascending=False)
    largest_idx = 0  # because we sorted descending

    banner(f"Pie chart of {category}")
    print(counts.to_string())
    print(f"\nLargest slice: {counts.index[0]}  ({counts.iloc[0]:.0f} = "
          f"{counts.iloc[0] / counts.sum():.0%} of total)")

    fig, ax = plt.subplots(figsize=(8, 7))
    colors = gray_with_one_highlight(len(counts), largest_idx,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    wedges, _texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.0f%%",
        startangle=90,
        counterclock=False,
        colors=colors,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        pctdistance=0.75,
        textprops={"color": "#3F3F3F"},
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontweight("bold")

    ax.set_title(title or f"{counts.index[0]} is the largest share of {category}",
                 loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_pie")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    p.add_argument("file", help="Path to .xlsx or .csv file")
    p.add_argument("--column", "--category", dest="category", required=True,
                   help="Column that names the categories (the slices)")
    p.add_argument("--values", default=None,
                   help="Optional numeric column to sum per category. "
                        "If omitted, counts rows in each category.")
    add_common_args(p)
    p.add_argument("--save", dest="save_to", default=None,
                   help="Path for the PNG output (default: alongside the data file)")
    args = p.parse_args()
    apply_common_args(args)
    make_pie_chart(args.file, args.category, args.values, args.sheet,
                   args.title, args.save_to)
