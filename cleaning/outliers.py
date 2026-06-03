# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
OUTLIERS

Find values that sit far from the rest of a numeric column.
Two methods:
  * --method iqr     flag values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]   (default)
  * --method zscore  flag values more than --threshold std-devs from the mean

  --action  is one of:
    report  print and chart them, but don't change the file (default)
    drop    write a new file with outlier rows removed
    cap     clip outliers to the threshold value (Winsorize)

USAGE:
    python cleaning/outliers.py data.xlsx --column Revenue
    python cleaning/outliers.py data.xlsx --column Salary --action drop --save trimmed.xlsx
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _bounds(values, method, threshold):
    if method == "iqr":
        q1, q3 = np.percentile(values, [25, 75])
        iqr = q3 - q1
        return q1 - threshold * iqr, q3 + threshold * iqr
    else:
        m, s = values.mean(), values.std(ddof=1)
        return m - threshold * s, m + threshold * s


def run_outliers(file, column, method="iqr", threshold=None, action="report",
                 sheet=None, save=None, title=None, save_chart=None):
    apply_swd_style()
    if threshold is None:
        threshold = 1.5 if method == "iqr" else 3.0

    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    values = df[column].dropna().astype(float).values
    lo, hi = _bounds(values, method, threshold)
    flag = (df[column] < lo) | (df[column] > hi)
    n_flagged = int(flag.sum())

    banner(f"Outliers in {column}  (method={method}, threshold={threshold})")
    print(f"Bounds: [{lo:.4f}, {hi:.4f}]")
    print(f"Flagged: {n_flagged} of {len(df)} rows  ({n_flagged / len(df):.1%})")
    if n_flagged:
        flagged = df.loc[flag, [column]].head(20).copy()
        flagged["row"] = flagged.index
        print("\nFirst 20 flagged values:")
        print(flagged[["row", column]].to_string(index=False))

    if action != "report" and n_flagged:
        cleaned = df.copy()
        if action == "drop":
            cleaned = cleaned.loc[~flag]
            note = f"dropped {n_flagged} rows"
        elif action == "cap":
            cleaned[column] = cleaned[column].clip(lower=lo, upper=hi)
            note = f"capped {n_flagged} values to [{lo:.2f}, {hi:.2f}]"
        out = Path(save) if save else Path(file).with_name(
            Path(file).stem + "_no_outliers.xlsx")
        cleaned.to_excel(out, index=False)
        print(f"\nAction taken: {action} ({note})")
        print(f"Wrote cleaned file: {out}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].hist(values, bins=40, color=SWD_GRAY_LIGHT,
                 edgecolor="white", linewidth=0.5)
    axes[0].axvline(lo, color=SWD_ACCENT, linestyle="--", linewidth=1.2)
    axes[0].axvline(hi, color=SWD_ACCENT, linestyle="--", linewidth=1.2)
    axes[0].set_title(f"{column}  --  {n_flagged} outliers", loc="left")
    axes[0].set_xlabel(column)
    strip_chart_junk(axes[0])

    sns.boxplot(x=values, ax=axes[1], color=SWD_GRAY_LIGHT,
                linecolor=SWD_GRAY_DARK, linewidth=1.2)
    axes[1].set_xlabel(column)
    axes[1].set_title("Box plot view", loc="left")
    strip_chart_junk(axes[1])

    fig.suptitle(title or f"Outliers in {column}",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_chart, suffix="_outliers")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Detect and handle outliers.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--method", default="iqr", choices=["iqr", "zscore"])
    p.add_argument("--threshold", type=float, default=None,
                   help="Default: 1.5 (iqr) or 3.0 (zscore)")
    p.add_argument("--action", default="report", choices=["report", "drop", "cap"])
    add_common_args(p)
    p.add_argument("--save-chart", dest="save_chart", default=None)
    args = p.parse_args()
    apply_common_args(args)
    run_outliers(args.file, args.column, args.method, args.threshold,
                 args.action, args.sheet, args.save, args.title, args.save_chart)
