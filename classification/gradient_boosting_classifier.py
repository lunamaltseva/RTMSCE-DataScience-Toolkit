# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GRADIENT BOOSTING CLASSIFIER

Builds many small trees in sequence, each fixing the previous ones' mistakes.
Often the single most accurate "off-the-shelf" classifier on tabular data.

USAGE:
    python classification/gradient_boosting_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species
"""

import argparse
import sys
from pathlib import Path

from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_gb_classifier(file, features, target, n_trees=200, learning_rate=0.05,
                     sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = GradientBoostingClassifier(
        n_estimators=n_trees, learning_rate=learning_rate, random_state=42,
    ).fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        "Gradient Boosting", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    print("\nFeature importance:")
    for f, imp in sorted(zip(features, model.feature_importances_),
                         key=lambda t: t[1], reverse=True):
        print(f"  {f:<25}  {imp:.3f}")
    fig = plot_confusion_and_importance(
        "Gradient Boosting", target, classes, cm, acc_te,
        importance=model.feature_importances_, feature_names=features,
    )
    show_or_save(fig, file, save_to=save_to, suffix="_gb_cls")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Gradient Boosting classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--trees", dest="n_trees", type=int, default=200)
    p.add_argument("--learning-rate", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_gb_classifier(args.file, args.features, args.target, args.n_trees,
                      args.learning_rate, args.sheet, args.title, args.save_to)
