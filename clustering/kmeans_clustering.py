# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
K-MEANS CLUSTERING

Finds k natural groups in your data without being told what to look for.
You must choose k. Use the elbow plot output to help pick it.

USAGE:
    python clustering/kmeans_clustering.py data/sample_customers.xlsx \\
        --features AnnualSpend VisitsPerMonth --k 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_kmeans(file, features, k=3, sheet=None, save_labeled=False,
               title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, *features)
    data = df[list(features)].dropna()
    scaler = StandardScaler().fit(data.values)
    Xs = scaler.transform(data.values)

    model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(Xs)
    labels = model.labels_

    banner(f"K-Means: {k} clusters from {len(features)} features")
    counts = pd.Series(labels).value_counts().sort_index()
    for cluster_id, n in counts.items():
        print(f"  Cluster {cluster_id}:  {n} rows  ({n / len(labels):.0%})")

    print("\nCluster centers (in your data's units):")
    centers = scaler.inverse_transform(model.cluster_centers_)
    print(pd.DataFrame(centers, columns=features).round(2).to_string())

    # Optional: save a copy of the file with a 'Cluster' column
    if save_labeled:
        labeled = df.loc[data.index].copy()
        labeled["Cluster"] = labels
        out_path = Path(file).with_name(Path(file).stem + "_clustered.xlsx")
        labeled.to_excel(out_path, index=False)
        print(f"\nWrote labeled data to: {out_path}")

    # Elbow plot to help choose k
    k_range = range(1, min(11, len(data)))
    inertias = []
    for kk in k_range:
        m = KMeans(n_clusters=kk, n_init=10, random_state=42).fit(Xs)
        inertias.append(m.inertia_)

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    ax.plot(list(k_range), inertias, "-o", color=SWD_GRAY_DARK)
    ax.scatter([k], [inertias[k - 1]] if k - 1 < len(inertias) else [], color="#D1495B",
               s=80, zorder=5)
    ax.set_xlabel("k (number of clusters)")
    ax.set_ylabel("total within-cluster variance")
    ax.set_title("Elbow plot: look for the 'bend'", loc="left")
    strip_chart_junk(ax)

    ax = axes[1]
    if len(features) >= 2:
        f0, f1 = features[0], features[1]
        for cluster_id in sorted(set(labels)):
            mask = labels == cluster_id
            ax.scatter(data[f0].values[mask], data[f1].values[mask],
                       color=SWD_MULTI[cluster_id % len(SWD_MULTI)],
                       alpha=0.7, s=40, edgecolor="white", linewidth=0.5,
                       label=f"Cluster {cluster_id}")
        ax.scatter(centers[:, 0], centers[:, 1], marker="X", s=160,
                   color="black", zorder=5, label="centers")
        ax.set_xlabel(f0)
        ax.set_ylabel(f1)
        ax.set_title(f"Clusters (first two features)", loc="left")
        ax.legend(loc="best")
    strip_chart_junk(ax)

    fig.suptitle(title or f"K-Means clustering (k = {k})",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_kmeans{k}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="K-Means clustering.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True,
                   help="Numeric columns to cluster on (2+ recommended)")
    p.add_argument("--k", type=int, default=3, help="Number of clusters (default: 3)")
    p.add_argument("--save-labeled", action="store_true",
                   help="Write an .xlsx copy with a Cluster column added")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_kmeans(args.file, args.features, args.k, args.sheet,
               args.save_labeled, args.title, args.save_to)
