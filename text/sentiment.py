# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SENTIMENT ANALYSIS

Scores each row of text from -1 (very negative) to +1 (very positive).
Uses VADER, a rule-based scorer designed for social-media style text.

NOTE: needs the 'vaderSentiment' library.  Install it once:
    pip install vaderSentiment

USAGE:
    python text/sentiment.py reviews.xlsx --column Review
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_ACCENT_ALT, SWD_GRAY_LIGHT, SWD_GRAY_DARK,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
)


def _bucket(score):
    if score >= 0.05:  return "positive"
    if score <= -0.05: return "negative"
    return "neutral"


def run_sentiment(file, column, sheet=None, save=None,
                  title=None, save_to=None):
    apply_swd_style()
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    except ImportError:
        sys.exit("ERROR: this script needs the 'vaderSentiment' library.\n"
                 "       Run:  pip install vaderSentiment")

    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    analyzer = SentimentIntensityAnalyzer()

    scores = df[column].fillna("").astype(str).apply(
        lambda t: analyzer.polarity_scores(t)["compound"])
    buckets = scores.apply(_bucket)

    banner(f"Sentiment of '{column}'")
    print(f"Mean compound score:  {scores.mean():+.3f}")
    print(f"Median compound score: {scores.median():+.3f}")
    print("\nBuckets:")
    print(buckets.value_counts().reindex(["positive", "neutral", "negative"]).fillna(0).astype(int).to_string())

    out_df = df.copy()
    out_df[column + "_sentiment_score"] = scores.round(3)
    out_df[column + "_sentiment"] = buckets
    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_sentiment.xlsx")
    out_df.to_excel(out, index=False)
    print(f"\nWrote labeled file: {out}")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax = axes[0]
    ax.hist(scores, bins=30, color=SWD_GRAY_LIGHT, edgecolor="white", linewidth=0.5)
    ax.axvline(0, color=SWD_GRAY_DARK, linestyle="--", linewidth=1)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("sentiment score (-1 = negative, +1 = positive)")
    ax.set_ylabel("count")
    ax.set_title("Distribution of sentiment", loc="left")
    strip_chart_junk(ax)

    ax = axes[1]
    counts = buckets.value_counts().reindex(["positive", "neutral", "negative"]).fillna(0)
    colors = [SWD_ACCENT, SWD_GRAY_LIGHT, SWD_ACCENT_ALT]
    ax.bar(counts.index, counts.values, color=colors,
           edgecolor="white", linewidth=0.5)
    for i, v in enumerate(counts.values):
        ax.text(i, v, f"{int(v)}", ha="center", va="bottom", fontsize=10,
                color=SWD_GRAY_DARK)
    ax.set_title("Buckets", loc="left")
    ax.tick_params(axis="x", length=0)
    strip_chart_junk(ax)

    fig.suptitle(title or f"Sentiment of {column}",
                 x=0.06, ha="left", fontsize=14, fontweight="bold")
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_sentiment")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Sentiment scoring (VADER).")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", default=None,
                   help="Path for the labeled output file")
    p.add_argument("--title", default=None)
    p.add_argument("--save-chart", dest="save_to", default=None)
    args = p.parse_args()
    run_sentiment(args.file, args.column, args.sheet, args.save,
                  args.title, args.save_to)
