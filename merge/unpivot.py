# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
UNPIVOT  (wide -> long, a.k.a. melt)

Take a wide table where each column is a measurement (e.g., one column per
month) and turn it into a long table with one row per observation.
This is the format most charts and models want.

USAGE:
    python merge/unpivot.py wide_data.xlsx --keep Country --melt Jan Feb Mar Apr \\
        --var-name Month --value-name Sales
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import load_table, require_columns, banner  # noqa: E402


def run_unpivot(file, keep, melt, var_name="variable", value_name="value",
                sheet=None, save=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *keep, *melt)

    melted = df.melt(id_vars=list(keep), value_vars=list(melt),
                     var_name=var_name, value_name=value_name)

    banner(f"Unpivoted {len(melt)} columns into {var_name}/{value_name}")
    print(f"Before: {len(df)} rows x {len(df.columns)} columns")
    print(f"After:  {len(melted)} rows x {len(melted.columns)} columns")
    print("\nFirst 8 rows of the unpivoted table:")
    print(melted.head(8).to_string(index=False))

    out = Path(save) if save else Path(file).with_name(
        Path(file).stem + "_long.xlsx")
    melted.to_excel(out, index=False)
    print(f"\nWrote long-format file: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Unpivot (melt) a wide table to long.")
    p.add_argument("file")
    p.add_argument("--keep", nargs="+", required=True,
                   help="Columns to keep as identifiers (one row per combination)")
    p.add_argument("--melt", nargs="+", required=True,
                   help="Columns to fold into a single column")
    p.add_argument("--var-name", default="variable",
                   help="Name for the new column that holds the OLD column names")
    p.add_argument("--value-name", default="value",
                   help="Name for the new column that holds the values")
    add_common_args(p)
    args = p.parse_args()
    apply_common_args(args)
    run_unpivot(args.file, args.keep, args.melt, args.var_name,
                args.value_name, args.sheet, args.save)
