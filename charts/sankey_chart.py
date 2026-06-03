# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SANKEY CHART

Shows flow from one set of categories to another. Each ribbon's thickness is
the amount that moved from a source to a target.

Use for:
  * Where did our budget go? (source = department, target = expense type)
  * Where did our website visitors come from / go to?
  * Customer transitions between tiers.

USAGE:
    python charts/sankey_chart.py data.xlsx --source From --target To --value Amount
    python charts/sankey_chart.py data.xlsx --source From --target To
        (counts rows if --value is omitted)
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY_DARK, SWD_GRAY_LIGHT,
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _bezier_ribbon(x_left, x_right, y_left_top, y_left_bot, y_right_top, y_right_bot,
                   color, alpha):
    """Draw a smooth ribbon between two vertical segments."""
    n = 60
    t = np.linspace(0, 1, n)
    s = 3 * t**2 - 2 * t**3       # smooth-step

    x = x_left + (x_right - x_left) * t
    y_top = y_left_top + (y_right_top - y_left_top) * s
    y_bot = y_left_bot + (y_right_bot - y_left_bot) * s
    poly_x = np.concatenate([x, x[::-1]])
    poly_y = np.concatenate([y_top, y_bot[::-1]])
    return poly_x, poly_y


def make_sankey(file, source, target, value=None, sheet=None,
                title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, source, target)
    if value is None:
        flows = df.groupby([source, target]).size().reset_index(name="_value")
    else:
        require_columns(df, value)
        flows = df.groupby([source, target])[value].sum().reset_index().rename(
            columns={value: "_value"})

    flows = flows.sort_values("_value", ascending=False)
    sources = list(flows.groupby(source)["_value"].sum()
                   .sort_values(ascending=False).index)
    targets = list(flows.groupby(target)["_value"].sum()
                   .sort_values(ascending=False).index)

    banner(f"Sankey: {source}  ->  {target}")
    print(flows.to_string(index=False))

    total = flows["_value"].sum()
    pad = 0.02 * total

    # Layout source nodes on left
    left_x = 0.05
    bar_w = 0.04
    right_x = 0.91
    source_heights = flows.groupby(source)["_value"].sum().reindex(sources)
    target_heights = flows.groupby(target)["_value"].sum().reindex(targets)
    n_sources, n_targets = len(sources), len(targets)
    src_height_total = source_heights.sum() + pad * (n_sources - 1)
    tgt_height_total = target_heights.sum() + pad * (n_targets - 1)
    height = max(src_height_total, tgt_height_total)

    source_y = {}
    y_cursor = height
    for s in sources:
        h = source_heights[s]
        source_y[s] = (y_cursor - h, y_cursor)    # (bottom, top)
        y_cursor -= h + pad

    target_y = {}
    y_cursor = height
    for t in targets:
        h = target_heights[t]
        target_y[t] = (y_cursor - h, y_cursor)
        y_cursor -= h + pad

    src_used = {s: source_y[s][1] for s in sources}      # next-top
    tgt_used = {t: target_y[t][1] for t in targets}
    ribbon_colors = (SWD_MULTI * 10)[:len(sources)]
    src_color = dict(zip(sources, ribbon_colors))

    fig, ax = plt.subplots(figsize=(11, max(5, 0.5 * max(n_sources, n_targets) + 3)))

    # ribbons
    for _, row in flows.iterrows():
        s, t, v = row[source], row[target], row["_value"]
        y_left_top = src_used[s]
        y_left_bot = y_left_top - v
        y_right_top = tgt_used[t]
        y_right_bot = y_right_top - v
        px, py = _bezier_ribbon(left_x + bar_w, right_x,
                                y_left_top, y_left_bot,
                                y_right_top, y_right_bot,
                                None, None)
        ax.fill(px, py, color=src_color[s], alpha=0.35, edgecolor="none")
        src_used[s] -= v
        tgt_used[t] -= v

    # source bars
    for s in sources:
        bot, top = source_y[s]
        ax.add_patch(plt.Rectangle((left_x, bot), bar_w, top - bot,
                                   color=src_color[s], alpha=0.9))
        ax.text(left_x - 0.005, (bot + top) / 2, str(s),
                ha="right", va="center", fontsize=10, color=SWD_GRAY_DARK)

    # target bars
    for t in targets:
        bot, top = target_y[t]
        ax.add_patch(plt.Rectangle((right_x, bot), bar_w, top - bot,
                                   color=SWD_GRAY_LIGHT, alpha=0.95))
        ax.text(right_x + bar_w + 0.005, (bot + top) / 2,
                f"{t}  ({target_heights[t]:,.0f})",
                ha="left", va="center", fontsize=10, color=SWD_GRAY_DARK)

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.02 * height, height + 0.02 * height)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(False)
    ax.set_title(title or f"Flow from {source} to {target}", loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_sankey")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Sankey (flow) chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--source", required=True, help="Categorical 'from' column")
    p.add_argument("--target", required=True, help="Categorical 'to' column")
    p.add_argument("--value", default=None,
                   help="Numeric column to sum. Omit to count rows.")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_sankey(args.file, args.source, args.target, args.value,
                args.sheet, args.title, args.save_to)
