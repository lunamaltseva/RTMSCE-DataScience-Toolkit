# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
TREEMAP

A grid of rectangles whose sizes are proportional to values. Good for
showing how a total breaks down across many categories on one screen.

NOTE: needs the 'squarify' library.  Install once:
    pip install squarify

USAGE:
    python charts/treemap.py data/sample_sales.xlsx --category Region --value Revenue
    python charts/treemap.py data.xlsx --category Product      (counts rows)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_MULTI,
    apply_swd_style, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_treemap(file, category, value=None, sheet=None, title=None,
                 save_to=None, single_color=False):
    apply_swd_style()
    try:
        import squarify
    except ImportError:
        sys.exit("ERROR: this script needs 'squarify'.\n"
                 "       Run:  pip install squarify")

    df = load_table(file, sheet=sheet)
    require_columns(df, category)
    if value is None:
        series = df[category].value_counts()
        label = "count"
    else:
        require_columns(df, value)
        series = df.groupby(category)[value].sum().sort_values(ascending=False)
        label = value
    series = series.sort_values(ascending=False)
    total = series.sum()

    banner(f"Treemap of {label} by {category}")
    print(series.to_string())
    print(f"\nLargest piece: {series.index[0]}  "
          f"({series.iloc[0] / total:.0%} of total)")

    if single_color:
        colors = gray_with_one_highlight(len(series), 0,
                                         accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    else:
        colors = (SWD_MULTI * 5)[:len(series)]

    labels = [f"{name}\n{v:,.0f}\n{v / total:.0%}"
              for name, v in series.items()]
    fig, ax = plt.subplots(figsize=(10, 6))
    squarify.plot(sizes=series.values, label=labels, color=colors,
                  alpha=0.9, ax=ax, edgecolor="white", linewidth=1,
                  text_kwargs={"color": "white", "fontsize": 10, "fontweight": "bold"})
    ax.axis("off")
    ax.set_title(title or f"{label} by {category}", loc="left", pad=12)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_treemap")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Treemap from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--category", required=True)
    p.add_argument("--value", default=None)
    p.add_argument("--single-color", action="store_true",
                   help="Highlight only the largest tile (gray everything else)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_treemap(args.file, args.category, args.value, args.sheet,
                 args.title, args.save_to, args.single_color)
