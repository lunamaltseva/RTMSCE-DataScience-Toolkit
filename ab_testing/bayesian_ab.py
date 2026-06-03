# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
BAYESIAN A/B TEST  ("What's the probability B beats A?")

Frequentist tests answer "if there's no difference, how unusual is this
data?" Bayesian tests answer the question business people actually ask:
"how likely is it that B is better than A, and by how much?"

For conversion rates we use a Beta(1,1) prior, which is uniform: before
seeing data we believe every conversion rate is equally likely.

USAGE  (conversion rates):
    python ab_testing/bayesian_ab.py data.xlsx \\
        --group Variant --success Converted --control A

USAGE  (one-shot, pass counts):
    python ab_testing/bayesian_ab.py --counts 1000 100 1000 130 --names A B
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def _bayesian_compare(s_c, n_c, s_v, n_v, n_samples=200000, seed=42):
    rng = np.random.default_rng(seed)
    a = rng.beta(1 + s_c, 1 + n_c - s_c, n_samples)
    b = rng.beta(1 + s_v, 1 + n_v - s_v, n_samples)
    diff = b - a
    return a, b, diff


def run_bayesian(file=None, group=None, control=None, success=None,
                 counts=None, names=None, sheet=None, n_samples=200000,
                 title=None, save_to=None):
    apply_swd_style()
    if counts:
        if len(counts) % 2:
            sys.exit("ERROR: --counts needs pairs of  n, successes")
        groups = [(names[i] if names and i < len(names) else f"Group {i}",
                   int(counts[2 * i]), int(counts[2 * i + 1]))
                  for i in range(len(counts) // 2)]
    else:
        if not (file and group and control and success):
            sys.exit("ERROR: provide --counts, or (file + --group + --control + --success)")
        df = load_table(file, sheet=sheet)
        require_columns(df, group, success)
        groups = []
        for g in df[group].unique():
            sub = df[df[group] == g][success].astype(int)
            groups.append((g, len(sub), sub.sum()))
        # control first
        groups.sort(key=lambda t: 0 if t[0] == control else 1)

    name_c, n_c, s_c = groups[0]
    banner(f"Bayesian A/B test  (control = {name_c})")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    x = np.linspace(0, 1, 400)
    pdf_c = stats.beta.pdf(x, 1 + s_c, 1 + n_c - s_c)
    ax.plot(x, pdf_c, color=SWD_GRAY, linewidth=2, label=f"{name_c}  ({s_c}/{n_c})")
    ax.fill_between(x, pdf_c, color=SWD_GRAY, alpha=0.2)

    results = []
    for name_v, n_v, s_v in groups[1:]:
        a, b, diff = _bayesian_compare(s_c, n_c, s_v, n_v, n_samples)
        p_b_better = float((diff > 0).mean())
        ci_lo, ci_hi = np.quantile(diff, [0.025, 0.975])
        rel_lift = b.mean() / a.mean() - 1
        results.append((name_v, n_v, s_v, p_b_better, diff, ci_lo, ci_hi))
        print(f"\n  {name_v}  vs  {name_c}:")
        print(f"    {name_c}: {s_c}/{n_c} = {s_c/n_c:.4%}")
        print(f"    {name_v}: {s_v}/{n_v} = {s_v/n_v:.4%}")
        print(f"    P({name_v} > {name_c}) = {p_b_better:.1%}")
        print(f"    95% credible interval for lift: [{ci_lo:+.4%}, {ci_hi:+.4%}]")
        print(f"    Posterior mean relative lift:   {rel_lift:+.2%}")

        pdf_v = stats.beta.pdf(x, 1 + s_v, 1 + n_v - s_v)
        ax.plot(x, pdf_v, color=SWD_ACCENT, linewidth=2.5,
                label=f"{name_v}  ({s_v}/{n_v})")
        ax.fill_between(x, pdf_v, color=SWD_ACCENT, alpha=0.25)

    ax.set_xlabel("conversion rate")
    ax.set_ylabel("posterior density")
    ax.set_title("Posterior distributions", loc="left")
    ax.legend(loc="best", frameon=False)
    strip_chart_junk(ax)

    ax = axes[1]
    if results:
        # show the first variant's diff distribution
        _, _, _, p_better, diff_samples, _, _ = results[0]
        ax.hist(diff_samples, bins=60, color=SWD_ACCENT, alpha=0.85,
                edgecolor="white", linewidth=0.4)
        ax.axvline(0, color=SWD_GRAY, linewidth=1, linestyle="--")
        ax.set_xlabel(f"lift  ({results[0][0]} - {name_c})")
        ax.set_ylabel("posterior samples")
        ax.set_title(f"P({results[0][0]} > {name_c}) = {p_better:.1%}", loc="left")
    strip_chart_junk(ax)

    fig.suptitle(title or "Bayesian A/B test",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file or Path.cwd() / "bayesian_ab.xlsx",
                 save_to=save_to, suffix="_bayes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bayesian A/B test for conversion rates.")
    p.add_argument("file", nargs="?", default=None)
    p.add_argument("--group", default=None)
    p.add_argument("--control", default=None)
    p.add_argument("--success", default=None)
    p.add_argument("--counts", nargs="+", type=int, default=None,
                   help="Pairs of n successes, repeated per group "
                        "(e.g. 1000 100 1000 130 means group1: 100/1000, group2: 130/1000)")
    p.add_argument("--names", nargs="+", default=None,
                   help="Names matching --counts pairs")
    p.add_argument("--samples", dest="n_samples", type=int, default=200000)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_bayesian(args.file, args.group, args.control, args.success,
                 args.counts, args.names, args.sheet, args.n_samples,
                 args.title, args.save_to)
