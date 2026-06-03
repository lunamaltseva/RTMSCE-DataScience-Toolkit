# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
VIOLIN PLOT

Like a box plot but shows the full shape of the distribution. Wider parts
mean more values in that range.

USAGE:
    python charts/violin_plot.py data/sample_students.xlsx --y FinalScore --group Passed
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_violin(file, y, group=None, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, y)
    if group:
        require_columns(df, group)
        df = df[[y, group]].dropna()
    else:
        df = df[[y]].dropna()

    banner(f"Distribution of {y}" + (f" by {group}" if group else ""))
    if group:
        print(df.groupby(group)[y].describe().round(2).to_string())
    else:
        print(df[y].describe().round(2).to_string())

    fig, ax = plt.subplots()
    if group:
        sns.violinplot(data=df, x=group, y=y, ax=ax,
                       color=SWD_GRAY_LIGHT, linewidth=1.0, inner="quartile")
    else:
        sns.violinplot(data=df, y=y, ax=ax,
                       color=SWD_ACCENT, linewidth=1.0, inner="quartile")
    ax.set_title(title or f"Shape of {y}" + (f" by {group}" if group else ""),
                 loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_violin")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Violin plot from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--y", required=True)
    p.add_argument("--group", default=None)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_violin(args.file, args.y, args.group, args.sheet,
                args.title, args.save_to)
