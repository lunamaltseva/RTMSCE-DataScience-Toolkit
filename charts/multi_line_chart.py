# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
MULTI-LINE CHART

Several lines on the same axes — for comparing trends.

Following Storytelling-with-Data conventions, this script labels each line
DIRECTLY at the right edge (no legend). When --highlight names a line, that
line is drawn in the accent color and every other line in gray, so the eye
goes where you want it to.

USAGE:
    python charts/multi_line_chart.py data/sample_timeseries.xlsx \\
        --x Date --y Sales Visitors

    python charts/multi_line_chart.py data.xlsx --x Year --y A B C --highlight B
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_LIGHT, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_multi_line_chart(file, x, ys, highlight=None, sheet=None,
                          title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, *ys)

    df = df[[x] + list(ys)].dropna().copy()
    try:
        df[x] = pd.to_datetime(df[x])
    except (ValueError, TypeError):
        pass
    df = df.sort_values(x)

    banner(f"Comparing {len(ys)} series over {x}")
    print(df[ys].describe().round(2).to_string())

    fig, ax = plt.subplots()

    if highlight and highlight in ys:
        for col in ys:
            color = SWD_ACCENT if col == highlight else SWD_GRAY_LIGHT
            lw = 2.8 if col == highlight else 1.5
            ax.plot(df[x], df[col], color=color, linewidth=lw)
            ax.annotate(col, xy=(df[x].iloc[-1], df[col].iloc[-1]),
                        xytext=(6, 0), textcoords="offset points",
                        color=color, fontweight=("bold" if col == highlight else "normal"),
                        va="center", fontsize=10)
        auto_title = f"{highlight} compared to the others"
    else:
        colors = (SWD_MULTI * 3)[:len(ys)]
        for col, color in zip(ys, colors):
            ax.plot(df[x], df[col], color=color, linewidth=2.2)
            ax.annotate(col, xy=(df[x].iloc[-1], df[col].iloc[-1]),
                        xytext=(6, 0), textcoords="offset points",
                        color=color, fontweight="bold", va="center", fontsize=10)
        auto_title = f"{', '.join(ys)} over {x}"

    ax.set_title(title or auto_title, loc="left")
    ax.set_xlabel("")
    ax.set_ylabel("")
    # Give the right edge some breathing room for the labels.
    x_min, x_max = ax.get_xlim()
    ax.set_xlim(x_min, x_max + (x_max - x_min) * 0.08)
    strip_chart_junk(ax)
    fig.autofmt_xdate()
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_multiline")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Multi-line chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", nargs="+", required=True, dest="ys",
                   help="Two or more numeric columns to plot")
    p.add_argument("--highlight", default=None,
                   help="Name of one line to emphasize (the rest go gray)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_multi_line_chart(args.file, args.x, args.ys, args.highlight,
                          args.sheet, args.title, args.save_to)
