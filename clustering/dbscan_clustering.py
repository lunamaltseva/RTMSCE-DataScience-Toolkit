# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DBSCAN CLUSTERING  (density-based)

Finds clusters of any shape AND flags outliers as 'noise' (label = -1).
You don't tell it how many clusters to find; you tell it:
  * --eps    how close points must be to count as 'neighbors'
  * --min-samples  how many neighbors are needed to start a cluster (default 5)

If everything ends up labeled as noise, raise --eps; if everything is in
one cluster, lower --eps.

USAGE:
    python clustering/dbscan_clustering.py data/sample_customers.xlsx \\
        --features AnnualSpend VisitsPerMonth --eps 0.5 --min-samples 5
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI, SWD_GRAY,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_dbscan(file, features, eps=0.5, min_samples=5, sheet=None,
               save_labeled=False, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, *features)
    data = df[list(features)].dropna()
    scaler = StandardScaler().fit(data.values)
    Xs = scaler.transform(data.values)

    model = DBSCAN(eps=eps, min_samples=min_samples).fit(Xs)
    labels = model.labels_
    n_clusters = len(set(labels) - {-1})
    n_noise = (labels == -1).sum()

    banner(f"DBSCAN: {n_clusters} clusters + {n_noise} outliers")
    print(f"  eps = {eps}, min_samples = {min_samples}")
    counts = pd.Series(labels).value_counts().sort_index()
    for cluster_id, n in counts.items():
        tag = "noise (outliers)" if cluster_id == -1 else f"Cluster {cluster_id}"
        print(f"  {tag:<24}  {n} rows  ({n / len(labels):.0%})")

    if save_labeled:
        labeled = df.loc[data.index].copy()
        labeled["Cluster"] = labels
        out_path = Path(file).with_name(Path(file).stem + "_clustered.xlsx")
        labeled.to_excel(out_path, index=False)
        print(f"\nWrote labeled data to: {out_path}")

    if len(features) >= 2:
        fig, ax = plt.subplots()
        f0, f1 = features[0], features[1]
        # noise first so clusters draw on top
        for cid in sorted(set(labels)):
            mask = labels == cid
            if cid == -1:
                ax.scatter(data[f0].values[mask], data[f1].values[mask],
                           color=SWD_GRAY, alpha=0.4, s=25, marker="x",
                           label="noise")
            else:
                ax.scatter(data[f0].values[mask], data[f1].values[mask],
                           color=SWD_MULTI[cid % len(SWD_MULTI)], alpha=0.75,
                           s=40, edgecolor="white", linewidth=0.5,
                           label=f"Cluster {cid}")
        ax.set_xlabel(f0)
        ax.set_ylabel(f1)
        ax.legend(loc="best")
        ax.set_title(title or f"DBSCAN (eps={eps}, min_samples={min_samples}):"
                              f" {n_clusters} clusters + {n_noise} outliers",
                     loc="left")
        strip_chart_junk(ax)
        plt.tight_layout()
        show_or_save(fig, file, save_to=save_to, suffix="_dbscan")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="DBSCAN density-based clustering.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--eps", type=float, default=0.5,
                   help="Neighborhood radius (in standardized units)")
    p.add_argument("--min-samples", type=int, default=5)
    p.add_argument("--save-labeled", action="store_true")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_dbscan(args.file, args.features, args.eps, args.min_samples,
               args.sheet, args.save_labeled, args.title, args.save_to)
