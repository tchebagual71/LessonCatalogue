"""STAGED FILE for the episode. Do not use this for anything real.

This is the kind of first answer you get when you ask for a "days until"
function without saying anything about edge cases. It reads well, it gives
the right number for ordinary dates, and it is wrong in two places:

  1. "Next year" is done by adding 365 days. A year with a 29 February in the
     way has 366, so some answers are one day short.
  2. 29 February is never handled. In a year that is not a leap year,
     date(year, 2, 29) raises ValueError, so the function crashes.

To show the tests catching it: copy this file into your working folder under
the name days_until.py, then run the tests.
"""

from datetime import date, timedelta


def days_until(month, day, today=None):
    """Return the number of days until the next occurrence of month/day."""
    if today is None:
        today = date.today()

    target = date(today.year, month, day)

    # If the date has already passed this year, use next year's instead.
    if target < today:
        target = target + timedelta(days=365)

    return (target - today).days


if __name__ == "__main__":
    import sys

    month, day = (int(part) for part in sys.argv[1].split("-"))
    print(f"{days_until(month, day)} days until {sys.argv[1]}")
