# S3E02: Lives, speed-up, game over, restart

## At a glance

- **Promise:** you can turn a toy into a game with a beginning and an end, and you can
  check that "play again" really starts a fresh game.
- **You build:** Star Catcher, finished: a title screen, three lives, stars that get
  faster as you score, a game over screen, restart without reloading, and a best score
  that is still there tomorrow.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser and any text editor. The game from S3E01, or start
  from that episode's `example/star-catcher.html`.
- **Working titles:**
  - Lives, game over and restart: finishing your first game
  - Your "play again" button is probably broken. Here is the test
  - Game state explained: title, playing, game over
- **Thumbnail idea:** the game over screen with "Play again?" and, behind the dimmed
  overlay, three old stars circled in red. Words: "RESTART BUG".

## Why this is worth an episode

The skill is game state: knowing which screen you are on, what is allowed to happen on
each, and exactly what a new round is made of. Restart is where that gets tested,
because any piece of the last round you forget to reset leaks into the next one. The
same thinking applies to any program with a "start over" or "new document" button.

## New to you?

- **Mode (or state machine).** One variable that says which screen the game is on:
  `'title'`, `'playing'` or `'gameover'`. Every part of the game asks it first. Update
  only moves things while playing. Draw adds a different overlay for each mode. The
  Space key means "start" on the title and "play again" on game over. Without it you
  end up with a pile of true/false flags (`isStarted`, `isDead`, `showMenu`) that can
  contradict each other.
- **Transitions.** The moments the mode changes. This game has three: title to
  playing, playing to game over, game over to playing. Each is one small function, so
  there is one place to look when a change of screen goes wrong.
- **Round state and what survives it.** Everything that belongs to one round (score,
  lives, stars, current speed, timers, basket position) lives in one object built by
  one function, `newState()`. Restart replaces the whole object. Exactly one thing is
  kept outside it on purpose: the best score.
- **Stored versus worked out.** The fall speed here is stored and nudged up on every
  catch. Anything stored has to be reset. The alternative is to work it out from the
  score each time (`150 + 8 * score`), which cannot go stale. Both are fine; know
  which one your code does.
- **localStorage.** A small key-and-value store the browser keeps per site, on that
  device, until it is cleared. `localStorage.setItem('name', '12')` saves,
  `getItem('name')` reads, and everything is text, so numbers are converted on the way
  in and out. It can be switched off (some private windows), and the stored value can
  be anything, so reads go in `try`/`catch` and are checked before use. To see it:
  developer tools, Application tab (Storage in some browsers), Local Storage.
- **Difficulty ramp.** Each catch adds 8 px/s to the fall speed, up to 460, and
  shortens the gap between stars by 3%, down to 0.45 s. Without the limits the game
  becomes impossible in a way that feels unfair rather than hard.
- **Fair spawns.** A new star never appears farther sideways from the last one than
  the basket can travel in the time between them. Random is not the same as fair.
- **Key repeat.** Holding a key fires keydown over and over. `e.repeat` is true for
  the repeats, so "start" ignores them. The game over screen also ignores input for
  0.6 seconds, so the frantic tap that was meant to catch a star does not skip it.
- **Test hook.** As in S3E01, `window.__game` is there for testing only. New this
  time: `__game.state` is a getter, because restart replaces the state object, and
  `__game.pressGo()` does what Space does.
- **Try off camera first:** play `example/catch-stale-restart.html` to about 15, lose,
  press Space and watch round two start with stars already on screen. Press I in both
  files to see the mode, star count and fall speed.

## Before you film

- Editor on the left, browser on the right, font at least 18 pt. Close other tabs.
- Check the reference runs: double-click `example/star-catcher.html`.
- Start the on-camera build from your S3E01 file (or a copy of the S3E01 reference).
- Clear the saved best score so the title screen starts clean: in the console run
  `localStorage.removeItem('starCatcher.best')` and reload. Opened as a file, each
  browser keeps its own copy, and some browsers share one store between every local
  file you open.
- Have `example/catch-stale-restart.html` open in a second tab for the catch.
- Practise losing on purpose: park the basket in a corner.
- Optional, for you only: the robot tests need Node and the Playwright package with
  its Chromium browser. From this episode's folder:
  `node --test example/tests/star-catcher.test.js`.

## Cold open (first 30 seconds)

Mid-round, score in the teens, stars falling fast. You miss three, "Game over, you
caught 15 stars, New best!". You press Space. Round two starts, and the old stars are
still on screen, falling fast; you lose in two seconds. Freeze. Point: "That restart
is broken, and it is how AI-written restarts usually break. Today we finish the game,
and we write the one function that makes this impossible."

(The cold open uses the staged file. Say so when you come back to it in segment 5.)

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | Three boxes drawn or typed: title, playing, game over, with arrows | A game is a few screens and the rules for moving between them; one variable says which; list what each screen lets you do | Type the three modes and three arrows as a comment at the top of the file |
| 2 | 1:45-4:00 | AI chat, then the title screen and a round with lives | Mode decides what update and draw do; a miss costs a life; nothing moves on the title or after the end | Send P1, reload. Wait on the title 5 seconds to show nothing falls. Start, lose on purpose |
| 3 | 4:00-6:00 | Chat, then a round that speeds up; the I readout | Stored numbers that change during a round; limits; fair spawns | Send P2, reload, press I, catch ten and read the fall speed climbing |
| 4 | 6:00-7:45 | Chat, then game over and "play again" | The restart transition; a short delay so a stray key does not skip the screen | Send P3, reload, play, lose, restart |
| 5 | 7:45-10:45 | Round two starting wrong; the restart function in the editor | The catch. Make a list: what does a round consist of? Compare with what restart resets. Then: one function builds a round, restart calls it | Steps 1-3 of "Test it on camera" on your file. If round two is clean, switch to the staged file and say so. Send P4 |
| 6 | 10:45-12:30 | Chat, then best score surviving a reload; the storage panel | The one thing that should survive; text in, text out; never trust what you read back | Send P5, reload, set a best, reload the page, show it. Steps 5-6 of "Test it on camera" |
| 7 | 12:30-13:15 | The finished game | The one idea; challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> This is my Star Catcher game (file pasted below). Step 1 of finishing it: add a mode
> variable with three values, 'title', 'playing' and 'gameover'. The game starts on a
> title screen with the name, the controls and "Press Space or tap to start". Nothing
> moves until I start. While playing I have 3 lives, shown in the top right; a star
> that reaches the bottom costs one. At 0 lives the mode becomes 'gameover' and
> everything stops. Do not add restart or difficulty yet. Keep all speeds in pixels
> per second multiplied by dt.
>
> (paste your file)

A good answer: one `mode` value checked at the top of `update` and in `draw`; a single
function for each change of mode; pointer input that starts the game on the title and
moves the basket while playing. If it adds several booleans instead of one mode, ask
"use one mode variable with those three values". Check that stars do not fall behind
the title screen.

**P2**

> Step 2: difficulty. Each catch makes stars fall 8 pixels per second faster, starting
> at 150 and never above 460, and shortens the time between stars by 3 percent,
> starting at 1 second and never below 0.45. Keep it fair: never place a new star
> farther sideways from the previous one than the basket can travel before it lands.
> Add an I key that shows the mode, the number of stars, the fall speed and the time
> between stars in a corner.

A good answer: the two limits (`Math.min`, `Math.max`); the readout. The fairness rule
can be done several ways; any is fine if a star at the far side never follows one at
the near side when stars are coming quickly. If the AI works the speed out from the
score instead of storing it, that is a good answer too: note it, because it changes
what can go wrong in segment 5 (speed cannot go stale; stars and timers still can).

**P3**

> Step 3: on the game over screen show "Game over", how many stars I caught, and
> "Press Space or tap to play again". Pressing it starts a new round without reloading
> the page. Ignore that key for the first 0.6 seconds of the game over screen so I
> cannot skip it by accident, and ignore key repeats.

Do not hint at how to reset. You want to see what it does unprompted. Then run the
test in segment 5 whatever the code looks like.

**P4** (the fix)

> Restart does not fully reset the game: after a restart there are still old stars on
> screen and the fall speed is still high. Put everything that belongs to one round
> into a single state object created by one function, newState(mode). Starting a round
> must replace the whole object with a new one from that function. Nothing about a
> round may live outside it. List every variable you moved.

A good answer: `newState()` returning a fresh object including a fresh empty stars
list, the starting speed and timers, and the basket in the middle; `startRound` that
is one line. Read the list it gives you and compare with your own from segment 5.
Then rerun the test.

**P5**

> Step 5: remember the best score. Keep it in a variable outside the round state, save
> it with localStorage when a round ends with a higher score, and load it when the
> page opens. Show it under the score and on both the title and game over screens, and
> say "New best!" when I beat it. Storage can be unavailable or hold junk, so the game
> must still work then and treat that as 0.

A good answer: `try`/`catch` around both the read and the write; the loaded value
checked to be a real number above 0; best kept outside `newState()` on purpose. If the
best score resets on restart, it was put inside the round state.

## Reference solution

Files in `example/`:

- `star-catcher.html`: the finished episode. Double-click to run.
- `catch-stale-restart.html`: the staged catch. Identical except for `startRound`.
- `tests/star-catcher.test.js`: robot tests for both files.
- `screenshot.png`: what a round looks like.

Controls: Space, Enter, click or tap to start and to play again. Arrow keys, A and D,
mouse or finger to move. I shows the readout.

The part to point at:

```js
function newState(mode) {
  return {
    mode,                         // 'title', 'playing' or 'gameover'
    basket: { x: W / 2, y: H - 34, w: 96, h: 20 },
    stars: [],
    score: 0,
    lives: START_LIVES,
    fallSpeed: START_FALL_SPEED,
    spawnEvery: START_SPAWN_EVERY,
    spawnTimer: 0,
    lastSpawnX: W / 2,
    overTimer: 0,
    newBest: false,
  };
}

let state = newState('title');
let best = loadBest();            // the one thing that survives a restart

function startRound() { state = newState('playing'); }

function endRound() {
  state.mode = 'gameover';
  state.overTimer = 0;
  if (state.score > best) { best = state.score; state.newBest = true; saveBest(); }
}

function pressGo() {
  if (state.mode === 'title') startRound();
  else if (state.mode === 'gameover' && state.overTimer >= RESTART_DELAY) startRound();
}

function update(dt) {
  if (state.mode === 'playing') updatePlaying(dt);
  else if (state.mode === 'gameover') state.overTimer += dt;
}
```

Walkthrough:

- `newState` is the list of what a round is made of. If a new feature needs a number
  that changes during play, it goes here and restart handles it for free.
- `startRound` is one line. There is nothing in it to forget.
- `best` sits outside on purpose, with a comment saying so.
- `pressGo` is the whole transition table: what "go" means depends on the mode.
- `update` does nothing at all on the title, and only runs a clock on game over.

The staged file differs in one function:

```js
function startRound() {
  state.mode = 'playing';
  state.score = 0;
  state.lives = START_LIVES;
  state.newBest = false;
}
```

The test hook is `window.__game`, as in S3E01, there for testing only: `__game.state`,
`__game.best`, `__game.step(dt)`, `__game.pressGo()`, and `__game.manual = true` to
stop the real loop from updating.

## The catch

**The mistake:** a restart that resets what you can see and forgets the rest. The AI
writes a restart that sets the score to 0 and the lives to 3, because those are the
numbers on screen. The stars list, the fall speed, the spawn rate, the spawn timer and
the basket position are left as they were. Round two starts with the old stars still
in the air and at the speed round one ended on. It often survives a quick test,
because if you lose early the leftovers are small.

A related version worth knowing: restart calls `requestAnimationFrame` again while the
old loop is still running, so two loops run at once. It was not staged here.

**How to notice by testing:** make round one go a long way before you lose, so the
leftovers are big. Catch about 15, park the basket in a corner, lose, press I, restart,
and read the corner before you touch anything. In the staged file, measured for this
plan: at game over the readout said 2 stars, fall 270 px/s, spawn every 0.63 s; right
after restart it said score 0, lives 3, and still 2 stars, 270 px/s, 0.63 s. With the
basket left in the corner, that second round was over in 1.7 seconds. In the fixed
file the same steps gave 0 stars, 150 px/s, 1.00 s, and the untouched second round
lasted 7.1 seconds.

**How to notice by reading:** write down everything that changes during a round, then
tick each one off against the restart code. Anything unticked is a leak.

**The fix:** P4. One function builds a round; restart replaces the whole state.

**If it does not happen on the day:** open `example/catch-stale-restart.html`, say it
is staged to show a mistake that is common but did not happen this time, and run the
same test. Then show its `startRound` beside the one-line version.

## Test it on camera

All of these were run against `example/star-catcher.html` in Chromium; the results are
what was seen.

1. Open the file and wait on the title screen. Expected: nothing falls. Press I: mode
   title, stars 0.
2. Press Space, catch about 15 stars, then park the basket in the left corner and stop
   moving. Expected: three misses, then "Game over", "You caught 15 stars", "New
   best!". At score 15 the readout says fall 270 px/s, spawn every 0.63 s. From
   parking, the round ended in about 2 seconds.
3. Press Space immediately. Expected: nothing; the screen holds for 0.6 seconds, then
   "Press Space or tap to play again" appears. Press Space again. Expected: score 0,
   three lives, no stars on screen, fall 150 px/s, spawn every 1.00 s, basket back in
   the middle, Best 15.
4. Touch nothing. Expected: the round lasts about 7 seconds before three stars get
   past, and Best stays 15.
5. Reload the page. Expected: the title screen shows "Best 15".
6. Try to break it: in the console run
   `localStorage.setItem('starCatcher.best', 'banana')` and reload. Expected: the game
   loads with no error in the console and no best score shown (it reads as 0).
7. Click or tap instead of Space on the title and on game over. Expected: both start a
   round. On a touch screen a tap at the left edge moves the basket there.
8. Repeat steps 2 and 3 in `example/catch-stale-restart.html`. Expected: after
   restart, old stars are still on screen and the readout still says 270 px/s.

## The one idea

A restart is only as good as your list of what a round is made of. Keep that list in
one place, one function that builds a fresh round, and restart cannot forget anything.
It is like resetting a board game by tipping everything back into the box and setting
up from the rules, instead of trying to remember which pieces moved.

## Viewer challenge and next episode

Challenge: every tenth catch gives a life back, up to three. First prompt:

> In my Star Catcher game, give one life back on every tenth catch, never above 3.
> Tell me whether this needs any new variable in newState(), and why or why not.

Then run the restart test again. A new feature is exactly when a restart breaks.

Next episode: the game works and feels flat. We add sound with no sound files,
sparks, screen shake and a pause key, and find out why browsers refuse to make a noise
until you click.

## Description, chapters, tags

- **Description:** Finish Star Catcher: a title screen, lives, stars that speed up, a
  game over screen, restart, and a saved best score, built step by step with an AI.
  Along the way, the restart bug that AI-written games often have, the test that
  exposes it, and the one function that prevents it.
- **Chapters:**
  - 0:00 A restart that is broken
  - 0:30 Three screens and one variable
  - 1:45 Title screen and lives
  - 4:00 Getting harder, fairly
  - 6:00 Game over and play again
  - 7:45 The catch: restart keeps old state
  - 10:45 A best score that survives a reload
  - 12:30 The one idea and your challenge
- **Tags:** make a game with AI, game state, state machine, javascript game tutorial,
  localStorage high score, game over screen, html canvas game, coding with AI

## Verification status

- **Run here:** `node --test example/tests/star-catcher.test.js` from this folder, in
  headless Chromium through Playwright: 11 tests, 11 pass. They cover: nothing moves on
  the title; three misses end the round and catches cost nothing; speed is 150, then
  190 after five catches, and stops at 460 with the gap at 0.45 s; nothing moves on
  game over; restart gives exactly a fresh round with best kept; the staged file keeps
  the old stars and speed after restart; "go" is ignored for 0.6 s; best is saved,
  survives a reload and is not lowered by a worse round; junk in storage reads as 0
  with no error; real Space, mouse move and click work; over two simulated minutes
  every new star was within reach of the last. Separately, steps 1-8 of "Test it on
  camera" were run once by script with real key, mouse and emulated touch input (a
  script steered the mouse to make the 15 catches), with the numbers quoted above.
  `screenshot.png` is from that run at 1280 by 720.
- **Not run:** a human playing it for feel; the difficulty numbers are reasoned and
  machine-checked, not playtested by a person, so play a few rounds and adjust the
  constants if it is too easy or too hard. Browsers other than Chromium. A real phone.
  How your browser scopes localStorage for files opened from disk. In
  the S2E04 tests, headless Chromium lost saved data on about 1 reload in 15 for a
  page opened as a file and on none when the page was served locally, so check that
  your best score survives several reloads in your own browser before filming; if it
  does not, run `python -m http.server` in the folder and open the page from there. The two-loops
  variant of the restart bug.
- **Depends on the AI's answer:** all five prompts. Whether P3's restart is broken
  decides whether segment 5 uses your file or the staged one. If the AI works speed
  out from the score, your readout after a bad restart will show stale stars but a
  correct speed.
