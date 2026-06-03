# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
HIERARCHICAL (AGGLOMERATIVE) CLUSTERING

Builds clusters by repeatedly merging the two closest points or groups.
The tree of merges (a 'dendrogram') tells you how clusters relate.

USAGE:
    python clustering/hierarchical_clustering.py data/sample_customers.xlsx \\
        --features AnnualSpend VisitsPerMonth --k 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _linkage_matrix(model):
    """Build a scipy-style linkage matrix from a fitted AgglomerativeClustering."""
    counts = np.zeros(model.children_.shape[0])
    n_samples = len(model.labels_)
    for i, merge in enumerate(model.children_):
        current_count = 0
        for child_idx in merge:
            current_count += 1 if child_idx < n_samples else counts[child_idx - n_samples]
        counts[i] = current_count
    return np.column_stack([model.children_, model.distances_, counts]).astype(float)


def _draw_dendrogram(ax, linkage, max_show=30):
    """Tiny dendrogram drawer (so we don't need scipy)."""
    n = linkage.shape[0] + 1
    coords = {i: (float(i), 0.0) for i in range(n)}
    # Sort merges (already in order) and lay out
    # Use children order to keep leaves close enough
    leaf_order = []
    def _gather(node):
        if node < n:
            leaf_order.append(node)
        else:
            a, b = linkage[int(node) - n, 0], linkage[int(node) - n, 1]
            _gather(int(a)); _gather(int(b))
    _gather(2 * n - 2)
    pos = {leaf: (idx, 0.0) for idx, leaf in enumerate(leaf_order)}

    for i in range(linkage.shape[0]):
        a, b, h, _ = linkage[i]
        a, b = int(a), int(b)
        xa, ya = pos[a]
        xb, yb = pos[b]
        x_mid = (xa + xb) / 2
        ax.plot([xa, xa, xb, xb], [ya, h, h, yb], color=SWD_GRAY_DARK, linewidth=0.8)
        pos[n + i] = (x_mid, h)
    ax.set_xticks([])
    ax.set_xlabel("rows (in merge order)")
    ax.set_ylabel("distance between merged clusters")


def run_hierarchical(file, features, k=3, linkage="ward", sheet=None,
                     save_labeled=False, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, *features)
    data = df[list(features)].dropna()
    scaler = StandardScaler().fit(data.values)
    Xs = scaler.transform(data.values)

    model = AgglomerativeClustering(n_clusters=k, linkage=linkage,
                                    compute_distances=True).fit(Xs)
    labels = model.labels_

    banner(f"Hierarchical clustering: {k} clusters (linkage = {linkage})")
    counts = pd.Series(labels).value_counts().sort_index()
    for cluster_id, n in counts.items():
        print(f"  Cluster {cluster_id}:  {n} rows  ({n / len(labels):.0%})")

    if save_labeled:
        labeled = df.loc[data.index].copy()
        labeled["Cluster"] = labels
        out_path = Path(file).with_name(Path(file).stem + "_clustered.xlsx")
        labeled.to_excel(out_path, index=False)
        print(f"\nWrote labeled data to: {out_path}")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    Z = _linkage_matrix(model)
    _draw_dendrogram(axes[0], Z)
    axes[0].set_title("Dendrogram (how rows merge into clusters)", loc="left")

    if len(features) >= 2:
        f0, f1 = features[0], features[1]
        for cid in sorted(set(labels)):
            mask = labels == cid
            axes[1].scatter(data[f0].values[mask], data[f1].values[mask],
                            color=SWD_MULTI[cid % len(SWD_MULTI)], alpha=0.7,
                            s=40, edgecolor="white", linewidth=0.5,
                            label=f"Cluster {cid}")
        axes[1].set_xlabel(f0)
        axes[1].set_ylabel(f1)
        axes[1].set_title("Clusters (first two features)", loc="left")
        axes[1].legend(loc="best")
    strip_chart_junk(axes[1])

    fig.suptitle(title or f"Hierarchical clustering (k = {k})",
                 x=0.05, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_hier{k}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Hierarchical (agglomerative) clustering.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--linkage", default="ward",
                   choices=["ward", "complete", "average", "single"],
                   help="Strategy for merging clusters (default: ward)")
    p.add_argument("--save-labeled", action="store_true")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_hierarchical(args.file, args.features, args.k, args.linkage,
                     args.sheet, args.save_labeled, args.title, args.save_to)
