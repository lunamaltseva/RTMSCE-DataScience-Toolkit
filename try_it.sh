#!/usr/bin/env bash
# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
# Quick smoke test: runs one example from each folder using the sample data.
# Use this right after `pip install -r requirements.txt` to confirm everything works.
# Each chart is saved to /tmp/artemis_try_it/ so you don't need a working display.

set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="/tmp/artemis_try_it"
mkdir -p "$OUT"
cd "$HERE"

if [ ! -f "data/sample_sales.xlsx" ]; then
    echo "Generating sample data first..."
    python data/make_sample_data.py
fi

run() {
    echo ""
    echo "============================================================"
    echo "Running: $*"
    echo "============================================================"
    python "$@"
}

# Charts
run charts/bar_chart.py           data/sample_sales.xlsx       --x Region --y Revenue --save "$OUT/bar.png"
run charts/line_chart.py          data/sample_timeseries.xlsx  --x Date --y Sales     --save "$OUT/line.png"
run charts/scatter_plot.py        data/sample_students.xlsx    --x HoursStudied --y FinalScore --trend --save "$OUT/scatter.png"
run charts/correlation_heatmap.py data/sample_students.xlsx                                     --save "$OUT/corr.png"

# Modeling
run regression/linear_regression.py        data/sample_students.xlsx --x HoursStudied --y FinalScore --save "$OUT/linreg.png"
run classification/random_forest_classifier.py data/sample_flowers.xlsx --features SepalLength SepalWidth PetalLength PetalWidth --target Species --save "$OUT/rfcls.png"
run clustering/kmeans_clustering.py        data/sample_customers.xlsx --features AnnualSpend VisitsPerMonth --k 3 --save "$OUT/kmeans.png"

# Time series
run time_series/decomposition.py    data/sample_timeseries.xlsx --date Date --value Sales --period 12 --save "$OUT/decomp.png"

# Stats / summary
run stats/correlation_test.py       data/sample_students.xlsx --x HoursStudied --y FinalScore --save "$OUT/corr_test.png"
run summarize/describe.py           data/sample_sales.xlsx     --save "$OUT/summary.png"

echo ""
echo "============================================================"
echo "All scripts ran successfully."
echo "Charts saved to: $OUT"
echo "============================================================"
