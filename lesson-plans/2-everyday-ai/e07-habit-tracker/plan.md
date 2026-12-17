# S2E07: A habit tracker that is yours

## At a glance

- **Promise:** you can build a habit tracker that lives in one file on your own
  computer, and you can prove its streaks are right at midnight in any time zone.
- **You build:** one HTML page: add habits, tick today, see the current and best
  streak and a 30-day grid, all saved in the browser, with a backup you can export and
  import as a JSON file.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** a web browser and a text editor. Node is optional, only for the
  one-command date check at the end. No earlier episode required; S1E02 (never trust,
  always test) is the habit this episode leans on.
- **Working titles:**
  - I built my own habit tracker with AI. Then midnight broke it
  - A habit tracker in one file: no account, no app, your data
  - The date bug AI keeps writing (and how to catch it in 2 minutes)
- **Thumbnail idea:** the 30-day grid of green squares with one square circled in red
  and a clock showing 11:59. Words: "STREAK LOST?"

## Why this is worth an episode

The tracker is a nice thing to own, but the real skill is testing code that depends on
the time. You cannot wait until midnight to find out if a streak survives, so you make
the clock something you can set. That one move (hand the code its inputs instead of
letting it grab them) is what makes any program testable, and it is where AI-written
date code most often goes wrong without anyone noticing for weeks.

## New to you?

**localStorage.** Every browser gives each page a small private notebook called
`localStorage`. A page can write text into it (`localStorage.setItem("name", "text")`)
and read it back later (`getItem`). It survives closing the browser and restarting the
computer. It is tied to one browser on one device and to where the page was loaded from:
the same file opened in another browser, or on your phone, starts empty. Clearing
browsing data wipes it. Nothing is sent anywhere. That is why this build has an export
button: the backup file is the only copy you control.

**JSON.** `localStorage` holds only text, so the list of habits is turned into text with
`JSON.stringify(...)` and back with `JSON.parse(...)`. JSON is a plain-text way to write
lists and labelled values. The backup file is the same text, saved to disk.

**Where to see it.** In the browser press F12 to open the developer tools. In Chrome and
Edge the notebook is under the "Application" tab, "Local Storage" on the left; in
Firefox it is the "Storage" tab. You can watch the value change as you tick a habit.
Do this off camera once so you know where to click.

**Local time and UTC.** Your computer keeps time as one number: milliseconds since the
start of 1970, measured in UTC, the world's reference clock (what London reads in
winter). "What day is it?" has no single answer; it depends on the time zone. A
JavaScript `Date` can answer both ways:

- `date.getFullYear()`, `getMonth()`, `getDate()` answer in the device's own time zone.
- `date.toISOString()` answers in UTC. It looks like `2026-03-11T04:30:00.000Z`.

The famous shortcut `new Date().toISOString().slice(0, 10)` gives a tidy `2026-03-11`,
which is why AI reaches for it. But it is the UTC day. In Los Angeles at 8:30 in the
evening on 10 March it already says the 11th. In Berlin at half past midnight on the
11th it still says the 10th. A habit tracker using it flips to "tomorrow" in the middle
of the afternoon or evening for the Americas, and stays on "yesterday" through the
early morning for Europe, Asia and Australia.

Two more traps in the same family:

- `getMonth()` counts from 0, so March is 2. Forgetting the `+ 1` is a classic.
- "Yesterday" is not "now minus 24 hours". On the two days a year the clocks change, a
  day is 23 or 25 hours long. Ask the calendar instead: `new Date(year, month, day - 1)`
  lets JavaScript work out the date, month ends and leap years included.

**An injectable clock.** If the code calls `new Date()` wherever it needs the time, the
only way to test midnight is to stay up. So the page asks one function, `now()`, for
the time, and everything else is given "today" as an argument. Normally `now()` returns
the real time. Open the page with `?now=2026-03-10T20:30` on the end of the address and
`now()` returns that moment instead (a date-time with no zone on the end means "in this
device's time zone"). A yellow banner shows whenever the test clock is on. This is
called dependency injection: a long name for "pass it in".

**What a streak is, exactly.** You have to decide before you can test. This build uses:
days in a row ending today; if today is not ticked yet, the streak is still alive and
counts up to yesterday; if yesterday is missing too, it is 0. Say the rule out loud in
the episode. AI will pick some rule without telling you.

**Try off camera:** open `example/habit-tracker.html`, add a habit, tick it, press F12
and find the saved text. Then add `?now=2030-01-01T09:00` to the address and watch the
date at the top change.

## Before you film

- A browser with developer tools (Chrome, Edge or Firefox) and a text editor. Node is
  needed only for step 7 of "Test it on camera"; get it from the official Node.js site
  (the LTS installer).
- Make an empty folder, for example `habit-tracker`, and copy
  `example/tests/check_dates.js` into a `tests` folder inside it. You will save the AI's
  answer there as `habit-tracker.html`.
- To see the target: open `example/habit-tracker.html` in the browser, add
  `?now=2026-03-10T18:00` to the end of the address, click "Import backup" and choose
  `example/sample-backup.json`. You get three habits with 45 days of history.
  `example/screenshot.png` shows that state.
- Reset between takes: developer tools, Application, Local Storage, right-click, Clear.
  Or use a fresh private window (a private window forgets everything when closed, which
  is also a good thing to mention).
- Work out which side of UTC you are on. Type `new Date().getTimezoneOffset()` in the
  developer tools console. A positive number (the Americas) means you are behind UTC:
  the bug shows in the evening. A negative number (Europe, Africa, Asia, Australia)
  means ahead: it shows after midnight. Zero means the bug cannot show in the browser
  where you are today; use the staged file with the Node check instead (step 7).
- Browser zoom 125-150%, editor font 18 or more, bookmarks bar hidden, other tabs
  closed. Put the browser and the editor side by side.
- Run `node tests/check_dates.js` inside `example/` once to see what a pass looks like.

## Cold open (first 30 seconds)

On screen: the finished tracker with the sample data. Click "Mark done today" on
"Read 10 pages": the square fills and the streak goes from 12 to 13. Reload the page:
still 13. Say: this is one file on my computer, no account, no app, and nobody else has
this data. Then change the address to `?now=2026-03-10T23:59`, then `2026-03-11T00:01`:
the page moves to a new day and the streak is waiting to be continued. Say: I can also
make it midnight whenever I like, which is how I found the bug the AI wrote.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | Empty folder, editor, AI chat | What we want: one file, saved in the browser, streaks, a backup. Decide the streak rule now, in words | Say the rule: days in a row ending today; today not ticked yet does not break it |
| 2 | 1:30-3:30 | AI chat, then the page | The prompt asks for the date logic in its own block and for a clock we can set. I do not mention time zones on purpose | Send P1, save the answer as `habit-tracker.html`, open it, add two habits, tick one |
| 3 | 3:30-5:00 | Developer tools, Local Storage | Where the data lives; it is just text; one browser, one device; clearing browsing data deletes it | F12, show the saved JSON, tick a habit and watch it change, reload |
| 4 | 5:00-7:30 | Address bar with `?now=` | You cannot wait for midnight, so set the clock. Tick in the morning, look again in the evening | Run "Test it on camera" steps 1-3 on the AI's file. If it passes, switch to `habit-tracker-staged-bug.html` and say it is staged |
| 5 | 7:30-9:15 | The code: `dayKey`, then AI chat | Read the one line that decides what "today" is. `toISOString` means UTC. Describe what you saw, not what you think the fix is | Search the file for `toISOString`, send P2, save, repeat steps 1-3 |
| 6 | 9:15-10:45 | The page two days later, then the terminal | Second half of the catch: a streak that never ends. Then 29 checks in one second, in three time zones | Step 4 (missed day), then `node tests/check_dates.js` |
| 7 | 10:45-12:00 | Export and import | The backup is the only copy you control. A bad file must change nothing | Steps 5 and 6: export, open the file in the editor, import a broken file, import the good one |
| 8 | 12:00-12:45 | The finished page | The one idea; the challenge; next episode | Say the closing lines |

## Prompts

**P1 (the build)**

> Build me a habit tracker as one self-contained HTML file (inline CSS and JavaScript,
> no libraries, no network requests).
>
> What it does:
> - I can add a habit by name and remove one (ask before removing).
> - Each habit has a "done today" button I can switch on and off.
> - Each habit shows its current streak, its best streak, and a grid of the last 30
>   days with done days filled in. Clicking a square in the grid switches that day.
> - Streak rule: days in a row ending today. If today is not done yet, the streak still
>   counts up to yesterday. If yesterday is missing too, the streak is 0.
> - Everything is saved in localStorage and is still there after a reload.
> - An "Export backup" button downloads all data as a JSON file. An "Import backup"
>   button reads such a file, checks it, and asks before replacing my data. A bad file
>   changes nothing and tells me why.
>
> How to structure the code:
> - Put all date and streak logic in its own script tag: `<script id="logic">`. It
>   must define one object, `HabitLogic`, with these functions and nothing that touches
>   the page, localStorage or the current time: `dayKey(date)` returns "YYYY-MM-DD",
>   `addDays(key, n)`, `lastDays(todayKey, count)`, `currentStreak(doneKeys, todayKey)`,
>   `bestStreak(doneKeys)`, `toggleDay(doneKeys, key)`, `parseBackup(text)` returning
>   `{ ok: true, data }` or `{ ok: false, error }`.
> - The rest of the page gets the time from one function, `now()`. If the address ends
>   with `?now=2026-03-10T20:30`, `now()` returns that moment instead of the real time
>   and the page shows a visible note that a test clock is on.
> - Show habit names with textContent, never innerHTML.
>
> Give me the whole file.

A good answer contains: one HTML file with two script blocks; a `HabitLogic` object
with those names; one `now()` function that the `?now=` setting replaces; no other
direct use of the current time in the drawing code (search the file for `new Date()`
and `Date.now()` to check where they appear).

If the answer is different: looks do not matter. If it ignored the `id="logic"` block
or the function names, ask once: "Keep everything, but move the date functions into
`<script id="logic">` as `HabitLogic` with exactly the names I listed." Those names are
what lets `tests/check_dates.js` run against any version. If `?now=` is missing, ask for
it before going on; segment 4 depends on it.

**P2 (the fix, after you have seen the bug)**

> I tested the page with the test clock and found a bug. My time zone is [your zone].
> I ticked a habit with `?now=2026-03-10T08:00`, then opened the page with
> `?now=2026-03-10T20:30`, the same day. It showed the habit as not done.
> [Or, ahead of UTC: I ticked it with `?now=2026-03-10T12:00`, opened
> `?now=2026-03-11T00:30`, the next day, and it showed as already done.]
>
> A day in this app must be the calendar day on my device, never the UTC day. Fix
> `dayKey` and anything else that works out a date. Moving between days must go through
> the calendar (year, month, day), not by adding 24 hours, so it survives the days the
> clocks change. Then tell me every line you changed and why.

A good answer: `dayKey` built from `getFullYear()`, `getMonth() + 1` and `getDate()`;
`addDays` built with `new Date(year, month - 1, day + n)` or the same idea; no
`toISOString` left in the date logic. If it changes `dayKey` only and leaves an
`addDays` that adds milliseconds, the check in step 7 says so (the clock-change lines
fail in some zones); send it the failing lines.

If your AI's first answer had no date bug and you used the staged file, show P2 on
screen and then open `example/habit-tracker.html` as the result. Say that is what you
are doing.

**P3 (only if the streak never ends, step 4)**

> Second bug. A habit ticked on 8, 9 and 10 March shows a streak of 3 when I open the
> page with `?now=2026-03-13T09:00`. Two days were missed, so it must be 0. The rule is:
> count back from today; if today is not done, count back from yesterday; if yesterday
> is not done either, the streak is 0. Fix `currentStreak` only.

A good answer starts counting from today or yesterday, never from "the latest ticked
day".

## Reference solution

Files in `example/`:

- `habit-tracker.html`: the working tracker. Open it in a browser; nothing to install.
- `habit-tracker-staged-bug.html`: the same page with the two date bugs put back, for
  the catch.
- `sample-backup.json`: three habits with history up to 10 March 2026, for the cold
  open (use it with `?now=2026-03-10T18:00`).
- `tests/check_dates.js`: 29 checks of the date logic in several time zones. Run from
  `example/`: `node tests/check_dates.js` (add a file name to check another copy, for
  example `node tests/check_dates.js habit-tracker-staged-bug.html`).
- `tests/browser_check.js`: optional click-through in a real browser. It needs the
  Playwright test library, which the episode does not use; you can ignore it.
- `screenshot.png`: the target.

The part to point at is the logic block. Three functions carry the episode:

```js
// The calendar day ON THIS DEVICE, as "YYYY-MM-DD".
function dayKey(date) {
  return date.getFullYear() + "-" + pad(date.getMonth() + 1) + "-" + pad(date.getDate());
}

// Move a day key by whole calendar days. Built at noon so a clock change
// (daylight saving) can never push the result onto the wrong day.
function addDays(key, n) {
  const p = key.split("-").map(Number);
  return dayKey(new Date(p[0], p[1] - 1, p[2] + n, 12));
}

function currentStreak(done, todayKey) {
  const set = new Set(done);
  let day = set.has(todayKey) ? todayKey : addDays(todayKey, -1);
  let n = 0;
  while (set.has(day)) { n++; day = addDays(day, -1); }
  return n;
}
```

- `dayKey`: the three `get...` calls read the device's own time zone. `+ 1` because
  months count from 0. `pad` puts the leading zero on, so the keys sort correctly as
  plain text.
- `addDays`: it never does arithmetic on hours. It hands JavaScript "day 0 of March" or
  "day 32 of January" and lets the calendar sort it out.
- `currentStreak`: the first line inside is the rule you said out loud. Start at today
  if it is ticked, otherwise at yesterday; then walk backwards while the days are there.
  It takes `todayKey` as an argument. It has no idea what the real date is, which is why
  it can be tested.

And in the page block, the clock:

```js
let now = function () { return new Date(); };
const fakeNow = new URLSearchParams(location.search).get("now");
if (fakeNow) {
  const fixed = new Date(fakeNow);
  if (!isNaN(fixed)) { now = function () { return new Date(fixed.getTime()); }; /* and show the banner */ }
}
```

Also worth ten seconds each: `parseBackup` refuses a file before anything is replaced
(including dates that do not exist, such as 30 February); the same function reads
`localStorage` on start-up, and if that text is unreadable the page keeps a copy
instead of overwriting it; a timer notices when the day changes while the page is left
open overnight.

## The catch

**Dates in UTC, and a streak that never ends.** Asked for "today's date as
YYYY-MM-DD", AI very often writes `new Date().toISOString().slice(0, 10)`. It works
when you try it, because you try it in the daytime. It is the UTC day, so for part of
every day it is the wrong day for you.

How it looks: you tick a habit in the morning, open the page in the evening and it says
you have not done it (Americas). Or you open it just after midnight and today is
already ticked (everywhere east of London). Tick again to "fix" it and you have logged
a day you may then skip, so a missed day ends up counted as kept.

The second half is in the streak count: starting from the most recent ticked day
instead of from today. Stop using the tracker for a week and it still shows your old
streak.

How to notice:

1. Reading: search the file for `toISOString`. If it is anywhere near the word "today",
   that is it. Also look for `86400000` or `24 * 60 * 60 * 1000` (adding a day as
   hours).
2. Testing in the browser: steps 1-4 below, using the test clock.
3. Testing in one command: `node tests/check_dates.js`. On the staged file it prints 6
   failures out of 29, for example "Los Angeles, 8:30 in the evening on 10 March is
   still 10 March: expected 2026-03-10, got 2026-03-11" and "3 days ending two days ago
   (yesterday missed): streak 0: expected 0, got 3".

The fix: P2 and P3. Local calendar parts for the day, calendar arithmetic to move
between days, and a streak that starts from today or yesterday.

**If it does not happen on the day:** use `example/habit-tracker-staged-bug.html`. It
is the reference page with `dayKey` changed to the `toISOString` shortcut, `addDays`
changed to add milliseconds, and `currentStreak` changed to start from the last ticked
day. Say on camera that this version is staged and that the bug is one you have seen AI
write. If the time zone you film in is UTC itself, the browser test cannot show the
first bug; show the Node check instead, which pretends to be in Los Angeles, Sydney and
Berlin.

## Test it on camera

Done against `example/habit-tracker.html` in a real browser (see Verification status).
The times in `?now=` are your local time, so the results for the working page are the
same wherever you are. Start with empty storage.

1. Open the page with `?now=2026-03-10T08:00`. Add "Read". Click "Mark done today".
   Expected: yellow test-clock banner, the button reads "Done today", streak 1, the
   last square of the grid filled.
2. Change the address to `?now=2026-03-10T20:30` (if you are ahead of UTC, skip to
   step 3; this one is for viewers behind UTC). Expected: still "Done today", streak 1.
   On the staged file behind UTC: "Mark done today", as if the morning never happened.
3. Change to `?now=2026-03-11T00:30`. Expected: a new day. The button reads "Mark done
   today" and the streak is still 1, because yesterday counts. On the staged file ahead
   of UTC: it reads "Done today" although nothing was ticked on the 11th. Now click
   "Mark done today". Expected: streak 2.
4. The input chosen to break it: change to `?now=2026-03-13T09:00`, two days later with
   nothing ticked on the 12th. Expected: streak 0, best 2. On the staged file: streak 2.
   Then click the square for 12 March in the grid (hover to see the date). Expected:
   streak 3 (the 10th, 11th and 12th in a row, today still pending), best 3.
5. Click "Export backup". Expected: a file named `habits-2026-03-13.json` downloads.
   Open it in the editor: one habit, with the days you ticked listed as text.
6. Make a copy of that file, change one date to `2026-02-30`, and import the copy.
   Expected: "Nothing was changed. Habit 1 has a bad date: "2026-02-30"" and the page
   is untouched. Import `example/sample-backup.json`: a question appears; click
   "Replace"; three habits appear.
7. In a terminal, in the folder with the page: `node tests/check_dates.js`. Expected:
   29 lines starting PASS, then "All checks passed." Then
   `node tests/check_dates.js habit-tracker-staged-bug.html`: 6 lines starting FAIL and
   "6 check(s) FAILED."

## The one idea

Code that asks the world a question ("what time is it?") can only be tested when the
world happens to give the right answer. Hand the code its answer instead, and you can
test midnight at noon. It is like a flight simulator: nobody waits for a real storm to
find out whether the pilot can land in one. Whenever AI writes code that depends on the
time, the date, randomness or the network, ask for that part to be something you can
pass in.

## Viewer challenge and next episode

Challenge: not every habit is daily. Add a weekly target, for example "gym, 3 times a
week", with a streak counted in weeks. First prompt:

> Add an optional weekly target to a habit (for example 3 times a week). For those
> habits show how many times it was done this week and a streak of weeks in a row where
> the target was met. Weeks start on Monday in my local time. Put the week logic in
> `HabitLogic` as functions that take today's key as an argument, and tell me three
> dates I should test with the test clock, including a week that crosses a month end.

Next episode: you have a page that runs on your own data. Next, a game for a whole
room: a trivia night that runs from a question file you write, and what happens when
you let AI write the questions.

## Description, chapters, tags

- **Description:** Build your own habit tracker with AI: one HTML file, streaks, a
  30-day grid, saved in your browser, with a backup file you control. Then set the clock
  to midnight and catch the date bug that AI-written code is known for, in the browser
  and with a one-command check across time zones.
- **Chapters:**
  - `0:00 A tracker in one file, and a clock you can set`
  - `0:30 Decide the streak rule first`
  - `1:30 The build prompt`
  - `3:30 Where your data lives`
  - `5:00 Testing midnight at noon`
  - `7:30 Reading the bug and fixing it`
  - `9:15 The streak that never ends`
  - `10:45 Backups: export and import`
  - `12:00 The one idea`
- **Tags:** habit tracker, build with AI, javascript dates, time zones, localStorage,
  testing AI code, beginner coding, one file web app

## Verification status

- **Run here:**
  - `node tests/check_dates.js` (Node 22, Linux): 29 of 29 pass on
    `habit-tracker.html`. On `habit-tracker-staged-bug.html`: 6 fail (four "what day is
    it" checks, the morning-to-evening check, and the missed-day streak), 23 pass.
  - `node tests/browser_check.js` (headless Chromium through Playwright, time zone set
    to Los Angeles): 24 of 24 pass on the working page. This covers steps 1-6 above
    (with 9:00 on the 11th where the plan uses 0:30), the sample data streaks 12/3/5
    and best 12/6/5, the two-click remove, a name containing HTML shown as plain text,
    and no console errors. On the staged page the same script fails 2 checks: "evening
    of the same day: still ticked" and "after a missed day: streak 0" (got 2).
  - Steps 1-6 of "Test it on camera" and the cold open (12 to 13, reload, 23:59, then
    00:01) were also run literally on the working page in headless Chromium, time zone
    Chicago; the expected results in those steps are what the page showed.
  - A separate browser run of both pages in the Berlin, Los Angeles and Tokyo time
    zones confirmed what the plan says the staged bug looks like on each side of UTC:
    behind UTC the evening shows "Mark done today" after a morning tick; ahead of UTC
    the next morning shows "Done today" with nothing ticked. The working page was right
    in all three.
  - `screenshot.png` was taken by that script: 1280x720, sample data, test clock at
    18:00 on 10 March 2026.
  - One thing seen while writing: when the machine was busy, a page load that followed
    a save by a fraction of a second sometimes started with empty storage in the
    automated browser. The script now waits half a second before each reload. With
    that wait one reference run still started empty; a later 10 runs in a row passed.
    The cause is not established. The S2E04 tests saw the same thing: a page opened as
    a file lost saved data on about 1 reload in 15 in headless Chromium, and a page
    served locally lost none. Before filming, reload several times in your own browser
    and check the habits stay; if they do not, run `python -m http.server` in the
    `example` folder and open the page from there.
- **Not run:**
  - No AI assistant was used here, so P1, P2 and P3 have not been sent to one. Send P1
    off camera first and run `check_dates.js` on what you get.
  - Firefox and Safari were not run; only Chromium. Confirm the download in step 5 and
    the file picker in step 6 in the browser you film in.
  - The test clock was run on Linux only. Setting the time zone inside Node (how
    `check_dates.js` pretends to be in other places) is expected to work on Windows and
    macOS but was not run there: run step 7 once on your machine before filming.
  - The export file was read back by the test script, not opened by hand in an editor.
- **Depends on the AI's answer:** whether the UTC bug appears at all (if not, use the
  staged file and say so); whether the streak bug appears; how the page looks; the
  wording of buttons and messages (the expected texts in the steps are the reference
  page's); whether the function names match, which decides if `check_dates.js` runs
  against the AI's file without changes.
