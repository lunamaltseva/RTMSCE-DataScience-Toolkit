# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
PSEUDONYMIZE NAMES

Replace every real value in a column with a stable, readable pseudonym:
    "John Doe"  ->  "Person 0001"
    "Jane Doe"  ->  "Person 0002"

Same input -> same pseudonym within a single file, so within-row analysis
still works. Different files get different mappings unless you supply --salt.

USAGE:
    python anonymization/pseudonymize_names.py raw.xlsx --column Name
    python anonymization/pseudonymize_names.py raw.xlsx --column Name --prefix Student
"""

import argparse
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


def pseudonymize_names(file, column, prefix="Person", salt="", sheet=None,
                      save_to=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, column)

    banner(f"Pseudonymizing column: {column}")
    if salt:
        # deterministic mapping based on hash order
        unique = sorted(df[column].dropna().unique(),
                        key=lambda v: hashlib.sha256((salt + str(v)).encode()).hexdigest())
    else:
        # first-seen order (stable within this file only)
        unique = list(dict.fromkeys(df[column].dropna()))

    width = max(4, len(str(len(unique))))
    mapping = {real: f"{prefix} {i + 1:0{width}d}" for i, real in enumerate(unique)}
    df[column] = df[column].map(mapping).where(df[column].notna(), df[column])

    print(f"  {len(unique)} unique values replaced with {prefix} 1..{len(unique)}")

    p = Path(file)
    out = Path(save_to) if save_to else p.with_name(p.stem + "_pseudo.xlsx")
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        df.to_excel(out, index=False)
    print(f"wrote: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Replace a column's values with stable pseudonyms.")
    p.add_argument("file")
    p.add_argument("--column", required=True)
    p.add_argument("--prefix", default="Person",
                   help="Prefix for generated pseudonyms (default: 'Person')")
    p.add_argument("--salt", default="",
                   help="Optional salt that makes the numbering stable across files")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None)
    args = p.parse_args()
    pseudonymize_names(args.file, args.column, args.prefix, args.salt,
                       args.sheet, args.save_to)
