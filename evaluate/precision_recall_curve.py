# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
PRECISION-RECALL CURVE

Like the ROC curve, but better when one class is much rarer than the other
(e.g., fraud, churn, defects). Trades off:
  * precision: of those we flagged as positive, what % really were?
  * recall:    of those that really were positive, what % did we catch?

The average-precision (AP) score is the single-number summary.

USAGE:
    python evaluate/precision_recall_curve.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target Passed
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)

MODELS = {
    "logistic": lambda: LogisticRegression(max_iter=2000),
    "forest":   lambda: RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
}


def run_pr(file, features, target, model_name="logistic", sheet=None,
           title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values
    classes = np.unique(y)
    if len(classes) != 2:
        sys.exit(f"ERROR: need exactly 2 distinct target values; found {len(classes)}.")

    Xs = StandardScaler().fit_transform(X) if model_name == "logistic" else X
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = MODELS[model_name]().fit(Xtr, ytr)
    pos_label = classes[1]
    probs = model.predict_proba(Xte)[:, list(model.classes_).index(pos_label)]
    p_arr, r_arr, _ = precision_recall_curve(yte, probs, pos_label=pos_label)
    ap = average_precision_score((yte == pos_label).astype(int), probs)
    baseline = (yte == pos_label).mean()

    banner(f"Precision-Recall curve for {target} = {pos_label}")
    print(f"Model:              {model_name}")
    print(f"Average precision:  {ap:.3f}")
    print(f"Baseline (rate of positives in test set): {baseline:.3f}")

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot(r_arr, p_arr, color=SWD_ACCENT, linewidth=2.5,
            label=f"{model_name}  (AP = {ap:.2f})")
    ax.axhline(baseline, color=SWD_GRAY_LIGHT, linestyle="--",
               label=f"random baseline ({baseline:.2f})")
    ax.set_xlabel("recall")
    ax.set_ylabel("precision")
    ax.set_ylim(0, 1.02)
    ax.set_xlim(0, 1)
    ax.set_title(title or f"Precision-Recall (AP = {ap:.2f})", loc="left")
    ax.legend(loc="lower left", frameon=False)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_pr")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Precision-recall curve.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--model", default="logistic", choices=list(MODELS))
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_pr(args.file, args.features, args.target, args.model, args.sheet,
           args.title, args.save_to)
