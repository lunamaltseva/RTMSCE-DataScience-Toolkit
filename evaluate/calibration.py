# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CALIBRATION PLOT  ("Can I trust the predicted probabilities?")

A classifier that says "80% chance of yes" SHOULD be right ~80% of the time
on those predictions. This plot checks whether that's true:

  * Points on the diagonal:    well-calibrated probabilities
  * Curve above the diagonal:  model is under-confident (says 60% when truly 80%)
  * Curve below the diagonal:  model is over-confident  (says 90% when truly 60%)

USAGE:
    python evaluate/calibration.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target Passed
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)

MODELS = {
    "logistic": lambda: LogisticRegression(max_iter=2000),
    "forest":   lambda: RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
}


def run_calibration(file, features, target, model_name="logistic",
                    bins=10, sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values
    classes = np.unique(y)
    if len(classes) != 2:
        sys.exit("ERROR: calibration plot is for two-class problems only.")

    Xs = StandardScaler().fit_transform(X) if model_name == "logistic" else X
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.25, random_state=42,
                                          stratify=y)
    model = MODELS[model_name]().fit(Xtr, ytr)
    pos = classes[1]
    probs = model.predict_proba(Xte)[:, list(model.classes_).index(pos)]
    frac_true, mean_pred = calibration_curve(
        (yte == pos).astype(int), probs, n_bins=bins, strategy="uniform")
    brier = ((probs - (yte == pos).astype(int)) ** 2).mean()

    banner(f"Calibration of {model_name} on {target} = {pos}")
    print(f"Brier score (lower=better): {brier:.4f}")
    print(f"{'mean predicted':>18} {'actual rate':>15}")
    for mp, ft in zip(mean_pred, frac_true):
        print(f"{mp:>18.3f} {ft:>15.3f}")

    fig, axes = plt.subplots(2, 1, figsize=(8, 8),
                             gridspec_kw={"height_ratios": [3, 1]}, sharex=True)
    ax = axes[0]
    ax.plot([0, 1], [0, 1], "--", color=SWD_GRAY_LIGHT, linewidth=1,
            label="perfectly calibrated")
    ax.plot(mean_pred, frac_true, "-o", color=SWD_ACCENT, linewidth=2,
            label=f"{model_name}  (Brier = {brier:.3f})")
    ax.set_ylabel("actual % positive in bin")
    ax.set_title(title or f"Calibration plot: {target} = {pos}", loc="left")
    ax.legend(loc="best", frameon=False)
    ax.set_ylim(0, 1)
    strip_chart_junk(ax)

    ax = axes[1]
    ax.hist(probs, bins=bins, color=SWD_GRAY_LIGHT, edgecolor="white", linewidth=0.5)
    ax.set_xlabel("predicted probability")
    ax.set_ylabel("count")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_calibration")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Probability calibration plot.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--model", default="logistic", choices=list(MODELS))
    p.add_argument("--bins", type=int, default=10)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_calibration(args.file, args.features, args.target, args.model,
                    args.bins, args.sheet, args.title, args.save_to)
