# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
RIDGE REGRESSION  (multiple linear regression, but stable when inputs overlap)

Same idea as multiple linear regression, but adds a small penalty that
prevents any one coefficient from blowing up. Use this when:
  * You have many input columns.
  * Some inputs are correlated with each other (e.g., 'height_cm' and 'height_m').
  * Plain regression gives weird, unstable numbers.

The 'alpha' knob controls the penalty. Try 0.1, 1, 10, 100 if you don't know.

USAGE:
    python regression/ridge_regression.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore --alpha 1.0
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_ridge(file, features, target, alpha=1.0, sheet=None,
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

    model = Ridge(alpha=alpha).fit(Xtr, ytr)
    pred_te = model.predict(Xte)
    r2_te = r2_score(yte, pred_te)
    mae = mean_absolute_error(yte, pred_te)

    banner(f"Ridge regression: {target}  (alpha = {alpha})")
    print(f"R-squared on test: {r2_te:.3f}")
    print(f"Typical error:     {mae:.2f}")
    print("\nStandardized coefficients (sorted by impact):")
    sorted_pairs = sorted(zip(features, model.coef_),
                          key=lambda t: abs(t[1]), reverse=True)
    for f, c in sorted_pairs:
        print(f"  {f:<25}  {c:+.3f}")

    # plot
    names = [f for f, _ in sorted_pairs]
    vals = [c for _, c in sorted_pairs]
    colors = gray_with_one_highlight(len(names), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    fig, ax = plt.subplots()
    ax.barh(range(len(names)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.axvline(0, color=SWD_GRAY_DARK, linewidth=1)
    ax.set_xlabel("standardized coefficient")
    ax.set_title(title or f"Ridge regression coefficients (alpha={alpha})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ridge")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Ridge regression.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--alpha", type=float, default=1.0,
                   help="Penalty strength. Try 0.1, 1, 10, 100 (default: 1.0)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_ridge(args.file, args.features, args.target, args.alpha,
              args.sheet, args.title, args.save_to)
