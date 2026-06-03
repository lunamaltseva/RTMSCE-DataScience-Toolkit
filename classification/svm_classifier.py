# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SUPPORT VECTOR MACHINE CLASSIFIER (SVM)

Finds the line (or curve, with --kernel rbf) that best separates the
categories. Works well on small/medium datasets with clean numeric features.

USAGE:
    python classification/svm_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species
    python classification/svm_classifier.py data.xlsx ... --kernel rbf
"""

import argparse
import sys
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_svm(file, features, target, kernel="rbf", C=1.0, sheet=None,
            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    scaler = StandardScaler().fit(X)
    Xs = scaler.transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = SVC(kernel=kernel, C=C, gamma="scale").fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        f"SVM (kernel={kernel}, C={C})", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )

    importance = None
    if kernel == "linear":
        coefs = model.coef_
        importance = abs(coefs).sum(axis=0) if coefs.ndim > 1 else abs(coefs)

    fig = plot_confusion_and_importance(
        f"SVM (kernel={kernel})", target, classes, cm, acc_te,
        importance=importance, feature_names=features if importance is not None else None,
    )
    show_or_save(fig, file, save_to=save_to, suffix=f"_svm_{kernel}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Support Vector Machine classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--kernel", default="rbf",
                   choices=["linear", "rbf", "poly", "sigmoid"],
                   help="rbf (default) handles curves; linear gives feature importance")
    p.add_argument("--C", type=float, default=1.0,
                   help="Regularization strength. Higher = fit data tighter (default: 1.0)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_svm(args.file, args.features, args.target, args.kernel, args.C,
            args.sheet, args.title, args.save_to)
