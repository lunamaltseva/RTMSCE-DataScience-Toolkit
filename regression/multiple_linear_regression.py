# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
MULTIPLE LINEAR REGRESSION  (several inputs -> one number)

Like linear regression, but uses many columns at once. The output tells you
how strongly each input column moves the result, holding the others fixed.

USAGE:
    python regression/multiple_linear_regression.py data/sample_students.xlsx \\
        --features HoursStudied Attendance PriorGrade --target FinalScore
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def run_multiple_linear_regression(file, features, target, sheet=None,
                                   title=None, save_to=None, show_ticks=True):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, target, *features)
    data = df[list(features) + [target]].dropna()
    X = data[features].values
    y = data[target].values

    if len(data) >= 10:
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    else:
        Xtr, Xte, ytr, yte = X, X, y, y

    model = LinearRegression().fit(Xtr, ytr)
    pred_tr, pred_te = model.predict(Xtr), model.predict(Xte)
    r2_tr = r2_score(ytr, pred_tr)
    r2_te = r2_score(yte, pred_te)
    mae = mean_absolute_error(yte, pred_te)
    rmse = np.sqrt(mean_squared_error(yte, pred_te))

    # Standardized coefficients to compare apples-to-apples
    scaler = StandardScaler().fit(Xtr)
    std_model = LinearRegression().fit(scaler.transform(Xtr),
                                       (ytr - ytr.mean()) / ytr.std())
    std_coefs = std_model.coef_

    banner(f"Predicting {target} from {len(features)} inputs")
    print(f"R-squared:       train = {r2_tr:.3f}   test = {r2_te:.3f}")
    print(f"Typical error:   {mae:.2f}   (RMSE {rmse:.2f})")
    print("\nCoefficients (in your data's units):")
    for f, c in zip(features, model.coef_):
        print(f"  {f:<25}  {c:+.4f}")
    print(f"  intercept                  {model.intercept_:+.4f}")
    print("\nRelative impact (standardized; bigger |value| = more influence):")
    for f, c in sorted(zip(features, std_coefs), key=lambda t: abs(t[1]), reverse=True):
        print(f"  {f:<25}  {c:+.3f}")

    order = np.argsort(np.abs(std_coefs))[::-1]
    sorted_features = [features[i] for i in order]
    sorted_vals = std_coefs[order]

    fig, ax = plt.subplots(figsize=(9, max(4, 0.4 * len(sorted_features) + 1)))
    colors = gray_with_one_highlight(len(sorted_features), 0,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(range(len(sorted_features)), sorted_vals, color=colors,
            edgecolor="white", linewidth=0.5)
    ax.set_yticks(range(len(sorted_features)))
    ax.set_yticklabels(sorted_features)
    ax.invert_yaxis()
    ax.axvline(0, color=SWD_GRAY_DARK, linewidth=1)
    ax.set_xlabel("standardized coefficient")
    ax.set_title(title or f"Which inputs move {target} most   (R^2 = {r2_te:.2f})",
                 loc="left")
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_multireg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Multiple linear regression.")
    p.add_argument("file")
    p.add_argument("--features", nargs="+", required=True,
                   help="Input columns (numeric)")
    p.add_argument("--target", required=True, help="Numeric column to predict")
    add_common_args(p)
    args = p.parse_args()
    run_multiple_linear_regression(args.file, args.features, args.target,
                                   args.sheet, args.title, args.save_to,
                                   show_ticks=args.show_ticks)
