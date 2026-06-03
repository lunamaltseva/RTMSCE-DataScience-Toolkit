# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
WATERFALL CHART

Shows how a running total grows or shrinks step by step. Each bar is one
positive (gain) or negative (loss) contribution. The final bar is the total.

USAGE:
    python charts/waterfall_chart.py data.xlsx --category Step --value Amount
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_ACCENT_ALT, SWD_GRAY, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def make_waterfall(file, category, value, sheet=None, start=0,
                   title=None, save_to=None, show_ticks=True):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, category, value)
    df = df[[category, value]].dropna()

    labels = list(df[category].astype(str)) + ["Total"]
    contribs = list(df[value].astype(float))
    cum = np.cumsum([start] + contribs)
    total = cum[-1]

    banner(f"Waterfall: {value} by {category}")
    for label, c, t in zip(df[category], contribs, cum[1:]):
        sign = "+" if c >= 0 else ""
        print(f"  {label:<20}  {sign}{c:>10,.1f}    running total: {t:,.1f}")
    print(f"  {'Total':<20}  {' ':>11}    final total:   {total:,.1f}")

    fig, ax = plt.subplots(figsize=(max(9, 0.8 * len(labels) + 2), 5.5))
    x = np.arange(len(labels))
    for i, contrib in enumerate(contribs):
        bottom = cum[i]
        color = SWD_ACCENT if contrib >= 0 else SWD_ACCENT_ALT
        ax.bar(x[i], contrib, bottom=bottom, color=color,
               edgecolor="white", linewidth=0.5)
        ax.text(x[i], bottom + contrib + (0.02 * max(abs(cum.max()), abs(cum.min())) * (1 if contrib >= 0 else -1)),
                f"{contrib:+,.0f}", ha="center",
                va="bottom" if contrib >= 0 else "top",
                fontsize=9, color=SWD_GRAY_DARK)

    # final total bar
    ax.bar(x[-1], total - start, bottom=start, color=SWD_GRAY,
           edgecolor="white", linewidth=0.5)
    ax.text(x[-1], total, f"{total:,.0f}", ha="center", va="bottom",
            fontsize=10, fontweight="bold", color=SWD_GRAY_DARK)

    # connector lines
    for i in range(len(contribs)):
        ax.plot([x[i] + 0.4, x[i + 1] - 0.4], [cum[i + 1], cum[i + 1]],
                color=SWD_GRAY, linewidth=0.8, linestyle="--")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title(title or f"How we got from {start:,.0f} to {total:,.0f}", loc="left")
    ax.set_ylabel(value)
    ax.tick_params(axis="x", length=0)
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_waterfall")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Waterfall chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--category", required=True,
                   help="Column with the step labels (in order)")
    p.add_argument("--value", required=True,
                   help="Numeric column with the +/- contribution of each step")
    p.add_argument("--start", type=float, default=0,
                   help="Starting value before the first step (default: 0)")
    add_common_args(p)
    args = p.parse_args()
    make_waterfall(args.file, args.category, args.value, args.sheet,
                   args.start, args.title, args.save_to,
                   show_ticks=args.show_ticks)
