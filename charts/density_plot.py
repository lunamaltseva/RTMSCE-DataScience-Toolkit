# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DENSITY PLOT (KDE)

A smoothed version of a histogram — the curve estimates how often each value
occurs. Useful for comparing the shapes of several distributions on one chart.

USAGE:
    python charts/density_plot.py data/sample_students.xlsx --column FinalScore
    python charts/density_plot.py data.xlsx --column Score --group Department
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_density(file, column, group=None, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    if group:
        require_columns(df, group)
        df = df[[column, group]].dropna()
    else:
        df = df[[column]].dropna()

    banner(f"Density of {column}" + (f" by {group}" if group else ""))
    if group:
        print(df.groupby(group)[column].describe().round(2).to_string())
    else:
        print(df[column].describe().round(2).to_string())

    fig, ax = plt.subplots()
    if group:
        palette = SWD_MULTI[:df[group].nunique()]
        sns.kdeplot(data=df, x=column, hue=group, ax=ax, fill=True,
                    alpha=0.35, linewidth=2, palette=palette,
                    common_norm=False)
    else:
        sns.kdeplot(data=df, x=column, ax=ax, fill=True, alpha=0.4,
                    color=SWD_ACCENT, linewidth=2)
    ax.set_title(title or f"Density of {column}", loc="left")
    ax.set_ylabel("")
    ax.set_yticks([])
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_density")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Density (KDE) plot from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--group", default=None,
                   help="Optional categorical column to draw one curve per group")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_density(args.file, args.column, args.group, args.sheet,
                 args.title, args.save_to)
