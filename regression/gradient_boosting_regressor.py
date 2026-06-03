# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GRADIENT BOOSTING REGRESSION

Builds many small trees in sequence, each fixing the previous ones' mistakes.
Often the most accurate "off-the-shelf" model on tabular data.

USAGE:
    python regression/gradient_boosting_regressor.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_gb_regression(file, features, target, n_trees=200, learning_rate=0.05,
                     sheet=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    model = GradientBoostingRegressor(n_estimators=n_trees,
                                      learning_rate=learning_rate,
                                      random_state=42).fit(Xtr, ytr)
    r2 = r2_score(yte, model.predict(Xte))
    mae = mean_absolute_error(yte, model.predict(Xte))

    banner(f"Gradient boosting regressor for {target}")
    print(f"R-squared on test: {r2:.3f}")
    print(f"Typical error:     {mae:.2f}")
    print("\nFeature importance:")
    importance = sorted(zip(features, model.feature_importances_),
                        key=lambda t: t[1], reverse=True)
    for f, imp in importance:
        print(f"  {f:<25}  {imp:.3f}")

    fig, ax = plt.subplots()
    names = [f for f, _ in importance]
    vals = [v for _, v in importance]
    colors = gray_with_one_highlight(len(names), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(range(len(names)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("importance")
    ax.set_title(title or f"Gradient Boosting: R^2 = {r2:.2f}", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_gb_reg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Gradient Boosting regression.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--trees", dest="n_trees", type=int, default=200)
    p.add_argument("--learning-rate", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_gb_regression(args.file, args.features, args.target, args.n_trees,
                     args.learning_rate, args.sheet, args.title, args.save_to)
