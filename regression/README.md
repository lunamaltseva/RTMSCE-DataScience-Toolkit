> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# regression/

Predict a **number**.  Common output: a model that says "given inputs X, Y, Z, the answer is about __".

| Script | When to use |
|---|---|
| `linear_regression.py` | One input, straight-line relationship. |
| `multiple_linear_regression.py` | Several inputs, all roughly linear. Shows which input matters most. |
| `polynomial_regression.py` | One input, curved relationship. Choose the curve's "bendiness" with `--degree`. |
| `ridge_regression.py` | Many inputs, some correlated with each other. More stable than plain linear. |
| `logistic_regression.py` | Predict a yes/no probability (lives here for historic reasons). |
| `exponential_regression.py` | Growth or decay curves (population, viral counts, half-life). |
| `knn_regressor.py` | "Find the k most similar rows and average their answers." No formula. |
| `decision_tree_regressor.py` | A tree of yes/no questions. Prints an actual diagram. |
| `random_forest_regressor.py` | A workhorse. Almost always more accurate than a single tree. |
| `gradient_boosting_regressor.py` | Often the most accurate "off-the-shelf" model on tabular data. |

If you're not sure: try `random_forest_regressor.py` first, then `multiple_linear_regression.py` for an explanation in plain coefficients.

For honest performance numbers, see `evaluate/cross_validation.py`.
