# S1E02: Never trust, always test

## At a glance

- **Promise:** after this the viewer can take code an AI wrote, work out the cases
  where it could be wrong, and let a small set of tests prove whether it is.
- **You build:** a Python "days until" helper (days until a birthday or holiday) with
  a test file that catches a wrong answer the AI gave with full confidence.
- **Runtime target:** 11-13 minutes.
- **Viewer needs:** Python 3 installed, a text editor, a terminal, any AI assistant.
  S1E01 helps (the four-part prompt) but is not required.
- **Working titles:**
  - Never trust, always test: catching AI code that looks right
  - The AI's code looked perfect. It was wrong on 29 February
  - How I check code I did not write
- **Thumbnail idea:** a terminal with "7 failed" in red next to a calendar page showing
  29 February circled. Words: "LOOKED RIGHT. WASN'T."

## Why this is worth an episode

AI code fails in a particular way: it is right for the inputs you would try by hand and
wrong at the edges, and it reads as if it were correct. Reading harder does not fix
that; a list of cases with answers you worked out yourself does. The viewer learns the
habit (edge cases first, expected answers from somewhere other than the code) on a
problem small enough to check with a wall calendar.

## New to you?

- **Edge case.** An input at the boundary of what the code handles: the first or last
  of something, zero, "today", the end of a month, a leap day. Ordinary cases tell you
  the idea is right. Edge cases tell you the code is right.
- **Leap years.** A year has 366 days when it is divisible by 4, except century years,
  which must be divisible by 400 (2000 was a leap year, 1900 was not, 2100 will not
  be). 2024 and 2028 are leap years; 2023, 2025, 2026 and 2027 are not. Python knows
  this: `calendar.isleap(2024)` is `True`.
- **Python's `date`.** `from datetime import date`. `date(2026, 12, 25)` is a date.
  Subtracting two dates gives a `timedelta`; its `.days` is the whole number of days
  between them. `date(2025, 2, 29)` does not return a wrong date, it raises
  `ValueError`, because that day does not exist. That is good behaviour and is exactly
  where naive code crashes.
- **A decision hiding in the problem.** Someone born on 29 February: when is their
  birthday in 2025? There is no correct answer, only a choice (28 February or
  1 March). The reference picks 28 February. An AI will pick one without telling you,
  or not notice the question exists. Finding questions like this is half the value of
  listing edge cases.
- **A test** is a small piece of code that calls your code with a known input and
  checks the answer: `assert days_until(...) == 9`. `assert` does nothing when the
  statement is true and stops with an error when it is false.
- **pytest** is the standard Python tool that finds functions whose names start with
  `test_`, runs them all, and reports which failed and why. Install it once with
  `python -m pip install pytest`. It comes from the Python Package Index, the official
  place Python packages are published. Run it with `python -m pytest -q` from the
  folder that holds your code. On macOS and Linux the command may be `python3`; on
  Windows `py` also works.
- **`parametrize`.** The test file uses `@pytest.mark.parametrize` to run one test
  function once per row of a table. You do not need to explain the decorator in
  detail: say "this runs the same check for every row".
- **Where expected numbers come from.** This is the rule that makes the episode work:
  the expected answer in a test must not come from the code being tested, and
  preferably not from the same AI in the same breath. Count on a calendar, use a
  second method, or use a fact you know. If the AI writes both the function and the
  expected numbers, a matching pair of mistakes passes.
- **Passing a fake "today".** The function takes `today` as an optional input so a test
  can say "pretend it is 28 February 2025". Code that reads the real clock inside
  cannot be tested for dates that are not today. Asking for this is part of the
  prompt.
- **Try off camera:** in a Python prompt, type `from datetime import date`, then
  `date(2025, 2, 29)` and read the error. Then `(date(2024, 3, 1) - date(2024, 2, 28)).days`
  (it is 2).

## Before you film

- Python 3.10 or newer from the official Python site. Check with `python --version`.
- `python -m pip install pytest`, then `python -m pytest --version` to confirm.
- Make an empty working folder, for example `days/`, with an empty `tests/` folder
  inside it. You save the AI's files here on camera. Do not film inside `example/`.
- Check the reference: from `example/` run `python -m pytest -q`. Expect
  `23 passed`.
- Rehearse the staged failure: copy `example/staged_wrong_days_until.py` into a spare
  folder as `days_until.py`, copy `example/tests/` next to it, run
  `python -m pytest -q`. Expect `7 failed, 16 passed`.
- Have a calendar that shows 2023 to 2025 ready on screen (a calendar app or a printed
  year view), for counting days by hand in segment 3.
- Fresh AI conversation. Terminal font 18 or larger, editor font 18 or larger.
- The expected numbers in this plan that depend on the real date (segment 1) were
  written with today as 16 December 2026. On the day, use `--today` or work out the
  number for your filming date first.

## Cold open (first 30 seconds)

On screen: a terminal. Run `python days_until.py 12-25` (your AI's first version, or
the staged one). It prints a number and it is correct; check it against a calendar in
one glance. Then run `python -m pytest -q`: a wall of red ending in `7 failed`.

Say: this code gave me the right answer every time I tried it. It is also wrong, and
it crashes for anyone born on 29 February. I did not find that by reading it. Here is
how I found it.

If the red output comes from the staged file rather than from your AI's own first
answer, change the line to "code like this" and say in segment 5 that it is staged.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | AI chat, then editor and terminal | A normal request gets normal-looking code. Try a few dates you can check by eye. All correct. This is the moment most people stop. | Send P1. Save as `days_until.py`. Run it for two or three dates. |
| 2 | 2:00-3:30 | AI chat: a list of edge cases, no code | Ask where it could be wrong, before asking for tests. The list is the useful part. One item is a decision, not a fact: 29 February in an ordinary year. You decide it, out loud. | Send P2. Read the list. Pick the rule for 29 February. |
| 3 | 3:30-5:30 | A table of cases next to a calendar | Expected numbers come from me, not from the code and not from the AI. Count two of them by hand on camera; the rest were counted before filming. | Fill in the table from "Test it on camera". Count the 274 case month by month. |
| 4 | 5:30-7:00 | AI chat, test file saved, terminal | The AI is good at turning a table into test code; that part is typing, not judgement. Install pytest once, run it. | Send P3 with your table. Save as `tests/test_days_until.py`. Run `python -m pytest -q`. |
| 5 | 7:00-8:45 | Red test output, scrolled slowly | Read one failure top to bottom: which case, what it expected, what it got. One answer is off by one day. Another is not a wrong number at all, it is a crash. | Point at `assert 273 == 274` and at `ValueError: day is out of range for month`. If your AI's version passes everything, say so and switch to the staged file. |
| 6 | 8:45-10:45 | AI chat, new code, green output | Give it the failures, not your opinion. Tell it the tests are right and must not change. Run again. Green means these cases pass, nothing more. | Send P4. Replace `days_until.py`. Run `python -m pytest -q` until it says `23 passed`. |
| 7 | 10:45-11:45 | The fixed function in the editor | Now read it, with the tests as a guide to what each line is for. Show the two lines that changed. | Point at the 29 February rule and at how "next year" is built. |
| 8 | 11:45-12:30 | Terminal with the green line | The one idea. Challenge. Next episode. | Say "The one idea". |

## Prompts

**P1 (an ordinary request)**

> Write a Python function `days_until(month, day, today=None)` that returns how many
> days there are until the next time that month and day comes round, for example the
> next 25 December. `today` is a `datetime.date`; if it is not given, use the real
> date. Standard library only. Also let me run the file from the command line like
> `python days_until.py 12-25`. Put it all in one file called `days_until.py`.

This prompt leaves the edge cases out on purpose; that is honest, because it is how
people ask. A typical answer builds this year's date, and if it has passed, moves to
next year. What must be true of any answer for the episode to continue: the function
is called `days_until`, takes `month`, `day` and an optional `today`, and returns a
whole number. If the names differ, ask for exactly that signature; the tests depend on
it. Many answers will be correct for ordinary dates and wrong or crashing for
29 February. Some will already handle it. You find out in segment 5, not before.

**P2 (where could it be wrong?)**

> Do not write any code yet. List the edge cases for `days_until`: inputs where a
> simple version could give the wrong answer or crash. For each one, say in one line
> why it is risky. Point out any case where the right answer is a decision I have to
> make rather than a fact.

A good answer includes most of: the date is today; the date was yesterday; crossing
the end of a month; crossing the end of the year; February in a leap year and in an
ordinary year; a full year that contains a 29 February; a 29 February target in a year
that has none (the decision); dates that never exist, such as 30 February. If it
misses the 29 February decision, ask: "What should happen for someone born on
29 February when this year is not a leap year?" If it gives expected numbers, ignore
them; yours come from the calendar.

**P3 (table to tests)**

> Turn this table into a pytest file, `tests/test_days_until.py`, that imports
> `days_until` from `days_until.py`. Use one parametrized test with a readable name
> for each row. The expected numbers are mine and were counted on a calendar: copy
> them exactly and do not recalculate or "correct" them. Rule for 29 February: in a
> year that is not a leap year it counts as 28 February. Add a second test that
> `days_until` raises `ValueError` for dates that never exist: 30 February, 31 April,
> month 13, month 0, day 0. Do not change `days_until.py`.
>
> today, month, day, expected, why
> 2026-12-16, 12, 25, 9, ordinary case
> 2026-12-16, 12, 16, 0, it is today
> 2026-12-16, 12, 15, 364, it was yesterday
> 2026-12-31, 1, 1, 1, over the end of the year
> 2026-01-31, 2, 1, 1, over the end of a month
> 2025-02-28, 3, 1, 1, end of February in an ordinary year
> 2024-02-28, 3, 1, 2, end of February in a leap year
> 2025-01-01, 12, 31, 364, whole ordinary year
> 2024-01-01, 12, 31, 365, whole leap year
> 2023-06-01, 3, 1, 274, next year with 29 February 2024 in the way
> 2023-12-31, 3, 1, 61, over new year into a leap year
> 2023-03-01, 2, 29, 365, 29 February and the next one is real
> 2024-02-29, 2, 29, 0, 29 February and it is today
> 2025-01-10, 2, 29, 49, 29 February in an ordinary year counts as the 28th
> 2025-02-28, 2, 29, 0, 29 February birthday celebrated today
> 2025-03-01, 2, 29, 364, 29 February just missed and next year is ordinary
> 2024-03-01, 2, 29, 364, 29 February just missed in a leap year

A good answer is a short file with the table as a list, one test function that calls
`days_until(month, day, today=date.fromisoformat(today))` and compares with
`expected`, and a second test using `pytest.raises(ValueError)`. Check two things
before running: the numbers in the file match your table (assistants sometimes
"helpfully" change one), and it did not touch `days_until.py`. If its test file looks
very different from `example/tests/test_days_until.py`, that is fine as long as every
row is there. If you would rather not depend on it, use the reference test file and
say so.

**P4 (the failures, and what not to touch)**

> I ran the tests. Here is the full output. [paste the pytest output]
>
> The tests and their expected numbers are correct: do not change them. Fix
> `days_until.py` so they all pass. Two things I can see: one answer is a day short
> when a 29 February falls between today and the date, and 29 February as a target
> crashes in years that are not leap years. Use real calendar dates to find next
> year's date; do not add 365 days. Tell me in two sentences what was wrong.

A good answer builds next year's date as a real date (`date(today.year + 1, month,
day)`), handles 29 February with a leap-year check, and still raises `ValueError` for
impossible dates. Run the tests again. If some still fail, paste the new output with
the same instruction; do not describe the failure in your own words when you can paste
it. If the answer edits the test file or the expected numbers to make them pass,
reject it and say why on camera: that is the test being changed to fit the code.

## Reference solution

Files in `example/`:

- `days_until.py`: the correct helper and its command line. Run
  `python days_until.py 12-25`, or with a pretend date:
  `python days_until.py 02-29 --today 2025-01-10`.
- `tests/test_days_until.py`: 23 tests. Run `python -m pytest -q` from `example/`.
- `staged_wrong_days_until.py`: the staged first answer with two real mistakes. Not
  imported by anything; copy it over `days_until.py` in a spare folder to use it.

The lines to point at:

```python
def occurrence_in_year(year, month, day):
    if month == 2 and day == 29 and not calendar.isleap(year):
        return date(year, 2, 28)
    return date(year, month, day)


def days_until(month, day, today=None):
    if today is None:
        today = date.today()

    date(2000, month, day)

    target = occurrence_in_year(today.year, month, day)
    if target < today:
        target = occurrence_in_year(today.year + 1, month, day)
    return (target - today).days
```

- `occurrence_in_year` is the 29 February decision, written once, in one place.
- `date(2000, month, day)` looks odd and is worth a sentence: 2000 was a leap year, so
  this line accepts 29 February and raises `ValueError` for anything that is never a
  date. Its result is thrown away; it is there only to refuse bad input.
- `if target < today` uses `<`, not `<=`, which is why "today" returns 0 and not a
  year.
- Next year's date is built as a real date. Nothing adds 365.

Compare with the staged version:

```python
    target = date(today.year, month, day)

    # If the date has already passed this year, use next year's instead.
    if target < today:
        target = target + timedelta(days=365)

    return (target - today).days
```

The comment says "next year's". The code says "365 days later". Those are the same
thing three years out of four.

## The catch

**Right in the middle, wrong at the edges.** Date code from an AI is very often correct
for the dates you would try and wrong for the ones you would not. Two common forms,
both in the staged file:

1. Treating a year as 365 days. From 1 June 2023 to 1 March 2024 is 274 days, because
   29 February 2024 is in between. The staged code says 273.
2. Not handling 29 February at all. `date(2025, 2, 29)` raises `ValueError`, so the
   function crashes for a leap-day birthday in three years out of four.

How it looks: nothing looks wrong. `python days_until.py 12-25` prints the right
number. The code is short, commented, and reads well.

How to notice: you cannot rely on reading. Run the tests. With the staged file,
`python -m pytest -q` reports `7 failed, 16 passed`. Two failures are wrong numbers
(`assert 273 == 274`, `assert 60 == 61`) and five are
`ValueError: day is out of range for month`.

The fix: P4. Paste the failures, say the tests stay as they are.

A second catch to mention in segment 6: asked to make failing tests pass, an AI
sometimes changes the tests. Reading which file it changed takes five seconds.

**If it does not happen on the day:** your AI's first answer may pass all 23 tests.
Say so plainly; that is a real result and the tests are what let you say it with
confidence. Then say you are switching to a staged version to show what a failure
looks like: copy `example/staged_wrong_days_until.py` over `days_until.py` in your
working folder and run the tests. Tell the viewer the file is staged and that its two
mistakes are common ones, not ones your AI made today.

## Test it on camera

All results below were produced by running the commands against the files in
`example/`.

1. `python days_until.py 12-25 --today 2026-12-16`. Expect:
   `9 days until 25 December.` (Without `--today` you get the number for your filming
   date; check it on a calendar.)
2. `python days_until.py 12-16 --today 2026-12-16`. Expect: `16 December is today.`
3. `python days_until.py 12-17 --today 2026-12-16`. Expect:
   `1 day until 17 December.` ("day", not "days").
4. `python days_until.py 02-29 --today 2025-01-10`. Expect:
   `49 days until 29 February.` (the rule: it counts as 28 February in 2025).
5. Break it: `python days_until.py 02-30`. Expect a usage line and
   `error: not a real date. Use MM-DD, for example 12-25, and --today YYYY-MM-DD.`
   Same for `python days_until.py banana`.
6. `python -m pytest -q` with the reference `days_until.py`. Expect `23 passed`.
7. Break it properly: the same command with the staged file in place of
   `days_until.py`. Expect `7 failed, 16 passed`, including `assert 273 == 274` and
   `ValueError: day is out of range for month`.
8. The staged file on ordinary dates, to show why it fooled you: with today as
   16 December 2026 it returns 9 for 25 December, 200 for 4 July and 16 for 1 January.
   The reference returns the same three numbers.

Counting the 274 by hand for segment 3 (1 June 2023 to 1 March 2024, first of the
month to first of the next): June 30, July 31, August 31, September 30, October 31,
November 30, December 31, January 31, February 29. Total 274. With a 28-day February
it would be 273, which is what the staged code returns.

## The one idea

Code from an AI is a claim, not a fact, and a claim is only worth what you checked it
against. Think of buying a second-hand car: it looks fine parked on the drive, so you
take it on the motorway, up a hill and through a tight turn before you pay. Edge cases
are the hill and the turn. Decide the answers before you look at the code, let the
tests run them, and trust the result of that, not how tidy the code looks.

## Viewer challenge and next episode

Challenge: add a second function, `days_since(year, month, day, today=None)`, for
"how many days old am I". Write the edge cases and expected numbers first. First
prompt:

> Do not write code yet. I want a Python function
> `days_since(year, month, day, today=None)` that returns how many days have passed
> since that date. List the edge cases where a simple version could be wrong or crash,
> and point out any that are decisions I have to make (for example a date in the
> future).

Next episode: the tests pass, and you still could not say what line 12 does. How to
make an AI explain code you did not write, and how to catch it when the explanation is
wrong.

## Description, chapters, tags

- **Description:** An AI wrote a "days until my birthday" function that gave the right
  answer every time I tried it, and was still wrong. This episode shows how I list
  edge cases, work out the expected answers myself, and let a small test file catch
  what reading the code never would.
- **Chapters:**
  - `0:00 It works. It is also wrong`
  - `0:30 Asking for the function`
  - `2:00 Where could it be wrong?`
  - `3:30 Expected answers come from you`
  - `5:30 Turning the table into tests`
  - `7:00 Reading the failures`
  - `8:45 Fixing it without touching the tests`
  - `10:45 Reading the fixed code`
  - `11:45 The one idea and your challenge`
- **Tags:** AI coding, Python for beginners, pytest, testing code, edge cases, leap
  year bug, coding with AI, learn to code

## Verification status

- **Run here** (Python 3.13.18, pytest 9.1.1):
  - `python -m pytest -q` in `example/`: `23 passed`.
  - All 17 expected numbers in the table were recomputed by a separate throwaway
    script that steps forward one calendar day at a time and counts, without using
    date subtraction or the reference code: 17 of 17 matched. The 274 case was also
    added up month by month as shown above.
  - Steps 1 to 5 of "Test it on camera": run as written; the expected text is the
    output that was printed. Step 5 exits with status 2.
  - Step 7: `staged_wrong_days_until.py` copied as `days_until.py` next to a copy of
    `tests/` in a scratch folder, `python -m pytest -q`: `7 failed, 16 passed`. The
    failures were `assert 273 == 274`, `assert 60 == 61`, and
    `ValueError: day is out of range for month` five times (four table rows and the
    never-negative sweep).
  - Step 8: the three values (9, 200, 16) were printed from both files.
- **Not run:**
  - No prompt was sent to any AI assistant. P1 to P4 are untested as prompts.
  - Not run on Windows or macOS, or on a Python older than 3.13. The code uses nothing
    newer than `date.fromisoformat` (Python 3.7). The exact wording of the
    `ValueError` message can differ between Python versions; check what yours prints
    before quoting it on camera.
  - The viewer challenge (`days_since`) was not built.
- **Depends on the AI's answer:** whether the first `days_until.py` fails any tests at
  all (segment 5), how many rounds P4 takes, and what the AI's test file looks like.
  The table of expected numbers does not depend on the AI and should be used as
  written.
