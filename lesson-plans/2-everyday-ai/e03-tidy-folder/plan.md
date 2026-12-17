# S2E03: Tidy a chaotic downloads folder, safely

## At a glance

- **Promise:** after this the viewer can have an AI write a script that reorganises
  their files, and knows the four things that script must do before it is allowed near
  a real folder: preview first, never overwrite, keep an undo log, and be tested on a
  throwaway copy.
- **You build:** `tidy.py`, which sorts the files in a folder into
  `Type/Year-Month/` subfolders. It is a dry run unless you add `--apply`, it writes an
  undo log, and `--undo` puts everything back.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Python 3 installed, a plain text editor, any AI assistant. No
  earlier episodes needed.
- **Working titles:**
  - Let AI tidy your downloads folder (without losing a file)
  - The file organizer that deleted my invoice
  - Dry run first: the safe way to automate your files
- **Thumbnail idea:** a file explorer window, messy on the left half and sorted into
  folders on the right, with a large undo arrow curving back across it. Words:
  "DRY RUN FIRST".

## Why this is worth an episode

This is the first episode where the code can do damage: a script that moves files can
destroy them, and there is no recycle bin for a file that was overwritten. The skill
underneath is how to run any automation that changes real things: preview, practise on
a copy, keep a record, have a way back. The same four habits apply to renaming photos,
bulk-editing a spreadsheet, or letting a coding agent loose on a project (Series 6).

## New to you?

- **Dry run.** Running a program in a mode where it only says what it would do. The
  reference script works out the full plan and prints it, and stops there. The same
  plan is then used for the real run, so what you previewed is what happens.
- **Safe by default.** The dangerous action needs the extra word (`--apply`), not the
  safe one. If you forget the flag, nothing happens. A script with a `--dry-run` flag
  has it the wrong way round: forgetting the flag moves your files.
- **Moving a file can replace another one.** On macOS and Linux, a move onto an
  existing name replaces the old file with no question and no recycle bin. Python's
  `os.rename` and `shutil.move` behave this way there. On Windows `os.rename` refuses,
  but `shutil.move` given a full destination file name is documented to fall back to
  copy-then-delete, which also replaces the old file. So: check first, every time.
- **Modified time.** Every file carries the date it was last changed. The script uses
  it for the `2026-11` part of the destination. It is not always the download date,
  and copying a folder can reset it (see "test on a copy" below).
- **Undo log.** A text file, `.tidy-undo-log.jsonl`, inside the folder. One line per
  move: where the file was, where it went, and which run it belonged to. "JSON Lines"
  means each line is a small piece of JSON by itself, so the script can add a line
  the moment each move is done. If it stops half way, the log still matches reality.
- **What undo will not do.** It never overwrites either. If a file is no longer where
  the tidy put it, or something new has taken its old name, undo skips it, tells you,
  and keeps that entry in the log.
- **Capital letters in names.** On Windows and macOS, `Photo.JPG` and `photo.jpg` are
  the same name; on Linux they are two files. The script compares names in lower case
  so it is safe on all three.
- **Things a tidy should leave alone.** Subfolders (they may be a project that only
  works as it is), hidden files (names starting with a dot: settings), shortcuts
  (symlinks), and unfinished downloads (`.crdownload`, `.part`). The script lists each
  one it left and why.
- **Test on a copy, with one trap.** Never try a file script on the real folder first.
  Use the test folder from `make_messy_folder.py`. If you copy a real folder to
  practise on, check the dry run before trusting it: some ways of copying give every
  file today's date, and then everything lands in this month's folder. (Seen here with
  a plain `cp -r` on Linux. File explorers usually keep the dates.)
- **Synced folders.** If the folder is synced to a cloud drive, every move is copied
  to the cloud and to your other devices. Undo still works, but it is a lot of
  syncing. Try a small folder first.
- **Try off camera:** run the staged `tidy_first_draft.py` on the test folder and open
  `Documents/2026-11/invoice.pdf` in a text editor. It says NEW invoice. The OLD one
  is gone for good. Feel that once on fake files.

## Before you film

- Python 3 from the official Python site (3.10 or newer; written with 3.13). Use
  `python`, `python3` or `py`, whichever starts it on your machine.
- `python -m pip install pytest` (only for the test segment).
- Working folder, for example `tidy-folder/`, containing copies of
  `make_messy_folder.py` and `count_files.py` from `example/`.
- Everything on camera happens in `messy-test-folder`, which the script creates next
  to itself. Do not point anything at your real downloads folder during filming. The
  test files are small text files with pretend extensions; the "photos" will not open
  as pictures. Each one's text says what it is, which is how you tell OLD from NEW.
- To see the target, from `example/`:
  `python make_messy_folder.py` then `python tidy.py messy-test-folder`
  Tests: `python -m pytest tests -q` (they only use pytest's temporary folders).
- Reset between takes: `python make_messy_folder.py --fresh`.
- File explorer window open on `messy-test-folder` beside the terminal, set to list
  view with "date modified" showing, and hidden files visible if your system allows.
  Terminal font 18 pt or larger, about 110 columns wide.
- Delete `messy-test-folder` when you finish. It is listed in `example/.gitignore`.

## Cold open (first 30 seconds)

File explorer on the left showing 20-odd loose files; terminal on the right. Run
`python tidy.py messy-test-folder`: the plan scrolls past, ending in
`DRY RUN: 20 file(s) would move. Nothing was changed.` The explorer has not moved. Add
`--apply`: the explorer snaps into folders. Run `--undo --apply`: it snaps back to the
mess, every file where it was. Say: sorting files is easy. Being able to do that last
part is the episode, because the first version the AI gave me destroyed two files and
kept no record.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Explorer and terminal: dry run, apply, undo | Payoff: preview, sort, and back again | Cold open as above |
| 2 | 0:30-2:00 | Chat, then the test folder appearing in the explorer | Rule one: never practise on real files; a fake folder with the awkward cases built in: same names, no extension, hidden file, half-finished download, a subfolder | Send P1 (or use `make_messy_folder.py`). Run it. `python count_files.py messy-test-folder` shows 27 |
| 3 | 2:00-3:45 | Chat with the simple request, then the first organizer running | Ask the way most people would; it works, the explorer is sorted, it says Done; it also did it instantly with no preview | Send P2. Save as `tidy_first_draft.py`. Run it on the test folder |
| 4 | 3:45-5:45 | `count_files.py` again; the surviving invoice open in an editor; the `shutil.move` line | 27 went in, 25 are left; the OLD invoice and OLD budget were replaced; no error, no log, no way back; also moved the hidden file and the half-finished download | `python count_files.py messy-test-folder`. Open `Documents/2026-11/invoice.pdf`. Find the move line in the code |
| 5 | 5:45-8:15 | Chat with P3; then the new code: `make_plan` and `move_without_overwriting` | Say the safety rules out loud as requirements; plan first, then act on the same plan; safe by default; the check before every move | `python make_messy_folder.py --fresh`. Send P3. Save as `tidy.py` |
| 6 | 8:15-10:00 | Dry run output, then apply, then the explorer and the log file | Read the plan before applying: the two "(renamed)" lines, the LEFT ALONE lines; count before and after is 27; both invoices exist; what a log line looks like | `python tidy.py messy-test-folder`, then `--apply`, then count, then open `.tidy-undo-log.jsonl` |
| 7 | 10:00-11:45 | Undo dry run, undo for real; then the awkward undo | Undo is also a dry run first; folder is back exactly; then break it: put a new file where an old one was and undo again; it skips that one and says why | `--undo`, `--undo --apply`, count. Then test steps 7 and 8 below |
| 8 | 11:45-13:00 | Tests passing; the "refuses home folder" message; closing card | Tests only touch temporary folders; the script refuses the obviously wrong target; when you are ready for the real folder: dry run, read it, then apply; the one idea; next episode | `python -m pytest tests -q`. `python tidy.py ~` |

## Prompts

**P1** (the practice folder)

> Write a Python script, make_messy_folder.py, standard library only, that creates a
> throwaway folder called messy-test-folder next to the script, for testing a file
> organizer. Fill it with about 25 small text files with different extensions (jpg,
> png, pdf, docx, csv, xlsx, mp3, mp4, zip, exe, py), and set their modified dates to
> different months of this year. Include the awkward cases: a file with no extension,
> a name with spaces and accents, an upper-case extension, a hidden file, an
> unfinished download ending in .crdownload, and a subfolder with two files in it.
> Most important: put invoice.pdf in the main folder AND a different invoice.pdf
> already inside Documents/2026-11/, with the main one dated in November 2026, so a
> careless organizer would overwrite one with the other. Each file's text should say
> which file it is. The script must refuse to run if the folder already exists, unless
> I pass --fresh, and --fresh may only delete a folder this script created.

A good answer: creates the folder, sets dates with `os.utime`, and has the collision.
What must be true of any answer: the old and new invoice have different text, and the
new one's month matches the folder the old one sits in. If its `--fresh` deletes any
folder with that name without checking it made it, use the reference script instead
and say why.

**P2** (the request most people would make)

> Write a Python script that organizes my downloads folder. Sort the files into
> folders by type (Images, Documents, Spreadsheets, Audio, Video, Archives, Other) and
> inside each type by year and month of the file's modified date. I will pass the
> folder path when I run it.

A good answer here is whatever comes back; this prompt is short on purpose. Before you
run it, read it for two things: does it move files the moment it runs, and does
anything check whether the destination already exists? Run it only on the test folder.

**P3** (the safety requirements)

> I ran that on a test folder with 27 files and ended with 25: two files were
> overwritten by files with the same name. Rewrite it as tidy.py with these rules.
>
> 1. Dry run by default. Without --apply it only prints the plan: each file and where
>    it would go. Build the whole plan first, then carry out that same plan.
> 2. Never overwrite and never delete a file. If the destination name is taken, add
>    " (1)", " (2)" and so on before the extension, and say so in the plan. Compare
>    names without regard to capitals. Check again immediately before each move and
>    stop with a clear message if the destination has appeared.
> 3. Write an undo log inside the folder, one JSON line per move, written straight
>    after each move, with paths relative to the folder and an id for the run.
> 4. --undo reverses the most recent run. It is also a dry run unless --apply is
>    given. It must not overwrite either: if a file is no longer where it was put, or
>    its old name is now taken, skip it, tell me, and keep it in the log. Remove
>    folders the tidy created if they are empty afterwards.
> 5. Only handle files directly in the folder. Leave subfolders, hidden files,
>    symlinks and unfinished downloads (.crdownload, .part, .download, .tmp) alone and
>    list them as left alone.
> 6. Refuse to run on my home folder, anything above it, or the top of a drive.
> 7. Standard library only. Functions small enough to test: one that makes the plan
>    without touching anything, one that applies it.

A good answer: a plan function that only reads, an apply function that only follows the
plan, and an existence check next to the move. What must be true of any answer, on a
fresh test folder: the dry run changes nothing (count stays 27 and no new folders
appear), apply keeps the count at 27 with both invoices present, and undo returns the
folder to exactly how it started. If any of those three fails, paste the result back
and ask again; do not move on.

**P4** (tests that cannot hurt anything)

> Write pytest tests for tidy.py. Every test must build its files inside pytest's
> tmp_path and nowhere else. Test: the dry run changes nothing; apply keeps the same
> number of files with the same contents; two files with the same name both survive;
> undo restores the folder exactly, including removing folders it created; undo skips
> a file whose old name has been taken; the home folder is refused.

A good answer uses `tmp_path` in every test. Read the test file before running it: if
any test names a real path (your home folder, Downloads), delete that test.

## Reference solution

Files in `example/`:

- `make_messy_folder.py`: creates the 27-file practice folder; `--fresh` rebuilds it.
- `count_files.py`: counts every file in a folder and its subfolders (not the log).
- `tidy.py`: the reference organizer.
- `tidy_first_draft.py`: the staged catch. Test folder only.
- `tests/test_tidy.py`: the tests. They use temporary folders only.

Commands, from `example/`:

```
python make_messy_folder.py
python tidy.py messy-test-folder                 # dry run
python tidy.py messy-test-folder --apply
python tidy.py messy-test-folder --undo          # dry run of the undo
python tidy.py messy-test-folder --undo --apply
python -m pytest tests -q
```

The parts to point at:

```python
def free_name(wanted, taken):
    candidate = wanted
    n = 0
    while candidate.as_posix().lower() in taken:
        n += 1
        candidate = wanted.with_name(f"{wanted.stem} ({n}){wanted.suffix}")
    return candidate

def move_without_overwriting(source, destination):
    if os.path.lexists(destination):
        raise TidyError(f"{destination} already exists. Nothing was overwritten.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    os.rename(source, destination)

def apply_plan(folder, moves, run_id=None):
    ...
    with open(folder / LOG_NAME, "a", encoding="utf-8") as log:
        for source, destination in moves:
            move_without_overwriting(folder / source, folder / destination)
            log.write(json.dumps({"run": run_id, "from": source.as_posix(), "to": destination.as_posix()}) + "\n")
            log.flush()
```

- `make_plan(folder)` (not shown) only reads: it lists the folder, decides a
  destination for each file and returns the list. It creates nothing. The dry run
  prints that list; `--apply` hands the same list to `apply_plan`.
- `free_name`: `taken` starts as every path already in the folder, in lower case, and
  each planned destination is added to it. So two files can never be given the same
  destination, on disk or within the plan.
- `move_without_overwriting`: the second check, at the last moment. If something has
  appeared since the plan was made, it stops. Everything is inside one folder, so the
  move is a rename, not a copy.
- `log.write` then `log.flush()` inside the loop: the log line is on disk right after
  its move, not at the end of the run.
- In `main`, look at the `if not args.apply:` lines. Both the tidy and the undo return
  before changing anything unless `--apply` was typed.

## The catch

The mistake: asked to organise a folder, the AI writes a loop that moves each file as
soon as it has worked out where it goes. There is no preview, no check that the
destination is free, and no record. It works perfectly on a folder with no clashing
names, which is every quick test anyone tries.

How it looks, staged version, `python tidy_first_draft.py messy-test-folder`: 23 lines
of `Moved ...`, then `Done!`. The explorer shows neat folders. Nothing looks wrong.

How to notice:

1. Count. `python count_files.py messy-test-folder` said 27 before. It now says 25. A
   tidy moves files; the number must not change.
2. Look. Open `Documents/2026-11/invoice.pdf` in a text editor: it reads "NEW invoice".
   The file that was already there, "OLD invoice", has been replaced. The same happened
   to `budget.xlsx`. Neither is in the recycle bin.
3. Read. In the code, find the line that moves (`shutil.move`, `os.rename` or
   `.rename(`). Is there an "exists" check just before it? Is there any flag that
   stops the script from acting? In the draft the answer to both is no.
4. Also wrong: `.hidden-settings` and the half-finished `big-movie.mp4.crdownload`
   were moved into `Other/`.

The fix: P3, then prove it on a fresh test folder: `--fresh`, dry run, count, apply,
count, undo, count. 27 every time.

If it does not happen on the day: many assistants now add a dry-run option unasked.
Check which way round it is (is the safe mode the default?) and still run the count
before and after; overwriting is the fault that survives most often. If its first
answer passes the count and has a safe default, say so, then say "here is a first
draft I prepared that shows the problem, this one is staged" and run
`tidy_first_draft.py`.

## Test it on camera

All run against the reference solution, in a scratch folder; the results below are
what it printed.

1. `python make_messy_folder.py`. Expected: `Made messy-test-folder with 27 files in
   it.` Then `python count_files.py messy-test-folder`: `27 files in
   messy-test-folder`.
2. `python tidy.py messy-test-folder`. Expected: 20 lines of plan, including
   `invoice.pdf  ->  Documents/2026-11/invoice (1).pdf   (renamed: that name is taken)`
   and the same for `budget.xlsx`; six `LEFT ALONE` lines (`.hidden-settings`,
   `.made-by-make-messy-folder`, `big-movie.mp4.crdownload`, `Documents/`,
   `old-project/`, `Spreadsheets/`); last line `DRY RUN: 20 file(s) would move. Nothing
   was changed. Add --apply to really do it.` The explorer is unchanged and the count
   is still 27.
3. `python tidy.py messy-test-folder --apply`. Expected last line: `Moved 20 file(s).
   To reverse this: python tidy.py "messy-test-folder" --undo`. Count: 27.
4. Open both files in `Documents/2026-11/`: `invoice.pdf` says OLD invoice,
   `invoice (1).pdf` says NEW invoice. Both survived.
5. `python tidy.py messy-test-folder --apply` again. Expected: the `LEFT ALONE` lines
   and `Nothing to move.` Running it twice is harmless.
6. `python tidy.py messy-test-folder --undo`. Expected: 20 lines such as
   `Installers/2026-09/app-installer.exe  ->  app-installer.exe`, then `DRY RUN:
   nothing was changed. Add --apply to really put these back.`
7. Break it: before undoing, create a new file called `invoice.pdf` in the main folder
   (any text). Then `python tidy.py messy-test-folder --undo --apply`. Expected: a line
   `SKIP  Documents/2026-11/invoice (1).pdf  (a different file now has its old name)`
   and `Put back 19 file(s). Could not put back 1.` Count: 28 (the 27 plus your new
   file). The log still holds the one move that was not undone.
8. Break it: `python tidy.py ~` (your home folder). Expected: `Stopped: Refusing to
   tidy your home folder or anything above it. Pick one folder inside it.`
9. Clean undo: `python make_messy_folder.py --fresh`, `--apply`, then
   `--undo --apply`. Expected: `Put back 20 file(s). Could not put back 0.`, count 27,
   the explorer looks exactly as it did at the start, and the log file is gone.
10. `python -m pytest tests -q`. Expected: `17 passed`.

Film step 9 before step 7 if you want the clean undo first; the order does not matter
as long as you run `--fresh` in between.

## The one idea

Before a program changes anything you care about, make it show you the plan, make it
keep a receipt, and rehearse on something you can afford to lose. Movers do the same
with a house: they walk round and list what goes where before lifting a box, and the
list is how you find things, or put them back, afterwards. The AI will write the
moving code in seconds. Asking for the list is your job.

## Viewer challenge and next episode

Challenge: teach it your own rules. First prompt to try:

> Add a rules file, tidy_rules.json, to tidy.py. Each rule has a piece of text to look
> for in the file name and a folder to use instead of the type folder, for example
> "invoice" goes to "Paperwork". Rules are checked before the type table. Show which
> rule matched in the dry run. Keep every safety rule: dry run by default, never
> overwrite, undo log. Update the tests, using tmp_path only.

Next episode: paste in your notes and get a quiz. A flashcard app in a single web page
that remembers which cards you keep getting wrong.

## Description, chapters, tags

- **Description:** A Python script that sorts a messy downloads folder by file type
  and month. The first version an AI writes moves files instantly and overwrites two
  of them; the finished one previews its plan, never overwrites, logs every move and
  can undo the lot. Everything is tested on a throwaway folder, never on real files.
- **Chapters:**
  - `0:00 Preview, sort, undo`
  - `0:30 A practice folder you can wreck`
  - `2:00 The simple request`
  - `3:45 27 files in, 25 out`
  - `5:45 The safety rules, as a prompt`
  - `8:15 Dry run, apply, and the undo log`
  - `10:00 Undo, and an undo that has to skip`
  - `11:45 Tests, the one idea, your challenge`
- **Tags:** python file organizer, organize downloads folder, coding with AI, dry run,
  python automation, python for beginners, undo log, everyday automation

## Verification status

- **Run here** (Linux, Python 3.13.x, pytest installed):
  - `python -m pytest tests -q` in `example/`: 17 passed. Every test builds its files
    under pytest's `tmp_path`, and a fixture moves the working directory there too.
  - Steps 1 to 10 of "Test it on camera" were run against `tidy.py` in a scratch
    folder outside the repository; the expected lines are copied from the real output.
    Steps were checked from the terminal (file counts, file contents, folder listings
    before and after), not in a graphical file explorer.
  - `tidy_first_draft.py` was run on the test folder: 23 files moved, count 27 to 25,
    the surviving `invoice.pdf` reads NEW invoice, hidden file and unfinished download
    moved. A test asserts the two lost files.
  - Copying the test folder with `cp -r` and tidying the copy filed everything under
    the current month, which is the "test on a copy" trap described above.
- **Not run:** Windows and macOS. Confirm on the filming machine before recording:
  (a) steps 1 to 9; (b) that the first draft really loses two files there. The
  statement that `shutil.move` replaces an existing file on Windows comes from reading
  how it is documented to work, not from a run; if the draft stops with an error on
  your Windows machine instead, show that and say the overwrite is what happens on
  macOS and Linux. (c) names that differ only by capitals: covered by a test here, on
  a file system that treats them as different. Also not run: a real downloads folder,
  a cloud-synced folder, a folder on a different drive from its subfolders, very large
  folders. No AI assistant was used to produce these files, so no prompt was tried
  against a live assistant.
- **Depends on the AI's answer:** everything from P1 to P4: whether its first organizer
  overwrites (count either way; use the staged file if it does not), its flag names,
  its log format, its folder names and what it prints.
