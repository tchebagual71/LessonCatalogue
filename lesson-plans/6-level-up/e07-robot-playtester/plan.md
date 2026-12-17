# S6E07: A robot that playtests your game

## At a glance

- **Promise:** You can write a script that opens your web game in a real browser, plays
  it, checks score, lives and game over, and then plays it badly hundreds of times to
  find the crash you would never find by hand.
- **You build:** A small grid game ("Spark Yard", one HTML file) with a test hook, eight
  automated tests that play it, and a random-input "monkey" bot that runs 200 seeded
  games and reports the seed of any game that breaks.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** Node.js and the Playwright library (both free, installed on camera
  in segment 2), a text editor, a terminal. Any of the series 3 browser-game episodes
  helps but is not required. S6E06 (worlds from a seed) introduced seeds; this episode
  uses them again.
- **Working titles:**
  - I built a robot to playtest my game. It found a crash in 2 seconds
  - Stop testing your game by hand: let a robot play it 200 times
  - The bug my tests missed and a random button-masher found
- **Thumbnail idea:** The game frozen mid-play with a red "CRASH: seed 17" terminal
  line across it, and a small robot icon holding a game controller. Words: "ROBOT FOUND
  IT".

## Why this is worth an episode

Everyone who makes a game ends up playing the first 20 seconds of it a thousand times
and the last 20 seconds almost never, which is exactly where the bugs live. The skill
underneath is making software *testable*: giving a script a way to see the state and to
move time forward one step at a time. That idea is the same for a game, a web form, or
a spreadsheet macro. The second skill is knowing the limit of tests you write by hand:
they only check what you thought of, and a random bot checks what you did not.

## New to you?

**Browser automation library.** A program that drives a real web browser the way a
person would: open a page, press keys, click, read what is on the page, take a
screenshot. You write a script; the library starts the browser and carries out the
steps. **Playwright** is one such library, free and open source, and it is what this
episode uses. You write the script in JavaScript and run it with Node.

**Node.js** is the program that runs JavaScript outside a browser, from the terminal.
`node myscript.js` runs a file. Node comes with **npm**, its package installer, and
**npx**, which runs a tool that a package provides.

**Installing it on your own computer** (do this off camera once, then again on camera):

1. Install Node.js from the official Node.js website. Take the version marked LTS
   (long-term support). Close and reopen the terminal, then `node --version` should
   print a version number. This episode was written with Node 22.
2. In the `example/` folder run `npm install`. It reads `package.json`, sees that the
   project needs `playwright`, and downloads it into a `node_modules` folder. In a
   brand-new folder of your own you would run `npm init -y` and then
   `npm install --save-dev playwright` instead.
3. Run `npx playwright install chromium`. Playwright does not use the browser you
   already have; it downloads its own copy of Chromium (the open-source browser Chrome
   is built from) so that tests behave the same on every computer. This is a download
   of a few hundred megabytes and happens once.

The official Playwright documentation has a "Getting started: Library" page that shows
these same steps. Note that Playwright comes in two forms: the plain library (package
name `playwright`), which this episode uses, and a full test runner (package name
`@playwright/test`) with its own commands and report pages. The library is less to
learn: it is just functions you call from a normal script.

**Headless and headed.** Headless means the browser runs with no window. It is the
default, it is faster, and it is what you want for 200 runs. Headed means you see the
window and watch the robot play. In this example you switch with an environment
variable: `HEADED=1 node --test` shows the window, and `SLOWMO=100` adds a 100 ms
pause after each action so a human can follow. (On Windows PowerShell, set a variable
with `$env:HEADED=1` on its own line first, then run the command.)

**The pieces of a Playwright script** you will see on screen:

- `chromium.launch()` starts the browser. `browser.newPage()` opens a tab.
- `page.goto(address)` loads a page. For a file on your disk the address starts with
  `file:`; the helper builds it for you.
- `page.keyboard.press('ArrowRight')` presses a real key.
- `page.evaluate(function)` runs a function *inside the page* and hands the result
  back to your script. This is how the script reads the game's state.
- `page.screenshot({ path })` saves a picture of the page.
- `page.on('console', ...)` and `page.on('pageerror', ...)` tell you when the page
  logs an error or throws one. A robot should treat either as a failure.
- Almost every call has `await` in front. Talking to a browser takes time, and `await`
  means "wait for this to finish before the next line".

**The test runner.** Node has one built in: files whose names end in `.test.js` hold
`test('name', async () => { ... })` blocks, and `node --test` finds and runs them. Each
block passes if it finishes and fails if an `assert` inside it is false.
`assert.equal(a, b)` fails unless a equals b; `assert.deepEqual` compares whole objects.

**What makes a game testable.** Two things, and the game in this episode has both:

1. *A state hook.* The game drawing on a canvas is just pixels; a script cannot read
   "lives: 2" from pixels. So the game puts a small object on the page,
   `window.__game`, with `getState()` returning score, lives, positions and so on.
   (The double underscore is a habit that says "for tools, not for players".)
2. *A deterministic step.* Deterministic means: same start, same inputs, same result,
   every time. The game's rules live in one `update()` function that advances the game
   by one step and never looks at the clock. In normal play a timer calls it every
   140 ms. In a test, the script pauses the timer and calls `__game.step(1)` itself.
   Random events come from a seeded generator (the mulberry32 function from S6E06), so
   `__game.reset(7)` always starts the same game.

**Flaky test.** A test that sometimes passes and sometimes fails with no change to the
code. The usual cause is real time: the test sleeps for a moment and hopes the program
got as far as expected. Flaky tests are worse than no tests because you stop believing
red.

**Monkey testing.** Feeding a program random input to see if it breaks, like a monkey
on the keyboard. It does not know the rules, so instead of checking exact answers it
checks **invariants**: things that must always be true whatever happens (lives are
never negative, score never goes down, the robot is inside the yard, the page threw no
errors). With a seeded bot, a failure comes with a seed number, and that seed replays
the exact same game.

Try off camera first: install, run `node --test`, run both monkey commands, and run
one test headed so you know what the window looks like on your screen.

## Before you film

- Install Node.js (LTS) from the official Node.js website. Check `node --version`.
- In `example/`: `npm install`, then `npx playwright install chromium`. For the
  on-camera install in segment 2, copy `example/` to a fresh folder without
  `node_modules` so the install is real, and make sure the Chromium download is
  already cached (run it once before) or the wait will be long.
- Check everything runs: `node --test` (8 pass), `node monkey.js game.html` (no
  problems), `node monkey.js game-buggy.html` (finds problems, exit code 1).
- Open `game.html` in your normal browser in one window, the editor in another, a
  terminal at the bottom. Terminal font large enough to read on a phone.
- Delete the `shots/` folder if it exists, so the screenshots appear fresh on camera.
- Make a copy of `game-buggy.html` called `my-fix.html` for segment 7. Leave
  `game-buggy.html` untouched.
- Start a new AI conversation. Have `game.html` ready to paste or attach.
- The headed run steals keyboard focus while it plays. Do not type during it.

## Cold open (first 30 seconds)

Terminal on the left, nothing else. Run `node monkey.js game-buggy.html`. Within a few
seconds lines appear: `seed 17, step 91: CRASH: ... RangeError: Invalid count value:
-1`, then more seeds. Cut to the game open in a browser, frozen, one heart on the HUD.
You say: this game passed all eight of my tests. Then a robot that presses random
buttons played it 200 times and broke it nine times, and it told me exactly how to
replay each one. Today we build that robot.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:15 | `game.html` played by hand, then its code at `update()` and `window.__game` | The game: move the robot, grab batteries, sparks cost a life, three lives. Testing by hand is slow and you never reach the rare cases. A script needs two things: a way to see the state, and a way to move time itself. Show both in the code | Play 20 seconds. If the AI writes the game, send P1 here (speed up the wait); otherwise say the game is the reference file. Scroll to `update()` ("nothing in here reads the clock") and to the `window.__game` block. In the browser console type `__game.getState()` and `__game.pause()` then `__game.step(1)` a few times |
| 2 | 2:15-4:00 | Terminal: install; then the helper file | What a browser automation library is. Node runs the script, Playwright drives a browser it downloads itself. Headless means no window | Run `npm install` and `npx playwright install chromium`. Open `tests/helpers.js`, point at `launch`, `newPage`, `goto`, and the two `page.on` lines |
| 3 | 4:00-6:30 | AI chat, then `tests/game.test.js`, then the terminal | Ask for tests that use the hook. Read one test out loud: reset with a seed, press a real key, step once, check the position. Run all eight. Then watch the robot play | Send P2 with the game attached. Run `node --test`. Run `HEADED=1 SLOWMO=60 node --test`. Open `shots/02-game-over.png` |
| 4 | 6:30-8:45 | `tests/flaky-example.js`, terminal | The catch. The obvious way to test a game is press, sleep, check. 700 ms should be 5 steps. It is not. Adding a bit more sleep makes it pass most of the time, which is worse. Stepping needs no sleep at all | Run `node tests/flaky-example.js 700`, then `node tests/flaky-example.js` (720 ms), twice. Send P3 if the AI's tests sleep. Show the same check done with `step(5)` |
| 5 | 8:45-10:30 | AI chat, then `monkey.js` | My tests only check what I thought of. A monkey bot presses random buttons and checks rules that must always hold. Read the list of rules. The bot's randomness is seeded too, so a failure can be replayed | Send P4. Open `monkey.js` at `brokenRule` and `playOneRun`. Run `node monkey.js game.html`: 200 runs, no problems |
| 6 | 10:30-12:15 | Terminal, then the frozen game | Same eight tests pass on the buggy copy. The monkey does not. It gives a seed and a step. Replay it. Read the error: a count of -1. Lives went from 1 to -1 in one step | Run `GAME=game-buggy.html node --test` (8 pass). Run `node monkey.js game-buggy.html`. Run `node monkey.js game-buggy.html --seed 17`. Open `shots/monkey-seed-17.png` |
| 7 | 12:15-13:45 | `my-fix.html` in the editor, terminal | Find the cause: two hits in one step, and the game-over check asks "is it exactly 0". Fix it, then prove it with the same seed and with all 200 runs | Send P5 with the error and the function. Edit `my-fix.html`. Run `node monkey.js my-fix.html --seed 17`, then `node monkey.js my-fix.html` |
| 8 | 13:45-14:30 | The monkey's clean output, then the game | The one idea. Viewer challenge. Next episode | Say the closing lines |

## Prompts

**P1** (only if you want the AI to write the game; otherwise use `example/game.html`
and say so):

> Write a small original grid game in one HTML file with inline CSS and JavaScript, no
> libraries, no network. A robot moves one cell per step on a 9 by 7 grid with the
> arrow keys. One battery sits on a random cell; walking onto it scores 10 and a new
> battery appears. Sparks enter from the edges and travel in straight lines; a spark on
> the robot's cell costs one life and the spark disappears. Three lives, then game
> over; R restarts. Sparks arrive more often as the game goes on.
>
> Build it so a script can test it:
> - All game rules live in one `update()` function that advances the game by exactly
>   one step and never reads the clock. A timer calls it every 140 ms in normal play.
> - All randomness comes from a small seeded generator, so the same seed gives the same
>   game.
> - Expose `window.__game` with: `getState()` (a plain copy of score, lives, over,
>   tick, player, battery, sparks), `reset(seed)`, `pause()`, `resume()`,
>   `input(direction)` to set the move for the next step, and `step(n)` to run n steps
>   and redraw.

A good answer has one function that holds the rules, no `Date.now()` or
`Math.random()` inside it, and a `getState()` that returns a copy, not the live object.
If the answer mixes drawing, timing and rules in one animation loop, ask: "Separate the
rules into an update function that takes no time argument, and call it from the loop on
a fixed 140 ms step." If names in the hook differ from the reference, either keep the
AI's names and adjust the tests, or switch to `example/game.html`. Check the answer for
the lives bug in "The catch" before you trust it; if the AI wrote that bug for real,
keep it and skip the staged copy.

**P2** (attach or paste the game file):

> Here is my game. Write automated tests for it using the Playwright library (the
> plain `playwright` package, not the test runner) and Node's built-in test runner
> (`node:test` and `node:assert`). Put shared setup in `tests/helpers.js`: launch
> Chromium, open the HTML file from disk, and collect console errors and page errors
> into a list. Headless by default, with a window when the environment variable HEADED
> is set.
>
> Rules for the tests: pause the live game, reset with a fixed seed, and move the game
> only with `__game.step()`. Never wait for real time. Test: the starting state; that
> real arrow key presses move the robot; that the robot cannot leave the grid; that
> walking onto the battery scores 10; that lives go 3, 2, 1, 0 and then the game is
> over and stays frozen; that R restarts; that the same seed gives the same game; and
> that the page reported no errors. Save a screenshot at the start and at game over
> into a `shots` folder.

A good answer never calls `waitForTimeout` or `setTimeout`, resets with a seed before
each test, and reads state through the hook. It should press real keys at least once
(`page.keyboard`), otherwise nothing proves the keyboard is wired up. If the tests
assert exact values that depend on the seed (for example "hit on step 41"), that is
allowed but brittle; prefer checks like "lives only ever drop by one". If it used the
`@playwright/test` runner anyway, that is a fine tool but a different install; ask it
to redo the tests with the plain library so the episode matches.

**P3** (the fix for the catch; send it if any test sleeps):

> These tests wait for real time with waitForTimeout and then check how far the game
> got. That makes them slow and unreliable. Rewrite them so the game is paused and
> every test advances it with `__game.step(n)`. There should be no sleeps left in the
> file.

A good answer removes every sleep. Search the file for `Timeout` and `sleep` to
confirm.

**P4:**

> Now write `monkey.js`: a random-input bot for the same game, using the same helper.
> For each seed from 1 to 200: pause, reset the game with that seed, and for up to 600
> steps choose a random input from left, right, up, down or nothing, apply it and step
> once. The bot's choices must come from its own seeded generator using the same seed,
> so any run can be replayed exactly. After every step check rules that must always
> hold: lives between 0 and 3, game over exactly when lives is 0, score never goes
> down and is a multiple of 10, robot and battery inside the grid, no console errors,
> no page errors, and no exception from the step itself. On the first problem in a
> run, print the seed, the step number and what went wrong, and move on to the next
> seed. For the first failure also save a screenshot and print the command that
> replays that seed. Support `--seed N` to replay one run and `--runs N`. Exit with
> code 1 if anything failed.

A good answer has the list of rules in one readable place, seeds both the game and
the bot, and reports seed plus step. If it uses `Math.random()` for the bot's choices,
a failure cannot be replayed: ask for the seeded generator. If it stops at the first
failing seed, that is fine too; the count of failing seeds is just nice to show.

**P5:**

> My monkey bot crashes this game at seed 17, step 91 with "RangeError: Invalid count
> value: -1". Before that step lives was 1. Here are the functions that change lives
> and the function that draws the HUD. Explain how lives can reach -1, then give the
> smallest fix. Do not hide it by clamping the number in the drawing code.

A good answer names both causes: more than one hit can land in a single step, and the
game-over check compares with exactly 0. The fix ends the game the moment lives reach
0 and ignores further hits. If the answer is `Math.max(0, lives)` in the HUD, that
hides the crash and leaves a game that keeps running with no lives; push back with
the last sentence of the prompt.

## Reference solution

Files in `example/`:

- `game.html`: Spark Yard, the game, with the `window.__game` hook. Open it in a
  browser to play. `game.html?seed=7` starts a known game.
- `tests/helpers.js`: starts the browser, opens the game, collects errors.
- `tests/game.test.js`: the eight tests. Writes `shots/01-start.png` and
  `shots/02-game-over.png`.
- `monkey.js`: the random-input bot.
- `tests/flaky-example.js`: STAGED. The sleep-and-hope test for "The catch".
- `game-buggy.html`: STAGED. The game with one mistake in the lives logic.
- `package.json`: says the project needs Playwright; defines `npm test`.
- `screenshot.png`: what the game looks like mid-play.

Commands, all from inside `example/`:

```
npm install
npx playwright install chromium
node --test
node monkey.js game.html
node monkey.js game-buggy.html
node monkey.js game-buggy.html --seed 17
```

The part of the game that makes it testable:

```js
window.__game = {
  COLS: COLS, ROWS: ROWS, TICK_MS: TICK_MS,
  getState: function () { return JSON.parse(JSON.stringify(state)); },
  reset: function (seed) { reset(seed); },
  pause: function () { running = false; },
  resume: function () { last = null; acc = 0; running = true; },
  input: function (dir) { queuedDir = dir; },      // move for the next step
  step: function (n) {                             // advance n steps, no clock
    for (let i = 0; i < (n || 1); i++) update();
    render();
    return window.__game.getState();
  }
};
```

Point at: `getState` returns a copy (the JSON round trip), so a test cannot change the
game by accident. `step` calls the same `update()` the live timer calls, so tests run
the real rules, not a test-only version. `pause` stops the timer and nothing else.

One test, the one to read aloud:

```js
test('the real arrow keys move the robot one cell per step', async () => {
  await page.keyboard.down('ArrowRight');
  let s = await step(1);
  assert.deepEqual(s.player, { x: 5, y: 3 });
  s = await step(2);
  assert.deepEqual(s.player, { x: 7, y: 3 }, 'holding the key keeps moving');
  await page.keyboard.up('ArrowRight');
  s = await step(1);
  assert.deepEqual(s.player, { x: 7, y: 3 }, 'releasing the key stops');
});
```

A real key goes down in a real browser, but time only moves when the test says so.
That is why the expected position is exact.

The monkey's rules:

```js
function brokenRule(s, prev, cols, rows) {
  if (s.lives < 0) return 'lives went below zero (' + s.lives + ')';
  if (s.lives > 3) return 'lives went above 3 (' + s.lives + ')';
  if (s.over !== (s.lives === 0)) return 'over is ' + s.over + ' but lives is ' + s.lives;
  if (s.score < prev.score) return 'score went down (' + prev.score + ' to ' + s.score + ')';
  ...
}
```

Each line is a sentence about the game that must always be true. The bot never needs
to know what the right move was. In `playOneRun`, the `try`/`catch` around the step
turns an exception inside the page into a reported crash, which is how the staged bug
shows up.

## The catch

There are two, and the episode shows both because they are the two ways a game test
suite goes wrong.

**Catch 1: tests that sleep and hope.** Ask for tests of a game and you will often get
"press right, wait 700 milliseconds, expect the robot to have moved 5 cells". On paper
5 steps of 140 ms is 700 ms. In practice the first step starts a frame late, and how
late depends on the machine. Then the natural repair is "add a little margin", which
produces a test that passes most of the time.

How to notice: search the test file for `waitForTimeout`, `setTimeout` or `sleep`. Any
hit in a test that then checks game state is suspect. To prove it, run the same test
20 times and count.

The fix: pause the game and call `step(5)`. Five steps is five steps on any machine,
and all eight tests take about 2 seconds, where 20 attempts of the sleeping test took
about 15.

If it does not happen on the day: `tests/flaky-example.js` is the staged version; say
on camera that it is staged. Measured while writing this plan, on one machine:

- `node tests/flaky-example.js 700`: 2 of 20 passed (it saw tick 4 almost every time).
- `node tests/flaky-example.js` (720 ms): 19, 16 and 16 of 20 passed on three runs;
  13 of 20 at 710 ms.
- `node tests/flaky-example.js 750`: 20 of 20 passed.

Your numbers will differ, which is the point. Do not claim 750 ms is safe: it passed
on one quiet machine, and each attempt still costs three quarters of a second.

**Catch 2: the bug your tests agree with.** `game-buggy.html` has a lives bug of a
kind AI-written (and human-written) games often have: every hit subtracts a life, and
at the end of the step the game checks `if (state.lives === 0)`. Two hits can land in
one step (a spark moves onto the robot and a new one appears on the same cell). From 1
life that makes -1, the check for exactly 0 never fires, the game does not end, and
the HUD's `'♥'.repeat(-1)` throws. In live play the game freezes with the error in the
browser console.

How to notice: the eight hand-written tests pass on the buggy copy
(`GAME=game-buggy.html node --test`), because standing still with seed 7 never takes
two hits in a step. The monkey finds it: 9 of 200 seeds, the lowest seed 17 at step
91. Reading the code also finds it: look for `=== 0` on a number that is changed in
more than one place.

The fix (compare `game.html`):

```js
if (!state.over) {
  state.lives -= 1;
  if (state.lives <= 0) state.over = true;
}
```

Say on camera that `game-buggy.html` is staged, unless the game the AI wrote for P1
has the bug on its own.

## Test it on camera

All run from `example/`. Results are the ones seen while writing this plan; times will
differ on your machine.

1. `node --test`. Expected: 8 tests, 8 pass, 0 fail, about 2.5 seconds. `shots/`
   now holds `01-start.png` and `02-game-over.png`; the second shows GAME OVER and an
   empty lives display.
2. `HEADED=1 SLOWMO=60 node --test`. Expected: a browser window opens and the game
   plays itself through the same tests; still 8 pass.
3. `node tests/flaky-example.js 700`, then `node tests/flaky-example.js`. Expected:
   the first fails most attempts (it prints the tick it saw each time, mostly 4); the
   second passes most but usually not all 20. If the second passes 20 of 20, run it
   again, and say honestly what you got.
4. `node monkey.js game.html`. Expected: `200 run(s), up to 600 steps each`, then `No
   problems found.` About 20 seconds here.
5. Input chosen to break it: `GAME=game-buggy.html node --test`, then
   `node monkey.js game-buggy.html`. Expected: the tests report 8 pass. The monkey
   prints nine lines, the first `seed 17, step 91: CRASH: page.evaluate: RangeError:
   Invalid count value: -1`, a screenshot path and a replay command, then `9 run(s)
   found a problem. Lowest seed: 17.`
6. `node monkey.js game-buggy.html --seed 17`. Expected: the same crash at the same
   step, in under a second. `shots/monkey-seed-17.png` shows the last frame drawn
   before the crash: tick 90, one heart.
7. After the fix in `my-fix.html`: `node monkey.js my-fix.html --seed 17` then
   `node monkey.js my-fix.html`. Expected: `No problems found.` both times. (This is
   the result for `game.html`, which is the fixed game; your own edit should match.)

## The one idea

A test can only check what you thought to ask, and you cannot ask about a game you
cannot step. Give the game a window to look through and a handle to turn time by hand,
and a script can play it exactly; add random input and a list of things that must
always be true, and the script also plays the games you never imagined. It is like
proofreading: reading your own essay finds the mistakes you expect, and handing it to
someone who reads every word in a strange order finds the rest.

## Viewer challenge and next episode

Turn the monkey's find into a permanent test, so this bug can never come back
unnoticed. First prompt:

> Add a test to `tests/game.test.js` that replays the monkey bot's seed 17 against the
> game (same seeded input sequence as `monkey.js`, 600 steps) and asserts that no step
> throws, lives never go below 0 and the game is over exactly when lives is 0. Move
> the seeded generator into `tests/helpers.js` so the bot and the test share it.

Then try it on a game of your own from series 3: add the hook first, and let the
monkey loose.

Next episode: the robot checks that the game works. It cannot tell you whether the
game is fair. For that we invent 10,000 fake players and let them open loot chests.

## Description, chapters, tags

- **Description:** A script that opens a web game in a real browser, plays it, checks
  score, lives and game over, and then plays it with random input 200 times to find a
  crash that eight hand-written tests missed. Covers installing Node and Playwright,
  what makes a game testable, why tests that sleep are unreliable, and how a seed lets
  you replay any failure.
- **Chapters:**
  - 0:00 A robot breaks my game
  - 0:30 The game and its test hook
  - 2:15 Installing Node and Playwright
  - 4:00 Tests that play the game
  - 6:30 The catch: tests that sleep and hope
  - 8:45 The monkey bot
  - 10:30 The bug my tests missed
  - 12:15 Fixing it and proving the fix
  - 13:45 The one idea and your challenge
- **Tags:** game testing, playwright, browser automation, automated testing, javascript
  game, coding with AI, monkey testing, game development

## Verification status

- **Run here:** Node 22, Playwright library 1.63, Chromium, headless, on Linux.
  - `node --test`: 8 tests, 8 pass, about 2.4 s.
  - `GAME=game-buggy.html node --test`: 8 pass (the tests do not catch the staged bug,
    as the plan says).
  - `node monkey.js game.html`: 200 runs, no problems, exit code 0, about 20 s.
  - `node monkey.js game-buggy.html`: problems at seeds 17, 33, 53, 91, 100, 111, 159,
    171 and 187, all `RangeError: Invalid count value: -1`; exit code 1.
  - `node monkey.js game-buggy.html --seed 17`: same crash at step 91; screenshot
    viewed (tick 90, one heart).
  - The staged bug in live mode: replayed seed 17 to step 90, resumed the real-time
    loop; lives went to -1, the page reported `Invalid count value: -1`, and the tick
    display stopped at 90.
  - `tests/flaky-example.js`: results listed under "The catch" (700, 710, 720 and
    750 ms, 20 attempts each; 720 ms run three times).
  - Live play checked by script: real ArrowLeft held for one second moved the robot
    to the left wall with no page errors. `screenshot.png` was taken at 1280x720 and
    viewed.
- **Not run:**
  - `npm install` and `npx playwright install chromium`: Playwright was already
    installed where this was written. Confirm both commands on your computer, and note
    how long the browser download takes.
  - Headed mode (`HEADED=1`, `SLOWMO`): no display was available. Confirm the window
    opens and the tests still pass.
  - Windows: the `GAME=...` and `HEADED=1` prefixes are written for macOS and Linux
    shells. In PowerShell set `$env:GAME` or `$env:HEADED` first. Not tried.
  - Playing the game by hand in a desktop browser, and typing `__game.step(1)` in the
    browser console (segment 1).
  - The fix as typed by hand into `my-fix.html`: what was run is `game.html`, which
    contains that fix.
  - Prompts P1 to P5 were not sent to an AI.
- **Depends on the AI's answer:** the game from P1 (names in the hook, whether it has
  a lives bug of its own), whether the tests from P2 sleep (if not, catch 1 is the
  staged file), the exact rules the monkey from P4 checks, and which seeds fail on a
  different game. Seed numbers and step numbers in this plan are for the files in
  `example/` only.
