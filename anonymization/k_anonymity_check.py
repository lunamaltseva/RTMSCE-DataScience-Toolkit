# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
K-ANONYMITY CHECK

A row is "k-anonymous" if at least k-1 other rows look identical on the
columns an outsider could plausibly know -- the "quasi-identifiers".

If only 1 row matches a particular (Region, Age, Gender) combo, that person
is uniquely identifiable even without a name. This script reports the worst
offenders so you can decide what to bucket or drop.

A common rule of thumb is k >= 5.

USAGE:
    python anonymization/k_anonymity_check.py raw.xlsx \\
        --quasi-identifiers Region Age Gender
    python anonymization/k_anonymity_check.py raw.xlsx \\
        --quasi-identifiers Region Age Gender --k 5
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


def k_anonymity_check(file, quasi_identifiers, k=5, sheet=None,
                      save_to=None, show=20):
    df = load_table(file, sheet=sheet)
    require_columns(df, *quasi_identifiers)

    counts = df.groupby(list(quasi_identifiers), dropna=False).size()
    counts.name = "rows_with_this_combo"
    counts = counts.sort_values()

    n_total      = len(df)
    n_groups     = len(counts)
    n_unique     = int((counts == 1).sum())
    n_below_k    = int((counts < k).sum())
    rows_below_k = int(counts[counts < k].sum())

    banner(f"k-anonymity check on: {', '.join(quasi_identifiers)}")
    print(f"  rows analyzed:                {n_total}")
    print(f"  distinct combos:              {n_groups}")
    print(f"  combos with k = 1 (unique):   {n_unique}   ({n_unique/n_groups:.0%})")
    print(f"  combos with k < {k}:            {n_below_k}   "
          f"covering {rows_below_k} rows ({rows_below_k/n_total:.0%})")

    smallest = counts.head(show).reset_index()
    if n_below_k:
        print(f"\nRiskiest {min(show, len(smallest))} combos (smallest group size):")
        print(smallest.to_string(index=False))
        print(f"\nWARNING: at least one quasi-identifier combo has k < {k}.")
        print("         Consider bucketing or dropping a quasi-identifier.")
    else:
        print(f"\nAll combos have k >= {k}. Looks safe under that threshold.")

    if save_to:
        out = Path(save_to)
        if out.suffix.lower() == ".csv":
            counts.reset_index().to_csv(out, index=False)
        else:
            counts.reset_index().to_excel(out, index=False)
        print(f"\nwrote per-combo counts to: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Check k-anonymity on a set of quasi-identifier columns.")
    p.add_argument("file")
    p.add_argument("--quasi-identifiers", "--qi", dest="quasi_identifiers",
                   nargs="+", required=True,
                   help="Columns that an outsider might plausibly know")
    p.add_argument("--k", type=int, default=5,
                   help="Threshold below which rows are flagged (default: 5)")
    p.add_argument("--show", type=int, default=20,
                   help="How many riskiest combos to print (default: 20)")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None,
                   help="Optional: write the full per-combo count table to this file.")
    args = p.parse_args()
    k_anonymity_check(args.file, args.quasi_identifiers, args.k,
                      args.sheet, args.save_to, args.show)
