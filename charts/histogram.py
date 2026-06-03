# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
HISTOGRAM

Shows the distribution of a single numeric column: how often values fall in
each range. Use to spot skew, peaks, gaps, or outliers.

USAGE:
    python charts/histogram.py data/sample_students.xlsx --column FinalScore
    python charts/histogram.py data.xlsx --column Age --bins 20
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


def make_histogram(file, column, bins=20, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    values = df[column].dropna().astype(float)

    mean = values.mean()
    median = values.median()
    banner(f"Distribution of {column}")
    print(values.describe().round(2).to_string())

    fig, ax = plt.subplots()
    ax.hist(values, bins=bins, color=SWD_ACCENT, edgecolor="white", linewidth=0.6)
    ax.axvline(mean, color=SWD_GRAY_DARK, linestyle="--", linewidth=1.2)
    ax.annotate(f"mean = {mean:.1f}",
                xy=(mean, ax.get_ylim()[1] * 0.95),
                xytext=(6, -2), textcoords="offset points",
                color=SWD_GRAY_DARK, fontsize=9)
    ax.set_title(title or f"How {column} is distributed", loc="left")
    ax.set_xlabel(column)
    ax.set_ylabel("Count")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_hist")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Histogram from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--column", required=True, help="Numeric column to bin")
    p.add_argument("--bins", type=int, default=20)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_histogram(args.file, args.column, args.bins, args.sheet,
                   args.title, args.save_to)
