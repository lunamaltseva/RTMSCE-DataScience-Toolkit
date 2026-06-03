# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
EXTRACT DATE PARTS

Take a Date column and add new columns for Year, Month, Quarter, Day-of-Week,
etc.  Useful when you want to slice/group your data by time.

USAGE:
    python feature_engineering/extract_date_parts.py data.xlsx --column Date
    python feature_engineering/extract_date_parts.py data.xlsx --column OrderDate --parts year month dayofweek
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


EXTRACTORS = {
    "year":       lambda s: s.dt.year,
    "quarter":    lambda s: s.dt.quarter,
    "month":      lambda s: s.dt.month,
    "month_name": lambda s: s.dt.month_name(),
    "week":       lambda s: s.dt.isocalendar().week.astype(int),
    "day":        lambda s: s.dt.day,
    "dayofweek":  lambda s: s.dt.dayofweek,        # 0 = Monday
    "dayname":    lambda s: s.dt.day_name(),
    "is_weekend": lambda s: s.dt.dayofweek.isin([5, 6]).astype(int),
    "hour":       lambda s: s.dt.hour,
}


def run_extract(file, column, parts=None, sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, column)

    dt = pd.to_datetime(df[column], errors="coerce")
    if dt.isna().all():
        sys.exit(f"ERROR: column '{column}' couldn't be parsed as dates.")

    if not parts:
        parts = ["year", "quarter", "month", "month_name", "dayofweek",
                 "dayname", "is_weekend"]

    df = df.copy()
    df[column] = dt
    for part in parts:
        if part not in EXTRACTORS:
            sys.exit(f"ERROR: unknown date part '{part}'. "
                     f"Choose from: {', '.join(EXTRACTORS)}")
        df[f"{column}_{part}"] = EXTRACTORS[part](dt)

    banner(f"Extracted {len(parts)} date parts from {column}")
    print("Sample:")
    cols = [column] + [f"{column}_{p}" for p in parts]
    print(df[cols].head(8).to_string(index=False))

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_dates.xlsx")
    df.to_excel(out, index=False)
    print(f"\nWrote file with date parts: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Extract year/month/etc from a date column.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--parts", nargs="+", default=None,
                   choices=list(EXTRACTORS),
                   help=f"Which parts to add. Default: a sensible set.")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_extract(args.file, args.column, args.parts, args.sheet, args.save)
