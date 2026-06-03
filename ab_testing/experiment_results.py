# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
A/B TEST RESULTS  (proper analysis with confidence intervals)

Compares the control group to one or more variant groups.
Prints lift, 95% confidence interval, and a p-value.

Two flavors:
  * --metric proportion (counts of success / total)
  * --metric mean       (numeric column)

USAGE  (proportion -- file has one row per visitor, with a 0/1 success column):
    python ab_testing/experiment_results.py data.xlsx \\
        --metric proportion --group Variant --success Converted --control A

USAGE  (mean -- file has one row per visitor with a numeric metric):
    python ab_testing/experiment_results.py data.xlsx \\
        --metric mean --group Variant --value Revenue --control A
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_ACCENT_ALT, SWD_GRAY, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _proportion_test(s_c, n_c, s_v, n_v, alpha=0.05):
    p_c = s_c / n_c
    p_v = s_v / n_v
    diff = p_v - p_c
    se_diff = np.sqrt(p_c * (1 - p_c) / n_c + p_v * (1 - p_v) / n_v)
    z = diff / se_diff if se_diff else 0
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    margin = stats.norm.ppf(1 - alpha / 2) * se_diff
    return p_c, p_v, diff, (diff - margin, diff + margin), p_value


def _mean_test(x_c, x_v, alpha=0.05):
    diff = x_v.mean() - x_c.mean()
    t, p = stats.ttest_ind(x_v, x_c, equal_var=False)
    se = np.sqrt(x_c.var(ddof=1) / len(x_c) + x_v.var(ddof=1) / len(x_v))
    df = (se**4) / ((x_c.var(ddof=1) / len(x_c))**2 / (len(x_c) - 1)
                     + (x_v.var(ddof=1) / len(x_v))**2 / (len(x_v) - 1))
    margin = stats.t.ppf(1 - alpha / 2, df) * se
    return diff, (diff - margin, diff + margin), p


def run_experiment(file, group, control, metric="proportion",
                   success=None, value=None, alpha=0.05, sheet=None,
                   title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, group)
    if metric == "proportion":
        if not success:
            sys.exit("ERROR: --metric proportion needs --success")
        require_columns(df, success)
    else:
        if not value:
            sys.exit("ERROR: --metric mean needs --value")
        require_columns(df, value)

    groups = df[group].unique()
    if control not in groups:
        sys.exit(f"ERROR: control group '{control}' not found in {group} column.")
    variants = [g for g in groups if g != control]

    banner(f"A/B test on {group}  ({metric}, control = {control})")

    results = []
    if metric == "proportion":
        ctrl = df[df[group] == control][success].astype(int)
        for v in variants:
            var = df[df[group] == v][success].astype(int)
            p_c, p_v, diff, ci, p = _proportion_test(
                ctrl.sum(), len(ctrl), var.sum(), len(var), alpha)
            results.append((v, p_c, p_v, diff, ci, p))
            print(f"\n  Variant '{v}':")
            print(f"    Control rate:   {p_c:.4%}   ({ctrl.sum()}/{len(ctrl)})")
            print(f"    Variant rate:   {p_v:.4%}   ({var.sum()}/{len(var)})")
            print(f"    Absolute lift:  {diff:+.4%}   95% CI: [{ci[0]:+.4%}, {ci[1]:+.4%}]")
            rel = diff / p_c if p_c else 0
            print(f"    Relative lift:  {rel:+.2%}")
            print(f"    p-value:        {p:.4f}   "
                  f"{'<- SIGNIFICANT' if p < alpha else '(not significant)'}")
    else:
        ctrl = df[df[group] == control][value].astype(float).dropna()
        for v in variants:
            var = df[df[group] == v][value].astype(float).dropna()
            diff, ci, p = _mean_test(ctrl, var, alpha)
            results.append((v, ctrl.mean(), var.mean(), diff, ci, p))
            print(f"\n  Variant '{v}':")
            print(f"    Control mean:   {ctrl.mean():.4f}   (n={len(ctrl)})")
            print(f"    Variant mean:   {var.mean():.4f}   (n={len(var)})")
            print(f"    Absolute lift:  {diff:+.4f}   95% CI: [{ci[0]:+.4f}, {ci[1]:+.4f}]")
            print(f"    p-value:        {p:.4f}   "
                  f"{'<- SIGNIFICANT' if p < alpha else '(not significant)'}")

    fig, ax = plt.subplots(figsize=(9, max(3.5, 0.6 * len(results) + 2)))
    y_positions = np.arange(len(results))
    for y, (v, _, _, diff, ci, p) in zip(y_positions, results):
        color = SWD_ACCENT if p < alpha and diff > 0 else (
            SWD_ACCENT_ALT if p < alpha and diff < 0 else SWD_GRAY)
        ax.plot([ci[0], ci[1]], [y, y], color=color, linewidth=3, alpha=0.85)
        ax.scatter([diff], [y], color=color, s=100, zorder=5)
        marker = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < alpha else ""
        ax.text(ci[1], y, f"  p = {p:.4f} {marker}", va="center", fontsize=10,
                color=SWD_GRAY_DARK)
    ax.axvline(0, color=SWD_GRAY_DARK, linewidth=1, linestyle="--")
    ax.set_yticks(y_positions)
    ax.set_yticklabels([f"{v}  vs  {control}" for v, *_ in results])
    ax.set_xlabel("lift (95% confidence interval)")
    ax.set_title(title or f"A/B test results  ({metric})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_ab")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Analyze an A/B test from an .xlsx file.")
    p.add_argument("file")
    p.add_argument("--group", required=True,
                   help="Column with the variant labels (A/B/C/...)")
    p.add_argument("--control", required=True, help="Which value of --group is control")
    p.add_argument("--metric", default="proportion", choices=["proportion", "mean"])
    p.add_argument("--success", default=None,
                   help="Column with 0/1 success (for --metric proportion)")
    p.add_argument("--value", default=None,
                   help="Numeric column (for --metric mean)")
    p.add_argument("--alpha", type=float, default=0.05)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_experiment(args.file, args.group, args.control, args.metric,
                   args.success, args.value, args.alpha, args.sheet,
                   args.title, args.save_to)
