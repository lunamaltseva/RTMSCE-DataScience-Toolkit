# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
VLOOKUP  (join two .xlsx files on a shared key column)

Like Excel's VLOOKUP -- pull columns from a lookup file into your main file
by matching a key column.

USAGE:
    python merge/vlookup.py orders.xlsx --right customers.xlsx --on CustomerId
    python merge/vlookup.py orders.xlsx --right customers.xlsx \\
        --left-on CustomerId --right-on Id --how left
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_vlookup(left_file, right_file, on=None, left_on=None, right_on=None,
                how="left", left_sheet=None, right_sheet=None, save=None):
    left = load_table(left_file, sheet=left_sheet)
    right = load_table(right_file, sheet=right_sheet)

    if on:
        require_columns(left, on)
        require_columns(right, on)
        merged = left.merge(right, on=on, how=how, indicator=True)
        keys_desc = on
    else:
        if not (left_on and right_on):
            sys.exit("ERROR: provide either --on or both --left-on and --right-on")
        require_columns(left, left_on)
        require_columns(right, right_on)
        merged = left.merge(right, left_on=left_on, right_on=right_on,
                            how=how, indicator=True)
        keys_desc = f"{left_on} <-> {right_on}"

    counts = merged["_merge"].value_counts()
    banner(f"VLOOKUP: {Path(left_file).name}  <-  {Path(right_file).name}  on {keys_desc}")
    print(f"Join type: {how}")
    print(f"Left rows:        {len(left)}")
    print(f"Right rows:       {len(right)}")
    print(f"Result rows:      {len(merged)}")
    print(f"\nMatch breakdown:")
    for cat, n in counts.items():
        label = {"left_only":  "only in left  (no match found)",
                 "right_only": "only in right (left had no row for it)",
                 "both":       "matched"}.get(cat, cat)
        print(f"  {label:<40} {n}")

    merged = merged.drop(columns=["_merge"])
    out = Path(save) if save else Path(left_file).with_name(
        Path(left_file).stem + "_merged.xlsx")
    merged.to_excel(out, index=False)
    print(f"\nWrote merged file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Join two .xlsx files on a key column.")
    p.add_argument("file", help="Main (left) file")
    p.add_argument("--right", required=True, help="Lookup (right) file")
    p.add_argument("--on", default=None, help="Shared column name in both files")
    p.add_argument("--left-on", default=None)
    p.add_argument("--right-on", default=None)
    p.add_argument("--how", default="left", choices=["left", "right", "inner", "outer"],
                   help="left = keep all main rows; inner = only matches; "
                        "outer = keep everything")
    p.add_argument("--sheet", dest="left_sheet", default=None)
    p.add_argument("--right-sheet", default=None)
    p.add_argument("--save", default=None)
    args = p.parse_args()
    run_vlookup(args.file, args.right, args.on, args.left_on, args.right_on,
                args.how, args.left_sheet, args.right_sheet, args.save)
