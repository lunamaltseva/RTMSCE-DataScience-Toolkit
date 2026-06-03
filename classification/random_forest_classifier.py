# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
RANDOM FOREST CLASSIFIER

Hundreds of decision trees voting together. Strong default for tabular
prediction; needs almost no tuning to work well.

USAGE:
    python classification/random_forest_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species
"""

import argparse
import sys
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_rf_classifier(file, features, target, n_trees=200, sheet=None,
                     title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = RandomForestClassifier(n_estimators=n_trees, random_state=42,
                                   n_jobs=-1).fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        f"Random Forest ({n_trees} trees)", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    print("\nFeature importance:")
    for f, imp in sorted(zip(features, model.feature_importances_),
                         key=lambda t: t[1], reverse=True):
        print(f"  {f:<25}  {imp:.3f}")

    fig = plot_confusion_and_importance(
        f"Random Forest ({n_trees} trees)", target, classes, cm, acc_te,
        importance=model.feature_importances_, feature_names=features,
    )
    show_or_save(fig, file, save_to=save_to, suffix="_rf_cls")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Random Forest classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--trees", dest="n_trees", type=int, default=200)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_rf_classifier(args.file, args.features, args.target, args.n_trees,
                      args.sheet, args.title, args.save_to)
