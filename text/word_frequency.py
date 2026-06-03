# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
WORD FREQUENCY

Count the most common words in a text column and chart them.
Strips simple punctuation and a small list of common "stop" words.

USAGE:
    python text/word_frequency.py reviews.xlsx --column Review --top 25
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT,
    apply_swd_style, strip_chart_junk, gray_with_one_highlight,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


STOP_WORDS = set("""
the a an and or but if then so of in on at to for from by with as is are was
were be been being have has had do does did this that these those it its
i you he she we they them us our your his her their my me i'm you're we're
not no yes can will would should could may might just very too also more
about into over under than which who whom whose what when where why how
""".split())


def tokenize(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9'\s]", " ", text)
    return [t for t in text.split() if t not in STOP_WORDS and len(t) > 1]


def run_word_freq(file, column, top=25, sheet=None, extra_stop=None,
                  min_len=2, title=None, save_to=None, save_csv=False):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    stop = set(STOP_WORDS)
    if extra_stop:
        stop.update(w.lower() for w in extra_stop)

    counter = Counter()
    for text in df[column].dropna():
        for tok in tokenize(text):
            if tok not in stop and len(tok) >= min_len:
                counter[tok] += 1

    banner(f"Top {top} words in '{column}'")
    if not counter:
        sys.exit("No words found.")
    most_common = counter.most_common(top)
    for word, n in most_common:
        print(f"  {word:<20}  {n}")
    print(f"\nTotal distinct words: {len(counter)}")

    if save_csv:
        import pandas as pd
        out = Path(file).with_name(Path(file).stem + "_word_freq.xlsx")
        pd.DataFrame(counter.most_common(), columns=["word", "count"]).to_excel(out, index=False)
        print(f"Wrote frequency table: {out}")

    words = [w for w, _ in most_common][::-1]
    counts = [c for _, c in most_common][::-1]
    fig, ax = plt.subplots(figsize=(9, max(4, 0.35 * len(words) + 2)))
    colors = gray_with_one_highlight(len(words), len(words) - 1,
                                     accent=SWD_ACCENT, base=SWD_GRAY_LIGHT)
    ax.barh(words, counts, color=colors, edgecolor="white", linewidth=0.5)
    for i, c in enumerate(counts):
        ax.text(c, i, f"  {c}", va="center", fontsize=9)
    ax.set_title(title or f"Top {top} words in {column}", loc="left")
    ax.set_xlabel("count")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_word_freq")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Word frequency in a text column.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--top", type=int, default=25)
    p.add_argument("--extra-stop", nargs="+", default=None,
                   help="Extra words to ignore")
    p.add_argument("--min-len", type=int, default=2)
    p.add_argument("--save-csv", action="store_true",
                   help="Also write the full word-count table as .xlsx")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_word_freq(args.file, args.column, args.top, args.sheet,
                  args.extra_stop, args.min_len, args.title, args.save_to,
                  args.save_csv)
