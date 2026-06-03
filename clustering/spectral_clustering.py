# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SPECTRAL CLUSTERING

Finds clusters using a graph of how similar rows are to each other. Excels
at non-round / oddly-shaped clusters (e.g., concentric rings) that K-Means
gets wrong.

USAGE:
    python clustering/spectral_clustering.py data/sample_customers.xlsx \\
        --features AnnualSpend VisitsPerMonth --k 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import SpectralClustering
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_spectral(file, features, k=3, affinity="nearest_neighbors",
                 sheet=None, save_labeled=False, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, *features)
    data = df[list(features)].dropna()
    scaler = StandardScaler().fit(data.values)
    Xs = scaler.transform(data.values)

    model = SpectralClustering(n_clusters=k, affinity=affinity,
                               assign_labels="kmeans", random_state=42,
                               n_jobs=-1).fit(Xs)
    labels = model.labels_

    banner(f"Spectral clustering: {k} clusters (affinity = {affinity})")
    counts = pd.Series(labels).value_counts().sort_index()
    for cluster_id, n in counts.items():
        print(f"  Cluster {cluster_id}:  {n} rows  ({n / len(labels):.0%})")

    if save_labeled:
        labeled = df.loc[data.index].copy()
        labeled["Cluster"] = labels
        out_path = Path(file).with_name(Path(file).stem + "_clustered.xlsx")
        labeled.to_excel(out_path, index=False)
        print(f"\nWrote labeled data to: {out_path}")

    if len(features) >= 2:
        fig, ax = plt.subplots()
        f0, f1 = features[0], features[1]
        for cid in sorted(set(labels)):
            mask = labels == cid
            ax.scatter(data[f0].values[mask], data[f1].values[mask],
                       color=SWD_MULTI[cid % len(SWD_MULTI)],
                       alpha=0.75, s=40, edgecolor="white", linewidth=0.5,
                       label=f"Cluster {cid}")
        ax.set_xlabel(f0)
        ax.set_ylabel(f1)
        ax.legend(loc="best")
        ax.set_title(title or f"Spectral clustering (k = {k})", loc="left")
        strip_chart_junk(ax)
        plt.tight_layout()
        show_or_save(fig, file, save_to=save_to, suffix=f"_spectral{k}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Spectral clustering.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--affinity", default="nearest_neighbors",
                   choices=["nearest_neighbors", "rbf"])
    p.add_argument("--save-labeled", action="store_true")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_spectral(args.file, args.features, args.k, args.affinity,
                 args.sheet, args.save_labeled, args.title, args.save_to)
