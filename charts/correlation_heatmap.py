# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CORRELATION HEATMAP

Color-coded grid showing how every numeric column relates to every other.
Values close to +1 (dark) move together; near -1 move opposite;
near 0 are unrelated.

USAGE:
    python charts/correlation_heatmap.py data/sample_students.xlsx
    python charts/correlation_heatmap.py data.xlsx --columns A B C D
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style,
    load_table, require_columns, numeric_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_correlation_heatmap(file, columns=None, sheet=None,
                             title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    if columns:
        require_columns(df, *columns)
        df = df[columns]
    df = df[numeric_columns(df)]
    if df.shape[1] < 2:
        sys.exit("ERROR: need at least 2 numeric columns to compute correlations.")

    corr = df.corr()
    banner("Correlation matrix")
    print(corr.round(2).to_string())

    # report the strongest pair
    pairs = []
    for i, a in enumerate(corr.columns):
        for b in corr.columns[i+1:]:
            pairs.append((a, b, corr.loc[a, b]))
    pairs.sort(key=lambda t: abs(t[2]), reverse=True)
    if pairs:
        a, b, r = pairs[0]
        print(f"\nStrongest relationship: {a} <-> {b}  (r = {r:+.2f})")

    fig, ax = plt.subplots(figsize=(max(6, 0.7 * len(corr.columns) + 3),
                                    max(5, 0.6 * len(corr.columns) + 2)))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                vmin=-1, vmax=1, linewidths=0.5, linecolor="white",
                square=True, ax=ax, cbar_kws={"shrink": 0.7})
    ax.set_title(title or "How numeric columns relate to each other", loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_corr_heatmap")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Correlation heatmap from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--columns", nargs="+", default=None,
                   help="Limit to these columns (default: all numeric columns)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_correlation_heatmap(args.file, args.columns, args.sheet,
                             args.title, args.save_to)
