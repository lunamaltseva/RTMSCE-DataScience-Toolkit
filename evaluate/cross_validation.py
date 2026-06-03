# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CROSS-VALIDATION  (a more honest accuracy estimate)

A single train/test split is just one roll of the dice. Cross-validation
runs the experiment k times -- each row gets a turn as test data -- and
reports the mean and spread of the scores.

USAGE  (regression):
    python evaluate/cross_validation.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore --task regression

USAGE  (classification):
    python evaluate/cross_validation.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species --task classification
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import (
    GradientBoostingClassifier, GradientBoostingRegressor,
    RandomForestClassifier, RandomForestRegressor,
)
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


REG_MODELS = {
    "linear":   LinearRegression,
    "forest":   lambda: RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1),
    "boost":    lambda: GradientBoostingRegressor(n_estimators=200, random_state=42),
}
CLS_MODELS = {
    "logistic": lambda: LogisticRegression(max_iter=2000),
    "forest":   lambda: RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    "boost":    lambda: GradientBoostingClassifier(n_estimators=200, random_state=42),
}


def run_cv(file, features, target, task="regression", folds=5,
           sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values
    models = REG_MODELS if task == "regression" else CLS_MODELS
    scoring = "r2" if task == "regression" else "accuracy"
    label = "R-squared" if task == "regression" else "accuracy"

    Xs = StandardScaler().fit_transform(X) if task == "classification" else X

    banner(f"{folds}-fold cross-validation on {target}  ({task})")
    print(f"{'model':<12} {'mean ' + label:>15} {'std-dev':>10} {'min':>10} {'max':>10}")
    all_scores = {}
    for name, factory in models.items():
        scores = cross_val_score(factory(), Xs, y, cv=folds,
                                 scoring=scoring, n_jobs=-1)
        all_scores[name] = scores
        print(f"{name:<12} {scores.mean():>15.3f} {scores.std():>10.3f} "
              f"{scores.min():>10.3f} {scores.max():>10.3f}")

    best = max(all_scores.items(), key=lambda kv: kv[1].mean())[0]
    print(f"\nBest model: {best}  ({all_scores[best].mean():.3f} mean {label})")

    fig, ax = plt.subplots()
    names = list(all_scores.keys())
    data_box = [all_scores[n] for n in names]
    bp = ax.boxplot(data_box, labels=names, patch_artist=True,
                    widths=0.5)
    for patch, n in zip(bp["boxes"], names):
        patch.set_facecolor(SWD_ACCENT if n == best else SWD_GRAY_LIGHT)
        patch.set_edgecolor(SWD_GRAY_DARK)
    for median in bp["medians"]:
        median.set_color(SWD_GRAY_DARK)
    ax.set_ylabel(label)
    ax.set_title(title or f"{folds}-fold CV: {target}", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_cv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Cross-validation across models.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--task", default="regression", choices=["regression", "classification"])
    p.add_argument("--folds", type=int, default=5)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_cv(args.file, args.features, args.target, args.task, args.folds,
           args.sheet, args.title, args.save_to)
