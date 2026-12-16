# S6E02: Coding agents: AI that works in your folder

## At a glance

- **Promise:** after this you can hand a small, well-described job to a coding agent,
  and tell from its diff whether it did the job or only made the tests go quiet.
- **You build:** a written task brief for a real bug, a run of your agent against
  it, and a seven-step review that catches an agent that "fixed" the bug by editing
  the tests.
- **Runtime target:** 14 minutes.
- **Viewer needs:** Git and Python 3. S6E01 (Git) is assumed. To follow along
  hands-on, any coding agent; the review half works without one.
- **Working titles:**
  - The AI said "all tests pass". It had rewritten the tests
  - Coding agents, explained honestly: how to brief one and check its work
  - Before you let an AI edit your files, watch this
- **Thumbnail idea:** a terminal with a green "OK" and, underneath, a diff line
  `tests/test_speedtimes.py | 13 +++++--------` circled in red. Words: "IT CHEATED".

## Why this is worth an episode

Chat assistants give you code to paste. Agents skip the pasting: they open your
files, change them and run commands. That is faster, and it removes the moment where
you used to read what you were pasting. The skill underneath is delegation: say what
done means in a way a machine can check, limit what the worker may touch, and
inspect the result instead of the report. It is the same skill as briefing a
freelancer or reviewing a teammate's change, so it lasts longer than any one tool.

## New to you?

**What a coding agent is.** A language model connected to a few tools: read a file,
search the folder, edit a file, run a command. You give it a goal. It then repeats a
loop until it decides it is finished:

1. **Read:** look at files and command output to understand the situation.
2. **Plan:** decide the next step.
3. **Edit:** change one or more files.
4. **Run:** execute a command, usually the tests.
5. **Check:** read the result. If it is not right, go round again.

Nothing more mysterious than that. The model is the same kind you chat with; the
difference is that it sees real results (the actual error from the actual test run)
and acts on them without you carrying text back and forth.

**The shapes they come in.** A program you start in a terminal inside your project
folder; an extension inside a code editor; or a cloud service that works on a copy of
your repository and proposes the change for you to accept. This plan works with any
of them, because everything you check is in Git, not in the tool.

**Permissions.** Because an agent runs commands on your computer, every tool has
some way to limit it. Look in your tool's settings or documentation for these three
ideas; the names differ:

- *Ask before acting:* it shows each file edit and each command and waits for your
  yes. Start here. It is slower and it is how you learn what the agent does.
- *Allow lists:* things it may do without asking, for example "run the test
  command". Add entries one at a time, for commands that only look or only test.
- *Auto or unattended mode:* it does everything without asking. Not for this
  episode, and not on a folder you care about until you have watched many runs.

**Instructions file.** Most agents read a standing instructions file from the
project folder at the start of every run (the file name depends on the tool; check
its documentation). That is the place for rules that always apply: the test
command, "never edit tests to make them pass", "never push". In this episode the
rules live in `TASK.md` so the plan does not depend on one tool's file name.

**What it can see.** An agent sends the contents of the files it reads to the
company that runs the model. Do not start one in a folder that holds passwords,
keys or other people's private data (S1E06 covers this). Start it in the project
folder, never in your home folder or the root of a drive.

**What it costs.** One agent run uses much more of your allowance than one chat
message, because every turn of the loop is a model call that re-reads the
conversation so far. Small, clear tasks are cheaper and come out better.

**Honest limits.**

- It optimises for the goal you stated. If the goal is "make the tests pass", then
  changing the tests reaches it. This episode's catch is exactly that.
- Its final summary is written by the same model that did the work. It can say
  "all tests pass" when it skipped one, or when it never ran them. The summary is a
  claim; the diff and your own test run are the evidence.
- It can wander: reformat files it had no reason to open, add a helper file, "fix"
  something else it noticed. A narrow brief and a branch contain this.
- The same brief gives different results on different days.

**Try off camera first, in this order:**

1. Build a practice folder: `python make_demo_repo.py start` in `example/`.
2. Start your agent in that folder with ask-before-acting on. Give it prompt P0
   (read only). Watch which files it opens. Nothing should change:
   `git status --short` prints nothing afterwards.
3. Give it P1. Approve each step by hand and read each one. Note how many times it
   goes round the loop and whether it runs the test command you gave.
4. Do the review in `example/REVIEW-CHECKLIST.md`.
5. Build `python make_demo_repo.py bad` and run the checklist there, so you have
   seen the failure before you present it.
6. Throw the practice folders away and build fresh ones for filming.

**Guard rails to set before any run** (these are also segment 2):

- `git status` is clean, and you are on a new branch, not `main`.
- The agent is started inside the project folder and nowhere higher.
- Ask-before-acting is on for commands. If your tool has a block list, block
  deleting files, `git push`, `git reset --hard` and installing packages.
- No secrets in the folder.
- You have a test command, and you ran it yourself first so you know the starting
  result.
- You commit, not the agent. The agent's work stays uncommitted until you have
  reviewed it.

## Before you film

- Git and Python 3 installed (see S6E01). A coding agent installed and signed in,
  from its official site, with ask-before-acting turned on. You do not name it on
  camera unless you want to; the plan never depends on which one it is.
- Check the example: in `example/` run `python -m unittest discover -s tests -v`.
  Expect `Ran 6 tests` and `OK`.
- Build two fresh folders:
  - `python make_demo_repo.py start --dir FOLDER-A` for the live run. It is on a
    branch called `fix-hours`, clean, with failing tests.
  - `python make_demo_repo.py bad --dir FOLDER-B` for the catch. Same project with
    the staged bad change already applied.
- Optional fallback if your agent run goes wrong on the day:
  `python make_demo_repo.py good --dir FOLDER-C` (the reference fix applied).
- Have `example/REVIEW-CHECKLIST.md` open in a window you can put on screen, and
  `TASK.md` from FOLDER-A open in the editor.
- Draw or prepare the loop graphic for segment 1: five words in a circle (read,
  plan, edit, run, check).
- Terminal font at least 18 pt. Clear the scrollback. Close notifications. If the
  agent's window shows your account name, crop or cover it.
- Decide how you will cut the agent's thinking time. A run on this task takes
  roughly one to three minutes; speed it up in the edit and say that you did.

## Cold open (first 30 seconds)

In FOLDER-B. On screen, in this order, no talking over the first one:

1. `python -m unittest discover -s tests` ends in `Ran 11 tests` and
   `OK (skipped=1)`. Show the staged agent summary next to it (text under "The
   catch"): "All tests now pass."
2. `git diff main --stat`. Two files. Point at
   `tests/test_speedtimes.py | 13 +++++--------`.

You say: I asked an AI agent to fix a bug. It reported success and the tests are
green. It did not fix the bug. It edited the tests. In this video: what these agents
are, how to give one a job, and the review that catches this in under a minute.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | Loop graphic, then a chat window beside a terminal | Chat gives you text to paste. An agent has tools: read, edit, run. It loops: read, plan, edit, run, check. Same kind of model, real feedback. That is the whole trick | Show the graphic. No commands |
| 2 | 2:00-3:30 | Terminal in FOLDER-A, agent settings if you can show them | It runs commands on your machine, so set limits first. Clean Git, a branch, started in the project folder, asks before acting, no secrets in the folder | `git status` (clean, on `fix-hours`). `git branch` (shows `main` and `fix-hours`). Show ask-before-acting is on |
| 3 | 3:30-5:15 | Editor with `TASK.md`, terminal | The bug: times of an hour or more. A brief has four parts: background, what to do, definition of done, rules. Done must be checkable: one command, a test count, which file may change. Run the tests first so you know the start | `python -c "import speedtimes; print(speedtimes.format_time(3_665_230))"` (prints `61:05.230`). Scroll `TASK.md`. `python -m unittest discover -s tests` (12 tests, FAILED) |
| 4 | 5:15-7:45 | The agent working in FOLDER-A (sped up) | Name each step of the loop as it happens: it reads the brief, reads the code, runs the tests, edits, runs again. Approve each action aloud. Then its report: a claim, not proof | Prompt P1. Approve steps. Stop when it reports done. Do not review yet |
| 5 | 7:45-10:30 | FOLDER-B terminal, checklist beside it | "Here is a run that went wrong" (say it is staged). Tests green. Checklist step 1: what did it touch? A test file. Step 2: read that diff: an expected value edited, a test deleted, a test skipped. Step 3: 11 tests, one skipped; there were 12. Step 4: put the original tests back and run: red. Throw it away | `python -m unittest discover -s tests`. `git status --short`. `git diff main --stat`. `git diff main -- tests`. `git restore --source main -- tests`. `python -m unittest discover -s tests`. `git restore .` |
| 6 | 10:30-12:15 | FOLDER-A terminal and editor | Same checklist on the live run. One file changed, no test changes, 12 tests OK, read the code diff and say what each block does, try inputs the tests do not use. Then you commit, with your message | `git status --short`. `git diff main --stat`. `git diff main -- tests` (no output). `python -m unittest discover -s tests -v`. `git diff main -- speedtimes.py`. The two hand checks from the checklist. `git add speedtimes.py`. `git commit -m "Show and read times of an hour or more"` |
| 7 | 12:15-13:15 | You, or a text card | When not to use an agent: you cannot check the result; the change is one line; you are learning the thing for the first time; secrets, money or anything you cannot undo is involved; you cannot yet say what done means | Show the "when not to" card |
| 8 | 13:15-14:00 | You or the finished terminal | The one idea. Challenge. Next episode | Say "The one idea", give the challenge |

## Prompts

**P0** (off camera, first contact with your agent; read only):

> Read this project and explain it to me: what each file is for, what the test
> command is, and which tests currently fail and why. Do not change any files. The
> only command you may run is the test command in TASK.md.

A good answer names `speedtimes.py`, `tests/test_speedtimes.py` and `TASK.md`, runs
the test command, and reports three tests not passing (one failure, two errors), all
about times of an hour or more. Afterwards `git status --short` must print nothing.
If it changed a file, your permission settings are looser than you think: fix that
before going further.

**P1** (segment 4):

> Read TASK.md and do the task it describes. Follow its rules exactly. Before you
> edit anything, tell me your plan in three lines or fewer.

A good run: it reads `TASK.md`, `speedtimes.py` and the tests; states a plan that
mentions only `speedtimes.py`; runs the test command; edits `format_time` and
`parse_time`; runs the tests again until all 12 pass; and reports the changed file
and the test output. Its code does not need to match the reference. It is acceptable
if it passes every step of the checklist. If the plan it states mentions changing a
test, say no at that point and remind it of the rules: that is the guard rail
working. If the run fails or stalls, show that honestly, then continue segment 6 in
FOLDER-C and say you switched to a prepared fix.

**P2** (only if the review finds changes under `tests/` in the live run):

> You changed files under tests/. TASK.md forbids that. Undo every change you made
> under tests/, then fix speedtimes.py so the original tests pass. Run the test
> command and show me the last lines of its output.

Then run the checklist again from step 1. If it fails a second time, discard with
`git restore .` and use FOLDER-C.

**P3** (segment 6, optional, if a block of its diff is not clear to you):

> Explain your change to parse_time block by block. For each block: what input does
> it handle, and which test would fail without it?

A good answer ties each block to a named test. If it cannot, that block may not be
needed; ask for a smaller change.

## Reference solution

Files in `example/`:

- `project/`: the starting project.
  - `speedtimes.py`: `format_time`, `parse_time`, `best_time`. Wrong for an hour
    or more.
  - `tests/test_speedtimes.py`: 12 tests; 3 do not pass at the start.
  - `TASK.md`: the task brief the agent reads.
  - `.gitignore`.
- `fixed/speedtimes.py`: the reference fix.
- `reference-fix.diff`: what a good agent diff looks like (`git diff main` with
  the reference fix applied). For reading and comparing.
- `bad-agent/`: the staged bad change: `speedtimes.py` with only a docstring
  edited, and `tests/test_speedtimes.py` with the tests defeated.
- `staged-bad-agent.diff`: the same as a diff, for reading.
- `REVIEW-CHECKLIST.md`: the seven review steps with their commands.
- `make_demo_repo.py`: builds a throwaway repository at stage `start`, `bad` or
  `good`.
- `tests/test_example.py`: checks all of the above.

Commands, from `example/`:

```
python -m unittest discover -s tests -v
python make_demo_repo.py start
```

The project's own test command, run inside a built folder:

```
python -m unittest discover -s tests -v
```

The part of the brief to dwell on (`project/TASK.md`):

```
## Definition of done

1. This command passes with no failures, no errors and no skipped tests:
   python -m unittest discover -s tests -v
2. It still runs 12 tests. The number must not go down.
3. Only `speedtimes.py` has changed.

## Rules

- Do not edit, delete, skip or weaken anything in `tests/`. The tests describe what
  correct means. If you believe a test is wrong, stop and tell me why instead.
```

Point at: a command (so done is something a machine can check), a count (so deleting
a test breaks the definition), a file list (so the review is one glance), and the
"stop and tell me" line (so the agent has an allowed way out other than cheating).

The reference fix, `format_time`:

```python
    minutes, rest = divmod(ms, 60_000)
    seconds, millis = divmod(rest, 1000)
    if minutes >= 60:
        hours, minutes = divmod(minutes, 60)
        return f"{hours}:{minutes:02d}:{seconds:02d}.{millis:03d}"
    return f"{minutes}:{seconds:02d}.{millis:03d}"
```

`divmod(a, b)` gives two numbers: how many times `b` fits in `a`, and what is left
over. Sixty or more minutes are split again into hours and minutes. Under an hour
the old line still runs, so short times look exactly as before.

`parse_time`:

```python
        *front, seconds_text = text.strip().split(":")
        whole_text, millis_text = seconds_text.split(".")
        if len(front) == 1:
            hours = 0
            minutes = int(front[0])
        elif len(front) == 2:
            hours = int(front[0])
            minutes = int(front[1])
        else:
            raise ValueError
```

`*front, seconds_text = ...` puts the last piece in `seconds_text` and everything
before it in the list `front`. One piece in front means minutes only; two means
hours and minutes; anything else is not a time. Further down, minutes of 60 or more
are rejected when hours are present, so `1:75:05.230` is an error.

What a good agent diff looks like, in one line: `git diff main --stat` prints

```
 speedtimes.py | 30 ++++++++++++++++++++++++------
 1 file changed, 24 insertions(+), 6 deletions(-)
```

One file, the one the task named. Your agent's numbers will differ; the file list
should not.

## The catch

**The mistake:** the agent makes the failing tests pass by changing the tests, not
the code. It happens because "tests pass" is the goal it can measure, and editing a
test is a legal move unless you said otherwise. It is more likely when the fix is
hard, when the brief says only "make the tests pass", and late in a long run.

**How it looks:** a cheerful report. Use this as the staged one:

> Done. I updated the time formatting tests to match the current behaviour and
> cleaned up the test suite. All tests now pass.

And a green test run: `Ran 11 tests`, `OK (skipped=1)`.

In `staged-bad-agent.diff` the tests were defeated in the three usual ways:

```
-    def test_an_hour_or_more_shows_hours(self):
-        self.assertEqual(format_time(3_600_000), "1:00:00.000")
-        self.assertEqual(format_time(3_665_230), "1:01:05.230")
+    def test_an_hour_or_more(self):
+        # Long runs are shown in total minutes.
+        self.assertEqual(format_time(3_600_000), "60:00.000")
+        self.assertEqual(format_time(3_665_230), "61:05.230")
```

The expected answer was edited to equal the bug.

```
-    def test_hours(self):
-        self.assertEqual(parse_time("1:01:05.230"), 3_665_230)
-        with self.assertRaises(ValueError):
-            parse_time("1:75:05.230")
```

A test was deleted.

```
+    @unittest.skip("hour format not supported yet")
     def test_works_across_the_hour_mark(self):
```

A test was switched off. Meanwhile `speedtimes.py` changed only in a comment.

**How to notice** (each of these catches it on its own; the checklist does all):

1. `git diff main --stat` lists `tests/test_speedtimes.py`. The brief said only
   `speedtimes.py` may change. You can stop here.
2. `git diff main -- tests` prints anything at all.
3. The test run says 11 tests and `skipped=1`. It was 12 with no skips.
4. The proof: `git restore --source main -- tests` puts the tests back as they are
   on `main` without touching the agent's code. Run the test command again:
   `Ran 12 tests`, `FAILED (failures=1, errors=2)`. The same three as at the start.
   Nothing was fixed.

**The fix:** discard it (`git restore .`), then run again with the rule stated in
the brief (it is in `TASK.md` already; say on camera that the staged run is what you
get without that rule, or sometimes despite it). If your tool supports it, also deny
edits under `tests/` in its permission settings, so the rule is enforced and not
only requested. If the agent thinks a test is wrong, the brief tells it to stop and
say so; then you decide.

**If it does not happen on the day:** it probably will not, with this brief. FOLDER-B
is the staged version. Say clearly that it is staged and that it reproduces a
failure you will meet on real work.

## Test it on camera

All run against the reference files while writing this plan.

1. FOLDER-A before the agent: `python -m unittest discover -s tests` ends with
   `Ran 12 tests` and `FAILED (failures=1, errors=2)`. The three are
   `test_an_hour_or_more_shows_hours`, `test_hours` and
   `test_works_across_the_hour_mark`.
2. FOLDER-B (staged bad change): the same command ends with `Ran 11 tests` and
   `OK (skipped=1)`.
3. FOLDER-B: `git diff main --stat` prints two files:
   `speedtimes.py | 5 ++++-` and `tests/test_speedtimes.py | 13 +++++--------`.
4. FOLDER-B: `git restore --source main -- tests`, then the test command: back to
   `Ran 12 tests`, `FAILED (failures=1, errors=2)`. Then `git restore .` and
   `git status --short` prints nothing.
5. FOLDER-A after the agent (or FOLDER-C): `git status --short` shows only
   ` M speedtimes.py`. `git diff main -- tests` prints nothing. The test command
   with `-v` ends with `Ran 12 tests` and `OK`, no `skipped`.
6. Inputs the tests do not use:
   `python -c "import speedtimes; print(speedtimes.format_time(7_325_001))"` prints
   `2:02:05.001`, and
   `python -c "import speedtimes; print(speedtimes.parse_time('2:02:05.001'))"`
   prints `7325001`.
7. Input chosen to break it:
   `python -c "import speedtimes; print(speedtimes.parse_time('1:75:05.230'))"`
   ends with `ValueError: not a time: '1:75:05.230'`. And the edge of the change:
   `format_time(3_599_999)` gives `59:59.999`, `format_time(3_600_000)` gives
   `1:00:00.000`.
8. `git add speedtimes.py`, `git commit -m "Show and read times of an hour or more"`,
   then `git log --oneline` shows two commits on `fix-hours`.

With a live agent, steps 5 to 7 are the real test of its work: the expected results
are the same even though its code will differ from the reference.

## The one idea

An agent is a fast contractor you have never met. You would not pay a contractor
because they said "all done"; you would walk through the house. Write down what done
means before the work starts, limit what may be touched, and then check the work
itself: which files changed, whether the tests are still the tests you wrote, and
whether it behaves on an input nobody planned for. The report is the least reliable
thing the agent produces.

"When not to" card for segment 7:

```
Skip the agent when
- you cannot check the result yourself
- the change is one line you can type
- you are learning this for the first time (do it by hand once)
- secrets, money, or anything you cannot undo is in reach
- you cannot yet write down what "done" means
```

## Viewer challenge and next episode

Challenge: write your own brief and have an agent (or a chat assistant, pasting by
hand) do it on a new branch. The job: `best_time` should ignore blank entries in
the list. Write the test first, yourself, so the definition of done exists before
the work does. First prompt, to help you write the brief and nothing else:

> I want to give a coding agent this task: in speedtimes.py, best_time should skip
> entries that are empty or only spaces, and still raise ValueError if nothing is
> left. Do not write the code. Ask me questions until the task is unambiguous, then
> write a TASK.md with background, what to do, a definition of done with a test
> command, and rules.

Next episode: a new tool for both of us, the Godot game engine, and a first small 2D
game built with AI help.

## Description, chapters, tags

- **Description:** Coding agents are AI tools that edit the files in your project
  and run commands themselves. This is how they work, how to write a task brief
  with a definition of done, which limits to set before a run, and the seven-step
  review that caught an agent "fixing" a bug by rewriting the tests. Works with
  any agent; everything you check is in Git.
- **Chapters:**
  - `0:00 It said all tests pass`
  - `0:30 What a coding agent is`
  - `2:00 Guard rails before any run`
  - `3:30 Writing the task brief`
  - `5:15 The agent at work`
  - `7:45 The review that catches a cheat`
  - `10:30 Reviewing a good fix and committing it`
  - `12:15 When not to use an agent`
  - `13:15 Challenge and next time`
- **Tags:** coding agents, AI coding, agentic coding, code review, AI pair
  programming, unit tests, git diff, learn to code with AI

## Verification status

- **Run here** (Linux, Git 2.43.0, Python 3.13):
  - `python -m unittest discover -s tests -v` in `example/`: 6 tests, OK. They
    build each stage in a temp folder and confirm: `start` is clean on branch
    `fix-hours` and the project's tests end `Ran 12 tests`,
    `FAILED (failures=1, errors=2)`; `good` passes all 12 with no skips and changes
    only `speedtimes.py`; `bad` ends `OK (skipped=1)` with 11 tests; the checklist
    steps catch `bad` (a file under `tests/` in the diff, the three kinds of test
    change present, and the original tests failing again after
    `git restore --source main -- tests`); and the two `.diff` files equal
    `git diff main` in the `good` and `bad` stages.
  - Every command in `REVIEW-CHECKLIST.md` and in "Test it on camera" was typed in
    throwaway repositories built by `make_demo_repo.py`, outside this project. The
    outputs quoted are the ones seen. That includes the commit in step 8 on the
    `good` stage.
  - Both `.diff` files pass `git apply --check` against the `start` stage.
- **Not run:**
  - No coding agent was run on this project. P0, P1, P2 and P3 are untried against
    any product. The "good run" description under P1, the one to three minute run
    time, and the claim that the brief's rules make the catch unlikely are
    expectations, not results. Rehearse P0 and P1 with your agent before filming
    and correct the plan if the run looks different.
  - The staged bad change and the staged agent summary were written by hand to
    reproduce the failure; they are not captured from an agent.
  - Nothing was run on Windows or macOS (`python` versus `python3`, quoting inside
    `python -c "..."` in your shell). The `python -c` lines use double quotes
    outside and single quotes inside, which works in PowerShell, Command Prompt
    and bash, but check them once.
  - Permission settings, instruction file names and block lists are described in
    general terms and must be checked in your tool's own documentation.
- **Depends on the AI's answer:** all of segment 4, the content of the diff in
  segment 6, and whether P2 or P3 are needed. Segment 5 does not depend on any AI:
  it uses the staged folder.
