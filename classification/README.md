> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# classification/

Predict a **category** (yes/no, A/B/C, spam/not-spam).

| Script | When to use |
|---|---|
| `logistic_regression_classifier.py` | Simple, explainable, supports many classes. Good first model. |
| `knn_classifier.py` | "Look at the k closest rows and take a vote." No training, but slow at prediction time. |
| `naive_bayes.py` | Fast and surprisingly effective when you have many inputs but little data. |
| `decision_tree_classifier.py` | Outputs an actual tree diagram. Most explainable model there is. |
| `random_forest_classifier.py` | A workhorse default. Almost always strong out of the box. |
| `svm_classifier.py` | Works well on small/medium clean numeric data. Try `--kernel rbf` for curved boundaries. |
| `gradient_boosting_classifier.py` | Often the most accurate off-the-shelf classifier. |

If you're not sure: try `random_forest_classifier.py` first.

For evaluation (ROC, confusion, calibration) see `evaluate/`.
