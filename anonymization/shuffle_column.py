# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
SHUFFLE A COLUMN

Randomly reorder one column so its values can no longer be tied to the rest
of the row. Use when you need the column-level distribution (averages,
counts) but the row-level link to other fields would re-identify someone.

Example: keep Salary statistics intact while breaking the link to Department
and Manager.

USAGE:
    python anonymization/shuffle_column.py raw.xlsx --column Salary
    python anonymization/shuffle_column.py raw.xlsx --column Salary --seed 42
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


def shuffle_column(file, column, seed=None, sheet=None, save_to=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, column)

    rng = np.random.default_rng(seed)
    banner(f"Shuffling column: {column}")
    print(f"  rows:           {len(df)}")
    print(f"  unique values:  {df[column].nunique()}")
    print(f"  seed:           {seed if seed is not None else '(random)'}")

    shuffled = df[column].sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df[column] = shuffled.values

    p = Path(file)
    out = Path(save_to) if save_to else p.with_name(p.stem + "_shuffled.xlsx")
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        df.to_excel(out, index=False)
    print(f"\nwrote: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Shuffle one column to break row-level linkage.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--seed", type=int, default=None,
                   help="Reproducible shuffle if you pass the same seed twice.")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None)
    args = p.parse_args()
    shuffle_column(args.file, args.column, args.seed, args.sheet, args.save_to)
