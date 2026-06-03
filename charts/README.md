> Part of the **RTMSCE** educational toolkit (AUCA Center for Civic Engagement). See the top-level [README](../README.md) for context.

# charts/

Visualizations. Pick the one that matches your story.

## Compare categories

| Script | Use it for |
|---|---|
| `bar_chart.py` | The default. Compare a number across categories. |
| `horizontal_bar_chart.py` | Same idea, but with long labels or many categories. |
| `stacked_bar_chart.py` | Each bar split into parts that sum to the total. |
| `grouped_bar_chart.py` | Sub-categories side-by-side for direct comparison. |
| `lollipop_chart.py` | Decluttered bar chart. |
| `bullet_chart.py` | Actual vs. target across many rows. |
| `pie_chart.py` | Parts of a whole (3-5 slices max). |
| `donut_chart.py` | Pie chart with a headline number in the middle. |

## Show change over time

| Script | Use it for |
|---|---|
| `line_chart.py` | One number over time. |
| `multi_line_chart.py` | Several numbers over time. |
| `area_chart.py` | Line chart emphasizing totals. |
| `stacked_area_chart.py` | Composition over time. |
| `slope_chart.py` | Before/after for several categories on one chart. |
| `dumbbell_chart.py` | Two-point comparison across categories. |
| `waterfall_chart.py` | Step-by-step gains/losses to a final total. |
| `calendar_heatmap.py` | Daily values laid out as a year-grid. |

## Show the shape of a distribution

| Script | Use it for |
|---|---|
| `histogram.py` | How often each value range occurs. |
| `box_plot.py` | Median, spread, outliers (per group, optional). |
| `violin_plot.py` | Box plot + the shape of the distribution. |
| `density_plot.py` | Smooth distribution curve. |
| `ridgeline_plot.py` | One density per group, stacked. |

## Relationships between variables

| Script | Use it for |
|---|---|
| `scatter_plot.py` | Two numbers -- are they related? |
| `correlation_heatmap.py` | Every numeric column vs. every other. |
| `heatmap.py` | A number across two categorical dimensions. |

## Specialty

| Script | Use it for |
|---|---|
| `treemap.py` | Hierarchy of parts on one screen. |
| `funnel_chart.py` | Conversion steps with retention %. |
| `sankey_chart.py` | Flow from sources to targets. |
| `radar_chart.py` | Compare profiles across several metrics. |
| `geo_bubbles.py` | Lat/lon points sized by value. |

Every script takes `--help` and accepts `.xlsx` or `.csv`.
