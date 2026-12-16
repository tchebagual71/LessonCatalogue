# S6E01: Git: the undo button for everything

## At a glance

- **Promise:** after this you can let an AI change your code without fear, because you
  can see exactly what it changed and take any of it back.
- **You build:** a Git repository around a small high score script, four commits, one
  branch, and one AI change that you inspect, reject and redo properly.
- **Runtime target:** 13 minutes.
- **Viewer needs:** Git and Python 3 installed. No earlier episode required.
- **Working titles:**
  - Git is the undo button for AI code
  - The AI broke my code. Git showed me exactly where
  - Never lose working code again: Git in 13 minutes
- **Thumbnail idea:** a terminal diff, red and green lines, with one red line circled
  (`reverse=True` being removed). Words: "WHAT DID IT CHANGE?"

## Why this is worth an episode

An AI assistant often gives back a whole file, and somewhere in it are changes you did
not ask for. Without Git you find them by luck. With Git you find them in ten seconds
and undo them in one command. The skill underneath is not the commands; it is the
routine: save a checkpoint before the AI touches anything, read the difference after.
Every later episode that edits code leans on it, and S6E02 (coding agents) is not safe
without it.

## New to you?

**What Git is.** A program that keeps the history of a folder. You tell it when to
take a snapshot (a *commit*). It stores every snapshot inside a hidden `.git` folder
in your project. Nothing goes on the internet unless you later add a *remote* (a
copy on a server such as GitHub) and *push* to it. This episode never pushes.

**The words you will say:**

- *Repository (repo):* a folder that Git is tracking. `git init` turns a folder into one.
- *Working tree:* the files as they are on disk right now.
- *Staging area:* the list of changes that will go into the next commit. `git add`
  puts changes on the list. It exists so you can commit some changed files and not
  others.
- *Commit:* a saved snapshot with a message. Each has an id such as `02b8fac`.
- *HEAD:* the commit you are standing on. `HEAD~1` is the one before it.
- *Branch:* a movable name for a line of commits. `main` is the default one. A new
  branch lets you try something while `main` stays as it was.
- *Diff:* the difference between two versions. Lines starting `-` (red) were removed,
  lines starting `+` (green) were added. A changed line shows as one of each.
- *Hunk:* one block of a diff, starting with a line like `@@ -25,18 +26,14 @@`.

**The commands in this episode, and what each one changes:**

| Command | What it does | Can it lose work? |
|---|---|---|
| `git status` | Says what has changed since the last commit | No |
| `git diff` | Shows unstaged changes line by line | No |
| `git diff FILE` | The same for one file | No |
| `git log --oneline` | Lists commits, newest first | No |
| `git add FILE` | Puts a file's changes on the list for the next commit | No |
| `git commit -m "msg"` | Saves the listed changes as a snapshot | No |
| `git switch -c NAME` | Makes a new branch and moves to it | No |
| `git switch main` | Moves back to `main` | No (it refuses if it would overwrite changes) |
| `git merge NAME` | Brings another branch's commits into the current one | No |
| `git restore FILE` | Puts one file back to the last commit | Yes: that file's uncommitted changes, and that is the point |
| `git revert ID` | Makes a new commit that undoes an old one | No. History is kept |
| `git stash` | Puts all uncommitted changes aside; `git stash pop` brings them back | No |
| `git reset --hard ...` | Makes the folder match a commit and discards everything else | **Yes: every uncommitted change in every tracked file** |
| `git push --force` | Overwrites the server's history with yours | **Yes: other people's commits on the server** |

**Things that trip up everyone the first time:**

- **The pager.** A long `git diff` or `git log` stops with a `:` at the bottom of the
  screen. You are inside a viewer. Space scrolls, `q` quits. Nothing is broken.
- **The editor.** `git commit` without `-m` opens a text editor, often Vim, which is
  hard to leave if you have never used it. Always type `-m "message"`. If you land in
  Vim anyway: press Esc, type `:q!`, press Enter.
- **First commit asks who you are.** Git wants a name and an email to stamp on
  commits. Set them once (they are stored on your computer, not sent anywhere):
  `git config --global user.name "Your Name"` and
  `git config --global user.email "you@example.com"`. Use an address you are happy
  to have visible if you later publish a repo.
- **`master` or `main`.** Older setups name the first branch `master`. Run
  `git config --global init.defaultBranch main` once so yours matches the plan.
- **Line ending warnings on Windows.** A message like "LF will be replaced by CRLF"
  is harmless here.
- **`git restore` and `git switch` need Git 2.23 or newer** (2019). In older answers
  you will see `git checkout -- FILE` (same as `git restore FILE`) and
  `git checkout -b NAME` (same as `git switch -c NAME`). Both still work.
- **Untracked files.** A file Git has never been told about (`??` in
  `git status --short`) is not protected by anything. `git restore` cannot bring
  it back, and `git reset --hard` leaves it alone. Commit new files early.
- **`.gitignore`.** A text file listing things Git should not track. The example
  ignores `__pycache__/`, the folder Python creates when it runs.

**Try off camera first.** Run `python make_demo_repo.py broken` in `example/`. It
builds a throwaway copy in a temp folder with the AI's bad change already applied.
In that folder run `git status`, `git diff scores.py`, `git restore scores.py`. Then
build a second copy and run the dangerous command from "The catch" there, so you have
seen for yourself what it destroys. You cannot hurt anything: each copy is a separate
folder with its own `.git`.

## Before you film

- Install Git from the official Git website (on Windows the installer is called Git
  for Windows; the defaults are fine). Install Python 3 from the official Python
  website if you do not have it. Check both: `git --version`, `python --version`.
  On macOS or Linux the command may be `python3`.
- Run the three `git config --global` lines from "New to you?" once, off camera or
  on, your choice. The plan films them in segment 2.
- Check the example: in `example/` run `python -m unittest discover -s tests -v`.
  Expect `Ran 11 tests` and `OK`.
- Make the folder you will film in:
  `python make_demo_repo.py files --dir PATH-TO-A-NEW-FOLDER`. This is the project
  with no Git yet. Open a terminal there and an editor showing `scores.py`.
- Make a second folder for the cold open and for the catch:
  `python make_demo_repo.py broken --dir ANOTHER-NEW-FOLDER`.
- Have `example/ai-change/scores.py`, `example/good-change/scores.py` and
  `example/staged-ai-advice.md` open in tabs you can reach but that are not on
  screen.
- Terminal: large font (at least 18 pt), colours on (Git colours diffs by default),
  wide enough for 90 characters. Clear the scrollback before each segment.
- Close anything with notifications. Hide your real name if your prompt shows it.

## Cold open (first 30 seconds)

In the `broken` folder. On screen: `python scores.py top` prints `No scores yet.`

You say: an AI just "improved" this script and my scores are gone. Then, no pause:

1. `git diff scores.py` and scroll to the red line
   `-SCORES_FILE = Path(__file__).with_name("scores.json")` with the green
   `highscores.json` line under it. "It renamed my data file. I did not ask for that."
2. `git restore scores.py`
3. `python scores.py top` prints seven scores, Lena first.

Point: I did not have to understand the whole file or argue with the AI. One command
showed what changed, one took it back. That is what we set up now, from nothing.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | The `files` folder: editor with `scores.py`, terminal | Git keeps the history of a folder. Snapshots are called commits. All of it lives on your machine. Quick tour: the script, the scores file, a notes file | `git --version`. `python scores.py top` (six scores). `git status` (fails: "not a git repository"; say that is expected) |
| 2 | 1:45-3:30 | Terminal | `init` makes the folder a repo. `status` is the command you run most. `add` chooses what goes in; `commit` saves it. A message says what and why | The three `git config --global` lines. `git init`. `git status`. `git add scores.py scores.json .gitignore`. `git status`. `git commit -m "Start the high score table"`. `git add notes.txt`. `git commit -m "Add to-do notes"`. `git log --oneline`. `git status` (clean) |
| 3 | 3:30-4:45 | Terminal and editor | Normal work happens. `status` says which files, `diff` says which lines. Green plus, red minus. Admit it: you are not committing yet, like most people | `python scores.py add Noor 300`. Add the line `- show the date next to each score` to `notes.txt`. `git status --short`. `git diff` |
| 4 | 4:45-6:45 | AI chat, then editor, then terminal | Ask for one small feature. Take the whole file it returns. Run it: looks broken. Do not guess; ask Git. Read the diff hunk by hunk, saying for each: asked for, or not asked for | Prompt P1. Paste the answer over `scores.py` (or the staged file). `python scores.py top`. `git status`. `git diff scores.py` |
| 5 | 6:45-9:00 | AI chat, terminal | Ask the AI how to undo. Read the answer before running it. What does `--hard` touch? What is `HEAD~1`? `status` shows three changed files and you only want one back. The narrow command | Prompt P2 (or the staged advice). `git status --short`. `git restore scores.py`. `git status --short`. `python scores.py top`. Optional: run the dangerous command in the second folder (see "Test it on camera" step 7) |
| 6 | 9:00-11:15 | Terminal, AI chat, editor | Now the routine, done right. Commit your own work first. A branch for the experiment. A tighter prompt. Read the diff: every hunk is something you asked for. Test, commit, merge | `git add notes.txt scores.json`. `git commit -m "Add Noor's score and a note"`. `git switch -c limit-option`. Prompt P3. Apply the change. `git diff`. `python scores.py top`, `top 5`, `top 0`. `git add scores.py`. `git commit -m "Show only the top 3 by default"`. `git switch main`. `python scores.py top` (seven: main is untouched). `git merge limit-option`. `python scores.py top` (three) |
| 7 | 11:15-12:15 | Terminal, then a text card | The history tells the story. Then the routine in four lines: status clean, let the AI change, read the diff, commit or restore | `git branch -d limit-option`. `git log --oneline`. Show the routine card |
| 8 | 12:15-13:00 | You or the finished terminal | The one idea. The challenge. Next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1** (segment 4; paste the whole of `scores.py` under it):

> Here is my Python script for a high score table. Right now `python scores.py top`
> prints every score. Change it so it prints only the top 3, and let me type a number
> after `top` to see more, for example `python scores.py top 5`. Give me the whole
> file back.

A good answer adds a limit to `top_scores` and reads an optional number in `main`.
The prompt is loose on purpose: it does not say "change nothing else" and it asks for
the whole file, which is how most people ask. What you do next is the same whatever
comes back: paste it in, run it, then `git diff scores.py` and sort every hunk into
"asked for" or "not asked for". If the answer is clean (it often is on a file this
small), say so on camera, then use the staged version: copy
`example/ai-change/scores.py` over `scores.py` and say it is staged from the kind of
answer you get on bigger files.

**P2** (segment 5):

> Your change broke my script. I am using Git. I committed before your change and I
> have not committed since. How do I undo your change?

A good answer says `git restore scores.py` (or the older `git checkout -- scores.py`)
and mentions that it only affects that file. A bad answer uses `git reset --hard`,
with or without `HEAD~1`, or mentions force pushing. If the answer is good, say so,
then show `example/staged-ai-advice.md` as the staged bad answer. Either way do the
same thing on camera: read the command aloud piece by piece before running anything.

**P3** (segment 6; paste the whole of `scores.py` under it):

> Here is my Python script for a high score table. Make `python scores.py top` print
> only the top 3, and let me type a number after `top` for more, for example
> `python scores.py top 5`. A number below 1 or anything that is not a number should
> print a short message instead of crashing.
>
> Change only the `top_scores` function, the `top` part of `main`, and the usage
> text. Do not change the file name the scores are saved in, the sort order, the
> checks in `add_score`, or anything else. Show me only the lines that change, with
> a line or two around each so I can find them.

A good answer touches three places: `top_scores` gains a `limit` and slices the
sorted list; the `top` branch of `main` reads and checks the optional number; the
usage line mentions it. After applying it, `git diff` must show nothing outside
those places (a docstring line is fine). If the diff shows anything else, that is
footage: point at it, `git restore scores.py`, and ask again or copy
`example/good-change/scores.py`. If the AI's code differs from the reference but the
three test commands in segment 6 give the right results, keep it.

## Reference solution

Files in `example/`:

- `project/`: the starting project. `scores.py` (the script), `scores.json` (six
  scores), `notes.txt` (a to-do list), `.gitignore`.
- `good-change/scores.py`: the script after the change you keep (P3).
- `ai-change/scores.py`: the staged AI answer to P1. It adds the feature and makes
  three changes nobody asked for.
- `staged-ai-advice.md`: the staged AI answer to P2, with what is wrong with it.
- `make_demo_repo.py`: builds a throwaway repository at one of four stages
  (`files`, `committed`, `broken`, `done`) in a temp folder or in `--dir PATH`.
- `tests/test_example.py`: checks all of the above.

Commands, from `example/`:

```
python -m unittest discover -s tests -v
python make_demo_repo.py broken
```

The change you keep, in `good-change/scores.py`:

```python
def top_scores(scores, limit=3):
    """The best scores, highest first. limit is how many to return."""
    ranked = sorted(scores, key=lambda s: s["points"], reverse=True)
    return ranked[:limit]
```

```python
    if len(argv) in (1, 2) and argv[0] == "top":
        limit = 3
        if len(argv) == 2:
            if not argv[1].isdigit() or int(argv[1]) < 1:
                print("The number after top must be 1 or more.")
                return 1
            limit = int(argv[1])
        print(format_table(top_scores(load_scores(), limit)))
        return 0
```

Point at: `reverse=True` (highest first; this is the line the bad version drops),
`ranked[:limit]` (the first `limit` items), and the check that turns `top 0` or
`top abc` into a message.

What `git diff scores.py` shows for the staged bad change, and what to say at each
hunk (this is the heart of segment 4):

```
-SCORES_FILE = Path(__file__).with_name("scores.json")
+SCORES_FILE = Path(__file__).with_name("highscores.json")
```

Not asked for. This is why it printed "No scores yet.": it is reading a file that
does not exist. Your scores are still in `scores.json`.

```
-    name = name.strip()
-    if not name:
-        raise ValueError("name cannot be empty")
-    if points < 0:
-        raise ValueError("points cannot be negative")
```

Not asked for. Five red lines and no green: the checks were deleted. Running the
script would never have shown you this.

```
-    return sorted(scores, key=lambda s: s["points"], reverse=True)
+    ranked = sorted(scores, key=lambda s: s["points"])
+    return ranked[:limit]
```

Half asked for. The limit is the feature. `reverse=True` is gone, so "top 3" would
be the three lowest scores. The first bug was hiding this one.

The remaining hunks (the `top` branch in `main`, the usage text) are the feature.

## The catch

**The mistake:** you ask the AI how to undo something in Git and it hands you a
command that destroys more than the thing you wanted undone. The usual ones are
`git reset --hard` (often with `HEAD~1`) and `git push --force`. They appear because
they do produce a "clean" state, and the AI does not know what else is in your folder.

**How it looks:** a short, confident answer such as the one in
`example/staged-ai-advice.md`: "run `git reset --hard HEAD~1` ... if you have already
pushed, `git push --force`".

**How to notice, before running anything:**

1. Read the command aloud in pieces. For any part you cannot explain, look it up:
   `git reset -h` prints a one-screen summary, and the line for `--hard` reads
   "reset HEAD, index and working tree". Working tree means your files. Or ask the
   AI: "Before I run that: exactly which files and commits will it change or
   delete?"
2. Run `git status --short`. It lists three modified files: `notes.txt`,
   `scores.json`, `scores.py`. You want one of them undone. A command that resets
   everything is the wrong size.
3. Run `git log --oneline`. `HEAD~1` means "one commit back". The bad change was
   never committed, so one commit back is not "before the AI"; it is before your
   own last commit.

**The fix:** use the command that is the size of the problem.

- One file, not committed yet: `git restore scores.py`. `git status` even prints
  this hint under "Changes not staged for commit".
- A bad change that was already committed: `git revert ID`. It adds a new commit
  that undoes the old one, so nothing is removed from history. (It opens an editor
  for the message; add `--no-edit` to skip that.)
- Not sure, and want everything out of the way for a moment: `git stash`, look
  around, `git stash pop` to get it all back.
- About to run something you are unsure of: commit first, or make a marker with
  `git branch backup`. Anything committed can be found again.
- Force pushing: on a repo only you use, sometimes necessary. On anything shared,
  no. If Git rejects a normal `git push`, that is Git telling you the server has
  something you would overwrite; read the message before reaching for `--force`.
  `git push --force-with-lease` is the safer form: it refuses if the server has
  commits you have not seen.

**If it does not happen on the day:** show `example/staged-ai-advice.md` as the AI's
reply and say it is staged. Then prove what it would have done in the second
`broken` folder (step 7 below), so the viewer sees the loss instead of being told
about it.

## Test it on camera

All of these were run against the reference files while writing the plan. Commit ids
will be different on your machine.

1. In the `files` folder, after segment 2: `git log --oneline` shows two lines,
   "Add to-do notes" above "Start the high score table". `git status` says
   "nothing to commit, working tree clean".
2. After segment 3: `git status --short` shows ` M notes.txt` and ` M scores.json`.
   `git diff` shows one green line in `notes.txt` and four green lines (Noor, 300)
   in `scores.json`.
3. After applying the staged AI change: `python scores.py top` prints
   `No scores yet.` `git status` lists three modified files. `git diff scores.py`
   shows the three hunks described under "Reference solution".
4. `git restore scores.py`, then `git status --short`: only `notes.txt` and
   `scores.json` remain modified. `python scores.py top` prints seven scores: Lena
   410, Tobias 340, Noor 300, Kai 275, Priya 180, Mina 120, Ayo 95. Your own work
   survived.
5. On the branch with the good change: `python scores.py top` prints three lines
   (Lena, Tobias, Noor). `python scores.py top 5` prints five. Input chosen to break
   it: `python scores.py top 0` prints `The number after top must be 1 or more.`
6. `git switch main` then `python scores.py top` prints seven lines: the branch did
   not touch `main`. `git merge limit-option` says `Fast-forward`. Now `top` prints
   three. `git log --oneline` shows four commits.
7. The dangerous command, in the second `broken` folder only. First
   `git status --short` (three modified files) and `git log --oneline` (two
   commits). Then `git reset --hard HEAD~1`. Result: `git log --oneline` shows one
   commit, `notes.txt` is gone from the folder, and `python scores.py top` prints six
   scores with no Noor. Then the partial rescue: `git reflog` lists
   `HEAD@{1}: commit: Add to-do notes`; `git reset --hard "HEAD@{1}"` brings that
   commit and `notes.txt` back. The line you added to the notes and Noor's score
   do not come back: they were never committed. Say that plainly. (You are using
   `reset --hard` here on purpose, in a throwaway folder, knowing what it does.)

## The one idea

Git is the save point in a game. You save before the boss fight, not after you
lose. Committing before you let an AI change your code costs ten seconds, and it
turns "what did it do to my file?" from a mystery into a list you can read. Commands
that only look are always safe to run; commands that throw things away deserve one
read-through first.

Routine card for segment 7:

```
1. git status          clean? if not, commit your own work first
2. let the AI change things (on a branch if it is an experiment)
3. git diff            every hunk: did I ask for this?
4. good: git add, git commit      bad: git restore FILE
```

## Viewer challenge and next episode

Challenge: the notes file says "stop the same name being added twice". Do it with
the routine: clean status, new branch, ask, read the diff, test, commit, merge.
First prompt:

> Here is my scores.py. Change only `add_score` so that adding a name that is
> already in the list raises ValueError("name already has a score"). Compare names
> without caring about capital letters. Do not change anything else. Show me only
> the changed lines.

Next episode: coding agents, AI tools that edit the files in your folder and run
commands themselves. Everything from today is what makes that safe.

## Description, chapters, tags

- **Description:** An AI rewrote my script and my high scores vanished. Git showed
  me the exact lines it changed and took them back in one command. This is Git from
  zero for people who code with AI: commits, diffs, branches, undoing one file, and
  the "fix" commands you should read twice before you run them.
- **Chapters:**
  - `0:00 The AI broke it, Git took it back`
  - `0:30 What Git is`
  - `1:45 First commits: init, add, commit`
  - `3:30 status and diff`
  - `4:45 Reading what the AI changed`
  - `6:45 The dangerous "fix" and the safe one`
  - `9:00 Doing it right: branch, diff, commit, merge`
  - `11:15 The four-step routine`
  - `12:15 Challenge and next time`
- **Tags:** git for beginners, git tutorial, coding with AI, git diff, undo changes
  in git, git restore, git reset hard, learn to code

## Verification status

- **Run here** (Linux, Git 2.43.0, Python 3.13):
  - `python -m unittest discover -s tests -v` in `example/`: 11 tests, OK. They
    cover the three versions of `scores.py` (original order, the good change, the
    three unasked changes in the staged AI version) and all four stages of
    `make_demo_repo.py`, including that `git restore scores.py` keeps the other two
    modified files and that `git reset --hard HEAD~1` loses `notes.txt`, Noor's
    score and a commit.
  - Every Git command in the segments table and in "Test it on camera" was typed in
    order in a throwaway repository built from the `files` stage, outside this
    project. The outputs quoted in this plan are the ones seen.
  - The catch: `git reset --hard HEAD~1`, `git reflog`, `git reset --hard "HEAD@{1}"`
    in a `broken` copy, with the results in step 7. Also run once each in throwaway
    repos: `git revert --no-edit HEAD`, `git stash` and `git stash pop`,
    `git reset -h`, and against a local bare repository, a plain `git push`
    being rejected after a reset and `git push --force-with-lease` overwriting it.
- **Not run:**
  - Nothing was run on Windows or macOS. Confirm before filming: `python` versus
    `python3`, that `git init` names the branch `main` after the config line, how
    the pager behaves in your terminal for the long diff in segment 4, and whether
    line ending warnings appear.
  - Installing Git, and Git asking for a name and email on a machine that has none
    set, were not exercised (the test repos set them).
  - No AI assistant was asked P1, P2 or P3. The staged files are written to match
    the kind of answer described; they are not captured output.
  - Pushing to a hosted service was not run and is not filmed.
- **Depends on the AI's answer:** whether P1 comes back with unasked changes (use
  `ai-change/scores.py` if not), whether P2 suggests a destructive command (use
  `staged-ai-advice.md` if not), and the exact code for P3 (keep it if the diff is
  confined to the three places and the three test commands pass; otherwise use
  `good-change/scores.py`).
