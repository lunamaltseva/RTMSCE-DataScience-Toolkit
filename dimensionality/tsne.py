# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
t-SNE  (a non-linear way to put high-dimensional data in 2D)

Squeezes many numeric columns into a 2D map where points that are similar
in the original space end up close together on the map.

  Use t-SNE for *exploring* and *visualizing* groups. Do NOT use the
  resulting coordinates as inputs to another model -- they're not stable.

USAGE:
    python dimensionality/tsne.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --color Species
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, numeric_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_tsne(file, features=None, color=None, perplexity=30, sheet=None,
             title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    if features is None:
        features = numeric_columns(df)
    else:
        require_columns(df, *features)
    if color:
        require_columns(df, color)
    data = df[features + ([color] if color else [])].dropna()
    X = data[features].values
    Xs = StandardScaler().fit_transform(X)

    perp = min(perplexity, max(5, (len(data) - 1) // 3))
    model = TSNE(n_components=2, perplexity=perp, random_state=42,
                 init="pca", learning_rate="auto")
    proj = model.fit_transform(Xs)

    banner(f"t-SNE on {len(features)} features  (perplexity = {perp})")
    print(f"Output shape:  {proj.shape}")
    print("(Coordinates are for plotting only -- they have no intrinsic meaning.)")

    fig, ax = plt.subplots()
    if color:
        cats = data[color].unique()
        colors = (SWD_MULTI * 3)[:len(cats)]
        for cat, c in zip(cats, colors):
            mask = data[color].values == cat
            ax.scatter(proj[mask, 0], proj[mask, 1], color=c, alpha=0.75,
                       s=40, edgecolor="white", linewidth=0.5, label=str(cat))
        ax.legend(title=color, loc="best", frameon=False)
    else:
        ax.scatter(proj[:, 0], proj[:, 1], color=SWD_ACCENT, alpha=0.65,
                   s=40, edgecolor="white", linewidth=0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("t-SNE 1")
    ax.set_ylabel("t-SNE 2")
    ax.set_title(title or f"t-SNE map (perplexity = {perp})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_tsne")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="t-SNE 2D embedding for visualization.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", default=None)
    p.add_argument("--color", default=None)
    p.add_argument("--perplexity", type=int, default=30,
                   help="Balance between local and global structure (default: 30)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_tsne(args.file, args.features, args.color, args.perplexity,
             args.sheet, args.title, args.save_to)
