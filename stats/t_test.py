# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
T-TEST  ("Are these two groups really different, or is it just noise?")

Compares the AVERAGE of a numeric column between two groups, and tells you
whether the difference is likely to be real or due to chance.

USAGE  (compare two groups in a 'group' column):
    python stats/t_test.py data/sample_students.xlsx --value FinalScore --group Passed

USAGE  (compare a column against a target number):
    python stats/t_test.py data.xlsx --value Score --mu 75
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _verdict(p, alpha=0.05):
    if p < alpha:
        return f"DIFFERENCE IS STATISTICALLY MEANINGFUL  (p = {p:.4f} < {alpha})"
    return f"No statistically meaningful difference  (p = {p:.4f} >= {alpha})"


def run_t_test(file, value, group=None, mu=None, alpha=0.05, sheet=None,
               title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, value)

    if mu is not None and group is None:
        x = df[value].dropna().astype(float).values
        t, p = stats.ttest_1samp(x, mu)
        banner(f"One-sample t-test: is the average of {value} different from {mu}?")
        print(f"Sample size:    {len(x)}")
        print(f"Sample mean:    {x.mean():.4f}")
        print(f"Target value:   {mu}")
        print(f"t = {t:+.3f}    p = {p:.4f}")
        print(f"\n{_verdict(p, alpha)}")
        return

    if group is None:
        sys.exit("ERROR: provide --group for a two-sample test, or --mu for a one-sample test.")

    require_columns(df, group)
    sub = df[[value, group]].dropna()
    groups = sub[group].unique()
    if len(groups) != 2:
        sys.exit(f"ERROR: {group} must have exactly 2 distinct values; found {len(groups)}.")

    g1, g2 = groups
    x1 = sub.loc[sub[group] == g1, value].astype(float).values
    x2 = sub.loc[sub[group] == g2, value].astype(float).values
    t, p = stats.ttest_ind(x1, x2, equal_var=False)   # Welch's t-test

    # Cohen's d
    sd_pooled = np.sqrt((x1.var(ddof=1) + x2.var(ddof=1)) / 2)
    cohen_d = (x1.mean() - x2.mean()) / sd_pooled if sd_pooled else 0
    effect_label = ("negligible" if abs(cohen_d) < 0.2 else
                    "small"      if abs(cohen_d) < 0.5 else
                    "medium"     if abs(cohen_d) < 0.8 else "large")

    banner(f"Two-sample t-test on {value} between {group} groups")
    print(f"{group} = {g1}:   n = {len(x1)}   mean = {x1.mean():.4f}   sd = {x1.std(ddof=1):.4f}")
    print(f"{group} = {g2}:   n = {len(x2)}   mean = {x2.mean():.4f}   sd = {x2.std(ddof=1):.4f}")
    print(f"\nDifference of means: {x1.mean() - x2.mean():+.4f}")
    print(f"t = {t:+.3f}    p = {p:.4f}")
    print(f"Effect size (Cohen's d): {cohen_d:+.3f}  ({effect_label})")
    print(f"\n{_verdict(p, alpha)}")

    fig, ax = plt.subplots()
    ax.hist(x1, bins=20, alpha=0.6, color=SWD_GRAY_LIGHT,
            label=f"{group} = {g1}", edgecolor="white", linewidth=0.5)
    ax.hist(x2, bins=20, alpha=0.7, color=SWD_ACCENT,
            label=f"{group} = {g2}", edgecolor="white", linewidth=0.5)
    ax.axvline(x1.mean(), color=SWD_GRAY_DARK, linestyle="--", linewidth=1)
    ax.axvline(x2.mean(), color=SWD_ACCENT, linestyle="--", linewidth=1.5)
    ax.set_xlabel(value)
    ax.set_ylabel("count")
    ax.set_title(title or f"Distribution of {value} by {group}  (p = {p:.4f})",
                 loc="left")
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ttest")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="T-test (one-sample or two-sample).")
    p.add_argument("file")
    p.add_argument("--value", required=True)
    p.add_argument("--group", default=None,
                   help="Categorical column with two values (two-sample test)")
    p.add_argument("--mu", type=float, default=None,
                   help="Target value (one-sample test against this number)")
    p.add_argument("--alpha", type=float, default=0.05,
                   help="Significance threshold (default: 0.05)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_t_test(args.file, args.value, args.group, args.mu, args.alpha,
               args.sheet, args.title, args.save_to)
