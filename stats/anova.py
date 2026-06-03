# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
ONE-WAY ANOVA  ("Are these THREE OR MORE groups different?")

Like a t-test, but for 3+ groups. If the p-value is small, at least one
group's mean is meaningfully different from the others. The post-hoc table
shows which specific pairs differ.

USAGE:
    python stats/anova.py data/sample_sales.xlsx --value Revenue --group Region
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from itertools import combinations
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_anova(file, value, group, alpha=0.05, sheet=None,
              title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, value, group)
    sub = df[[value, group]].dropna()
    groups = sub[group].unique()
    if len(groups) < 2:
        sys.exit(f"ERROR: need at least 2 groups in '{group}'.")
    samples = [sub.loc[sub[group] == g, value].astype(float).values for g in groups]
    f_stat, p = stats.f_oneway(*samples)

    banner(f"ANOVA: does {value} differ across {group}?")
    print(f"{'group':<20} {'n':>6} {'mean':>12} {'sd':>10}")
    for g, x in zip(groups, samples):
        print(f"{g!s:<20} {len(x):>6} {x.mean():>12.4f} {x.std(ddof=1):>10.4f}")
    print(f"\nF = {f_stat:.3f}    p = {p:.4f}")
    if p < alpha:
        print(f"At least one group is meaningfully different  (p < {alpha}).")
    else:
        print(f"No meaningful difference across groups  (p >= {alpha}).")

    # Pairwise t-tests with Bonferroni correction
    if p < alpha and len(groups) > 2:
        print("\nWhich pairs differ?  (pairwise t-tests, Bonferroni-corrected)")
        n_comp = len(groups) * (len(groups) - 1) // 2
        for (i, gi), (j, gj) in combinations(enumerate(groups), 2):
            t, pij = stats.ttest_ind(samples[i], samples[j], equal_var=False)
            pij_adj = min(pij * n_comp, 1.0)
            mark = "  <-- different" if pij_adj < alpha else ""
            print(f"  {gi!s:<12} vs {gj!s:<12}   p_adj = {pij_adj:.4f}{mark}")

    fig, ax = plt.subplots()
    sns.boxplot(data=sub, x=group, y=value, ax=ax,
                color=SWD_GRAY_LIGHT, linecolor="#3F3F3F", linewidth=1.2)
    ax.set_title(title or f"{value} by {group}  (ANOVA p = {p:.4f})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_anova")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="One-way ANOVA.")
    p.add_argument("file")
    p.add_argument("--value", required=True)
    p.add_argument("--group", required=True)
    p.add_argument("--alpha", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_anova(args.file, args.value, args.group, args.alpha, args.sheet,
              args.title, args.save_to)
