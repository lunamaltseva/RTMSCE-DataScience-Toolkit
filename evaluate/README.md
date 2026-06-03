> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# evaluate/

Once you've trained a model, is it actually good? These scripts give you the answers in pictures.

| Script | What it tells you |
|---|---|
| `cross_validation.py` | A trustworthy accuracy estimate -- compares several models on the same data. |
| `roc_curve.py` | True-positive vs false-positive trade-off for a two-class classifier. AUC is the summary. |
| `precision_recall_curve.py` | The right metric when one class is rare (fraud, churn). |
| `learning_curve.py` | "Would more data help?" / "Am I overfitting?" |
| `calibration.py` | "When the model says 80% chance, is it actually right 80% of the time?" |

All scripts take the same `--features` / `--target` interface as the modeling scripts, and most accept `--model logistic | forest` to compare two common choices.
