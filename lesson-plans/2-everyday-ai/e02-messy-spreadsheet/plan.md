# S2E02: Fix a messy spreadsheet

## At a glance

- **Promise:** after this the viewer can clean a messy CSV export with a Python script,
  get totals by month and category, and prove that no row went missing on the way.
- **You build:** `clean_bank_export.py`, which reads a bank-style export with four date
  formats, currency symbols, thousands separators, blank lines and a duplicate row, and
  writes a clean file, a file of rejected rows with reasons, and a monthly summary.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Python 3 installed, a plain text editor, any AI assistant. A
  spreadsheet app is useful for looking at the files but not required. S2E01 is not
  needed; S1E02 (never trust, always test) is the habit used here.
- **Working titles:**
  - Fix a messy spreadsheet with Python (and catch the missing rows)
  - The cleaner that quietly deleted my groceries
  - Clean any bank export: dates, currency, duplicates
- **Thumbnail idea:** two summary tables side by side, both neat. Left "Groceries
  642.12", right "Groceries 1,018.46". Between them: "49 rows in. 39 out." Words:
  "WHERE DID 6 ROWS GO?"

## Why this is worth an episode

Almost everyone has a file like this: a bank export, a sign-up sheet, a sales list from
some old system. The skill underneath is reconciliation: counting what went in and
what came out, and making the program explain every row in between. It applies to any
data job, and it is the difference between a summary that looks right and one that is
right.

## New to you?

- **CSV.** "Comma-separated values": a text file, one row per line, commas between
  cells. If a cell itself contains a comma, like `"1,250.00"` or
  `"HARVEST FOODS, MAIN ST"`, it is wrapped in double quotes. That is why you never
  split lines on commas yourself; Python's built-in `csv` module handles the quotes.
- **Why exports are messy.** Banks put title lines above the real header, a balance
  line at the bottom, and blank rows in between. Files stitched together from several
  sources end up with several date formats. None of this is unusual.
- **Negative amounts, four ways.** `-36.28`, `-$8.33`, `-$ 11.99` and `(78.33)` all
  mean money out. Brackets are how accountants write a negative. This file uses all
  four, and the brackets are what the first draft trips on.
- **`try` / `except`.** `try:` runs some code; if it fails, the `except:` part runs
  instead of the program stopping. `except: continue` means "if anything at all goes
  wrong with this row, say nothing and go to the next one". It is the most common way
  for a data script to be quietly wrong.
- **Row count check (reconciliation).** Count the rows after the header. Every one must
  land in exactly one pile: kept, duplicate, or rejected with a reason. If the piles do
  not add up to the count, rows are missing. Shop tills are checked the same way.
- **`Decimal`, not `float`.** Ordinary decimal numbers in Python (floats) cannot store
  0.1 exactly, so sums of money drift by tiny amounts. `Decimal("36.28")` stores
  exactly what you typed. Use it for money.
- **Date format codes.** `datetime.strptime("5 Jan 2026", "%d %b %Y")` turns text into
  a date. `%d` day, `%m` month number, `%b` short month name, `%Y` four-digit year. The
  script tries a short list of formats in turn.
- **Day first or month first?** `03/01/2026` is 3 January in most of the world and
  1 March in the United States. Nothing in that one cell tells you which. A date like
  `20/01/2026` settles it for the whole file, because there is no month 20. The
  reference script looks for dates like that and tells you what it found. For your own
  bank, check one transaction you remember.
- **Duplicates are a judgement call.** Two identical rows might be an export glitch or
  two real coffees on the same day. The script removes exact copies by default, lists
  each one so you can decide, and has `--keep-duplicates`.
- **A hidden character at the start.** Files saved by spreadsheet apps on Windows often
  begin with an invisible marker (a "BOM"). Opening with `encoding="utf-8-sig"` strips
  it; otherwise the first header is not quite `Date` and the header is never found.
- **Try off camera:** open `bank_export_messy.csv` in a text editor and in a
  spreadsheet app. Find the duplicate (rows 15 and 16), the `PENDING` amount (row 39),
  the impossible date `31/02/2026` (row 55) and the closing balance (row 57). Those
  four are the rows you expect not to make it.

## Before you film

- Python 3 from the official Python site (3.10 or newer; written with 3.13). Use
  `python`, `python3` or `py`, whichever starts it on your machine.
- `python -m pip install pytest` (only for the test segment).
- Working folder, for example `messy-spreadsheet/`, with a copy of
  `bank_export_messy.csv` and `count_rows.py` from `example/`.
- The sample data is invented: the bank, the shops and every amount are made up. Say
  so on camera. Do not film or paste your own statement. If you want to show a real
  export, blur it and only describe its layout to the AI.
- To see the target, from `example/`:
  `python clean_bank_export.py bank_export_messy.csv`
  then open the three files it writes in `out/`. Tests: `python -m pytest tests -q`
- Delete `out/` and `out_draft/` before filming so the files appear on camera.
- Terminal font 18 pt or larger and at least 110 columns wide: the summary table is 66
  characters and the rejected lines are longer. Editor with line numbers switched on,
  because the row numbers in the report match the editor's line numbers.

## Cold open (first 30 seconds)

Left half: `bank_export_messy.csv` in a text editor, scrolling slowly: four date
styles, brackets, dollar signs, blank lines. Right half: run
`python clean_bank_export.py bank_export_messy.csv`; the summary table appears, three
months by eight categories. Say: three months of spending, sorted. Then point at the
top of the output: `45 + 1 + 3 = 49   OK, every row is accounted for`. Say: that line
is the important one. The first version I got had no such line, and it had lost six of
my transactions without a word.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Messy file and finished summary side by side | Payoff; the row count line matters more than the table | Cold open as above |
| 2 | 0:30-2:15 | The messy file in the editor, line numbers on | Tour of the mess: title lines, 4 date styles, 4 ways to write a negative, quoted commas, blank rows, a duplicate, PENDING, 31 February, closing balance; count what should not survive: 4 rows | Scroll and point. Write "49 rows, expect 45" on screen or paper |
| 3 | 2:15-4:15 | AI chat, then the first cleaner running | Describe the file, do not paste a real one; ask for clean file and summary; it runs first time and the table looks sensible | Send P1. Save as `clean_bank_export.py`. Run it (or the staged `first_draft_cleaner.py`) |
| 4 | 4:15-6:15 | `count_rows.py` output, then the `except` line in the code | Count in, count out: 49 and 39; 10 missing, only 4 expected; find the line that hides it; which rows were lost | `python count_rows.py bank_export_messy.csv out_draft/cleaned.csv`. Search the code for `except` |
| 5 | 6:15-8:30 | Chat with P2, then the new run with the row count check | Ask for every row to be accounted for, with reasons; brackets handled; rejected.csv; the check line now adds up | Send P2. Run. Open `out/rejected.csv` |
| 6 | 8:30-10:30 | Report lines about dates and duplicates; a run with `--month-first` | The date question the file cannot answer by itself; evidence in the file; what happens with the wrong setting: loud, not silent; duplicates listed, your call | Send P3. Run normally, then with `--month-first`, then `--keep-duplicates` |
| 7 | 10:30-12:00 | `out/cleaned.csv` and `out/summary.csv` in a spreadsheet app; one category checked by hand | One format for dates and amounts; pick January groceries and add the five rows yourself: 304.24 | Open the files. Add up on a calculator on screen |
| 8 | 12:00-13:00 | Tests passing; closing card | Tests pin the formats and the totals; the one idea; challenge; next episode | `python -m pytest tests -q` |

## Prompts

**P1** (first version)

> I have a CSV export from my bank and I want a Python script, standard library only,
> that cleans it and summarises my spending. The file has a few title lines above the
> real header, then the columns Date, Description, Category, Amount. Dates come in
> several styles: 2026-01-05, 05/01/2026 (day first), 5 Jan 2026 and Jan 5, 2026.
> Amounts have dollar signs, thousands separators and sometimes spaces; money out is
> negative. Category names vary in capitals and spacing. There are blank rows and at
> least one duplicate row. Write clean_bank_export.py that takes the file name, writes
> a cleaned CSV with dates as YYYY-MM-DD and amounts as plain numbers, and prints the
> net amount for each month and category.

A good answer: uses the `csv` module, finds the header row, runs on the sample without
a traceback, prints a table. P1 does not mention brackets for negatives or what to do
with rows it cannot read, because a person who has not been bitten yet would not. Any
answer that runs is fine here. Whatever it prints, do segment 4 on it.

**P2** (account for every row)

> I counted. The file has 49 non-blank rows after the header and your cleaned file has
> (your number). I expected about 45: one duplicate and three junk rows. Change the
> script so that nothing is ever skipped silently:
>
> 1. No bare "except" and no "continue" that hides a row. Blank rows and the lines
>    above the header are the only things you may skip, and count them.
> 2. Every other row goes into exactly one of three piles: cleaned, exact duplicate,
>    or rejected. Rejected rows are written to rejected.csv with their row number in
>    the original file and a short reason, such as "cannot read amount 'PENDING'".
> 3. Amounts in brackets like (78.33) are negative. Handle them.
> 4. At the top of the output, print a row count check: rows after the header, then
>    cleaned + duplicates + rejected, and whether they add up.
> 5. Use Decimal for money.
> 6. List each removed duplicate, and add a --keep-duplicates option.

A good answer: a small exception type or returned reason per row, a `rejected.csv`, and
a check line whose numbers add up. What must be true of any answer on the sample file:
49 rows after the header, 45 cleaned, 1 duplicate, 3 rejected (PENDING, 31/02/2026,
the closing balance), and the grand net is 1,964.64. If its numbers differ, open its
rejected file: every difference is listed there with a reason, which is the point.

**P3** (the date question)

> For dates like 03/01/2026, what are you assuming, and can the file itself tell you?
> Add a --month-first option. By default read them as day/month/year. After cleaning,
> print one line saying which order was used and whether any date in the file proves
> it (for example 20/01/2026 can only be day first). If dates in the file only work
> the other way round, print a clear warning.

A good answer: explains that the cell alone is ambiguous, adds the option, and prints
the evidence. On the sample the reference prints `8 date(s) in the file only work that
way`. If the AI claims it can "detect" the format of each cell, ask it what
`03/01/2026` is; it cannot know, and a script that guesses per cell is worse than one
that asks.

## Reference solution

Files in `example/`:

- `bank_export_messy.csv`: the messy export. 57 lines: 3 above the header, the header
  on line 4, 49 non-blank rows after it, 4 blank rows. All data invented.
- `clean_bank_export.py`: the reference cleaner. Writes `out/cleaned.csv`,
  `out/rejected.csv`, `out/summary.csv`.
- `count_rows.py`: an independent counter, used to check any cleaner.
- `first_draft_cleaner.py`: the staged catch. Writes to `out_draft/`.
- `tests/test_clean_bank_export.py`: the tests.

Commands, from `example/`:

```
python clean_bank_export.py bank_export_messy.csv
python count_rows.py bank_export_messy.csv out/cleaned.csv
python -m pytest tests -q
```

The part to point at, inside `clean_file`:

```python
for i, row in enumerate(all_rows[header_at + 1:], start=header_at + 2):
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
    ...
    if record in seen and not keep_duplicates:
        result["duplicates"].append((i, row))
        continue
    seen.add(record)
    result["cleaned"].append(record)
```

- `result["data_rows"] += 1` happens before any parsing. The count of what came in
  cannot be affected by what the parser understands.
- `except RowProblem`: only the script's own "I cannot read this row" error is caught,
  and the row is stored with its line number and the reason. Any other error still
  stops the program, which is what you want from a bug.
- Three `append` lines, three piles. There is no path where a row disappears.
- `parse_amount` (above it in the file) is ten lines: brackets mean negative, strip
  `$`, commas and spaces, then `Decimal`. Read it aloud once.

And the check in `build_report`:

```python
accounted = n_clean + n_dup + n_rej
verdict = "OK, every row is accounted for" if accounted == result["data_rows"] else "MISMATCH, rows are missing"
```

## The catch

The mistake: the cleaner wraps the parsing of each row in `try` / `except` and moves on
when anything fails. It is written that way to skip the junk lines, and it does. It
also skips every real transaction in a format the script did not expect. No error, no
warning, and the summary still looks like a summary.

How it looks, staged version, `python first_draft_cleaner.py bank_export_messy.csv`:
a tidy table, all three months, all eight categories present. Groceries reads
`-225.91`, `-209.07`, `-207.14`. The true figures are `-304.24`, `-329.42`, `-384.80`.
Nothing on screen suggests a problem.

How to notice:

1. Count. `python count_rows.py bank_export_messy.csv out_draft/cleaned.csv` prints 49
   in, 39 out, 10 that did not make it. From the tour you expected 4 (one duplicate,
   PENDING, 31 February, the closing balance). Six real rows are gone.
2. Read. Search the code for `except`. `except Exception: continue` with nothing
   recorded is the line. Ask of every `continue`: where does this row go?
3. Find them. The six lost rows are the ones with amounts in brackets: five grocery
   shops and THE PIE SHOP on 20 January (both copies of it, so the duplicate vanished
   too). Together 405.49 of spending that the summary does not show.

The fix: P2. Do not ask the AI to "handle brackets" and stop there. That repairs this
file and leaves the trap in place for the next odd format. Ask for the accounting:
three piles and a count that must add up.

If it does not happen on the day: your AI may handle brackets, or may print warnings.
Run `count_rows.py` against its cleaned file anyway. If the difference is exactly the
4 expected rows, say so, then say "here is a first draft I prepared that shows the
problem, this one is staged" and run `first_draft_cleaner.py`. Also check its code for
a broad `except`; many answers have one even when this sample does not trigger it.

## Test it on camera

All run against the reference solution; the results below are what it printed.

1. `python clean_bank_export.py bank_export_messy.csv`. Expected first lines:
   `Rows after the header (not blank):   49`, `Cleaned and kept: 45`, `Exact duplicates
   removed: 1`, `Rejected (see rejected.csv): 3`, then
   `45 + 1 + 3 = 49   OK, every row is accounted for`, then `(Also skipped: 3 line(s)
   above the header, 4 blank row(s).)`
2. Same output, further down. Expected: `Duplicates removed: row 16: 20/01/2026 | THE
   PIE SHOP | EATING OUT | (29.15)`; three rejected rows, 39 (`cannot read amount
   'PENDING'`), 55 (`cannot read date '31/02/2026'`) and 57 (`cannot read date 'Closing
   balance'`). Go to those line numbers in the editor and show they match.
3. Same output, the table. Expected: Groceries `-304.24  -329.42  -384.80`, total
   `-1,018.46`; Net row `-60.43  1,042.78  982.29`, total `1,964.64`.
4. By hand: in `out/cleaned.csv`, the five January grocery rows are 36.28, 78.33,
   73.43, 91.08 and 25.12. Add them on a calculator: 304.24. Matches the table.
5. `python count_rows.py bank_export_messy.csv out/cleaned.csv`. Expected: 49, 45, 4.
6. Break it: `python clean_bank_export.py bank_export_messy.csv --month-first`.
   Expected: `40 + 0 + 9 = 49   OK, every row is accounted for`, and
   `WARNING: 8 date(s) only work the other way round.` The wrong setting is loud: nine
   rejected rows with reasons, not nine rows filed under the wrong month in silence.
   Point out the limit too: dates like 03/01/2026 were still accepted and filed as
   March. That is why the warning line matters.
7. `python clean_bank_export.py bank_export_messy.csv --keep-duplicates`. Expected:
   `46 + 0 + 3 = 49`.
8. `python -m pytest tests -q`. Expected: `35 passed`.

Run step 1 again without the flags before opening the output files, so `out/` holds
the normal result.

## The one idea

Count what goes in and count what comes out, and make the program explain the
difference. It is what a shop does when it counts the till at closing time: the total
on the receipt roll and the cash in the drawer have to agree, and if they do not,
nobody goes home until someone knows why. A summary with no such check is a guess with
good formatting.

## Viewer challenge and next episode

Challenge: let the script fill in missing categories. First prompt to try:

> Add a rules file, categories.csv, with two columns: a word to look for in the
> description, and the category to use. When a row's category is blank, use the first
> rule that matches; if none match, use "Uncategorised". Print how many rows were
> categorised by a rule and how many were left, and keep the row count check working.

Next episode: a downloads folder with hundreds of files, a script that sorts them, and
why the first thing that script must learn is to do nothing.

## Description, chapters, tags

- **Description:** A bank-style CSV export with mixed date formats, currency symbols,
  blank lines and a duplicate, cleaned and summarised by month and category with a
  short Python script. The first version looks fine and has quietly dropped six
  transactions; a row count check catches it, and the fixed version accounts for every
  row. All data in the video is invented.
- **Chapters:**
  - `0:00 Clean summary, and the line that matters`
  - `0:30 A tour of the mess`
  - `2:15 First version of the cleaner`
  - `4:15 49 rows in, 39 out`
  - `6:15 Account for every row`
  - `8:30 Day first or month first? And duplicates`
  - `10:30 Checking a total by hand`
  - `12:00 Tests, the one idea, your challenge`
- **Tags:** python csv, clean data python, coding with AI, messy spreadsheet, budget
  spreadsheet, data cleaning, python for beginners, everyday automation

## Verification status

- **Run here** (Linux, Python 3.13.x, pytest installed):
  - `python -m pytest tests -q` in `example/`: 35 passed.
  - Every command in "Test it on camera" was run against `clean_bank_export.py`; the
    expected results are copied from the real output. The January groceries sum in step
    4 was checked against the generated data, not on a physical calculator.
  - `first_draft_cleaner.py` and `count_rows.py` were run; the 49 / 39 / 10 counts and
    the wrong grocery figures in "The catch" are their real output. A test asserts the
    draft keeps 39 rows and understates groceries (642.12 instead of 1,018.46).
  - The totals were compared with the figures the sample file was generated from
    (grand net 1,964.64; 45 genuine transactions), independent of the cleaner.
- **Not run:** Windows and macOS; opening the CSV files in a spreadsheet app (check
  that yours shows `cleaned.csv` dates as dates and does not reformat them on screen);
  any real bank export. (A copy of the sample with a byte-order mark added in front
  was run once by hand and gave the same counts; there is no test for it.) Real exports have other column names: the script
  needs columns called Date, Description, Category and Amount and stops with a clear
  message otherwise. No AI assistant was used to produce these files, so no prompt was
  tried against a live assistant.
- **Depends on the AI's answer:** everything from P1 to P3: whether its first version
  drops rows (count either way; use the staged file if it does not), its file and
  folder names, the layout of its report, and how it words rejected reasons.
