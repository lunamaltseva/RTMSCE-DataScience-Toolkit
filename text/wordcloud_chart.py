# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
WORD CLOUD

A visual word frequency chart. Bigger words appear more often in your text.

NOTE: needs the 'wordcloud' library.  Install it once:
    pip install wordcloud

USAGE:
    python text/wordcloud_chart.py reviews.xlsx --column Review
"""

import argparse
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)
from text.word_frequency import STOP_WORDS, tokenize  # noqa: E402


def run_wordcloud(file, column, sheet=None, max_words=120,
                  title=None, save_to=None):
    apply_swd_style()
    try:
        from wordcloud import WordCloud
    except ImportError:
        sys.exit("ERROR: this script needs the 'wordcloud' library.\n"
                 "       Run:  pip install wordcloud")

    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    text = " ".join(
        " ".join(tokenize(t)) for t in df[column].dropna().astype(str))
    if not text.strip():
        sys.exit("No text to plot.")

    banner(f"Word cloud from '{column}'")
    print(f"Total characters: {len(text)}")
    print(f"Distinct words considered: ~{len(set(text.split()))}")

    cloud = WordCloud(width=1200, height=700, background_color="white",
                      max_words=max_words, colormap="Blues",
                      stopwords=STOP_WORDS, collocations=False).generate(text)

    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.imshow(cloud, interpolation="bilinear")
    ax.axis("off")
    ax.set_title(title or f"Most common words in {column}", loc="left", pad=12)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_wordcloud")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Word cloud from a text column.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--max-words", type=int, default=120)
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_wordcloud(args.file, args.column, args.sheet, args.max_words,
                  args.title, args.save_to)
