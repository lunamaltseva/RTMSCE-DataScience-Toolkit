# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
NAIVE BAYES CLASSIFIER

A simple, fast classifier based on probabilities. Especially useful when
you have many features and not a lot of data. The 'naive' part: it assumes
inputs are independent of each other, which is rarely true but often works.

USAGE:
    python classification/naive_bayes.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species
"""

import argparse
import sys
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_naive_bayes(file, features, target, sheet=None,
                    title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42,
                                          stratify=y)
    model = GaussianNB().fit(Xtr, ytr)
    classes = list(model.classes_)
    acc_te, cm = report_classifier(
        "Gaussian Naive Bayes", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    fig = plot_confusion_and_importance(
        "Gaussian Naive Bayes", target, classes, cm, acc_te,
    )
    show_or_save(fig, file, save_to=save_to, suffix="_nb")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Gaussian Naive Bayes classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_naive_bayes(args.file, args.features, args.target, args.sheet,
                    args.title, args.save_to)
