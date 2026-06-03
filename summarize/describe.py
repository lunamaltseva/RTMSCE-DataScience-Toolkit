# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ONE-CLICK DESCRIPTIVE REPORT

Run this on any .xlsx and get a plain-language report for every column:
  * For numbers:    count, missing, min, mean, median, max, std-dev
  * For text:       count, missing, unique values, most-common value
  * For dates:      range, span
  * Plus a chart showing missingness per column.

USAGE:
    python summarize/describe.py data.xlsx
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _is_datetime(series):
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    if series.dtype == object:
        sample = series.dropna().head(20)
        if not len(sample):
            return False
        try:
            pd.to_datetime(sample, errors="raise")
            return True
        except Exception:
            return False
    return False


def run_describe(file, sheet=None, title=None, save_to=None,
                 save_summary=False):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    n = len(df)

    banner(f"Summary of {Path(file).name}")
    print(f"Rows:    {n}")
    print(f"Columns: {len(df.columns)}")
    print(f"Memory:  ~{df.memory_usage(deep=True).sum() / 1024:.1f} KB")

    rows_for_xlsx = []
    for col in df.columns:
        s = df[col]
        missing = int(s.isna().sum())
        print(f"\n  Column: {col}  ({s.dtype})")
        print(f"    missing:  {missing}  ({missing / n:.0%})")
        if pd.api.types.is_numeric_dtype(s):
            stats = s.describe()
            print(f"    range:    {stats['min']:.4g}  to  {stats['max']:.4g}")
            print(f"    mean:     {stats['mean']:.4g}    median: {stats['50%']:.4g}    "
                  f"std-dev: {stats['std']:.4g}")
            rows_for_xlsx.append({
                "column": col, "type": "numeric", "missing": missing,
                "min": stats["min"], "max": stats["max"], "mean": stats["mean"],
                "median": stats["50%"], "std": stats["std"],
            })
        elif _is_datetime(s):
            dt = pd.to_datetime(s, errors="coerce")
            print(f"    range:    {dt.min()}  to  {dt.max()}")
            print(f"    span:     {(dt.max() - dt.min()).days} days")
            rows_for_xlsx.append({
                "column": col, "type": "date", "missing": missing,
                "min": str(dt.min()), "max": str(dt.max()),
            })
        else:
            n_unique = s.nunique(dropna=True)
            print(f"    unique:   {n_unique}")
            if n_unique > 0:
                vc = s.value_counts().head(5)
                print(f"    most common:")
                for val, cnt in vc.items():
                    print(f"      {val!s:<25}  {cnt}  ({cnt / n:.0%})")
            rows_for_xlsx.append({
                "column": col, "type": "text", "missing": missing,
                "unique": n_unique,
                "top": str(s.value_counts().index[0]) if n_unique else "",
            })

    if save_summary:
        out = Path(file).with_name(Path(file).stem + "_summary.xlsx")
        pd.DataFrame(rows_for_xlsx).to_excel(out, index=False)
        print(f"\nWrote summary table: {out}")

    # missingness chart
    miss = df.isna().sum()
    miss = miss[miss > 0].sort_values(ascending=True)
    if len(miss):
        fig, ax = plt.subplots(figsize=(9, max(3.5, 0.4 * len(miss) + 2)))
        ax.barh(miss.index.astype(str), miss.values, color=SWD_ACCENT,
                edgecolor="white", linewidth=0.5)
        for i, v in enumerate(miss.values):
            ax.text(v, i, f"  {v} ({v / n:.0%})", va="center", fontsize=9)
        ax.set_title(title or "Columns with missing values", loc="left")
        ax.set_xlabel("count of missing")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        strip_chart_junk(ax)
        plt.tight_layout()
        show_or_save(fig, file, save_to=save_to, suffix="_summary")
    else:
        print("\n(no missing values to chart)")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="One-click descriptive report.")
    p.add_argument("file")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save-summary", action="store_true",
                   help="Also write a tidy summary table as .xlsx")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_describe(args.file, args.sheet, args.title, args.save_to,
                 args.save_summary)
