# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
Generate sample .xlsx files so users have something to practice on.

Run once:
    python data/make_sample_data.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
rng = np.random.default_rng(42)


def sample_sales():
    """Categorical + numeric data — good for bar, pie, donut charts."""
    regions = ["North", "South", "East", "West", "Central"]
    products = ["Widget", "Gadget", "Gizmo", "Doohickey"]
    rows = []
    for _ in range(200):
        rows.append({
            "Region": rng.choice(regions),
            "Product": rng.choice(products),
            "Revenue": float(rng.integers(500, 5000)),
            "Units": int(rng.integers(1, 50)),
            "Quarter": f"Q{rng.integers(1, 5)}",
        })
    return pd.DataFrame(rows)


def sample_timeseries():
    """Monthly sales over three years — good for line, time series."""
    dates = pd.date_range("2023-01-01", periods=36, freq="MS")
    trend = np.linspace(100, 250, 36)
    season = 30 * np.sin(np.arange(36) * 2 * np.pi / 12)
    noise = rng.normal(0, 10, 36)
    sales = trend + season + noise
    visitors = sales * 4 + rng.normal(0, 30, 36)
    return pd.DataFrame({
        "Date": dates,
        "Sales": sales.round(1),
        "Visitors": visitors.round(0),
    })


def sample_students():
    """Numeric features + a category — good for scatter, regression, classification."""
    n = 150
    hours_studied = rng.uniform(0, 10, n)
    attendance = rng.uniform(40, 100, n)
    prior_grade = rng.uniform(50, 95, n)
    final_score = (
        4 * hours_studied
        + 0.3 * attendance
        + 0.4 * prior_grade
        + rng.normal(0, 5, n)
    )
    final_score = np.clip(final_score, 0, 100)
    passed = (final_score >= 60).astype(int)
    return pd.DataFrame({
        "HoursStudied": hours_studied.round(2),
        "Attendance": attendance.round(1),
        "PriorGrade": prior_grade.round(1),
        "FinalScore": final_score.round(1),
        "Passed": passed,
    })


def sample_customers():
    """Two-feature data with three natural clusters — good for clustering."""
    centers = [(20, 30), (60, 70), (80, 25)]
    rows = []
    for cx, cy in centers:
        for _ in range(80):
            rows.append({
                "AnnualSpend": cx + rng.normal(0, 5),
                "VisitsPerMonth": cy + rng.normal(0, 4),
            })
    df = pd.DataFrame(rows)
    df["AnnualSpend"] = (df["AnnualSpend"] * 100).round(2)
    df["VisitsPerMonth"] = df["VisitsPerMonth"].round(1)
    return df.sample(frac=1, random_state=0).reset_index(drop=True)


def sample_iris_like():
    """Three-class classification dataset."""
    species_params = {
        "Alpha":  ([5.0, 3.5, 1.5, 0.2], 0.3),
        "Beta":   ([6.0, 2.8, 4.5, 1.3], 0.4),
        "Gamma":  ([6.5, 3.0, 5.5, 2.0], 0.4),
    }
    rows = []
    for species, (mean, sd) in species_params.items():
        for _ in range(50):
            vals = rng.normal(mean, sd)
            rows.append({
                "SepalLength": round(float(vals[0]), 2),
                "SepalWidth":  round(float(vals[1]), 2),
                "PetalLength": round(float(vals[2]), 2),
                "PetalWidth":  round(float(vals[3]), 2),
                "Species": species,
            })
    df = pd.DataFrame(rows)
    return df.sample(frac=1, random_state=0).reset_index(drop=True)


def main():
    HERE.mkdir(exist_ok=True)
    datasets = {
        "sample_sales.xlsx":      sample_sales(),
        "sample_timeseries.xlsx": sample_timeseries(),
        "sample_students.xlsx":   sample_students(),
        "sample_customers.xlsx":  sample_customers(),
        "sample_flowers.xlsx":    sample_iris_like(),
    }
    for name, df in datasets.items():
        path = HERE / name
        df.to_excel(path, index=False)
        print(f"wrote {path}  ({len(df)} rows, {len(df.columns)} columns)")


if __name__ == "__main__":
    main()
