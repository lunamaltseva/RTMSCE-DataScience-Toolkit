# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
PCA  (PRINCIPAL COMPONENT ANALYSIS)

When you have many numeric columns, PCA compresses them into a few new
columns that capture most of the information. Useful for:
  * Visualizing high-dimensional data in 2D.
  * Speeding up models by reducing inputs.
  * Removing noise.

USAGE:
    python dimensionality/pca.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --color Species
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, numeric_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_pca(file, features=None, color=None, components=2, sheet=None,
            save_components=False, title=None, save_to=None):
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

    pca = PCA(n_components=min(components, len(features))).fit(Xs)
    proj = pca.transform(Xs)

    banner(f"PCA on {len(features)} features  ->  {pca.n_components_} components")
    print(f"Variance explained by each component:")
    for i, var in enumerate(pca.explained_variance_ratio_):
        print(f"  PC{i+1}:  {var:.1%}")
    print(f"  total: {pca.explained_variance_ratio_.sum():.1%}")
    print("\nWhich original features load most onto PC1 (sorted by |loading|):")
    loadings = pd.Series(pca.components_[0], index=features).abs().sort_values(ascending=False)
    for f, ld in loadings.items():
        print(f"  {f:<25}  {ld:.3f}")

    if save_components:
        out_df = data.copy().reset_index(drop=True)
        for i in range(pca.n_components_):
            out_df[f"PC{i+1}"] = proj[:, i]
        out = Path(file).with_name(Path(file).stem + "_pca.xlsx")
        out_df.to_excel(out, index=False)
        print(f"\nWrote projected data to: {out}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    ax = axes[0]
    if color:
        cats = data[color].unique()
        colors = (SWD_MULTI * 3)[:len(cats)]
        for cat, c in zip(cats, colors):
            mask = data[color].values == cat
            ax.scatter(proj[mask, 0], proj[mask, 1], color=c, alpha=0.75, s=40,
                       edgecolor="white", linewidth=0.5, label=str(cat))
        ax.legend(title=color, loc="best", frameon=False)
    else:
        ax.scatter(proj[:, 0], proj[:, 1], color=SWD_ACCENT, alpha=0.65, s=40,
                   edgecolor="white", linewidth=0.5)
    ax.set_xlabel(f"PC1  ({pca.explained_variance_ratio_[0]:.0%})")
    ax.set_ylabel(f"PC2  ({pca.explained_variance_ratio_[1]:.0%})"
                  if pca.n_components_ > 1 else "")
    ax.set_title("Data projected onto first two components", loc="left")
    strip_chart_junk(ax)

    ax = axes[1]
    cum = np.cumsum(pca.explained_variance_ratio_)
    ax.bar(range(1, len(cum) + 1), pca.explained_variance_ratio_,
           color=SWD_GRAY_LIGHT, edgecolor="white", linewidth=0.5,
           label="per component")
    ax.plot(range(1, len(cum) + 1), cum, "-o", color=SWD_ACCENT, label="cumulative")
    ax.set_xlabel("component")
    ax.set_ylabel("fraction of variance explained")
    ax.set_title("How much info does each component carry?", loc="left")
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)

    fig.suptitle(title or f"PCA: {len(features)} columns -> {pca.n_components_} components",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_pca")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Principal Component Analysis.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", default=None,
                   help="Numeric columns to compress (default: all numerics)")
    p.add_argument("--color", default=None,
                   help="Optional categorical column to color the plot by")
    p.add_argument("--components", type=int, default=2,
                   help="How many components to extract (default: 2)")
    p.add_argument("--save-components", action="store_true",
                   help="Write an .xlsx copy with PC1, PC2, ... columns added")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_pca(args.file, args.features, args.color, args.components, args.sheet,
            args.save_components, args.title, args.save_to)
