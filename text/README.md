> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# text/

Basic analysis of a text column (survey answers, reviews, descriptions).

| Script | What it does |
|---|---|
| `word_frequency.py` | Top words and a bar chart. No extra dependencies. |
| `wordcloud_chart.py` | A word cloud. Needs `pip install wordcloud`. |
| `sentiment.py` | Score each row from -1 (negative) to +1 (positive). Needs `pip install vaderSentiment`. |
| `topic_modeling.py` | Discover hidden topics with LDA. Writes per-row topic probabilities. |

`sentiment.py` and `topic_modeling.py` also write an .xlsx with per-row labels so you can sort, filter, or chart by them.
