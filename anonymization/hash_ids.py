# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
HASH IDS

Replace a real identifier (name, email, student-ID) with a salted SHA-256
hash. The same input always maps to the same hash, so you can still join two
anonymized files on the column -- but you cannot recover the original.

USAGE:
    python anonymization/hash_ids.py raw.xlsx --column StudentID
    python anonymization/hash_ids.py raw.xlsx --column Email --salt mysecret
"""

import argparse
import hashlib
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


def _hash(value, salt: str, length: int) -> str:
    h = hashlib.sha256((salt + str(value)).encode("utf-8")).hexdigest()
    return h[:length]


def hash_ids(file, columns, salt=None, length=12, sheet=None, save_to=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *columns)

    if salt is None:
        salt = secrets.token_hex(8)
        print(f"NOTE: no --salt supplied, generated one for this run: {salt}")
        print("      Re-run with --salt <value> to get matching hashes across files.")

    banner(f"Hashing {len(columns)} column(s) with SHA-256")
    for col in columns:
        n_unique = df[col].nunique()
        df[col] = df[col].apply(lambda v: _hash(v, salt, length) if v == v else v)
        print(f"  {col:<25}  {n_unique} unique values -> {length}-char hashes")

    p = Path(file)
    out = Path(save_to) if save_to else p.with_name(p.stem + "_hashed.xlsx")
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        df.to_excel(out, index=False)
    print(f"\nwrote: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Salt-and-hash identifier column(s).")
    p.add_argument("file")
    p.add_argument("--column", "--columns", dest="columns", nargs="+", required=True,
                   help="One or more identifier columns to hash")
    p.add_argument("--salt", default=None,
                   help="Salt string; reuse the same salt to get matching hashes "
                        "across files. If omitted, a fresh random salt is generated "
                        "and printed once.")
    p.add_argument("--length", type=int, default=12,
                   help="How many hex characters of the hash to keep (default: 12)")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None)
    args = p.parse_args()
    hash_ids(args.file, args.columns, args.salt, args.length,
             args.sheet, args.save_to)
