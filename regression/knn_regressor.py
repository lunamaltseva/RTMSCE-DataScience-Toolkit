# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
K-NEAREST NEIGHBORS REGRESSION

Predict a number by averaging the k most similar rows.
  * No formula -- just look at the closest neighbors and copy their answer.
  * Choose k small for wiggly fits, k large for smooth fits.

USAGE:
    python regression/knn_regressor.py data/sample_students.xlsx \\
        --features HoursStudied Attendance --target FinalScore --k 5
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_knn_regression(file, features, target, k=5, sheet=None,
                      title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    scaler = StandardScaler().fit(X)
    Xs = scaler.transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42)

    model = KNeighborsRegressor(n_neighbors=k).fit(Xtr, ytr)
    pred_te = model.predict(Xte)
    r2 = r2_score(yte, pred_te)
    mae = mean_absolute_error(yte, pred_te)

    banner(f"KNN regression for {target}  (k = {k})")
    print(f"R-squared on test: {r2:.3f}")
    print(f"Typical error:     {mae:.2f}")
    print(f"\nNeighbors are matched on these features (standardized): "
          f"{', '.join(features)}")

    fig, ax = plt.subplots()
    ax.scatter(yte, pred_te, color=SWD_ACCENT, alpha=0.7, s=40,
               edgecolor="white", linewidth=0.5)
    lo, hi = min(yte.min(), pred_te.min()), max(yte.max(), pred_te.max())
    ax.plot([lo, hi], [lo, hi], color=SWD_GRAY_DARK, linewidth=1, linestyle="--")
    ax.set_xlabel(f"actual {target}")
    ax.set_ylabel(f"predicted {target}")
    ax.set_title(title or f"KNN regression  (R^2 = {r2:.2f}, k = {k})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_knn{k}_reg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="K-Nearest-Neighbors regression.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--k", type=int, default=5, help="Number of neighbors (default: 5)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_knn_regression(args.file, args.features, args.target, args.k,
                       args.sheet, args.title, args.save_to)
