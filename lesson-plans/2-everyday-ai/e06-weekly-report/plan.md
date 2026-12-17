# S2E06: Automate a boring weekly report

## At a glance

- **Promise:** after this the viewer can turn a spreadsheet export into a finished
  report with one command, and knows how to check that the numbers in it are right
  before anyone else reads them.
- **You build:** `report.py`, which reads a CSV of a club's sign-ups and writes one
  self-contained HTML page: this week's total, the change from last week, a bar chart
  of the last 8 weeks, a table by session, and a list of every row it left out.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Python 3 installed, a plain text editor, a web browser, any AI
  assistant. S2E02 (messy spreadsheet) helps but is not needed.
- **Working titles:**
  - Automate your weekly report with AI (and check its maths)
  - One command, one report: no more copy and paste
  - The report said +214%. The real number was +57%
- **Thumbnail idea:** the finished report page on the right, a plain grid of CSV text
  on the left, an arrow between them. Words: "ONE COMMAND".

## Why this is worth an episode

Everyone has a number they add up by hand every week: sign-ups, orders, hours, steps.
The skill underneath is not the chart. It is that a report is a claim, and a script
repeats its claim every week without anyone looking, so a wrong sum goes out fifty
times. A viewer with no club and no CSV still gains the checking method: a file small
enough to add up in your head, and a report that says what it left out.

## New to you?

- **CSV.** A spreadsheet saved as plain text: one line per row, commas between the
  cells. Any spreadsheet program can save one ("Save as" or "Download", then CSV).
  Python reads it with the built-in `csv` module. Use that, not `line.split(",")`,
  because a cell can contain a comma inside quotes.
- **Self-contained HTML.** One `.html` file with its styles and its chart inside it.
  No other files, no internet needed. You can email it or open it from a folder and it
  looks the same. The reference report has no JavaScript at all.
- **Inline SVG.** SVG is a way to describe a picture as text: "a rectangle here, a
  line there". Put inside an HTML page, the browser draws it. A bar chart is one
  shape per bar plus some text labels, so Python can write it with string formatting
  and no chart library. Each bar's height is `value / biggest value * plot height`.
- **Week-over-week change.** `(this week - last week) / last week * 100`. Two things
  break it. If last week is 0, you are dividing by zero: there is no percentage, and
  the honest output is words ("up from 0"). And "last week" must mean the calendar
  week before, even if the file has no rows for it. A week with no rows is a week of
  0, not a week that never happened.
- **Monday of the week.** The script groups dates by the Monday of their week.
  `date.weekday()` gives 0 for Monday up to 6 for Sunday, so
  `day - timedelta(days=day.weekday())` is that week's Monday.
- **Total rows.** People type a "Total" row at the bottom of a spreadsheet. To a
  program it is one more row of data. Add it in and the total doubles.
- **Escaping.** A session name goes into the HTML page. If a name contained `<` it
  could break the page, so every piece of text from the file goes through
  `html.escape` first. Point at it once; you do not need to dwell on it.
- **Running it on a schedule.** "One command" matters because the computer can run
  one command for you. On Windows the built-in tool is Task Scheduler ("Create Basic
  Task", weekly, action "Start a program": the program is `python`, the argument is
  the full path to `report.py` followed by the full path to the CSV). On macOS and
  Linux it is cron: `crontab -e`, then one line such as
  `0 8 * * 1 cd /full/path/to/folder && python3 report.py data/signups.csv`, which
  means 08:00 every Monday. Scheduled jobs start in a different folder and with fewer
  settings than your terminal, which is why full paths matter. Try this off camera
  first; it was not run while writing this plan.
- **Which week it reports.** With no `--week`, the script reports the latest week
  that has rows in the file. Run it on Monday morning, after last week's rows are
  in, and that is last week. `--week 2026-11-16` (any date in the week) picks another.

## Before you film

- Python 3 (from the official Python site, or your system's package manager). Check
  with `python --version`. On macOS and Linux the command may be `python3`.
- Open a terminal in `example/`. Run `python report.py data/signups.csv` and open
  `report.html` in the browser. Compare with `example/screenshot.png`.
- Optional, for segment 7: `python -m pip install pytest`, then
  `python -m pytest tests -q`. Expect `13 passed`.
- Open `data/tiny.csv` in the editor. You will add it up by hand on camera: have a
  notepad window or paper ready.
- Build your own version with P1 and P2 off camera at least once, so you know how
  the AI's version differs from the reference.
- Delete `report.html` before the take so the command visibly creates it.
- Windows side by side: editor left, terminal bottom, browser right. Terminal and
  editor font at 18 or larger. Browser zoom so the whole report fits without
  scrolling past the chart.
- The club, its sessions and every number are invented. Say so once.

## Cold open (first 30 seconds)

Screen: a terminal and an empty browser window. Type
`python report.py data/signups.csv`, press Enter. The terminal prints
`Week of 2026-11-30: 44 sign-ups, last week 28, up 57.1% (+16)`. Refresh the browser:
the finished report, chart and all. Say: this used to be ten minutes of copying
numbers out of a spreadsheet every Monday. Now it is one line, and by the end you
will know why I trust the 44. An earlier version of this script said 88.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | `data/signups.csv` in the editor, then in a spreadsheet view if you like | Invented club, three columns; one row per session night; point at the blank line, the missing week of 9 Nov, and the "Week total" row someone typed in; real exports look like this | Scroll the file slowly. Do not fix anything |
| 2 | 1:45-3:30 | AI chat with P1; the answer arriving | Say what goes in and what comes out; name the columns exactly; ask for one command; ask it to report what it skips; standard library only so there is nothing to install | Paste P1. Save the answer as `report.py`. Run it |
| 3 | 3:30-5:00 | The report in the browser; `tiny.csv` beside it | First look is not a check; a report is a claim; pick a file small enough to add up yourself | Run `python report.py data/tiny.csv --out tiny.html`. Add the five rows by hand on screen: 15 this week, 10 last week, +50% |
| 4 | 5:00-7:15 | The staged script's report: 30, "up 200%", a session called "Week total" | The catch, part one: the total row was counted as data; the page looks just as tidy when it is wrong; the busiest "session" is the total itself | Run `python report_staged_bug.py data/tiny.csv --out tiny.html`. Say it is staged. Show STAGED BUG 1 in the code. Paste P2 |
| 5 | 7:15-9:15 | Terminal, two commands one above the other; then the "By session" table | The catch, part two: percentages. A week with no rows; a session that is new; "up 0.0%" for 0 to 7 is false, and so is comparing with the wrong week | Run both scripts with `--week 2026-11-16`. Compare the lines. Show STAGED BUG 2 and 3, then `describe_change` in `report.py`. Paste P3 if your AI version has the bug |
| 6 | 9:15-10:45 | `report.py`: `svg_chart`, then the chart in the browser | The chart is text: one path per bar, height from a division; the 9 Nov column is 0 because the script fills in missing weeks; the table below repeats the numbers so nobody has to read heights | Scroll `svg_chart`. Hover a bar to show its tooltip. View the page source briefly |
| 7 | 10:45-12:00 | Terminal: tests passing; then the schedule line in a text file | Tests hold the hand-checked numbers so the check runs itself from now on; same input gives the same file; how you would schedule it (say plainly whether you have done this on your machine) | `python -m pytest tests -q`. Show the cron line or the Task Scheduler screen |
| 8 | 12:00-13:00 | The final report, "Rows left out" section in view | The one idea; a report should say what it left out; challenge; next episode | Scroll to "Rows left out". End on the report |

## Prompts

**P1** (the script)

> Write a Python script, report.py, standard library only. It takes the path to a CSV
> file with the columns date (YYYY-MM-DD), session and signups, where each row is the
> number of sign-ups for one session of a club on one day. It writes one
> self-contained HTML file, report.html by default, with an --out option to change
> that: no external files, no JavaScript, styles inline.
>
> The report covers one week, Monday to Sunday. By default that is the latest week
> that has rows in the file; a --week option takes any date in the week I want. Show:
> the total sign-ups for that week; the change from the week before as a percentage
> and a difference; a column chart of weekly totals for the last 8 weeks, drawn as
> inline SVG with the value above each column and the week's Monday under it; and a
> table with one row per session showing this week, last week and the change.
>
> Real exports are messy. Skip blank lines. Do not count rows that are not data, and
> list every row you leave out, with its line number and the reason, both in the
> report and in the terminal. Print a one-line summary to the terminal. If the file is
> missing or has the wrong columns, print a clear message, not a traceback. Escape any
> text from the file before putting it into the HTML. Put the reading, the sums and
> the HTML in separate functions so I can test the sums.

A good answer has: the `csv` module, not `split(",")`; dates parsed with
`date.fromisoformat` or `strptime`; weeks grouped by their Monday; separate functions
for reading, summing and rendering; `html.escape` on session names; a list of skipped
rows. It will differ from the reference in layout, colours and function names, and
that is fine. Three things must be true of any answer before you move on, and the
next two prompts exist because the first answer often misses them: the `tiny.csv`
total is 15, the week of 16 November is compared with 0, and a new session does not
show a percentage. If the AI's page has no chart or a broken one, use the reference
`report.py` for segment 6 and say so.

**P2** (total rows; use if your version prints 30 for `tiny.csv`)

> The total is wrong. For this file the report says 30 sign-ups this week, but adding
> the rows by hand gives 15. The file has a row someone typed in:
> "2026-12-06,Week total,15". It is being counted as a session. Leave out any row
> where the session or the date is a total row, and list it under the rows left out
> with the reason. Do not hide it silently.

A good answer adds a check before the row is counted and puts the row in the skipped
list. Run `tiny.csv` again: 15, and one row left out, line 8. If the AI decides a
total row by a fixed position ("skip the last row"), push back: the row can be
anywhere, and a file without one would lose a real row.

**P3** (the percentage; use if `--week 2026-11-16` shows a percentage)

> Two problems with the change from last week. First, "last week" must be the
> calendar week before the report week, even if the file has no rows for it: a week
> with no rows is a total of 0. Right now the script compares with the previous week
> that has data, which is two weeks earlier when a week is missing. Second, when last
> week is 0 there is no percentage. Do not print 0%, infinity or crash. Say in words
> what happened, for example "up from 0", and "no change" when both weeks are 0. Use
> the same rule for each session in the table. The chart should show a missing week as
> a column of 0, not skip it.

A good answer computes last week as the report week minus 7 days, looks totals up
with a default of 0, and has one small function that turns two numbers into the
change text. Check: `--week 2026-11-16` says last week 0 and gives words, not a
percentage; the "Open Table Wednesday" row in the normal report does the same.

## Reference solution

Files in `example/`:

- `report.py`: the script. Standard library only.
- `data/signups.csv`: invented sign-ups for an invented club, 5 October to 6 December
  2026, with a blank line, a week with no rows (9 to 15 November), a session that
  starts in the last week, and a typed-in "Week total" row.
- `data/tiny.csv`: 5 rows plus a total row. Small enough to add up by hand.
- `report.html`: what the first command below produces. `screenshot.png` shows the
  top of it.
- `report_staged_bug.py`: the staged version for the catch. Same file with three
  marked bugs. Not for real use.
- `tests/test_report.py`: 13 tests, including two that prove the staged file has the
  bugs.

Commands, from `example/`:

```
python report.py data/signups.csv
python report.py data/tiny.csv --out tiny.html
python report.py data/signups.csv --week 2026-11-16
python -m pytest tests -q
```

The part to point at is the change text:

```python
def describe_change(this, last):
    if last == 0 and this == 0:
        return "no change (0 both weeks)"
    if last == 0:
        return "up from 0 (no percentage: nothing to compare with)"
    diff = this - last
    if diff == 0:
        return "no change"
    pct = diff / last * 100
    return f"{'up' if diff > 0 else 'down'} {abs(pct):.1f}% ({diff:+d})"
```

- The two `last == 0` lines come first, so the division below them can never divide
  by zero.
- The result is a sentence, not a number. That is what lets it say "up from 0".
- `{diff:+d}` prints the difference with its sign: `+16`, `-5`.

And the week it compares with:

```python
    this_week = week_start(week) if week else max(by_week)
    # Last week is always 7 days earlier, even if that week has no rows at all.
    last_week = this_week - timedelta(days=7)
    ...
    last_total = by_week.get(last_week, 0)
```

- `by_week` only has the weeks that appear in the file. `.get(last_week, 0)` is where
  a missing week becomes 0.

In `read_rows`, show the total-row check and that every skipped row is appended to
`skipped` with its line number and a reason. In `svg_chart`, show the one line
`h = plot_h * n / biggest`: that is the whole chart.

One limit to mention: the total-row check skips any row whose session or date
contains the word "total" as a whole word. A real session called "Total Beginners"
would be skipped too. It would appear under "Rows left out", which is why that list
is in the report.

## The catch

Asked for a weekly report, AI usually writes the sum and the percentage the short
way, and both are wrong on real files.

1. **Rows that are not data get counted.** A typed-in total row has a valid date and
   a valid number, so nothing crashes. The total doubles: `tiny.csv` gives 30, not
   15, and the main file gives 88, not 44, with "up 214.3%". A crash would be kinder.
   A repeated header or a half-empty row is the same family: code that wraps the
   number conversion in `try` and `continue` drops them without telling you.
2. **The percentage.** With last week at 0, the short formula divides by zero. The
   usual patch is `if last == 0: change = 0`, which prints "up 0.0%" for a session
   that went from 0 to 7. And when a whole week is missing from the file, code that
   takes "the previous entry in the list" compares with two weeks ago: the week of 16
   November shows "up 13.8% (+4)" against 29, when the week before it had no
   sign-ups at all.

How to notice: not by looking at the page. Both versions look finished. Add up
`tiny.csv` by hand and compare (15 and 10). Read the "By session" table for a row
that is not a session. Run a week that follows an empty week and read what it was
compared with. Look for a "rows left out" count: if the script reports 0 left out on
a file you know has a total row, it counted it.

The fix: P2 and P3, or the reference `read_rows` and `describe_change`.

If it does not happen on the day: use `report_staged_bug.py`. It is `report.py` with
three changes marked `STAGED BUG 1`, `2` and `3` in the code. Run it with the same
commands. Say on camera that this file is staged, and that these are the mistakes
this kind of script usually ships with.

## Test it on camera

From `example/`. Results below are what the reference produced when this plan was
written.

1. `python report.py data/tiny.csv --out tiny.html`. Terminal:
   `Week of 2026-11-30: 15 sign-ups, last week 10, up 50.0% (+5)`, then
   `Rows counted: 5. Rows left out: 1.` and
   `line 8: a total row typed into the spreadsheet, not a sign-up`. By hand:
   5 + 6 + 4 = 15 and 4 + 6 = 10.
2. `python report_staged_bug.py data/tiny.csv --out tiny.html`. Terminal:
   `Week of 2026-11-30: 30 sign-ups, last week 10, up 200.0% (+20)` and
   `Rows counted: 6. Rows left out: 0.` The hand sum catches it.
3. `python report.py data/signups.csv`. Terminal:
   `Week of 2026-11-30: 44 sign-ups, last week 28, up 57.1% (+16)`,
   `Rows counted: 25. Rows left out: 1.`, line 28. In the report, "Open Table
   Wednesday" shows 7, 0 and "up from 0 (no percentage: nothing to compare with)".
   The chart shows 23, 31, 27, 29, 0, 33, 28, 44.
4. `python report_staged_bug.py data/signups.csv`. Terminal:
   `Week of 2026-11-30: 88 sign-ups, last week 28, up 214.3% (+60)`. In its report
   the busiest session is "Week total (44)" and "Open Table Wednesday" says
   "up 0.0% (+0)".
5. The week after the empty week. `python report.py data/signups.csv --week 2026-11-16`:
   `33 sign-ups, last week 0, up from 0 (no percentage: nothing to compare with)`.
   The staged script with the same options: `33 sign-ups, last week 29, up 13.8% (+4)`.
6. The empty week itself. `python report.py data/signups.csv --week 2026-11-09`:
   `0 sign-ups, last week 29, down 100.0% (-29)`.
7. Inputs chosen to break it. `python report.py nope.csv` prints
   `Could not make the report:` and the reason, no traceback.
   `python report.py data/signups.csv --week tuesday` prints
   `--week must look like 2026-11-30, not 'tuesday'`.
8. `python -m pytest tests -q`: `13 passed`.

## The one idea

A report is a claim, and a script makes the same claim every week whether or not it
is true. So check it once against something you can add up yourself, and make it
show its working: which rows it counted and which it left out. It is like a till
receipt: you trust the total because the items are listed above it.

## Viewer challenge and next episode

Challenge: point it at your own numbers. First prompt to try:

> Here are the column names and five sample rows from my own CSV: [paste them, with
> anything private changed]. Change report.py to use these columns: tell me which
> column is the date, which is the category and which is the number, and ask me if it
> is not obvious. Keep the list of rows left out, the rule for a missing week and the
> rule for a change from 0. Then give me a five-row test file I can add up by hand.

Next episode: a habit tracker that lives in your browser and remembers your streaks.

## Description, chapters, tags

- **Description:** Turn a messy spreadsheet export into a finished weekly report with
  one Python command: totals, change from last week, and a bar chart, in a single
  HTML file. Then find the two mistakes an AI-written report script usually makes: a
  total row counted twice, and a percentage that is wrong when last week is zero or
  missing. Club and data are invented for the episode.
- **Chapters:**
  - `0:00 One command, one report`
  - `0:30 The messy file`
  - `1:45 Asking the AI for the script`
  - `3:30 Check it with a file you can add up`
  - `5:00 The total that doubled`
  - `7:15 Percentages from zero`
  - `9:15 A bar chart is just text`
  - `10:45 Tests and scheduling`
  - `12:00 The one idea`
- **Tags:** python, automation, csv, report, ai coding, beginners, data, svg chart

## Verification status

- **Run here:** Python 3.13, standard library only. Every command and result in
  "Test it on camera" steps 1 to 8 was run against the files in `example/` and the
  output copied into this plan. `python -m pytest tests -q`: 13 passed, including two
  tests that confirm `report_staged_bug.py` gives 30 for `tiny.csv` and compares the
  week of 16 November with 2 November. `report.html` was opened in headless Chromium
  at 1280x720 with no console errors, and `screenshot.png` was taken from it. The
  staged report was rendered and looked at too. A test confirms the page has no
  script tag and no outside addresses, and that the same input gives the same file.
- **Not run:** scheduling. No cron entry or Task Scheduler task was created; the
  cron line and the Task Scheduler steps in "New to you?" are written from knowledge
  of those tools. Set one up on your own machine before you show it, and check that
  the report appears in the folder you expect. The dark colour scheme in the CSS was
  not looked at. Not opened in Firefox or Safari. Not run on Windows or macOS.
- **Depends on the AI's answer:** everything from P1. Layout, colours and function
  names will differ. Whether the first answer has the total-row bug or the percentage
  bug varies; if it has neither, say so, use `report_staged_bug.py` for segments 4
  and 5, and say that it is staged. The exact wording of the change ("up from 0") is
  the reference's; any wording is fine as long as it is not a false percentage.
