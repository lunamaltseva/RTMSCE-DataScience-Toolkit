# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ROC CURVE  (two-class classifiers)

Trains a model and draws an ROC curve: for every possible decision threshold,
plots true-positive-rate vs false-positive-rate. The AUC (area under curve)
is a single-number summary:
  * 0.5  = the model is no better than coin-flipping
  * 0.8  = good
  * 1.0  = perfect

USAGE:
    python evaluate/roc_curve.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target Passed
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


MODELS = {
    "logistic": lambda: LogisticRegression(max_iter=2000),
    "forest":   lambda: RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
}


def run_roc(file, features, target, model_name="logistic", sheet=None,
            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values
    classes = np.unique(y)
    if len(classes) != 2:
        sys.exit(f"ERROR: target '{target}' must have exactly 2 distinct values; "
                 f"found {len(classes)}.")

    Xs = StandardScaler().fit_transform(X) if model_name == "logistic" else X
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = MODELS[model_name]().fit(Xtr, ytr)
    probs = model.predict_proba(Xte)[:, list(model.classes_).index(classes[1])]
    fpr, tpr, _ = roc_curve(yte, probs, pos_label=classes[1])
    auc = roc_auc_score((yte == classes[1]).astype(int), probs)

    banner(f"ROC curve for predicting {target} = {classes[1]}")
    print(f"Model: {model_name}")
    print(f"AUC:   {auc:.3f}")
    if auc >= 0.9:
        print("  -> excellent discrimination")
    elif auc >= 0.8:
        print("  -> good discrimination")
    elif auc >= 0.7:
        print("  -> fair discrimination")
    elif auc >= 0.6:
        print("  -> poor discrimination")
    else:
        print("  -> no better than chance")

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot(fpr, tpr, color=SWD_ACCENT, linewidth=2.5, label=f"{model_name}  (AUC = {auc:.2f})")
    ax.plot([0, 1], [0, 1], color=SWD_GRAY_LIGHT, linestyle="--", linewidth=1,
            label="random guess")
    ax.set_xlabel("false positive rate")
    ax.set_ylabel("true positive rate")
    ax.set_title(title or f"ROC curve (AUC = {auc:.2f})", loc="left")
    ax.legend(loc="lower right", frameon=False)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_roc")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="ROC curve for a two-class classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--model", default="logistic", choices=list(MODELS))
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_roc(args.file, args.features, args.target, args.model, args.sheet,
            args.title, args.save_to)
