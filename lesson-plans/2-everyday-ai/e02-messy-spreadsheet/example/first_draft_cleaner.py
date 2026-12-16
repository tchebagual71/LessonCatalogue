"""STAGED EXAMPLE OF THE CATCH. Do not use this one on real money.

This is the kind of first draft an AI often writes. It runs with no errors,
prints a tidy summary, and is wrong: the `except: continue` below was meant to
skip junk lines (the bank's title lines, blank rows, the closing balance), but
it also throws away every real transaction the script does not understand.
Here that is any amount written in brackets, like (78.33).

Nothing tells you. The totals just come out smaller.

    python first_draft_cleaner.py bank_export_messy.csv
    python count_rows.py bank_export_messy.csv out_draft/cleaned.csv
"""

import csv
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y", "%b %d, %Y"]


def parse_date(text):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            pass
    raise ValueError(text)


def clean(path):
    cleaned = []
    seen = set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            try:
                date = parse_date(row[0])
                amount = float(row[3].replace("$", "").replace(",", "").replace(" ", ""))
            except Exception:
                continue            # THE BUG: skips junk lines AND real rows, silently
            record = (date.strftime("%Y-%m-%d"), row[1].strip(), row[2].strip().capitalize(), amount)
            if record in seen:
                continue
            seen.add(record)
            cleaned.append(record)
    return cleaned


def main():
    cleaned = clean(sys.argv[1])
    out = Path("out_draft")
    out.mkdir(exist_ok=True)
    with open(out / "cleaned.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "description", "category", "amount"])
        w.writerows(cleaned)

    totals = defaultdict(float)
    for date, _desc, category, amount in cleaned:
        totals[(date[:7], category)] += amount
    print("Month    Category          Net amount")
    for (month, category), total in sorted(totals.items()):
        print(f"{month}  {category:<16} {total:>11,.2f}")
    print(f"\nDone. Cleaned file written to {out}/cleaned.csv")


if __name__ == "__main__":
    main()
