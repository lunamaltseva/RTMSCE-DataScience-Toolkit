# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
YEAR-OVER-YEAR (seasonal subseries) COMPARISON

Plots each year as its own line, with the month/day-of-year on the x-axis.
Lets you see at a glance whether this year is ahead of, behind, or on-track
with prior years.

USAGE:
    python time_series/year_over_year.py data/sample_timeseries.xlsx \\
        --date Date --value Sales
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT, SWD_GRAY_LIGHT, SWD_GRAY_DARK, SWD_MULTI,
    apply_swd_style, strip_chart_junk,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def run_yoy(file, date, value, sheet=None, highlight_year=None,
            title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    df = df.sort_values(date)
    df["Year"] = df[date].dt.year
    df["DayOfYear"] = df[date].dt.dayofyear
    df["Month"] = df[date].dt.month

    yearly_totals = df.groupby("Year")[value].sum()
    banner(f"Year-over-year totals of {value}")
    print(yearly_totals.round(2).to_string())
    yoy_change = yearly_totals.pct_change() * 100
    print("\nYoY change (% vs previous year):")
    for year, pct in yoy_change.dropna().items():
        print(f"  {year}:  {pct:+.1f}%")

    years = sorted(df["Year"].unique())
    h_year = highlight_year if highlight_year else years[-1]

    fig, ax = plt.subplots()
    for year in years:
        sub = df[df["Year"] == year].sort_values("DayOfYear")
        if year == h_year:
            ax.plot(sub["DayOfYear"], sub[value], color=SWD_ACCENT,
                    linewidth=2.5, label=str(year), zorder=5)
        else:
            ax.plot(sub["DayOfYear"], sub[value], color=SWD_GRAY_LIGHT,
                    linewidth=1.5, label=str(year))

    month_starts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    ax.set_xticks(month_starts)
    ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.set_xlabel("")
    ax.set_ylabel(value)
    ax.legend(title="Year", loc="best", frameon=False)
    ax.set_title(title or f"{value} year over year (highlighted: {h_year})",
                 loc="left")
    strip_chart_junk(ax)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix="_yoy")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Year-over-year comparison plot.")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--highlight-year", type=int, default=None,
                   help="Which year to highlight (default: the most recent)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_yoy(args.file, args.date, args.value, args.sheet,
            args.highlight_year, args.title, args.save_to)
