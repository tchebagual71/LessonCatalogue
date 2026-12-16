"""Tests for days_until. From the example folder run:

    python -m pytest -q

Every expected number below was worked out by hand on a calendar BEFORE the
code was trusted. That is the point: if the code and the expected numbers come
from the same place, the test proves nothing.
"""

from datetime import date

import pytest

from days_until import days_until

# today,        month, day, expected, why this case is here
CASES = [
    ("2026-12-16", 12, 25, 9, "ordinary case, later this month"),
    ("2026-12-16", 12, 16, 0, "it is today"),
    ("2026-12-16", 12, 15, 364, "it was yesterday, so nearly a full year"),
    ("2026-12-31", 1, 1, 1, "over the end of the year"),
    ("2026-01-31", 2, 1, 1, "over the end of a month"),
    ("2025-02-28", 3, 1, 1, "end of February, ordinary year"),
    ("2024-02-28", 3, 1, 2, "end of February, leap year"),
    ("2025-01-01", 12, 31, 364, "whole ordinary year"),
    ("2024-01-01", 12, 31, 365, "whole leap year"),
    ("2023-06-01", 3, 1, 274, "next year, with 29 February 2024 in the way"),
    ("2023-12-31", 3, 1, 61, "over new year into a leap year"),
    ("2023-03-01", 2, 29, 365, "29 February, next one is real (2024)"),
    ("2024-02-29", 2, 29, 0, "29 February, and it is today"),
    ("2025-01-10", 2, 29, 49, "29 February in an ordinary year counts as the 28th"),
    ("2025-02-28", 2, 29, 0, "29 February birthday, celebrated today"),
    ("2025-03-01", 2, 29, 364, "29 February, just missed, next year is ordinary too"),
    ("2024-03-01", 2, 29, 364, "29 February, just missed in a leap year"),
]


@pytest.mark.parametrize(
    "today, month, day, expected, why",
    CASES,
    ids=[f"{c[0]} to {c[1]:02d}-{c[2]:02d}: {c[4]}" for c in CASES],
)
def test_days_until(today, month, day, expected, why):
    assert days_until(month, day, today=date.fromisoformat(today)) == expected


@pytest.mark.parametrize("month, day", [(2, 30), (4, 31), (13, 1), (0, 10), (6, 0)])
def test_dates_that_never_exist_are_refused(month, day):
    with pytest.raises(ValueError):
        days_until(month, day, today=date(2026, 12, 16))


def test_answer_is_never_negative_and_never_more_than_a_year():
    start = date(2023, 1, 1).toordinal()
    for offset in range(0, 4 * 366, 5):
        today = date.fromordinal(start + offset)
        for month, day in [(1, 1), (2, 28), (2, 29), (3, 1), (7, 4), (12, 31)]:
            assert 0 <= days_until(month, day, today=today) <= 366
