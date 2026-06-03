# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LOGISTIC REGRESSION CLASSIFIER  (any number of categories)

Predicts a category by computing the probability of each class. Works for
two-class problems (yes/no) AND multi-class problems (A/B/C).

  Note: if your target has exactly two classes, the regression/ version of
  this same script prints the same information plus a probability histogram.

USAGE:
    python classification/logistic_regression_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species
"""

import argparse
import sys
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_logistic_classifier(file, features, target, sheet=None,
                            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    scaler = StandardScaler().fit(X)
    Xs = scaler.transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2,
                                          random_state=42, stratify=y)
    model = LogisticRegression(max_iter=2000, multi_class="auto").fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        "Logistic Regression", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    importance = np.abs(model.coef_).sum(axis=0) if model.coef_.ndim > 1 \
        else np.abs(model.coef_[0])
    print("\nFeature influence (sum of absolute standardized coefficients):")
    for f, imp in sorted(zip(features, importance), key=lambda t: t[1], reverse=True):
        print(f"  {f:<25}  {imp:.3f}")
    fig = plot_confusion_and_importance(
        "Logistic Regression", target, classes, cm, acc_te,
        importance=importance, feature_names=features,
    )
    show_or_save(fig, file, save_to=save_to, suffix="_logreg_cls")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Logistic regression classifier "
                                            "(multi-class supported).")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_logistic_classifier(args.file, args.features, args.target,
                            args.sheet, args.title, args.save_to)
