# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
GENERALIZE NUMERIC AND DATE COLUMNS

The standard k-anonymity trick: turn precise values into buckets so an
individual no longer stands out.

  Numeric:  23  ->  "20-29"   (with --bin-width 10)
  Date:     2007-04-12  ->  2007-04   (with --to month)
                       ->  2007      (with --to year)

USAGE:
    python anonymization/generalize.py raw.xlsx --bin-numeric Age --bin-width 10
    python anonymization/generalize.py raw.xlsx --truncate-date Birthday --to year
    python anonymization/generalize.py raw.xlsx \\
        --bin-numeric Age Income --bin-width 10 \\
        --truncate-date Birthday --to month
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


def _bin_numeric(series: pd.Series, width: float) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    lo = (s // width) * width
    hi = lo + width - (1 if width >= 1 else 0)
    out = lo.astype("Int64").astype(str) + "-" + hi.astype("Int64").astype(str)
    return out.where(s.notna(), other=None)


def _truncate_date(series: pd.Series, to: str) -> pd.Series:
    dt = pd.to_datetime(series, errors="coerce")
    if to == "year":
        return dt.dt.strftime("%Y")
    if to == "month":
        return dt.dt.strftime("%Y-%m")
    if to == "quarter":
        return dt.dt.to_period("Q").astype(str)
    raise ValueError(f"unknown --to value: {to}")


def generalize(file, bin_numeric=(), bin_width=10, truncate_date=(), to="year",
              sheet=None, save_to=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *bin_numeric, *truncate_date)

    banner("Generalizing columns")
    for col in bin_numeric:
        df[col] = _bin_numeric(df[col], bin_width)
        print(f"  {col:<25}  numeric -> buckets of {bin_width}")
    for col in truncate_date:
        df[col] = _truncate_date(df[col], to)
        print(f"  {col:<25}  date -> {to}")

    if not bin_numeric and not truncate_date:
        sys.exit("Nothing to do.  Pass --bin-numeric or --truncate-date.")

    p = Path(file)
    out = Path(save_to) if save_to else p.with_name(p.stem + "_generalized.xlsx")
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        df.to_excel(out, index=False)
    print(f"\nwrote: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bucket numeric columns / truncate date columns.")
    p.add_argument("file")
    p.add_argument("--bin-numeric", nargs="+", default=[],
                   help="Numeric column(s) to bucket")
    p.add_argument("--bin-width", type=float, default=10,
                   help="Bucket width for --bin-numeric (default: 10)")
    p.add_argument("--truncate-date", nargs="+", default=[],
                   help="Date column(s) to truncate")
    p.add_argument("--to", default="year", choices=["year", "month", "quarter"],
                   help="Truncate dates to this granularity (default: year)")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None)
    args = p.parse_args()
    generalize(args.file, args.bin_numeric, args.bin_width,
               args.truncate_date, args.to, args.sheet, args.save_to)
