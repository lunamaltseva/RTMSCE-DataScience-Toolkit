> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# clustering/

Find natural groups in your data **without** being told what to look for.

| Script | When to use |
|---|---|
| `kmeans_clustering.py` | The default. You pick the number of clusters `k`. Prints an "elbow plot" to help. |
| `hierarchical_clustering.py` | Builds a tree of merges (dendrogram). Good when you don't know the right `k`. |
| `dbscan_clustering.py` | Finds clusters of any shape AND flags outliers as noise. Tune `--eps`. |
| `gaussian_mixture.py` | Like K-Means but clusters can be elliptical, and rows get *probabilities* of belonging. |
| `spectral_clustering.py` | For weirdly-shaped clusters (rings, crescents) that K-Means gets wrong. |

Pass `--save-labeled` to write a copy of your file with a new `Cluster` column attached.

All scripts standardize the features first, so you can mix small and large columns safely.
