# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GAUSSIAN MIXTURE MODEL (GMM) CLUSTERING

Like K-Means, but clusters can be elliptical and rows have a *probability*
of belonging to each cluster (rather than a hard assignment).

USAGE:
    python clustering/gaussian_mixture.py data/sample_customers.xlsx \\
        --features AnnualSpend VisitsPerMonth --k 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_gmm(file, features, k=3, sheet=None, save_labeled=False,
            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, *features)
    data = df[list(features)].dropna()
    scaler = StandardScaler().fit(data.values)
    Xs = scaler.transform(data.values)

    model = GaussianMixture(n_components=k, random_state=42).fit(Xs)
    labels = model.predict(Xs)
    probs = model.predict_proba(Xs)

    banner(f"Gaussian Mixture: {k} components")
    counts = pd.Series(labels).value_counts().sort_index()
    for cluster_id, n in counts.items():
        print(f"  Component {cluster_id}:  {n} rows  ({n / len(labels):.0%})")
    print(f"\nLog-likelihood: {model.score(Xs) * len(Xs):.1f}")
    print(f"BIC (lower = better):  {model.bic(Xs):.1f}")
    print(f"AIC (lower = better):  {model.aic(Xs):.1f}")

    if save_labeled:
        labeled = df.loc[data.index].copy()
        labeled["Cluster"] = labels
        for i in range(k):
            labeled[f"P(cluster_{i})"] = probs[:, i].round(3)
        out_path = Path(file).with_name(Path(file).stem + "_clustered.xlsx")
        labeled.to_excel(out_path, index=False)
        print(f"\nWrote labeled data (with probabilities) to: {out_path}")

    if len(features) >= 2:
        fig, ax = plt.subplots()
        f0, f1 = features[0], features[1]
        for cid in sorted(set(labels)):
            mask = labels == cid
            ax.scatter(data[f0].values[mask], data[f1].values[mask],
                       color=SWD_MULTI[cid % len(SWD_MULTI)],
                       alpha=0.75, s=40, edgecolor="white", linewidth=0.5,
                       label=f"Component {cid}")
        ax.set_xlabel(f0)
        ax.set_ylabel(f1)
        ax.legend(loc="best")
        ax.set_title(title or f"Gaussian Mixture (k = {k})", loc="left")
        strip_chart_junk(ax)
        plt.tight_layout()
        show_or_save(fig, file, save_to=save_to, suffix=f"_gmm{k}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Gaussian Mixture Model clustering.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--save-labeled", action="store_true")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_gmm(args.file, args.features, args.k, args.sheet,
            args.save_labeled, args.title, args.save_to)
