# RTMSCE Data Science for Civic Engagement Toolkit

> All scripts are bundled under the *Artemis Civic Engagement* umbrella and are designed for student leaders in the area of civic engagement who are new to statistical inference. There are no restrictions on the use ot hese scripts for outside purposes. The toolkit was designed to be generic and simple.

This repository hosts a friendly collection of python scripts for those who need to perform inferential analysis on their data. A ground level of familiarity with digital environments is assumed. Feel free to use AI to help you analyze data, but ensure all data is properly anonymized.

Each script is designed to perform one, singular task on data from an `.xlsx` (Excel file) you can pass, and produces either a chart or an inferential task you can examine.

---

## 1. Installation

Libraries used:

```bash
pip install -r requirements.txt
```

or

```bash
pip install pandas numpy matplotlib seaborn openpyxl scikit-learn scipy statsmodels
```

- `openpyxl` lets `pandas` read `.xlsx` files (`.csv` also works automatically).
- `scikit-learn` for regression, classification, clustering, and dimensionality analysis.
- `scipy` for statistical tests.
- `statsmodels` for time-series decomposition, ARIMA, exponential smoothing, and ACF/PACF scripts.

*If you would like to have sample data to practice the scripts*:

```bash
python data/make_sample_data.py
```

\* Ensure your terminal prompt is in the correct folder to run the scripts.

---

## 2. Repository Layout

| Folder | Contents | Use-cases |
|---|---|---|
| `anonymization/` | Hash IDs, pseudonymize names, redact emails/phones, generalize, shuffle, k-anonymity check | **REMOVE SENSITIVE DATA BEFORE ANALYSIS** |
| `cleaning/` | Missing values, outliers, scaling, deduplication | **PREPARING DATA** |
| `merge/` | VLOOKUP, concat, pivot, unpivot, split-by | Aggregating data |
| `feature_engineering/` | One-hot encode, bin numerics, extract date parts, combine columns | Reshaping inputs for various models |
| `data/` | Example `.xlsx` files you can practice on | Sample data for scripts |
| `summarize/` | One-click descriptive report on any `.xlsx` | Explore a dataset |
| `charts/` | Pie, donut, bar (horizontal/stacked/grouped), line, multi-line, area, scatter, histogram, box, violin, density, ridgeline, heatmap, correlation heatmap, slope, dumbbell, waterfall, radar, sankey | Visualizing data |
| `classification/` | KNN, Naive Bayes, Decision Tree (with diagram), Random Forest, SVM, Gradient Boosting, Logistic | Predicting categories |
| `regression/` | Linear, multiple, polynomial, logistic, ridge, exponential, KNN, decision tree, random forest, gradient boosting | Predicting numbers |
| `clustering/` | K-Means, Hierarchical, DBSCAN, Gaussian Mixture, Spectral | Discover patterns/groups |
| `time_series/` | Plot, moving average, decomposition, exponential smoothing, ARIMA, autocorrelation, anomaly detection, year-over-year | Data is extensive and has seasonality |
| `text/` | Word frequency, word cloud, sentiment, topics (LDA) | Text-mining |
| `stats/` | t-test, ANOVA, chi-square, correlation test | Verify whether an observation is statistically significant |
| `ab_testing/` | Power analysis, frequentist results, Bayesian compare | A/B tests |
| `dimensionality/` | PCA, t-SNE | Visualizing many-many-many numeric columns |
| `evaluate/` | Cross-validation, ROC, precision-recall, learning curve, calibration | Model performance analysis |

Each folder also has its own `README.md`, explaining the scripts inside it.

## Verifying the install

If you would like to, you may smoke-test the install.

```bash
./try_it.sh        # macOS / Linux
try_it.bat         # Windows
```

---

## 3. How to use this

Every script follows the same rules, but there are two ways to use it:

### From commandline

```bash
python charts/pie_chart.py data/sample_sales.xlsx --column Region
```

Add `--save <insert_name>.png` to save it as a file instead.

### Python function call

```python
from charts.pie_chart import make_pie_chart
make_pie_chart("data/sample_sales.xlsx", column="Region")
```

---

## 4. Which arguments to pass

Most scripts ask for the names of one or more columns from the Excel file.
A bar chart, for instance, needs to know which column has the **categories** and
which column has the **numbers**:

```bash
python charts/bar_chart.py data/sample_sales.xlsx --x Region --y Revenue
```

In your Excel file, look at the column headers in row 1, and use those names.
Names with spaces need quotation marks: `--x "Product Category"`.

---

## 5. Common arguments (almost every script accepts these)

| Argument | What it does |
|---|---|
| `--title "My Title"` | Sets the chart title |
| `--save chart.png` | Saves the chart to a file instead of opening a window |
| `--sheet "Sheet1"` | Reads a specific Excel sheet (default: the first sheet) |
| `--noticks` | Removes line ticks from the graph for a cleaner look |
| `--help` | Shows what arguments the script accepts |

When unsure, run `python <script_name>.py --help`.

---

## 6. Which script do I need?

Pick the folder that matches what you're trying to do, then open the
`README.md` inside it — every folder has one, listing each of its scripts
with a one-line description of when to use it.

| If you want to... | Then... |
|---|---|
| Strip personal info before doing anything else | [`anonymization/README.md`](anonymization/README.md) |
| Fix missing cells, outliers, scaling, duplicates | [`cleaning/README.md`](cleaning/README.md) |
| Look a file over before deciding what to do | [`summarize/README.md`](summarize/README.md) |
| Combine, reshape, split, or pivot files | [`merge/README.md`](merge/README.md) |
| Reshape inputs before feeding a model | [`feature_engineering/README.md`](feature_engineering/README.md) |
| Make a chart | [`charts/README.md`](charts/README.md) |
| Predict a number | [`regression/README.md`](regression/README.md) |
| Predict a label (yes/no, A/B/C) | [`classification/README.md`](classification/README.md) |
| Find groups you didn't know about | [`clustering/README.md`](clustering/README.md) |
| Work with dates / seasonality / forecasting | [`time_series/README.md`](time_series/README.md) |
| Analyze open-ended text answers | [`text/README.md`](text/README.md) |
| Check whether a difference is significant | [`stats/README.md`](stats/README.md) |
| Plan or read an A/B test | [`ab_testing/README.md`](ab_testing/README.md) |
| Compress many numeric columns into 2-D | [`dimensionality/README.md`](dimensionality/README.md) |
| Grade a model you trained | [`evaluate/README.md`](evaluate/README.md) |
| Practice on sample data | [`data/README.md`](data/README.md) |

If you're not sure which folder, run the smoke test (`./try_it.sh`) — it
runs one example from each folder so you can see the kinds of output they
produce.

---

## 7. Troubleshooting

- **"FileNotFoundError"** — Check the path to your `.xlsx` file. Try the full path.
- **"KeyError: 'X'"** — The column name doesn't match. Open Excel and copy the exact header.
- **Chart window doesn't appear** — Add `--save mychart.png` and open the PNG file.
- **Numbers look wrong / all zeros** — Make sure the column actually contains numbers, not text. Excel sometimes stores numbers as text.

## 8. Recommended Resources

### Articles

- [Data Anonymization Guide](https://www.k2view.com/what-is-data-anonymization/)
- [Ethical Considerations in Data Analysis](https://www.thedataschool.co.uk/alex-briody/ethical-considerations-in-data-analysis/)
- [Making Sense of Too Much Data (Mona Chalabi, 2017)](www.ted.com/talks/mona_chalabi_3_ways_to_spot_a_bad_statistic)

### Books

- [Cole Nussbaumer's Books on Storytelling w/ Data](https://www.storytellingwithdata.com/)

---

## 9. Security & privacy notice

This toolkit runs **locally on your machine**. Nothing it does sends your
data anywhere on its own. But the responsibility for what enters the data
you process, and what leaves your machine afterwards, is yours.

Please follow these rules whenever you work with real (non-sample) data:

1. **Anonymize before you analyze.** Run the relevant scripts from
   [`anonymization/`](anonymization/README.md) on a copy of your file
   *before* you open it in any other tool, paste it into a chat, share
   it with a colleague, or upload it to a cloud service. The originals
   stay on your machine; every anonymization script writes a NEW file
   next to the original.
2. **Don't share raw data with AI assistants.** If you use an AI tool
   (Claude, ChatGPT, Copilot, ...) to help you decide what to do, share
   *column names and counts*, not raw rows. The repo includes a
   [`CLAUDE.md`](CLAUDE.md) file that instructs any AI assistant working
   in this directory to refuse to preview your data until it has been
   anonymized.
3. **Verify with k-anonymity.** After anonymizing, run
   `anonymization/k_anonymity_check.py` with the quasi-identifiers an
   outsider might plausibly know (region, age bucket, school, ...) and
   confirm k ≥ 5 before sharing.
4. **Treat output PNGs as data too.** A chart of "average score by
   school × region × grade" can still uniquely identify the only student
   in a small cell. Apply the same caution to saved charts as to
   spreadsheets.
5. **Reporting a concern.** If you discover that a script in this
   toolkit handles data unsafely (e.g. a redaction pattern misses a
   common PII format you've encountered), contact luna@lunamaltseva.dev
   directly. Do not include real data in the report.

This toolkit is provided **AS IS** with no warranty. It is meant to lower
the barrier for civic-engagement work; it is not a substitute for an
institutional data-protection review where one is required.

---

## 10. License

Released under the [MIT License](LICENSE). You are free to use, copy,
modify, merge, publish, and distribute this code for any purpose,
commercial or non-commercial, provided you keep the copyright and license
notice. See the [`LICENSE`](LICENSE) file for the full text.