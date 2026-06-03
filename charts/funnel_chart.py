# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
FUNNEL CHART

Stages from largest to smallest -- the classic shape of a sales or signup
funnel. Each stage shows its absolute count and the % retained from the
previous step.

USAGE  (one numeric column per stage):
    python charts/funnel_chart.py data.xlsx --stages Visited Signed_Up Purchased Repeated

USAGE  (long form):
    python charts/funnel_chart.py data.xlsx --stage Stage --value Count
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_funnel(file, stages=None, stage_col=None, value_col=None,
                sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)

    if stages:
        require_columns(df, *stages)
        values = df[list(stages)].sum().values.astype(float)
        labels = list(stages)
    else:
        if not (stage_col and value_col):
            sys.exit("ERROR: provide --stages OR (--stage and --value)")
        require_columns(df, stage_col, value_col)
        agg = df.groupby(stage_col, sort=False)[value_col].sum()
        labels = list(agg.index)
        values = agg.values.astype(float)

    banner(f"Funnel ({len(labels)} stages)")
    top = values[0]
    prev = top
    for i, (l, v) in enumerate(zip(labels, values)):
        pct_of_top = v / top if top else 0
        pct_of_prev = v / prev if prev else 0
        print(f"  {l:<25}  {v:>10,.0f}   "
              f"{pct_of_top:>6.1%} of top   "
              f"{pct_of_prev:>6.1%} of previous")
        prev = v

    n = len(labels)
    max_v = values.max()
    fig, ax = plt.subplots(figsize=(9, max(5, 0.7 * n + 1.5)))
    for i, (label, v) in enumerate(zip(labels, values)):
        width = v / max_v
        ax.barh(n - i - 1, width, height=0.7, color=SWD_ACCENT, alpha=0.85,
                edgecolor="white", linewidth=2)
        ax.text(0, n - i - 1, f"  {label}", va="center", ha="left",
                color="white", fontsize=11, fontweight="bold")
        ax.text(width, n - i - 1, f"  {int(v):,}  ({v/max_v:.0%})",
                va="center", ha="left", fontsize=10, color=SWD_GRAY_DARK)
    ax.set_xlim(0, 1.4)
    ax.set_yticks([])
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(False)
    ax.set_title(title or "Conversion funnel", loc="left", pad=10)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_funnel")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Funnel chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--stages", nargs="+", default=None,
                   help="Numeric columns, one per stage (wide form)")
    p.add_argument("--stage", dest="stage_col", default=None,
                   help="Categorical column of stage names (long form)")
    p.add_argument("--value", dest="value_col", default=None,
                   help="Numeric column of stage counts (long form)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_funnel(args.file, args.stages, args.stage_col, args.value_col,
                args.sheet, args.title, args.save_to)
