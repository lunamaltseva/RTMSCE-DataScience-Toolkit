# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SPLIT BY

Split one .xlsx into multiple files, one per category. Useful when each
team or region needs only their own slice.

USAGE:
    python merge/split_by.py data/sample_sales.xlsx --column Region
    python merge/split_by.py data.xlsx --column Region --out-dir ./by_region
"""

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def _safe(text):
    s = str(text)
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")
    return s[:60] or "blank"


def run_split(file, column, sheet=None, out_dir=None, prefix=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, column)

    out_dir = Path(out_dir) if out_dir else Path(file).parent / (
        Path(file).stem + "_split")
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = prefix or Path(file).stem

    banner(f"Splitting {Path(file).name} by '{column}'")
    print(f"Output directory: {out_dir}")
    for value, group in df.groupby(column):
        path = out_dir / f"{prefix}__{_safe(value)}.xlsx"
        group.to_excel(path, index=False)
        print(f"  {value!s:<30}  {len(group):>6} rows  ->  {path.name}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Split a file into one per category.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--out-dir", default=None)
    p.add_argument("--prefix", default=None)
    p.add_argument("--sheet", default=None)
    args = p.parse_args()
    run_split(args.file, args.column, args.sheet, args.out_dir, args.prefix)
