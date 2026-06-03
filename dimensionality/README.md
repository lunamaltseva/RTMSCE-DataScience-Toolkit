> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# dimensionality/

When you have many numeric columns and want to visualize them or feed fewer inputs into a model.

| Script | When to use |
|---|---|
| `pca.py` | Compress many numeric columns into a few. Linear, deterministic, gives interpretable "loadings." Good for both visualization AND as input to another model. |
| `tsne.py` | Non-linear 2D map for visualization only. Better than PCA at showing groups, but the coordinates are not meaningful. |

Use `--color` to point at a category column and color the dots.

Pass `--save-components` to PCA to write a copy of your file with PC1, PC2, ... columns added -- you can then feed those into the `regression/` or `classification/` scripts.
