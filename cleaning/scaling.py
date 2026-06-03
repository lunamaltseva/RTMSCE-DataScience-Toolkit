# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SCALING / NORMALIZATION

Puts numeric columns on the same scale so they can be compared or fed into
a model that expects similar ranges.

Methods:
  * standard  mean = 0, std-dev = 1   (a.k.a. z-score)         <-- default
  * minmax    rescale to [0, 1]
  * robust    like standard, but uses median + IQR (resistant to outliers)

USAGE:
    python cleaning/scaling.py data.xlsx --columns Revenue Units Score
    python cleaning/scaling.py data.xlsx --columns A B C --method minmax --save scaled.xlsx
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
    add_common_args, apply_common_args,
)


SCALERS = {
    "standard": StandardScaler,
    "minmax":   MinMaxScaler,
    "robust":   RobustScaler,
}


def run_scaling(file, columns, method="standard", sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *columns)

    scaler = SCALERS[method]()
    scaled = scaler.fit_transform(df[columns])
    out_df = df.copy()
    out_df[columns] = scaled

    banner(f"Scaling {len(columns)} columns ({method})")
    summary = pd.DataFrame({
        "before_min":  df[columns].min().values,
        "before_max":  df[columns].max().values,
        "before_mean": df[columns].mean().values,
        "after_min":   out_df[columns].min().values,
        "after_max":   out_df[columns].max().values,
        "after_mean":  out_df[columns].mean().values,
    }, index=columns).round(3)
    print(summary.to_string())

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + f"_scaled_{method}.xlsx")
    out_df.to_excel(out, index=False)
    print(f"\nWrote scaled file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Scale / normalize numeric columns.")
    p.add_argument("file")
    p.add_argument("--columns", nargs="+", required=True)
    p.add_argument("--method", default="standard", choices=list(SCALERS))
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_scaling(args.file, args.columns, args.method, args.sheet, args.save)
