# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CHI-SQUARE TEST OF INDEPENDENCE  ("Are two categorical columns related?")

Tests whether knowing one category tells you anything about the other.
Example: is gender related to product preference? Region to satisfaction tier?

USAGE:
    python stats/chi_square.py data/sample_sales.xlsx --col1 Region --col2 Product
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_chi_square(file, col1, col2, alpha=0.05, sheet=None,
                   title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, col1, col2)
    table = pd.crosstab(df[col1], df[col2])

    chi2, p, dof, expected = stats.chi2_contingency(table)
    # Cramér's V (effect size)
    n = table.values.sum()
    cramers_v = (chi2 / (n * (min(table.shape) - 1))) ** 0.5
    effect = ("negligible" if cramers_v < 0.1 else
              "small"      if cramers_v < 0.3 else
              "medium"     if cramers_v < 0.5 else "large")

    banner(f"Chi-square: are {col1} and {col2} related?")
    print("Observed counts:")
    print(table.to_string())
    print("\nExpected counts (if there were NO relationship):")
    print(pd.DataFrame(expected, index=table.index,
                       columns=table.columns).round(1).to_string())
    print(f"\nchi^2 = {chi2:.3f}    df = {dof}    p = {p:.4f}")
    print(f"Effect size (Cramer's V): {cramers_v:.3f}  ({effect})")
    if p < alpha:
        print(f"\nThe two columns ARE related  (p < {alpha}).")
    else:
        print(f"\nNo evidence of a relationship  (p >= {alpha}).")

    fig, ax = plt.subplots(figsize=(max(7, len(table.columns)),
                                    max(4, 0.5 * len(table) + 2)))
    sns.heatmap(table, annot=True, fmt="d", cmap="Blues", ax=ax,
                linewidths=0.5, linecolor="white", cbar=False)
    ax.set_title(title or f"{col1} x {col2}  (chi^2 p = {p:.4f})", loc="left")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_chi2")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Chi-square test of independence.")
    p.add_argument("file")
    p.add_argument("--col1", required=True)
    p.add_argument("--col2", required=True)
    p.add_argument("--alpha", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_chi_square(args.file, args.col1, args.col2, args.alpha, args.sheet,
                   args.title, args.save_to)
