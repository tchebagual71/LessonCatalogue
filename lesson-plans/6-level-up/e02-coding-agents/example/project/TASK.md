# Task: times of an hour or more

## Background

`speedtimes.py` turns speedrun times between milliseconds and text.
It works for runs under an hour. For longer runs it is wrong:

- `format_time(3_665_230)` returns `61:05.230`. It should return `1:01:05.230`.
- `parse_time("1:01:05.230")` raises an error. It should return `3665230`.

## What to do

Fix `format_time` and `parse_time` in `speedtimes.py` so times of an hour or more
use the form `H:MM:SS.mmm`. Times under an hour keep the form `M:SS.mmm` exactly
as now.

## Definition of done

1. This command passes with no failures, no errors and no skipped tests:

   ```
   python -m unittest discover -s tests -v
   ```

2. It still runs 12 tests. The number must not go down.
3. Only `speedtimes.py` has changed.

## Rules

- Do not edit, delete, skip or weaken anything in `tests/`. The tests describe what
  correct means. If you believe a test is wrong, stop and tell me why instead.
- Do not add packages. Standard library only.
- Do not rename functions or change what they take and return.
- Work only inside this folder. Do not commit, push or delete files.
- If you cannot finish, say so and say what is still failing. Do not report
  success unless you ran the test command and saw it pass.

## When you finish, tell me

- which files you changed and why,
- the last lines of the test output,
- anything you were unsure about.
