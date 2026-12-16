"""Days until the next time a date comes round (a birthday, a holiday).

Use it from the command line:

    python days_until.py 12-25
    python days_until.py 02-29 --today 2025-01-10

or from other code:

    from days_until import days_until
    days_until(12, 25)
"""

import argparse
import calendar
from datetime import date


def occurrence_in_year(year, month, day):
    """The date this month and day falls on in the given year.

    29 February only exists in leap years. In every other year this helper
    uses 28 February instead. That is a decision, not a fact: some people
    would pick 1 March. It is written down here and tested on purpose.
    """
    if month == 2 and day == 29 and not calendar.isleap(year):
        return date(year, 2, 28)
    return date(year, month, day)


def days_until(month, day, today=None):
    """Whole days from today until the next time month/day comes round.

    Returns 0 when it is today. Never returns a negative number.
    Raises ValueError for a date that never exists, such as 30 February.
    """
    if today is None:
        today = date.today()

    # 2000 was a leap year, so this accepts 29 February and rejects
    # anything that is never a real date (month 13, 31 April, 30 February).
    date(2000, month, day)

    target = occurrence_in_year(today.year, month, day)
    if target < today:
        target = occurrence_in_year(today.year + 1, month, day)
    return (target - today).days


def describe(month, day, today=None):
    """A sentence for people, for example '9 days until 25 December'."""
    if today is None:
        today = date.today()
    days = days_until(month, day, today)
    name = f"{day} {calendar.month_name[month]}"
    if days == 0:
        return f"{name} is today."
    if days == 1:
        return f"1 day until {name}."
    return f"{days} days until {name}."


def main(argv=None):
    parser = argparse.ArgumentParser(description="Days until the next MM-DD.")
    parser.add_argument("when", help="month and day as MM-DD, for example 12-25")
    parser.add_argument(
        "--today",
        help="pretend today is this date (YYYY-MM-DD); handy for checking edge cases",
    )
    args = parser.parse_args(argv)

    try:
        month_text, day_text = args.when.split("-")
        month, day = int(month_text), int(day_text)
        today = date.fromisoformat(args.today) if args.today else date.today()
        print(describe(month, day, today))
    except ValueError:
        parser.error("not a real date. Use MM-DD, for example 12-25, and --today YYYY-MM-DD.")


if __name__ == "__main__":
    main()
