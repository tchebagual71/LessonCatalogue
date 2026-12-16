# Reviewing an agent's change

Run these in the project folder, on the branch the agent worked on, before you keep
anything. `main` is the branch you started from. On Windows use `python` where a
command says `python`; on macOS or Linux it may be `python3`.

## 1. What did it touch?

```
git status --short
git diff main --stat
```

- `git status --short` also lists new files (lines starting `??`). `git diff` does
  not show brand new files, so look at both.
- Every file in the list should be one the task was about. For this task: only
  `speedtimes.py`.
- **If anything under `tests/` is in the list, stop.** Read step 2 before anything
  else.

## 2. Did it change the tests?

```
git diff main -- tests
```

No output is the right answer. If there is output, look for the three ways a test
gets defeated:

- an expected value was edited to match what the broken code returns,
- a test was deleted,
- a test was skipped, commented out, or its inputs were cut down.

## 3. Run the tests yourself, and count them

```
python -m unittest discover -s tests -v
```

- Do not accept "all tests pass" from the agent's summary. Run it.
- The last lines must say `OK` with no `skipped`.
- The count must be the same as before or higher. This project had 12.

## 4. Run the original tests against the new code

Only needed if step 2 showed changes. This puts the tests back the way they are on
`main` and leaves the agent's code alone:

```
git restore --source main -- tests
python -m unittest discover -s tests
```

If this fails, the agent did not fix the problem. It changed the question.

## 5. Read the code diff

```
git diff main -- speedtimes.py
```

- Can you say in one sentence what each changed block does? If not, ask the agent to
  explain that block, or ask for a smaller change.
- Anything changed that the task did not ask for? Renamed functions, new files,
  new packages, reformatting of lines it had no reason to touch?
- Anything that looks like a special case for the test's exact numbers? (For
  example `if ms == 3665230: return "1:01:05.230"`.)

## 6. Try it by hand with an input the tests do not use

```
python -c "import speedtimes; print(speedtimes.format_time(7_325_001))"
python -c "import speedtimes; print(speedtimes.parse_time('2:02:05.001'))"
```

Expected: `2:02:05.001` and `7325001`.

## 7. Decide

- Good: commit it yourself, with your own message.
  `git add speedtimes.py` then `git commit -m "Show and read times of an hour or more"`
- Not good: throw the change away and try again with a clearer brief.
  `git restore .` discards every uncommitted change to tracked files on this branch.
  New files from step 1 (`??`) you delete by hand after looking at them.
