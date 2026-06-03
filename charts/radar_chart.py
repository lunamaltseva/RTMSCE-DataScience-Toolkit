# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
RADAR CHART (a.k.a. spider chart)

One polygon per row, with one spoke per numeric column. Useful for comparing
profiles across several dimensions (e.g., player stats, product attributes).

Heads-up: radar charts make small differences look big. Don't use them when
exact comparison matters — use a bar chart instead.

USAGE:
    python charts/radar_chart.py data.xlsx --label Player \\
        --metrics Speed Power Accuracy Defense Stamina

If --metrics is omitted, every numeric column is used.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style,
    load_table, require_columns, numeric_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_radar(file, label, metrics=None, sheet=None, normalize=True,
               title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, label)
    if metrics:
        require_columns(df, *metrics)
    else:
        metrics = [c for c in numeric_columns(df) if c != label]
        if not metrics:
            sys.exit("ERROR: no numeric columns to plot.")

    data = df[[label] + metrics].dropna().set_index(label)
    if normalize:
        data = (data - data.min()) / (data.max() - data.min())
        data = data.fillna(0.0)

    banner(f"Radar: {', '.join(metrics)} by {label}")
    print(df[[label] + metrics].dropna().to_string(index=False))

    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    angles += angles[:1]   # close the polygon

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    colors = (SWD_MULTI * 3)[:len(data)]
    for (name, row), color in zip(data.iterrows(), colors):
        vals = row.tolist() + row.tolist()[:1]
        ax.plot(angles, vals, color=color, linewidth=2, label=str(name))
        ax.fill(angles, vals, color=color, alpha=0.18)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=10)
    ax.set_yticklabels([])
    ax.spines["polar"].set_color("#BFBFBF")
    ax.grid(color="#E5E5E5")
    ax.set_title(title or f"Profile comparison across {len(metrics)} metrics",
                 loc="left", pad=22)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), frameon=False)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_radar")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Radar chart from an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--label", required=True, help="Column that names each polygon")
    p.add_argument("--metrics", nargs="+", default=None,
                   help="Numeric columns to use as spokes (default: all numerics)")
    p.add_argument("--no-normalize", dest="normalize", action="store_false",
                   help="Don't rescale each metric to 0-1 (advanced)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_radar(args.file, args.label, args.metrics, args.sheet,
               args.normalize, args.title, args.save_to)
