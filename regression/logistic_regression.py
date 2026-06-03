# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LOGISTIC REGRESSION  (several inputs -> probability of a yes/no outcome)

Predicts the chance of a TRUE/FALSE event:
  * Will this customer churn?
  * Will this student pass?
  * Is this email spam?

The output is a probability between 0 and 1. The script also picks a 50%
threshold to make a yes/no decision.

USAGE:
    python regression/logistic_regression.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target Passed
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_logistic_regression(file, features, target, sheet=None,
                            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values
    if len(np.unique(y)) != 2:
        sys.exit(f"ERROR: target '{target}' must have exactly two values for "
                 f"logistic regression, found {len(np.unique(y))}.")

    scaler = StandardScaler().fit(X)
    Xs = scaler.transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2,
                                          random_state=42, stratify=y)
    model = LogisticRegression(max_iter=2000).fit(Xtr, ytr)
    pred_te = model.predict(Xte)
    acc = accuracy_score(yte, pred_te)
    cm = confusion_matrix(yte, pred_te)
    report = classification_report(yte, pred_te, zero_division=0)

    coefs = model.coef_[0]
    importance = sorted(zip(features, coefs), key=lambda t: abs(t[1]), reverse=True)

    banner(f"Probability of {target} = 1")
    print(f"Accuracy on test data: {acc:.1%}")
    classes = list(model.classes_)
    print(f"Confusion matrix (rows = actual {classes}, cols = predicted):")
    print(np.array2string(cm, separator="  "))
    print("\nClassification report:")
    print(report)
    print("Standardized coefficients (positive = pushes toward 1):")
    for f, c in importance:
        print(f"  {f:<25}  {c:+.3f}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    names = [f for f, _ in importance]
    vals = [c for _, c in importance]
    colors = gray_with_one_highlight(len(names), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(range(len(names)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.axvline(0, color=SWD_GRAY_DARK, linewidth=1)
    ax.set_xlabel("standardized coefficient")
    ax.set_title("Which inputs push toward 'yes'", loc="left")
    strip_chart_junk(ax)

    ax = axes[1]
    probs = model.predict_proba(Xte)[:, 1]
    for cls, color in zip(classes, [SWD_GRAY_LIGHT, SWD_ACCENT]):
        ax.hist(probs[yte == cls], bins=20, alpha=0.7, color=color,
                label=f"actual = {cls}", edgecolor="white", linewidth=0.5)
    ax.axvline(0.5, color=SWD_GRAY_DARK, linestyle="--", linewidth=1)
    ax.set_xlabel(f"predicted probability of {target}=1")
    ax.set_ylabel("count")
    ax.set_title("How well do probabilities separate the two groups?", loc="left")
    ax.legend()
    strip_chart_junk(ax)

    fig.suptitle(title or f"Logistic regression: probability of {target}",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_logreg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Logistic regression (yes/no prediction).")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True,
                   help="Target column with exactly two distinct values")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_logistic_regression(args.file, args.features, args.target,
                            args.sheet, args.title, args.save_to)
