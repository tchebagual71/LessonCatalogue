"""Run from the example folder:  python -m pytest tests -q"""

import csv
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXAMPLE))

import clean_bank_export as cbe  # noqa: E402
import count_rows  # noqa: E402
import first_draft_cleaner  # noqa: E402

MESSY = EXAMPLE / "bank_export_messy.csv"


# ----- amounts -----

@pytest.mark.parametrize("text, expected", [
    ("-36.28", "-36.28"),
    ("-$8.33", "-8.33"),
    ("-$ 11.99", "-11.99"),
    ("(78.33)", "-78.33"),
    ("(1,250.00)", "-1250.00"),
    ("-1,104.50", "-1104.50"),
    ("+2,840.00", "2840.00"),
    ("$ 45.00", "45.00"),
    (" 23.40 ", "23.40"),
])
def test_amount_formats(text, expected):
    assert cbe.parse_amount(text) == Decimal(expected)


@pytest.mark.parametrize("text", ["PENDING", "", "12.5.1", "NaN", "$"])
def test_bad_amounts_are_reported_not_guessed(text):
    with pytest.raises(cbe.RowProblem):
        cbe.parse_amount(text)


# ----- dates -----

@pytest.mark.parametrize("text", ["2026-01-05", "05/01/2026", "5 Jan 2026", "Jan 5, 2026", "  5  Jan 2026 "])
def test_date_formats_day_first(text):
    assert cbe.parse_date(text) == date(2026, 1, 5)


def test_month_first_option():
    assert cbe.parse_date("05/01/2026", day_first=False) == date(2026, 5, 1)


@pytest.mark.parametrize("text", ["31/02/2026", "Closing balance", "", "2026-13-01"])
def test_bad_dates_are_reported(text):
    with pytest.raises(cbe.RowProblem):
        cbe.parse_date(text)


# ----- the sample file -----

@pytest.fixture(scope="module")
def result():
    return cbe.clean_file(MESSY)


def test_every_row_is_accounted_for(result):
    assert result["data_rows"] == 49
    assert len(result["cleaned"]) == 45
    assert len(result["duplicates"]) == 1
    assert len(result["rejected"]) == 3
    assert len(result["cleaned"]) + len(result["duplicates"]) + len(result["rejected"]) == result["data_rows"]
    assert result["blank"] == 4


def test_independent_counter_agrees(result):
    assert count_rows.count_rows_after_header(MESSY) == result["data_rows"]


def test_rejected_rows_and_reasons(result):
    reasons = [reason for _line, reason, _row in result["rejected"]]
    assert reasons == [
        "cannot read amount 'PENDING'",
        "cannot read date '31/02/2026'",
        "cannot read date 'Closing balance'",
    ]


def test_totals_match_the_numbers_the_sample_was_built_from(result):
    by_cell, by_month = cbe.summarise(result["cleaned"])
    assert by_cell[("2026-01", "Groceries")] == Decimal("-304.24")
    assert by_cell[("2026-02", "Groceries")] == Decimal("-329.42")
    assert by_cell[("2026-03", "Groceries")] == Decimal("-384.80")
    assert by_cell[("2026-01", "Eating out")] == Decimal("-51.50")
    assert by_cell[("2026-02", "Income")] == Decimal("2885.00")
    assert by_cell[("2026-03", "Transport")] == Decimal("-41.60")
    assert by_cell[("2026-01", "Rent")] == Decimal("-1250.00")
    assert sum(amount for *_rest, amount in result["cleaned"]) == Decimal("1964.64")
    assert sorted(by_month) == ["2026-01", "2026-02", "2026-03"]


def test_categories_are_merged_whatever_the_capitals(result):
    cats = {cat for _d, _desc, cat, _a in result["cleaned"]}
    assert cats == {"Eating out", "Groceries", "Home", "Income", "Rent", "Subscriptions", "Transport", "Utilities"}


def test_keep_duplicates_option():
    r = cbe.clean_file(MESSY, keep_duplicates=True)
    assert len(r["cleaned"]) == 46 and r["duplicates"] == []


def test_wrong_date_order_is_visible_not_silent():
    r = cbe.clean_file(MESSY, day_first=False)
    assert len(r["rejected"]) > 3          # 20/01/2026 has no month 20: rejected, with a reason
    assert len(r["cleaned"]) + len(r["duplicates"]) + len(r["rejected"]) == r["data_rows"]
    assert "WARNING" in cbe.build_report(r, day_first=False)


def test_outputs_are_written(tmp_path, capsys):
    assert cbe.main([str(MESSY), "--out", str(tmp_path / "out")]) == 0
    printed = capsys.readouterr().out
    assert "45 + 1 + 3 = 49   OK, every row is accounted for" in printed
    with open(tmp_path / "out" / "cleaned.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["date", "description", "category", "amount"]
    assert len(rows) == 46
    assert rows[1] == ["2026-01-01", "RIVERSIDE APARTMENTS RENT", "Rent", "-1250.00"]
    assert count_rows.count_rows_after_header(tmp_path / "out" / "cleaned.csv") == 45
    assert len((tmp_path / "out" / "rejected.csv").read_text(encoding="utf-8").splitlines()) == 4
    assert (tmp_path / "out" / "summary.csv").exists()


def test_no_header_is_a_clear_error(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="Cannot find a header row"):
        cbe.clean_file(p)


def test_short_row_is_rejected_with_a_reason(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("Date,Description,Category,Amount\n2026-01-01,only two\n", encoding="utf-8")
    r = cbe.clean_file(p)
    assert r["cleaned"] == [] and r["rejected"][0][1] == "only 2 columns"


# ----- the staged first draft really has the bug -----

def test_first_draft_silently_loses_real_transactions():
    cleaned = first_draft_cleaner.clean(MESSY)
    assert len(cleaned) == 39                       # 49 in; only 4 of the missing 10 are explained
    groceries = sum(a for _d, _desc, cat, a in cleaned if cat == "Groceries")
    assert round(groceries, 2) == -642.12           # the true figure is -1,018.46
    assert not any(desc == "THE PIE SHOP" and d.startswith("2026-01") for d, desc, _c, _a in cleaned)
