# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
POLYNOMIAL REGRESSION  (one input -> one number, curved line)

Linear regression fits a straight line. Polynomial regression fits a curve.
The 'degree' controls how wavy the curve can be:
    degree = 1  -> straight line (same as linear)
    degree = 2  -> a single bend (parabola)
    degree = 3  -> S-shape
    degree = 4+ -> more bends; high risk of overfitting

USAGE:
    python regression/polynomial_regression.py data.xlsx --x Hours --y Score --degree 2
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_polynomial_regression(file, x, y, degree=2, sheet=None,
                              predict=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)
    data = df[[x, y]].dropna()
    X = data[[x]].values
    Y = data[y].values

    if len(data) >= 10:
        Xtr, Xte, Ytr, Yte = train_test_split(X, Y, test_size=0.2, random_state=42)
    else:
        Xtr, Xte, Ytr, Yte = X, X, Y, Y

    model = make_pipeline(PolynomialFeatures(degree), LinearRegression()).fit(Xtr, Ytr)
    pred_te = model.predict(Xte)
    r2_te = r2_score(Yte, pred_te)
    mae = mean_absolute_error(Yte, pred_te)

    # report each coefficient
    poly = model.named_steps["polynomialfeatures"]
    lin = model.named_steps["linearregression"]
    powers = poly.powers_.flatten()
    terms = []
    for p, c in zip(powers, lin.coef_):
        if p == 0:
            continue
        terms.append(f"{c:+.4f} * {x}^{p}")
    eq = " ".join(terms) + f" {lin.intercept_:+.4f}"

    banner(f"Polynomial regression (degree {degree}): {y} ~ {x}")
    print(f"Equation:   {y} = {eq}")
    print(f"R-squared on held-out data: {r2_te:.3f}")
    print(f"Typical error: {mae:.2f}")
    if degree > 3:
        print("(High degree -- watch out for overfitting on small data.)")

    if predict is not None:
        yhat = model.predict([[predict]])[0]
        print(f"\nPrediction: at {x} = {predict}, {y} ~= {yhat:.2f}")

    fig, ax = plt.subplots()
    ax.scatter(X, Y, color=SWD_ACCENT, alpha=0.65, s=40,
               edgecolor="white", linewidth=0.5)
    xs = np.linspace(X.min(), X.max(), 200).reshape(-1, 1)
    ax.plot(xs, model.predict(xs), color=SWD_GRAY_DARK, linewidth=2)
    if predict is not None:
        ax.scatter([predict], [model.predict([[predict]])[0]],
                   color="#D1495B", s=80, zorder=5)
    ax.set_title(title or f"Degree-{degree} curve  (R^2 = {r2_te:.2f})", loc="left")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_poly{degree}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Polynomial regression.")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--degree", type=int, default=2)
    p.add_argument("--predict", type=float, default=None)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_polynomial_regression(args.file, args.x, args.y, args.degree,
                              args.sheet, args.predict, args.title, args.save_to)
