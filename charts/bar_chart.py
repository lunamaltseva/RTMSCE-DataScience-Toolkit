# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
BAR CHART

The most reliable chart for comparing categories.

  By default this script sorts bars from largest to smallest and colors the
  biggest one blue. That single splash of color does the same job a paragraph
  of explanation would.

  If your category labels are long or numerous, the chart automatically
  switches to a horizontal layout so labels stay readable.

USAGE:
    python charts/bar_chart.py data/sample_sales.xlsx --x Region --y Revenue
    python charts/bar_chart.py mydata.xlsx --x Department         (counts rows)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, long_labels,
)


def make_bar_chart(file, x, y=None, agg="sum", sort=True, sheet=None,
                   title=None, highlight=None, save_to=None,
                   show_ticks=True, orientation="auto"):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x)

    if y is None:
        series = df[x].value_counts()
        y_label = "Count"
    else:
        require_columns(df, y)
        series = df.groupby(x)[y].agg(agg)
        y_label = f"{agg.title()} of {y}"

    if sort:
        series = series.sort_values(ascending=False)

    if highlight is not None and highlight in series.index:
        h_idx = list(series.index).index(highlight)
    else:
        h_idx = 0

    banner(f"{y_label} by {x}")
    print(series.to_string())

    labels = [str(s) for s in series.index]
    if orientation == "auto":
        horizontal = long_labels(labels, threshold=10) or len(labels) > 8
    else:
        horizontal = (orientation == "horizontal")

    colors = gray_with_one_highlight(len(series), h_idx,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    leader = series.index[h_idx]

    if horizontal:
        fig, ax = plt.subplots(figsize=(9, max(4, 0.4 * len(series) + 1)))
        bars = ax.barh(labels, series.values, color=colors,
                       edgecolor="white", linewidth=0.5)
        ax.invert_yaxis()
        for bar, v in zip(bars, series.values):
            ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2,
                    f"  {v:,.0f}", ha="left", va="center",
                    fontsize=9, color=SWD_GRAY_DARK)
        ax.set_xlabel(y_label)
        ax.set_ylabel("")
        ax.tick_params(axis="y", length=0)
    else:
        fig, ax = plt.subplots()
        bars = ax.bar(labels, series.values, color=colors,
                      edgecolor="white", linewidth=0.5)
        for bar, v in zip(bars, series.values):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    f"{v:,.0f}",
                    ha="center", va="bottom", fontsize=9, color=SWD_GRAY_DARK)
        ax.set_xlabel("")
        ax.set_ylabel(y_label)
        ax.tick_params(axis="x", length=0)

    ax.set_title(title or f"{leader} leads in {y_label.lower()}", loc="left")
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_bar")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bar chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True, help="Categorical column (the bars)")
    p.add_argument("--y", default=None,
                   help="Numeric column to aggregate. Omit to count rows.")
    p.add_argument("--agg", default="sum",
                   choices=["sum", "mean", "median", "min", "max", "count"],
                   help="How to combine multiple rows per category (default: sum)")
    p.add_argument("--no-sort", dest="sort", action="store_false",
                   help="Keep the natural order of categories instead of sorting")
    p.add_argument("--highlight", default=None,
                   help="Highlight a specific category instead of the largest")
    p.add_argument("--orientation", default="auto",
                   choices=["auto", "vertical", "horizontal"],
                   help="Force a layout (default: auto switches to horizontal for long labels)")
    add_common_args(p)
    args = p.parse_args()
    make_bar_chart(args.file, args.x, args.y, args.agg, args.sort, args.sheet,
                   args.title, args.highlight, args.save_to,
                   show_ticks=args.show_ticks, orientation=args.orientation)
