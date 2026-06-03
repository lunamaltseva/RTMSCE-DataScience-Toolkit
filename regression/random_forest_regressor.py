# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
RANDOM FOREST REGRESSION

Hundreds of decision trees voting together. Almost always more accurate than
a single tree and usually a good first model to try on tabular data.

USAGE:
    python regression/random_forest_regressor.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def run_rf_regression(file, features, target, n_trees=200, sheet=None,
                     title=None, save_to=None, show_ticks=True):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=n_trees, random_state=42,
                                  n_jobs=-1).fit(Xtr, ytr)
    r2 = r2_score(yte, model.predict(Xte))
    mae = mean_absolute_error(yte, model.predict(Xte))

    banner(f"Random Forest regressor for {target}  ({n_trees} trees)")
    print(f"R-squared on test: {r2:.3f}")
    print(f"Typical error:     {mae:.2f}")
    print("\nFeature importance:")
    importance = sorted(zip(features, model.feature_importances_),
                        key=lambda t: t[1], reverse=True)
    for f, imp in importance:
        print(f"  {f:<25}  {imp:.3f}")

    names = [f for f, _ in importance]
    vals = [v for _, v in importance]
    colors = gray_with_one_highlight(len(names), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    fig, ax = plt.subplots(figsize=(9, max(4, 0.4 * len(names) + 1)))
    ax.barh(range(len(names)), vals, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("importance")
    ax.set_title(title or f"Which inputs drive {target}   (R^2 = {r2:.2f})",
                 loc="left")
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_rf_reg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Random Forest regression.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--trees", dest="n_trees", type=int, default=200,
                   help="Number of trees in the forest (default: 200)")
    add_common_args(p)
    args = p.parse_args()
    run_rf_regression(args.file, args.features, args.target, args.n_trees,
                     args.sheet, args.title, args.save_to,
                     show_ticks=args.show_ticks)
