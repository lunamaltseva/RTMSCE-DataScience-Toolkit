# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
LINEAR REGRESSION  (one input -> one number)

Fits the best straight line through your data so you can predict Y from X.
Prints the equation, R-squared, and typical error.

USAGE:
    python regression/linear_regression.py data/sample_students.xlsx \\
        --x HoursStudied --y FinalScore --predict 5
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args,
)


def run_linear_regression(file, x, y, sheet=None, predict=None,
                          title=None, save_to=None, show_ticks=True):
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

    model = LinearRegression().fit(Xtr, Ytr)
    a = float(model.coef_[0])
    b = float(model.intercept_)
    pred_tr = model.predict(Xtr)
    pred_te = model.predict(Xte)

    r2_tr = r2_score(Ytr, pred_tr)
    r2_te = r2_score(Yte, pred_te)
    mae = mean_absolute_error(Yte, pred_te)
    rmse = np.sqrt(mean_squared_error(Yte, pred_te))

    banner(f"Predicting {y} from {x}")
    print(f"Best-fit line:   {y} = {a:.4f} * {x} + {b:.4f}")
    print(f"R-squared:       train = {r2_tr:.3f}   test = {r2_te:.3f}")
    print(f"Typical error:   {mae:.2f}   (RMSE {rmse:.2f})")

    if predict is not None:
        yhat = model.predict([[predict]])[0]
        print(f"Prediction:      {x} = {predict}  ->  {y} ~= {yhat:.2f}")

    fig, ax = plt.subplots()
    ax.scatter(X, Y, color=SWD_ACCENT, alpha=0.65, s=40,
               edgecolor="white", linewidth=0.5)
    xs = np.linspace(X.min(), X.max(), 100)
    ax.plot(xs, model.predict(xs.reshape(-1, 1)),
            color=SWD_GRAY_DARK, linewidth=2)
    if predict is not None:
        ax.scatter([predict], [model.predict([[predict]])[0]],
                   color="#D1495B", s=80, zorder=5)
    ax.set_title(title or f"{y} vs {x}   (R^2 = {r2_te:.2f})", loc="left")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    strip_chart_junk(ax, show_ticks=show_ticks)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_linreg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Linear regression on an .xlsx/.csv file.")
    p.add_argument("file")
    p.add_argument("--x", required=True, help="Input column (must be numeric)")
    p.add_argument("--y", required=True, help="Output column you want to predict")
    p.add_argument("--predict", type=float, default=None,
                   help="Predict y for this value of x")
    add_common_args(p)
    args = p.parse_args()
    run_linear_regression(args.file, args.x, args.y, args.sheet,
                          args.predict, args.title, args.save_to,
                          show_ticks=args.show_ticks)
