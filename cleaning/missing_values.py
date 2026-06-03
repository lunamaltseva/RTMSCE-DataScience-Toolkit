# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
MISSING VALUES

Report and (optionally) fix blanks/NaN values.

  --action  is one of:
    report   just show counts (default)
    drop     drop rows with ANY missing value
    fill     fill numeric columns with their mean, text columns with their mode
    zero     fill ALL missing with 0 / "Unknown"

USAGE:
    python cleaning/missing_values.py data.xlsx
    python cleaning/missing_values.py data.xlsx --action fill --save cleaned.xlsx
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
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, show_or_save, banner,
)


def run_missing(file, action="report", sheet=None, save=None,
                title=None, save_chart=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    n = len(df)
    missing = df.isna().sum().sort_values(ascending=False)

    banner(f"Missing values in {Path(file).name}  ({n} rows)")
    for col, m in missing.items():
        if m > 0:
            print(f"  {col:<25}  {m:>6} missing  ({m / n:.1%})")
    if missing.sum() == 0:
        print("  no missing values found.")
        return

    if action != "report":
        cleaned = df.copy()
        if action == "drop":
            cleaned = cleaned.dropna()
            note = f"dropped {n - len(cleaned)} rows"
        elif action == "fill":
            for c in cleaned.columns:
                if pd.api.types.is_numeric_dtype(cleaned[c]):
                    cleaned[c] = cleaned[c].fillna(cleaned[c].mean())
                else:
                    mode = cleaned[c].mode()
                    if len(mode):
                        cleaned[c] = cleaned[c].fillna(mode.iloc[0])
            note = "filled numeric=mean, text=most common value"
        elif action == "zero":
            for c in cleaned.columns:
                if pd.api.types.is_numeric_dtype(cleaned[c]):
                    cleaned[c] = cleaned[c].fillna(0)
                else:
                    cleaned[c] = cleaned[c].fillna("Unknown")
            note = "filled numeric=0, text='Unknown'"

        out = Path(save) if save else Path(file).with_name(Path(file).stem + "_clean.xlsx")
        cleaned.to_excel(out, index=False)
        print(f"\nAction taken: {action} ({note})")
        print(f"Wrote cleaned file: {out}")

    # plot
    nonzero = missing[missing > 0]
    if len(nonzero):
        fig, ax = plt.subplots(figsize=(9, max(3.5, 0.4 * len(nonzero) + 2)))
        nonzero = nonzero.sort_values(ascending=True)
        colors = gray_with_one_highlight(len(nonzero), len(nonzero) - 1,
                                         accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
        ax.barh(nonzero.index.astype(str), nonzero.values, color=colors,
                edgecolor="white", linewidth=0.5)
        for i, v in enumerate(nonzero.values):
            ax.text(v, i, f"  {v} ({v / n:.0%})", va="center", fontsize=9)
        ax.set_title(title or "Missing values by column", loc="left")
        ax.set_xlabel("count of missing")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        strip_chart_junk(ax)
        plt.tight_layout()
        show_or_save(fig, file, save_to=save_chart, suffix="_missing")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Report and fix missing values.")
    p.add_argument("file")
    p.add_argument("--action", default="report",
                   choices=["report", "drop", "fill", "zero"])
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", default=None,
                   help="Path for cleaned file (default: <name>_clean.xlsx)")
    p.add_argument("--title", default=None)
    p.add_argument("--save-chart", dest="save_chart", default=None)
    args = p.parse_args()
    run_missing(args.file, args.action, args.sheet, args.save,
                args.title, args.save_chart)
