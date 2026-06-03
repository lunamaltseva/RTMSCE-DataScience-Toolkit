# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
K-NEAREST NEIGHBORS CLASSIFIER

Predicts the category of a row by looking at its k closest neighbors and
taking a majority vote.

USAGE:
    python classification/knn_classifier.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species --k 5
"""

import argparse
import sys
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style, load_table, require_columns, show_or_save,
    add_common_args, apply_common_args,
)
from classification._shared import (  # noqa: E402
    report_classifier, plot_confusion_and_importance,
)


def run_knn_classifier(file, features, target, k=5, sheet=None,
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
    model = KNeighborsClassifier(n_neighbors=k).fit(Xtr, ytr)
    classes = sorted(set(y), key=str)
    acc_te, cm = report_classifier(
        f"KNN (k={k})", target, classes,
        ytr, model.predict(Xtr), yte, model.predict(Xte),
    )
    fig = plot_confusion_and_importance(
        f"KNN (k={k})", target, classes, cm, acc_te,
    )
    show_or_save(fig, file, save_to=save_to, suffix=f"_knn{k}_cls")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="K-Nearest-Neighbors classifier.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--k", type=int, default=5)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_knn_classifier(args.file, args.features, args.target, args.k,
                       args.sheet, args.title, args.save_to)
