# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
BOX PLOT

Each box summarizes a distribution:
  * the box covers the middle 50% of values
  * the line inside the box is the median
  * the whiskers cover most other values
  * dots beyond the whiskers are outliers

USAGE:
    python charts/box_plot.py data/sample_students.xlsx --y FinalScore --group Passed
    python charts/box_plot.py data.xlsx --y Salary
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


def make_box_plot(file, y, group=None, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, y)
    if group:
        require_columns(df, group)
        df = df[[y, group]].dropna()
    else:
        df = df[[y]].dropna()

    banner(f"Box plot of {y}" + (f" by {group}" if group else ""))
    if group:
        print(df.groupby(group)[y].describe().round(2).to_string())
    else:
        print(df[y].describe().round(2).to_string())

    fig, ax = plt.subplots()
    if group:
        sns.boxplot(data=df, x=group, y=y, ax=ax,
                    color=SWD_GRAY_LIGHT, linecolor="#3F3F3F", linewidth=1.2)
    else:
        sns.boxplot(data=df, y=y, ax=ax,
                    color=SWD_ACCENT, linecolor="#3F3F3F", linewidth=1.2)
    ax.set_title(title or f"Spread of {y}" + (f" by {group}" if group else ""),
                 loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_box")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Box plot from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--y", required=True, help="Numeric column")
    p.add_argument("--group", default=None,
                   help="Optional categorical column for side-by-side boxes")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_box_plot(args.file, args.y, args.group, args.sheet,
                  args.title, args.save_to)
