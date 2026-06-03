# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LEARNING CURVE  ("Would more data help?")

Trains the same model with increasingly larger fractions of your data and
plots accuracy at each step.

Read the picture:
  * Both lines converge to a high score:  you're set.
  * Training line high, test line low:    overfitting -- try simpler model or more data.
  * Both lines low and flat:              underfitting -- try a more complex model.
  * Lines still rising at the right edge: more data will keep helping.

USAGE  (regression):
    python evaluate/learning_curve.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore --task regression

USAGE  (classification):
    python evaluate/learning_curve.py data/sample_flowers.xlsx \\
        --features SepalLength SepalWidth PetalLength PetalWidth --target Species --task classification
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import learning_curve

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_learning_curve(file, features, target, task="regression",
                       sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    if task == "regression":
        model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        scoring = "r2"
        metric_label = "R-squared"
    else:
        model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        scoring = "accuracy"
        metric_label = "accuracy"

    sizes, train_scores, test_scores = learning_curve(
        model, X, y, train_sizes=np.linspace(0.1, 1.0, 8),
        cv=5, scoring=scoring, random_state=42, n_jobs=-1,
    )
    train_mean, train_std = train_scores.mean(axis=1), train_scores.std(axis=1)
    test_mean, test_std = test_scores.mean(axis=1), test_scores.std(axis=1)

    banner(f"Learning curve for {target}  ({task})")
    print(f"{'training rows':>15} {'train ' + metric_label:>20} {'test ' + metric_label:>20}")
    for n, tr, te in zip(sizes, train_mean, test_mean):
        print(f"{n:>15} {tr:>20.3f} {te:>20.3f}")
    gap = train_mean[-1] - test_mean[-1]
    print(f"\nFinal gap (overfitting indicator): {gap:+.3f}")
    if gap > 0.1:
        print("  -> model is overfitting; consider simpler model or more data.")
    elif test_mean[-1] - test_mean[-2] > 0.02:
        print("  -> test score still rising; more data would likely help.")
    else:
        print("  -> model has roughly converged.")

    fig, ax = plt.subplots()
    ax.plot(sizes, train_mean, "-o", color=SWD_GRAY_DARK, linewidth=2,
            label=f"train {metric_label}")
    ax.fill_between(sizes, train_mean - train_std, train_mean + train_std,
                    color=SWD_GRAY_DARK, alpha=0.1)
    ax.plot(sizes, test_mean, "-o", color=SWD_ACCENT, linewidth=2.5,
            label=f"test {metric_label}")
    ax.fill_between(sizes, test_mean - test_std, test_mean + test_std,
                    color=SWD_ACCENT, alpha=0.15)
    ax.set_xlabel("training data size (rows)")
    ax.set_ylabel(metric_label)
    ax.set_title(title or f"Learning curve: {target}", loc="left")
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_learning")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Learning curve: would more data help?")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--task", default="regression", choices=["regression", "classification"])
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_learning_curve(args.file, args.features, args.target, args.task,
                       args.sheet, args.title, args.save_to)
