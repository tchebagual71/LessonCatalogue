"""An independent row count: how many rows went in, how many came out?

    python count_rows.py bank_export_messy.csv out/cleaned.csv

It does not understand dates or money on purpose. It only counts, so it
cannot share a bug with the cleaner it is checking.
"""

import csv
import sys


def count_rows_after_header(path, header_first_cell="date"):
    """Count non-blank rows below the row whose first cell is 'date'."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    for i, row in enumerate(rows):
        if row and row[0].strip().lower() == header_first_cell:
            return sum(1 for r in rows[i + 1:] if any(c.strip() for c in r))
    raise SystemExit(f"No header row starting with {header_first_cell!r} in {path}")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python count_rows.py ORIGINAL.csv CLEANED.csv")
    rows_in = count_rows_after_header(sys.argv[1])
    rows_out = count_rows_after_header(sys.argv[2])
    print(f"Rows in the original (after the header, not blank): {rows_in}")
    print(f"Rows in the cleaned file:                           {rows_out}")
    print(f"Rows that did not make it:                          {rows_in - rows_out}")


if __name__ == "__main__":
    main()
