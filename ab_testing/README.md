> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# ab_testing/

Plan, analyze, and reason about experiments.

| Script | When to use |
|---|---|
| `power_analysis.py` | BEFORE the test. How many users per group do I need to detect a given lift? |
| `experiment_results.py` | AFTER the test. Frequentist analysis with p-values + 95% confidence intervals. |
| `bayesian_ab.py` | AFTER the test, business-friendly framing: "what's the probability B beats A, and by how much?" |

Both result scripts accept proportion metrics (conversion rates) and continuous metrics (mean revenue, time-on-page).
