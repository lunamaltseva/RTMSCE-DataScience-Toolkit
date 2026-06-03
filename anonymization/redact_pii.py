# RTMSCE educational toolkit -- AUCA Center for Civic Engagement (RTMS Civic Engagement).
"""
REDACT PII IN FREE-TEXT COLUMNS

Mask emails, phone numbers, and long ID-shaped strings inside any text
column (survey answers, comments, descriptions). Replacements are tagged
so a human reviewer can still see WHAT was removed:

    "Contact me at aigerim@auca.kg or +996 555 123 456"
    ->
    "Contact me at [EMAIL] or [PHONE]"

USAGE:
    python anonymization/redact_pii.py responses.xlsx --column Comment
    python anonymization/redact_pii.py responses.xlsx --column Comment Answer
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from helpers import (  # noqa: E402
    load_table, require_columns, banner,
)


PATTERNS = [
    ("EMAIL", re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?\d[\d\-\s\(\)]{7,}\d)(?!\w)")),
    ("ID",    re.compile(r"\b[A-Z]{1,4}[-\s]?\d{5,}\b")),
    ("URL",   re.compile(r"https?://\S+")),
]


def _redact(text):
    if not isinstance(text, str):
        return text
    counts = {}
    for tag, pat in PATTERNS:
        text, n = pat.subn(f"[{tag}]", text)
        if n:
            counts[tag] = counts.get(tag, 0) + n
    return text, counts


def redact_pii(file, columns, sheet=None, save_to=None):
    df = load_table(file, sheet=sheet)
    require_columns(df, *columns)

    banner(f"Redacting PII in {len(columns)} column(s)")
    totals = {}
    for col in columns:
        col_counts = {}
        new_values = []
        for v in df[col]:
            cleaned, counts = (_redact(v) if isinstance(v, str) else (v, {}))
            new_values.append(cleaned)
            for k, n in counts.items():
                col_counts[k] = col_counts.get(k, 0) + n
                totals[k]    = totals.get(k, 0) + n
        df[col] = new_values
        summary = "  ".join(f"{k}:{n}" for k, n in col_counts.items()) or "nothing matched"
        print(f"  {col:<25}  {summary}")

    if totals:
        print(f"\nTotal replacements: " + ", ".join(f"{k}={n}" for k, n in totals.items()))
    else:
        print("\nNo PII patterns matched. (That's a clean column -- or the patterns missed.)")

    p = Path(file)
    out = Path(save_to) if save_to else p.with_name(p.stem + "_redacted.xlsx")
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    else:
        df.to_excel(out, index=False)
    print(f"wrote: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Mask emails / phones / IDs in free text.")
    p.add_argument("file")
    p.add_argument("--column", "--columns", dest="columns", nargs="+", required=True,
                   help="Free-text column(s) to scan")
    p.add_argument("--sheet", default=None)
    p.add_argument("--save", dest="save_to", default=None)
    args = p.parse_args()
    redact_pii(args.file, args.columns, args.sheet, args.save_to)
