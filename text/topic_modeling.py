# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
TOPIC MODELING  (Latent Dirichlet Allocation)

Discovers the hidden topics in a column of text. Each topic is a list of
words that tend to appear together; each document gets a mix of topics.

USAGE:
    python text/topic_modeling.py reviews.xlsx --column Review --topics 5
"""

import argparse
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_topics(file, column, n_topics=5, n_words=10, sheet=None,
               save=None, title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, column)
    texts = df[column].dropna().astype(str).tolist()
    if len(texts) < n_topics * 5:
        print(f"Warning: only {len(texts)} documents -- topics may be unreliable.")

    vec = CountVectorizer(stop_words="english", min_df=2, max_df=0.95)
    X = vec.fit_transform(texts)
    lda = LatentDirichletAllocation(n_components=n_topics, random_state=42,
                                    learning_method="batch").fit(X)

    feature_names = vec.get_feature_names_out()
    banner(f"Topics in '{column}'  (LDA, {n_topics} topics)")
    topic_words = []
    for i, comp in enumerate(lda.components_):
        top_idx = comp.argsort()[::-1][:n_words]
        words = [feature_names[j] for j in top_idx]
        topic_words.append(words)
        print(f"\n  Topic {i+1}: {', '.join(words)}")

    # Most likely topic per document
    doc_topics = lda.transform(X)
    df_out = df.dropna(subset=[column]).copy()
    df_out["TopTopic"] = doc_topics.argmax(axis=1) + 1
    for i in range(n_topics):
        df_out[f"P(topic_{i+1})"] = doc_topics[:, i].round(3)

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_topics.xlsx")
    df_out.to_excel(out, index=False)
    print(f"\nWrote per-document topic table: {out}")

    fig, ax = plt.subplots(figsize=(10, max(5, 0.5 * n_topics + 2)))
    for i, words in enumerate(topic_words):
        comp = lda.components_[i]
        top_idx = comp.argsort()[::-1][:n_words]
        weights = comp[top_idx]
        weights = weights / weights.sum()
        bottom = 0
        for w, word in zip(weights, words):
            ax.barh(i, w, left=bottom, color=SWD_MULTI[i % len(SWD_MULTI)],
                    edgecolor="white", alpha=0.85)
            ax.text(bottom + w / 2, i, word, ha="center", va="center",
                    fontsize=8, color="white", fontweight="bold")
            bottom += w
    ax.set_yticks(range(n_topics))
    ax.set_yticklabels([f"Topic {i+1}" for i in range(n_topics)])
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlabel("relative word importance within topic")
    ax.set_title(title or f"{n_topics} topics in {column}", loc="left")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(False)
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_topics")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="LDA topic modeling on a text column.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--topics", dest="n_topics", type=int, default=5)
    p.add_argument("--words", dest="n_words", type=int, default=10)
    add_common_args(p)
    p.add_argument("--save-chart", dest="save_to", default=None)
    args = p.parse_args()
    apply_common_args(args)
    run_topics(args.file, args.column, args.n_topics, args.n_words,
               args.sheet, args.save, args.title, args.save_to)
