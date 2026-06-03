# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
DECISION TREE REGRESSION  (with a tree diagram)

Predicts a number by asking yes/no questions about the inputs. The output
includes an actual picture of the decision tree, so you can read out the
rules in plain language.

USAGE:
    python regression/decision_tree_regressor.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore \\
        --max-depth 3
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor, plot_tree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_tree_regression(file, features, target, max_depth=3, sheet=None,
                       title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    model = DecisionTreeRegressor(max_depth=max_depth, random_state=42).fit(Xtr, ytr)
    r2 = r2_score(yte, model.predict(Xte))
    mae = mean_absolute_error(yte, model.predict(Xte))

    banner(f"Decision tree regressor for {target}  (max depth = {max_depth})")
    print(f"R-squared on test: {r2:.3f}")
    print(f"Typical error:     {mae:.2f}")
    print("\nFeature importance:")
    importance = sorted(zip(features, model.feature_importances_),
                        key=lambda t: t[1], reverse=True)
    for f, imp in importance:
        print(f"  {f:<25}  {imp:.3f}")

    fig, axes = plt.subplots(1, 2, figsize=(15, 6),
                             gridspec_kw={"width_ratios": [1.5, 1]})
    plot_tree(model, feature_names=features, filled=True, rounded=True,
              ax=axes[0], fontsize=9, impurity=False, precision=2)
    axes[0].set_title(title or f"Decision tree (depth {max_depth})", loc="left")

    ax = axes[1]
    names = [f for f, _ in importance]
    vals = [v for _, v in importance]
    colors = gray_with_one_highlight(len(names), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(range(len(names)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("importance")
    ax.set_title("Which inputs the tree relied on most", loc="left")
    strip_chart_junk(ax)

    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_tree{max_depth}_reg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Decision tree regression with diagram.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--max-depth", type=int, default=3,
                   help="Max depth of the tree (default: 3). Keep small to stay readable.")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_tree_regression(args.file, args.features, args.target, args.max_depth,
                       args.sheet, args.title, args.save_to)
