# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CORRELATION TEST  ("Do these two numbers move together, and is it real?")

Computes the linear (Pearson) and rank-based (Spearman) correlations between
two numeric columns, with a p-value telling you whether the result is likely
to be real or random.

  * Pearson    measures straight-line relationships.
  * Spearman   measures any monotonic relationship (use when data is skewed
               or has outliers).

USAGE:
    python stats/correlation_test.py data/sample_students.xlsx \\
        --x HoursStudied --y FinalScore
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _strength(r):
    a = abs(r)
    if a < 0.2:   return "negligible"
    if a < 0.4:   return "weak"
    if a < 0.6:   return "moderate"
    if a < 0.8:   return "strong"
    return "very strong"


def run_correlation(file, x, y, alpha=0.05, sheet=None,
                    title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, x, y)
    sub = df[[x, y]].dropna()
    if len(sub) < 3:
        sys.exit("ERROR: need at least 3 rows of complete data.")

    r_p, p_p = stats.pearsonr(sub[x], sub[y])
    r_s, p_s = stats.spearmanr(sub[x], sub[y])

    banner(f"Correlation between {x} and {y}")
    print(f"Pearson  (linear):   r = {r_p:+.3f}    p = {p_p:.4f}    "
          f"({_strength(r_p)})")
    print(f"Spearman (rank):     r = {r_s:+.3f}    p = {p_s:.4f}    "
          f"({_strength(r_s)})")
    direction = "positive (move together)" if r_p >= 0 else "negative (move opposite)"
    print(f"\nDirection: {direction}")
    if p_p < alpha:
        print(f"The relationship is statistically meaningful  (p < {alpha}).")
    else:
        print(f"No evidence of a real relationship  (p >= {alpha}).")

    fig, ax = plt.subplots()
    ax.scatter(sub[x], sub[y], color=SWD_ACCENT, alpha=0.65, s=40,
               edgecolor="white", linewidth=0.5)
    m, b = np.polyfit(sub[x], sub[y], 1)
    xs = np.linspace(sub[x].min(), sub[x].max(), 50)
    ax.plot(xs, m * xs + b, color=SWD_GRAY_DARK, linestyle="--", linewidth=1.5)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(title or f"r = {r_p:+.2f}  (p = {p_p:.4f})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_corr_test")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Correlation test (Pearson + Spearman).")
    p.add_argument("file")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--alpha", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_correlation(args.file, args.x, args.y, args.alpha, args.sheet,
                    args.title, args.save_to)
