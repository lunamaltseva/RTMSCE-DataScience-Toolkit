# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
A/B TEST POWER ANALYSIS  ("How big a sample do I need?")

Plan an experiment before you run it. Tells you the per-group sample size
needed to detect a given difference with reasonable confidence.

Two flavors:
  * --metric proportion  for click-through / conversion rates (0-1)
  * --metric mean        for continuous metrics (revenue, time-on-page)

USAGE  (proportion):
    python ab_testing/power_analysis.py --metric proportion \\
        --baseline 0.10 --lift 0.02

USAGE  (mean):
    python ab_testing/power_analysis.py --metric mean \\
        --baseline 50 --lift 5 --sd 20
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
    apply_swd_style, strip_chart_junk, banner,
)


def _required_n_proportion(p1, p2, alpha=0.05, power=0.8):
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    pbar = (p1 + p2) / 2
    diff = abs(p2 - p1)
    n = ((z_a * np.sqrt(2 * pbar * (1 - pbar))
          + z_b * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) / diff) ** 2
    return int(np.ceil(n))


def _required_n_mean(mu_diff, sd, alpha=0.05, power=0.8):
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    n = ((z_a + z_b) * sd / mu_diff) ** 2 * 2 / 2
    return int(np.ceil(n))


def run_power(metric, baseline, lift, sd=None, alpha=0.05, power=0.8):
    apply_swd_style()
    banner(f"A/B test power analysis  ({metric})")

    if metric == "proportion":
        p1, p2 = float(baseline), float(baseline) + float(lift)
        n = _required_n_proportion(p1, p2, alpha, power)
        relative = lift / baseline if baseline else 0
        print(f"Baseline conversion rate:  {p1:.3%}")
        print(f"Target conversion rate:    {p2:.3%}  (+{lift*100:.2f} pts, "
              f"+{relative:.1%} relative)")
    else:
        if sd is None:
            sys.exit("ERROR: --metric mean requires --sd (the standard deviation).")
        p1, p2 = float(baseline), float(baseline) + float(lift)
        n = _required_n_mean(abs(lift), float(sd), alpha, power)
        print(f"Baseline mean:  {p1}")
        print(f"Target mean:    {p2}    (delta = {lift})")
        print(f"Standard deviation: {sd}")

    print(f"Significance (alpha): {alpha}")
    print(f"Power (1 - beta):     {power}")
    print(f"\nRequired sample size PER GROUP:  {n:,}")
    print(f"Total across both arms:          {2*n:,}")

    # Sensitivity plot: how sample size grows as the detectable lift shrinks
    if metric == "proportion":
        lifts = np.linspace(max(0.001, abs(lift) / 4), abs(lift) * 2, 40)
        ns = [_required_n_proportion(baseline, baseline + l, alpha, power) for l in lifts]
        xlabel = "lift (absolute, percentage points)"
        x_plot = lifts * 100
        marker_x = lift * 100
    else:
        lifts = np.linspace(max(1e-6, abs(lift) / 4), abs(lift) * 2, 40)
        ns = [_required_n_mean(l, sd, alpha, power) for l in lifts]
        xlabel = "lift (absolute units)"
        x_plot = lifts
        marker_x = lift

    fig, ax = plt.subplots()
    ax.plot(x_plot, ns, color=SWD_GRAY_DARK, linewidth=2)
    ax.scatter([marker_x], [n], color=SWD_ACCENT, s=80, zorder=5)
    ax.annotate(f"  n = {n:,}", xy=(marker_x, n), color=SWD_ACCENT,
                fontweight="bold", va="center")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("required sample size per group")
    ax.set_yscale("log")
    ax.set_title(f"Sample size vs. detectable lift  ({metric})", loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    out = Path.cwd() / f"ab_power_{metric}.png"
    fig.savefig(out)
    print(f"\nSaved sensitivity chart to: {out}")
    try:
        plt.show()
    except Exception:
        pass


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="A/B test sample-size / power planning.")
    p.add_argument("--metric", required=True, choices=["proportion", "mean"])
    p.add_argument("--baseline", type=float, required=True,
                   help="Baseline rate (0-1) or baseline mean")
    p.add_argument("--lift", type=float, required=True,
                   help="Difference you want to detect (absolute)")
    p.add_argument("--sd", type=float, default=None,
                   help="Standard deviation (only for --metric mean)")
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--power", type=float, default=0.8)
    args = p.parse_args()
    run_power(args.metric, args.baseline, args.lift, args.sd,
              args.alpha, args.power)
