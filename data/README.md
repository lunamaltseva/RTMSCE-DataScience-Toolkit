> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# data/

Practice datasets.

Run `python data/make_sample_data.py` once to (re)generate these files:

| File | What's inside | Good for |
|---|---|---|
| `sample_sales.xlsx` | Region, Product, Revenue, Units, Quarter | bar / pie / heatmap / sankey / pivot / chi-square |
| `sample_timeseries.xlsx` | Monthly Sales + Visitors, 3 years | line / decomposition / ARIMA / YoY / smoothing |
| `sample_students.xlsx` | HoursStudied, Attendance, PriorGrade, FinalScore, Passed | regression / logistic / classification / scatter |
| `sample_customers.xlsx` | AnnualSpend, VisitsPerMonth (3 hidden clusters) | clustering / KMeans / DBSCAN |
| `sample_flowers.xlsx` | Iris-style: 4 numeric features + Species | multi-class classification / PCA / t-SNE |

Bring your own `.xlsx` file when you want to do real work -- every script in this project accepts any path.
