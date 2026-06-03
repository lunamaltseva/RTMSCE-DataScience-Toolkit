> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# stats/

"Is this difference real, or could it just be noise?"

| Script | Question it answers |
|---|---|
| `t_test.py` | Is the average of two groups different? (or vs a target value) |
| `anova.py` | Is the average different across 3+ groups? Includes pairwise comparison. |
| `chi_square.py` | Are two categorical columns related (e.g., gender vs product)? |
| `correlation_test.py` | Are two numbers really related (Pearson + Spearman with p-values)? |

Every script prints a plain-language verdict, an effect-size measure, and a chart of the data.

A p-value below 0.05 (the default) is the conventional threshold for "statistically meaningful," but always check the effect size too -- with enough data, even tiny differences become "significant."
