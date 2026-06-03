# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
CALENDAR HEATMAP

Lays out a year of daily data as a grid: weeks on the X axis, weekdays
on the Y axis, color = value. Great for spotting day-of-week patterns,
seasonality, and missing days.

USAGE:
    python charts/calendar_heatmap.py data.xlsx --date Date --value Sales
    python charts/calendar_heatmap.py data.xlsx --date Date --value Sales --year 2025
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    SWD_ACCENT,
    apply_swd_style,
    load_table, require_columns, show_or_save, banner,
    add_common_args, apply_common_args,
)


def make_calendar_heatmap(file, date, value, year=None, sheet=None,
                          title=None, save_to=None):
    apply_swd_style()
    df = load_table(file, sheet=sheet)
    require_columns(df, date, value)
    df = df[[date, value]].dropna().copy()
    df[date] = pd.to_datetime(df[date])
    if year is None:
        year = int(df[date].dt.year.max())

    df = df[df[date].dt.year == year].copy()
    if df.empty:
        sys.exit(f"ERROR: no rows for year {year}.")
    df["DOY"] = df[date].dt.dayofyear
    df["DOW"] = df[date].dt.dayofweek
    df["Week"] = ((df[date].dt.dayofyear - 1) // 7).astype(int)

    daily = df.groupby([date])[value].sum().reset_index()
    daily["DOW"] = daily[date].dt.dayofweek
    daily["Week"] = ((daily[date].dt.dayofyear - 1) // 7).astype(int)

    # Build a 7-by-(weeks) matrix
    n_weeks = int(daily["Week"].max()) + 1
    grid = np.full((7, n_weeks), np.nan)
    for _, row in daily.iterrows():
        grid[int(row["DOW"]), int(row["Week"])] = row[value]

    banner(f"Calendar heatmap of {value} in {year}")
    print(f"Days with data:   {daily.shape[0]}")
    print(f"Mean per day:     {daily[value].mean():.2f}")
    busiest = daily.loc[daily[value].idxmax()]
    print(f"Busiest day:      {busiest[date].date()}  ({busiest[value]:.2f})")

    cmap = LinearSegmentedColormap.from_list(
        "SwdBlue", ["#F0F4F8", SWD_ACCENT])
    fig, ax = plt.subplots(figsize=(max(10, n_weeks * 0.25), 3.5))
    im = ax.imshow(grid, aspect="auto", cmap=cmap)
    ax.set_yticks(range(7))
    ax.set_yticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.set_xticks([])
    # Mark month boundaries
    months_starts = []
    for m in range(1, 13):
        ts = pd.Timestamp(year=year, month=m, day=1)
        if ts.year == year:
            doy = ts.dayofyear - 1
            week = doy // 7
            months_starts.append((week, ts.strftime("%b")))
    for w, name in months_starts:
        ax.text(w, -0.6, name, fontsize=9, ha="left", color="#3F3F3F")
    ax.set_title(title or f"{value} by day, {year}", loc="left", pad=18)
    cbar = plt.colorbar(im, ax=ax, shrink=0.7)
    cbar.set_label(value)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    plt.tight_layout()
    show_or_save(fig, file, save_to=save_to, suffix=f"_calendar_{year}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Calendar heatmap (year grid).")
    p.add_argument("file")
    p.add_argument("--date", required=True)
    p.add_argument("--value", required=True)
    p.add_argument("--year", type=int, default=None,
                   help="Which year to plot (default: most recent in the data)")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    make_calendar_heatmap(args.file, args.date, args.value, args.year,
                          args.sheet, args.title, args.save_to)
