"""Clean a messy bank-style CSV export and summarise it by month and category.

Usage:
    python clean_bank_export.py bank_export_messy.csv
    python clean_bank_export.py bank_export_messy.csv --out out --keep-duplicates
    python clean_bank_export.py my_export.csv --month-first      # for 01/31/2026 style dates

Writes three files into the output folder (default: out/):
    cleaned.csv    every row that was understood, in one tidy format
    rejected.csv   every row that was NOT understood, with the reason
    summary.csv    net amount per month and category

The rule this script follows: every row that comes in is accounted for.
Nothing is skipped quietly. Standard library only.
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

WANTED = ["date", "description", "category", "amount"]
TEXT_DATE_FORMATS = ["%Y-%m-%d", "%d %b %Y", "%b %d, %Y", "%d %B %Y", "%B %d, %Y"]


class RowProblem(Exception):
    """This one row could not be understood. The message says why."""


def parse_date(text, day_first=True):
    text = " ".join(text.split())
    if not text:
        raise RowProblem("date is empty")
    formats = TEXT_DATE_FORMATS + (["%d/%m/%Y"] if day_first else ["%m/%d/%Y"])
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise RowProblem(f"cannot read date {text!r}")


def parse_amount(text):
    """'$1,250.00' -> 1250.00, '(78.33)' -> -78.33, '-$ 11.99' -> -11.99."""
    t = text.strip()
    if not t:
        raise RowProblem("amount is empty")
    negative = False
    if t.startswith("(") and t.endswith(")"):      # accountants write negatives in brackets
        negative = True
        t = t[1:-1]
    t = t.replace("$", "").replace(",", "").replace(" ", "")
    if t.startswith("-"):
        negative = not negative
        t = t[1:]
    elif t.startswith("+"):
        t = t[1:]
    try:
        value = Decimal(t)
    except InvalidOperation:
        raise RowProblem(f"cannot read amount {text.strip()!r}")
    if not value.is_finite():
        raise RowProblem(f"cannot read amount {text.strip()!r}")
    return -value if negative else value


def clean_category(text):
    t = " ".join(text.split())
    return t.capitalize() if t else "Uncategorised"


def slash_date_evidence(rows):
    """Look at dates like 20/01/2026: which number can only be the day?"""
    day_first = month_first = 0
    for row in rows:
        parts = row[0].strip().split("/") if row else []
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            a, b = int(parts[0]), int(parts[1])
            if a > 12 >= b:
                day_first += 1
            elif b > 12 >= a:
                month_first += 1
    return day_first, month_first


def clean_file(path, day_first=True, keep_duplicates=False):
    """Read the export and sort every row into exactly one pile."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        all_rows = list(csv.reader(f))

    # 1. Find the header row; everything above it is the bank's preamble.
    header_at = None
    for i, row in enumerate(all_rows):
        names = [c.strip().lower() for c in row]
        if all(w in names for w in WANTED):
            header_at = i
            col = {w: names.index(w) for w in WANTED}
            break
    if header_at is None:
        raise SystemExit(f"Cannot find a header row with the columns {WANTED} in {path}")

    result = {
        "preamble_lines": header_at,
        "blank": 0,
        "data_rows": 0,       # non-blank rows after the header
        "cleaned": [],        # (date, description, category, amount)
        "duplicates": [],     # (line number, row)
        "rejected": [],       # (line number, reason, row)
    }
    result["evidence"] = slash_date_evidence(all_rows[header_at + 1:])

    seen = set()
    for i, row in enumerate(all_rows[header_at + 1:], start=header_at + 2):
        # i is the row's number counting from 1, as a spreadsheet would show it.
        if not any(cell.strip() for cell in row):
            result["blank"] += 1
            continue
        result["data_rows"] += 1
        try:
            if len(row) <= max(col.values()):
                raise RowProblem(f"only {len(row)} columns")
            when = parse_date(row[col["date"]], day_first)
            amount = parse_amount(row[col["amount"]])
        except RowProblem as problem:
            result["rejected"].append((i, str(problem), row))
            continue
        description = " ".join(row[col["description"]].split())
        record = (when, description, clean_category(row[col["category"]]), amount)
        if record in seen and not keep_duplicates:
            result["duplicates"].append((i, row))
            continue
        seen.add(record)
        result["cleaned"].append(record)
    return result


def summarise(cleaned):
    """Net amount per (month, category), plus money in and out per month."""
    by_cell = defaultdict(Decimal)
    by_month = defaultdict(lambda: {"in": Decimal(0), "out": Decimal(0)})
    for when, _desc, category, amount in cleaned:
        month = when.strftime("%Y-%m")
        by_cell[(month, category)] += amount
        by_month[month]["in" if amount > 0 else "out"] += amount
    return by_cell, by_month


def money(d):
    return f"{d:,.2f}"


def write_outputs(result, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "cleaned.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "description", "category", "amount"])
        for when, desc, cat, amount in sorted(result["cleaned"]):
            w.writerow([when.isoformat(), desc, cat, f"{amount:.2f}"])
    with open(out_dir / "rejected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row_number", "reason", "original_row"])
        for line, reason, row in result["rejected"]:
            w.writerow([line, reason, " | ".join(row)])
    by_cell, _ = summarise(result["cleaned"])
    with open(out_dir / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "category", "net_amount"])
        for (month, cat), total in sorted(by_cell.items()):
            w.writerow([month, cat, f"{total:.2f}"])


def build_report(result, day_first=True):
    lines = []
    n_clean, n_dup, n_rej = len(result["cleaned"]), len(result["duplicates"]), len(result["rejected"])
    accounted = n_clean + n_dup + n_rej
    lines.append("ROW COUNT CHECK")
    lines.append(f"  Rows after the header (not blank): {result['data_rows']:>4}")
    lines.append(f"  Cleaned and kept:                  {n_clean:>4}")
    lines.append(f"  Exact duplicates removed:          {n_dup:>4}")
    lines.append(f"  Rejected (see rejected.csv):       {n_rej:>4}")
    verdict = "OK, every row is accounted for" if accounted == result["data_rows"] else "MISMATCH, rows are missing"
    lines.append(f"  {n_clean} + {n_dup} + {n_rej} = {accounted}   {verdict}")
    lines.append(f"  (Also skipped: {result['preamble_lines']} line(s) above the header, {result['blank']} blank row(s).)")

    d, m = result["evidence"]
    order = "day/month/year" if day_first else "month/day/year"
    lines.append("")
    if d and m:
        lines.append(f"Dates like 03/01/2026 were read as {order}. WARNING: this file mixes both orders.")
    elif (d and day_first) or (m and not day_first):
        lines.append(f"Dates like 03/01/2026 were read as {order}. {d or m} date(s) in the file only work that way.")
    elif d or m:
        lines.append(f"Dates like 03/01/2026 were read as {order}. WARNING: {d or m} date(s) only work the other way round.")
    else:
        lines.append(f"Dates like 03/01/2026 were read as {order}. Nothing in the file proves that. Check with your bank.")

    for title, items in (("Duplicates removed", [(n, r) for n, r in result["duplicates"]]),
                         ("Rejected", [(n, r, why) for n, why, r in result["rejected"]])):
        if items:
            lines.append("")
            lines.append(f"{title}:")
            for item in items:
                text = f"  row {item[0]}: {' | '.join(c.strip() for c in item[1])}"
                if len(item) == 3:
                    text += f"   <-- {item[2]}"
                lines.append(text)

    by_cell, by_month = summarise(result["cleaned"])
    months = sorted(by_month)
    categories = sorted({cat for _m, cat in by_cell})
    width = max([len(c) for c in categories] + [10])
    lines.append("")
    lines.append("NET AMOUNT BY MONTH AND CATEGORY (minus means money out)")
    lines.append("  " + "Category".ljust(width) + "".join(mo.rjust(12) for mo in months) + "Total".rjust(12))
    for cat in categories:
        cells = [by_cell.get((mo, cat), Decimal(0)) for mo in months]
        lines.append("  " + cat.ljust(width) + "".join(money(c).rjust(12) for c in cells) + money(sum(cells)).rjust(12))
    for label, key in (("Money in", "in"), ("Money out", "out")):
        cells = [by_month[mo][key] for mo in months]
        lines.append("  " + label.ljust(width) + "".join(money(c).rjust(12) for c in cells) + money(sum(cells)).rjust(12))
    nets = [by_month[mo]["in"] + by_month[mo]["out"] for mo in months]
    lines.append("  " + "Net".ljust(width) + "".join(money(c).rjust(12) for c in nets) + money(sum(nets)).rjust(12))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Clean a messy bank CSV export and summarise it.")
    parser.add_argument("csv_file")
    parser.add_argument("--out", default="out", help="folder for cleaned.csv, rejected.csv, summary.csv")
    parser.add_argument("--month-first", action="store_true", help="read 01/02/2026 as January 2nd")
    parser.add_argument("--keep-duplicates", action="store_true", help="keep rows that are exact copies")
    args = parser.parse_args(argv)

    day_first = not args.month_first
    result = clean_file(args.csv_file, day_first=day_first, keep_duplicates=args.keep_duplicates)
    write_outputs(result, args.out)
    print(build_report(result, day_first))
    print(f"\nWrote cleaned.csv, rejected.csv and summary.csv to {args.out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
