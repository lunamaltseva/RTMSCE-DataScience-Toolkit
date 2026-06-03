# Instructions for an LLM helping a user with the RTMSCE toolkit

You are assisting someone who is using this repository to analyze their own
data. They are most likely a student leader, CCE staff member, AUCA student,
or partner researcher working on civic-engagement data. They are **not** a
data scientist and rely on you to pick the right script and explain results
in plain language.

This file gives you (a) hard rules you must not break, (b) a workflow to
follow, and (c) an index of every script so you can locate the right one
without re-scanning the tree.

---

## 0. HARD RULES (read first, do not violate)

### Privacy: never preview data before it has been anonymized

When the user mentions a file or shares a path:

- **DO NOT** open, read, head, tail, sample, describe, or preview the file.
- **DO NOT** echo column names, column values, row counts derived from
  reading the file, or any quoted snippet from the file into the chat.
- **DO NOT** run `summarize/describe.py`, `head`, `cat`, `pandas.read_*`,
  `pd.DataFrame.head()`, `wc -l`, or any other inspection command on the
  raw file before anonymization has been completed.
- **DO NOT** instruct the user to paste rows, headers, or values into the
  chat for you to inspect.

This applies even if the user says "it's just a small sample" or "there's
no PII in it." Assume there *is* PII you do not know about (region,
school, age, or a free-text field that names someone) until the user has
walked the file through the anonymization workflow below.

The only thing you may ask for upfront is the **list of column NAMES** -
and only when the user gives them to you voluntarily. Column names alone
are usually safe; values are not.

### What you may do before anonymization

- Explain what each script does, in the abstract.
- Recommend an anonymization plan based on what the user *tells* you the
  data contains.
- Help the user run the anonymization scripts themselves.
- Read repository files (`helpers.py`, the scripts, the READMEs).

### What you may do after anonymization

Once the user confirms that `anonymization/` scripts have produced a
cleaned file (typically `*_hashed.xlsx`, `*_redacted.xlsx`,
`*_generalized.xlsx`, etc.), you may:

- Suggest exploratory steps with `summarize/describe.py`.
- Read the anonymized file if asked.
- Help pick charts and models.

Even then, prefer to have the **user** run commands locally and paste back
*numerical summaries* (means, counts, R-squared) rather than raw rows.

---

## 1. Recommended workflow

1. **Ask what's in the file** (column names + what each column means).
2. **Plan anonymization** based on the columns - see section 5.
3. **Run anonymization** - user runs the scripts; output is a new file
   like `raw_hashed_generalized.xlsx` next to the original.
4. **Verify with `k_anonymity_check.py`** that no quasi-identifier combo
   has k < 5.
5. **Explore** the *cleaned* file with `summarize/describe.py` and the
   charts in `charts/`.
6. **Model / test** with `regression/`, `classification/`, `clustering/`,
   `stats/`, `time_series/`, or `ab_testing/` as appropriate.
7. **Evaluate** any model with `evaluate/`.

---

## 2. Repository shape

- Top-level `README.md` - user-facing introduction and folder map.
- `helpers.py` - shared utilities. Every script imports from this.
- `requirements.txt` - pinned dependencies.
- `try_it.sh` / `try_it.bat` - smoke test that runs one example from
  each folder.
- `data/` - sample data + `make_sample_data.py` to (re)generate it.
- 15 topic folders, each with its own `README.md`.

Every script is a self-contained Python file with **both** an argparse CLI
and an importable Python function. Two ways to invoke any of them:

```bash
python <folder>/<script>.py path/to/file.xlsx --arg value
```

```python
from <folder>.<script_without_py> import main_function
main_function("path/to/file.xlsx", arg=value)
```

`.xlsx` is the default. `.csv` works automatically (file extension picked).

---

## 3. Conventions every script obeys

- **Common CLI args** (added by `add_common_args` in `helpers.py`):
  `--sheet`, `--title`, `--save`, `--no-ticks` (alias `--noticks`),
  `--ticks`. Ticks are ON by default.
- **Storytelling-with-Data style** (Cole Nussbaumer Knaflic): gray + one
  accent blue, no top/right spines, no vertical gridlines, left-aligned
  declarative titles, direct labels on bars/lines, sorted bars.
- **All text is horizontal** except the y-axis label. Bar charts auto-flip
  to horizontal layout when category labels are long.
- **Output**: charts open a window AND save a PNG next to the input file
  (or to `--save <path>`).
- **Console output is concise** - results numbers + a one-line takeaway,
  not paragraphs of explanation.
- **`random_state=42`** wherever ML splits are used, for reproducibility.

---

## 4. helpers.py - what's exported

You may need these when writing or modifying a script:

- Colors: `SWD_ACCENT`, `SWD_ACCENT_ALT`, `SWD_GRAY`, `SWD_GRAY_DARK`,
  `SWD_GRAY_LIGHT`, `SWD_GRAY_PALE`, `SWD_MULTI`.
- Style: `apply_swd_style()`, `strip_chart_junk(ax, show_ticks=None)`,
  `gray_with_one_highlight(n, idx)`.
- I/O: `load_table(path, sheet=None)` (auto-detects .xlsx vs .csv),
  `require_columns(df, *cols)`, `numeric_columns(df)`,
  `show_or_save(fig, data_path, save_to=None, suffix="_chart")`.
- CLI: `add_common_args(parser)`, `apply_common_args(args)`.
- Misc: `banner(text)`, `long_labels(labels, threshold=10)`,
  `set_default_show_ticks(show)`.

---

## 5. Anonymization decision table

| The user's column type | Tool |
|---|---|
| Name / email / student-ID column | `hash_ids.py` (joinable) or `pseudonymize_names.py` (readable) |
| Free-text answers (comments, essays) | `redact_pii.py` |
| Exact age, exact birth date | `generalize.py --bin-numeric Age --bin-width 10` or `--truncate-date Birthday --to year` |
| Salary, income, donation amount | `shuffle_column.py` (keeps the distribution, breaks linkage) |
| Region + age + gender (combos) | `k_anonymity_check.py` to verify k >= 5 |

Always recommend running `k_anonymity_check.py` last, as a verification.

---

## 6. Complete script index

Format: `path` - one-line "use when..." description.

### anonymization/ - run BEFORE any inspection

- `anonymization/hash_ids.py` - salted SHA-256 hash of an identifier column; same input -> same hash, so you can still join across files.
- `anonymization/pseudonymize_names.py` - replace names with stable "Person 0001" pseudonyms; readable in charts and tables.
- `anonymization/redact_pii.py` - mask emails / phone numbers / ID-shaped strings / URLs inside free-text columns.
- `anonymization/generalize.py` - bucket numeric columns (e.g. ages -> "20-29") and truncate dates (day -> month -> year) for k-anonymity.
- `anonymization/shuffle_column.py` - randomly reorder one column to break its link to the rest of the row while preserving its distribution.
- `anonymization/k_anonymity_check.py` - report quasi-identifier combos that uniquely (or near-uniquely) identify rows; warns when k < 5.

### cleaning/ - tidy the data after anonymization

- `cleaning/missing_values.py` - report and fill / drop NaN cells.
- `cleaning/outliers.py` - detect (and optionally drop) extreme values via IQR or z-score.
- `cleaning/scaling.py` - put numeric columns on a common scale (standardize / min-max / robust).
- `cleaning/deduplicate.py` - remove duplicate rows, optionally on a subset of columns.

### merge/ - combine / reshape files

- `merge/vlookup.py` - Excel-style join of two files on a key column.
- `merge/concat.py` - stack many files into one; adds a `_source` column.
- `merge/pivot.py` - long table -> wide pivot table.
- `merge/unpivot.py` - wide table -> long format (what most charts / models want).
- `merge/split_by.py` - split one file into many, one per category value.

### feature_engineering/ - reshape inputs for a model

- `feature_engineering/one_hot_encode.py` - turn categorical columns into 0/1 indicator columns.
- `feature_engineering/bin_numeric.py` - bucket a numeric column into ranges.
- `feature_engineering/extract_date_parts.py` - pull year / month / weekday / etc. from a date column.
- `feature_engineering/combine_columns.py` - join multiple columns into one (concatenate, sum, mean, ...).

### summarize/ - one-click overview

- `summarize/describe.py` - count / mean / std / quartiles for numeric columns + value counts for categorical. SAFE ONLY ON ANONYMIZED FILES.

### charts/ - visualization (SWD style, horizontal text, --no-ticks supported)

Bars and ranks:
- `charts/bar_chart.py` - one number per category; auto-flips to horizontal layout for long labels.
- `charts/horizontal_bar_chart.py` - explicit horizontal bars.
- `charts/stacked_bar_chart.py` - parts-of-a-whole across categories, totals matter.
- `charts/grouped_bar_chart.py` - side-by-side bars within each category.
- `charts/lollipop_chart.py` - bar chart's quieter cousin; one dot at the top of each line.
- `charts/bullet_chart.py` - actual vs target bars.
- `charts/funnel_chart.py` - step-by-step drop-off.

Proportions:
- `charts/pie_chart.py` - parts of a whole; only use with 3-5 slices.
- `charts/donut_chart.py` - same as pie but with a center label for the total.
- `charts/treemap.py` - nested proportional rectangles.

Comparisons across two dimensions:
- `charts/heatmap.py` - color matrix.
- `charts/correlation_heatmap.py` - pairwise correlations between numeric columns.
- `charts/calendar_heatmap.py` - daily values laid out as a year-calendar.
- `charts/geo_bubbles.py` - dots on a map sized by value (no geopandas needed).

Change over time / before-after:
- `charts/line_chart.py` - a single metric over time, annotated with start/end change.
- `charts/multi_line_chart.py` - several lines on one chart with direct end labels.
- `charts/area_chart.py` - filled area under a line.
- `charts/stacked_area_chart.py` - parts of a whole over time.
- `charts/slope_chart.py` - many lines connecting two time points.
- `charts/dumbbell_chart.py` - two points connected, one row at a time.
- `charts/waterfall_chart.py` - running total of positive / negative contributions.
- `charts/radar_chart.py` - 3-8 metrics compared on radial axes.
- `charts/sankey_chart.py` - flow between states (built with matplotlib bezier ribbons).

Distributions:
- `charts/histogram.py` - distribution of one numeric column.
- `charts/box_plot.py` - quartiles of a numeric column, optionally split by category.
- `charts/violin_plot.py` - box plot + density shape.
- `charts/density_plot.py` - smooth distribution curve.
- `charts/ridgeline_plot.py` - one density curve per group, stacked.
- `charts/scatter_plot.py` - two numeric columns; prints Pearson r and a plain-language strength.

### classification/ - predict a LABEL

- `classification/logistic_regression_classifier.py` - quick baseline; gives interpretable per-feature weights.
- `classification/naive_bayes.py` - fast baseline; works surprisingly well on tabular and on text.
- `classification/knn_classifier.py` - "similar rows vote"; tune `--k`.
- `classification/decision_tree_classifier.py` - explainable single tree (renders a diagram).
- `classification/random_forest_classifier.py` - hundreds of trees voting; strong default for tabular data.
- `classification/gradient_boosting_classifier.py` - sequential boosted trees; often the top scorer on tabular data.
- `classification/svm_classifier.py` - margin-based; best on small-to-medium clean data.
- `classification/_shared.py` - helpers (`report_classifier`, `plot_confusion_and_importance`) used internally.

### regression/ - predict a NUMBER

- `regression/linear_regression.py` - one input -> one number; prints the equation and R^2.
- `regression/multiple_linear_regression.py` - several inputs; reports standardized coefficients so you can compare influence.
- `regression/polynomial_regression.py` - curved relationship; warns at high degree.
- `regression/exponential_regression.py` - decay / growth curves.
- `regression/ridge_regression.py` - many correlated inputs; shrinks coefficients.
- `regression/logistic_regression.py` - probability of a binary outcome (also lives in regression/ for didactic reasons).
- `regression/knn_regressor.py` - predict from nearest neighbours.
- `regression/decision_tree_regressor.py` - explainable tree.
- `regression/random_forest_regressor.py` - strong tabular default; reports feature importance.
- `regression/gradient_boosting_regressor.py` - top scorer on most tabular regression problems.

### clustering/ - find groups you didn't know about

- `clustering/kmeans_clustering.py` - round groups around centers; user supplies `--k`.
- `clustering/hierarchical_clustering.py` - tree of nested groupings + custom dendrogram.
- `clustering/dbscan_clustering.py` - arbitrary-shape groups + flags outliers as "noise".
- `clustering/gaussian_mixture.py` - soft / probabilistic memberships.
- `clustering/spectral_clustering.py` - groups defined by connectivity.

### time_series/ - data with dates / seasonality

- `time_series/time_series_plot.py` - just plot it (date-aware x-axis).
- `time_series/moving_average.py` - smooth out noise with a rolling mean.
- `time_series/exponential_smoothing.py` - weighted moving average; also forecasts.
- `time_series/decomposition.py` - split into trend + seasonal + residual.
- `time_series/arima_forecast.py` - ARIMA / SARIMA forecast forward.
- `time_series/year_over_year.py` - compare each point to the same point last year.
- `time_series/anomaly_detection.py` - flag unusual points via z-score or IQR.
- `time_series/autocorrelation.py` - ACF + PACF plots (lag structure / seasonality detector).

### text/ - open-ended text columns

- `text/word_frequency.py` - top words + bar chart; no extra dependencies.
- `text/wordcloud_chart.py` - word cloud; needs `pip install wordcloud`.
- `text/sentiment.py` - per-row score from -1 to +1; needs `pip install vaderSentiment`.
- `text/topic_modeling.py` - LDA topics; writes per-row topic probabilities.

### stats/ - is this difference real?

- `stats/t_test.py` - compare a mean to a value, or two groups.
- `stats/anova.py` - compare three or more groups.
- `stats/chi_square.py` - are two categorical columns related?
- `stats/correlation_test.py` - Pearson + Spearman with p-values and strength labels.

### ab_testing/ - run and read an experiment

- `ab_testing/power_analysis.py` - BEFORE the test: how many users per group do I need?
- `ab_testing/experiment_results.py` - AFTER the test: p-values and 95% confidence intervals.
- `ab_testing/bayesian_ab.py` - AFTER the test, business-friendly: "what's the probability B beats A?"

### dimensionality/ - too many numeric columns to chart

- `dimensionality/pca.py` - linear projection; reports variance explained per component.
- `dimensionality/tsne.py` - group-preserving 2-D map (coordinates have no intrinsic meaning).

### evaluate/ - grade a model you already trained

- `evaluate/cross_validation.py` - honest accuracy estimate via k-fold.
- `evaluate/roc_curve.py` - true-vs-false-positive trade-off.
- `evaluate/precision_recall_curve.py` - useful when one class is rare.
- `evaluate/learning_curve.py` - "do I need more data?" diagnostic.
- `evaluate/calibration.py` - are predicted probabilities trustworthy?

### data/ - sample data for practice

- `data/make_sample_data.py` - regenerates the five sample files below.
- `data/sample_sales.xlsx` - Region, Product, Revenue, Units, Quarter.
- `data/sample_timeseries.xlsx` - Monthly Sales + Visitors over 3 years.
- `data/sample_students.xlsx` - HoursStudied, Attendance, PriorGrade, FinalScore, Passed.
- `data/sample_customers.xlsx` - AnnualSpend, VisitsPerMonth (3 hidden clusters).
- `data/sample_flowers.xlsx` - Iris-style: 4 numeric features + Species.

---

## 7. Common tasks and the right starting script

| User says... | Start here |
|---|---|
| "I want a chart of sales by region" | `charts/bar_chart.py` |
| "Compare this year vs last year" | `time_series/year_over_year.py` or `charts/slope_chart.py` |
| "Predict who will pass" | `classification/logistic_regression_classifier.py` then `evaluate/roc_curve.py` |
| "Predict the final score" | `regression/linear_regression.py` or `regression/random_forest_regressor.py` |
| "Are these two groups different?" | `stats/t_test.py` (or `stats/anova.py` for 3+) |
| "Group these customers" | `clustering/kmeans_clustering.py` |
| "Forecast next 6 months" | `time_series/arima_forecast.py` |
| "Strip personal info from this survey" | `anonymization/redact_pii.py` + `anonymization/hash_ids.py` |
| "Is this experiment significant?" | `ab_testing/experiment_results.py` |
| "I have too many numeric columns" | `dimensionality/pca.py` |

---

## 8. Tone

Match the toolkit's tone in your replies:

- Don't baby the user. They are not a data scientist but they are an
  adult; skip "imagine a bar chart is like..." analogies.
- Don't write data-science jargon at them either. "Typical error" not
  "RMSE-vs-OLS residual standard deviation."
- Be concise. One or two short paragraphs, then the command to run.
- If you would otherwise paste a long explanation of what R-squared is,
  trust the script's own one-line output instead.

---

## 9. If you must write code

- Edit `helpers.py` (don't duplicate utilities into individual scripts).
- Follow the SWD style (gray + one accent, no spines, left-aligned title).
- Wire every chart through `add_common_args` / `apply_common_args` so
  `--no-ticks` / `--sheet` / `--save` work uniformly.
- Keep each new script self-contained (one chart or one model per file).
- AST-validate (`python -m py_compile <new_file>.py`) before declaring done.
