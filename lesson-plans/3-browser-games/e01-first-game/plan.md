# S3E01: Your first game in 15 minutes

## At a glance

- **Promise:** you can build a small playable game in one HTML file by asking an AI for
  it in four small steps, and you can prove it runs at the same speed on any screen.
- **You build:** "Star Catcher", step one: a basket you move with keys, mouse or
  finger, stars that fall, and a score that goes up when you catch one.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** a web browser and any text editor. Nothing to install. No earlier
  episode required.
- **Working titles:**
  - Your first game in 15 minutes, in one file (with AI)
  - Build a game with AI in four small prompts, not one big one
  - Why your game runs twice as fast on a gaming monitor
- **Thumbnail idea:** the game screen with a star just above the basket, and a split
  down the middle: left side labelled 60 Hz, right side labelled 120 Hz with the star
  blurred twice as far. Words: "SAME GAME, 2x SPEED?"

## Why this is worth an episode

The skill is building in small steps you can test, instead of one giant prompt. Each
step adds one thing you can see working before you ask for the next, so when something
is wrong you know which step did it. That habit matters for anything you make with an
AI, game or not. The episode also teaches the game loop and delta time, which every
later game in this series stands on.

## New to you?

- **Canvas.** An HTML element that is a blank rectangle you draw on with JavaScript.
  You get its drawing tool with `canvas.getContext('2d')` and call things like
  `fillRect`. Nothing stays on it by itself: to animate, you repaint the whole picture
  many times a second.
- **Game loop.** The heart of every game: update the numbers (where is everything
  now), draw the picture, repeat. Here `update(dt)` changes the state and `draw()`
  paints it. Keeping those two apart is what makes a game testable.
- **requestAnimationFrame.** You hand the browser a function and it calls it just
  before it next repaints the screen. Call it again from inside that function and you
  have a loop. It runs once per screen refresh: 60 times a second on most screens, 120
  or 144 on many phones, tablets and gaming monitors. That difference is this
  episode's catch.
- **Hz and frames per second.** Hz is how many times a second the screen repaints. One
  repaint is one frame.
- **Delta time (dt).** The seconds since the previous frame: about 0.0167 at 60 Hz,
  0.0083 at 120 Hz. If speeds are in pixels per second and every move is
  `speed * dt`, then twice as many frames each do half as much, and one second of play
  covers the same distance on every screen.
- **Clamping dt.** When you switch tabs the browser stops calling your loop. Come back
  after ten seconds and the next dt is 10, so everything jumps ten seconds at once.
  The fix is a cap: `Math.min(dt, 0.05)`.
- **State.** One object holding everything that changes while you play: the basket,
  the list of stars, the score. `update` is the only thing that changes it and `draw`
  only reads it.
- **Pointer events.** `pointerdown` and `pointermove` fire for a mouse, a finger and a
  pen alike, so one handler covers desktop and phone. The CSS line
  `touch-action: none` stops a finger on the canvas from scrolling the page.
- **Canvas size and CSS size.** The canvas is always 800 by 450 inside. CSS stretches
  that picture to fit the window. So a pointer position has to be converted from
  screen pixels to game pixels; `pointerToGameX` does it.
- **Developer console.** F12 (or Cmd+Option+I on a Mac), Console tab. `console.log`
  output shows here, errors show here in red, and you can type JavaScript at it.
- **Test hook.** The file ends by putting a small object on the page, `window.__game`,
  with the state and a `step(dt)` function. The game does not need it to run. It is
  there for testing: an automated test, or you in the console, can read the state and
  move time forward by hand. Off camera, open the console, type `__game.state.score`
  and press Enter.
- **Try off camera first:** open `example/star-catcher.html`, press I to show the
  readout, hold the right arrow and watch "basket 420 px/s". Press F and watch the
  frame rate halve while the speed stays put. Do the same in
  `example/catch-frame-rate.html` and watch the speed halve too.

## Before you film

- Editor on the left, browser on the right, font at least 18 pt. Close other tabs.
- Check the reference runs: double-click `example/star-catcher.html`. Nothing to
  install.
- Start the on-camera build from an empty file `star-catcher.html` in a new folder.
- Have `example/catch-frame-rate.html` open in a second tab in case the AI uses delta
  time straight away (many do when asked for a game loop; fewer do when asked casually).
- Know your screen's refresh rate (your display settings show it). The F key
  demonstration works on any screen, so you do not need a second monitor.
- Open the console once and dock it to the bottom so the game stays visible.
- Optional, for you only: the robot tests need Node and the Playwright package with
  its Chromium browser. From this episode's folder:
  `node --test example/tests/star-catcher.test.js`. You do not need them to film; they
  are how this plan was checked.

## Cold open (first 30 seconds)

The finished game, already running: stars fall, you slide the basket under three of
them, the score ticks 1, 2, 3, one star gets past. Cut to the editor scrolled top to
bottom fast: one file. Point: "One file, no installs, built with an AI in four small
steps. And the first version had a bug you cannot see on your own screen. We will find
it with one number."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | Empty file; the four steps as a comment list | Why not one giant prompt: when it breaks you cannot tell which part; small steps, each one you can see working; the plan is basket, stars, catching, then checking | Type the four steps as comments at the top of the empty file |
| 2 | 1:45-4:15 | AI chat, then the basket moving in the browser | Canvas is a blank rectangle you repaint; update then draw, repeat; requestAnimationFrame calls you once per screen refresh | Send P1, save the answer as `star-catcher.html`, open it, move with keys and with the mouse, hold right until it stops at the edge |
| 3 | 4:15-6:15 | Chat, then stars falling | One list of stars; add to it on a timer; remove what leaves the screen or the list grows forever | Send P2, reload, let stars fall. In the console type the list length (see P2) to show it stays small |
| 4 | 6:15-8:15 | Chat, then catching and the score | A catch is a rectangle check: close enough sideways, reached the rim, not already past it; test a clear miss as well as a catch | Send P3, reload. Catch three, deliberately miss one right beside the basket |
| 5 | 8:15-11:30 | The readout: frames per second and basket speed; then the update code | The catch. Ask "how fast is the basket, in pixels per second?" and measure it; press F to halve the frame rate; if the speed halves, the game is tied to the screen | Send P4, reload, press I, hold right, read the number, press F, read it again. If it does not change, switch to the staged file and say so. Then send P5 |
| 6 | 11:30-13:15 | Fixed version, same readout; then the console | Same measurement, now the number holds; the freeze test and why dt is capped | Steps 2-5 of "Test it on camera" |
| 7 | 13:15-14:15 | The game being played | The one idea; the test hook exists for testing; challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> I am building a small browser game called Star Catcher in a single HTML file with a
> canvas, no libraries and no image files. I want to build it in small steps and test
> each one, so please do only the step I ask for.
>
> Step 1: an 800 by 450 canvas, scaled with CSS to fit the window and keep its shape,
> with a night-sky background. A basket near the bottom that I move left and right
> with the arrow keys or A and D, and that follows the mouse or a finger. It must not
> leave the screen. Use a game loop with requestAnimationFrame, with separate update
> and draw functions, and keep everything that changes in one state object. No stars
> or score yet.

A good answer: one file; a `state` object; `update` and `draw` as separate functions;
`requestAnimationFrame`; keys stored as "is it held" flags on keydown and keyup rather
than moving the basket inside the key handler (moving inside the handler gives a jerky
start, because held keys repeat after a delay). If the basket jumps then pauses then
runs, that is the cause: ask "store which keys are held and move in update instead".
If the mouse position is off when the window is resized, ask it to convert from screen
pixels to canvas pixels using `getBoundingClientRect`. Do not correct how it handles
speed yet. That is segment 5.

**P2**

> Step 2: stars. Every 0.9 seconds a star appears at a random position along the top
> and falls straight down at a steady speed. Draw it as a five-pointed star. Remove a
> star from the list once it has fallen off the bottom. Still no catching or score.

A good answer: a `stars` list in the state; a timer that adds to it; removal when a
star passes the bottom. Check the removal in the console. In the reference you type
`__game.state.stars.length`; with your own file, ask the AI "how do I see the number
of stars from the console?" The number should hover around 3 and never climb. If it
climbs, stars are never removed: ask for that.

**P3**

> Step 3: catching. When a star touches the basket, remove it and add 1 to the score.
> Show the score in the top left. A star that falls beside the basket is not a catch.
> Count misses in the state but do not show them yet. Loop over the stars in a way
> that is safe when one is removed during the loop.

A good answer: a small function that answers "does this star touch the basket";
removal that does not skip the next star (looping backwards, or building a new list).
Test both ways: a clear catch, and a near miss just beside the rim. If near misses
count, the check ignores the sideways distance or uses the star's centre only.

**P4**

> Step 4: a debug readout that I can turn on with the I key. Show the measured frames
> per second and the measured speed of the basket in pixels per second, worked out
> from how far it really moved in real time, updated four times a second. Also log the
> same line to the console. Add an F key that makes the game loop skip every other
> frame, so I can pretend my screen is half as fast.

A good answer: the speed is measured from real positions and real time
(`performance.now()` or the timestamp requestAnimationFrame passes in), not printed
from the speed constant. Printing the constant proves nothing. If it prints the
constant, ask "measure it from the distance actually moved".

**P5** (the fix; only if the speed changed when you pressed F)

> The basket speed halves when the frame rate halves. Make the game independent of
> frame rate: write every speed in pixels per second and every timer in seconds, pass
> the seconds since the last frame (dt) into update, and multiply by it. Cap dt at
> 0.05 so a long pause cannot cause one huge jump. Change nothing else.

A good answer: `update(dt)`; every movement line multiplied by `dt`; the spawn timer
adding `dt` rather than 1; constants renamed or commented as per second; the cap. Read
every line that changes a position or a timer. One missed line is common: the basket
is fixed and the stars are not. Run the measurement again after the fix.

## Reference solution

Files in `example/`:

- `star-catcher.html`: the finished episode. Double-click to run.
- `catch-frame-rate.html`: the staged catch. Same game with per-frame speeds.
- `tests/star-catcher.test.js`: robot tests for both files.
- `screenshot.png`: what the finished episode looks like.

Controls: arrow keys or A and D, mouse or finger. I shows the readout. F skips every
other frame.

The loop and the update, the part to point at:

```js
const BASKET_SPEED = 420;  // px per second
const STAR_SPEED = 160;    // px per second
const SPAWN_EVERY = 0.9;   // seconds between stars
const MAX_DT = 0.05;       // never simulate more than 1/20 s in one step

function update(dt) {
  let direction = 0;
  if (input.left) direction -= 1;
  if (input.right) direction += 1;
  basket.x = clampBasket(basket.x + direction * BASKET_SPEED * dt);

  state.spawnTimer += dt;
  if (state.spawnTimer >= SPAWN_EVERY) {
    state.spawnTimer -= SPAWN_EVERY;
    spawnStar(STAR_RADIUS + Math.random() * (W - 2 * STAR_RADIUS), -STAR_RADIUS);
  }

  for (let i = state.stars.length - 1; i >= 0; i--) {
    const star = state.stars[i];
    star.y += STAR_SPEED * dt;
    if (touchesBasket(star)) { state.stars.splice(i, 1); state.score += 1; }
    else if (star.y - STAR_RADIUS > H) { state.stars.splice(i, 1); state.missed += 1; }
  }
}

function frame(now) {
  requestAnimationFrame(frame);
  const realDt = (now - last) / 1000;   // seconds since the previous frame
  last = now;
  update(Math.min(realDt, MAX_DT));
  draw();
}
```

Walkthrough:

- The constants say "per second" in the comment. That unit is the whole fix.
- Three lines carry `* dt` or `+= dt`: the basket, the spawn timer, the star. Those are
  the three places the staged file gets wrong.
- The star loop runs backwards. Removing item 3 while counting up would move item 4
  into slot 3 and skip it.
- `frame` is the only place that knows about real time. `update` just receives a
  number of seconds, which is why a test can call it directly.
- (The real file's `frame` also has the F key skip and the test hook's `manual` switch;
  they are left out above to keep the shape clear.)

The test hook, at the bottom of the file:

```js
const hook = { state, input, debug, manual: false, step(dt) { update(dt); }, spawnStar };
window.__game = hook;
```

It is there for testing only. With `__game.manual = true` the loop stops calling
`update` and only draws, so `__game.step(1 / 60)` moves the game forward exactly one
sixtieth of a second each time you call it.

## The catch

**The mistake:** speeds written per frame. The AI writes `basket.x += 7` and
`star.y += 2.7` inside the loop. On a 60 Hz screen that is 420 and 162 pixels per
second and the game feels right. On a 120 Hz screen the loop runs twice as often, so
everything moves twice as fast and stars arrive twice as often. On a slow laptop that
only manages 30 frames a second, the game crawls. The person who built it never sees
it, because their own screen is the one they tuned it on.

**How to notice by reading:** look at every line in `update` that changes a position
or a timer. A bare number added each frame, with no `dt` anywhere in the function, is
the bug.

**How to notice by testing:** measure the speed in pixels per second, then change the
frame rate and measure again. Press I, hold the right arrow, read the basket speed.
Press F to skip every other frame and read it again. In the staged file the readout
goes from "60 frames/s, basket 420 px/s" to "30 frames/s (half rate), basket 210
px/s", and you can see the stars slow down. In the fixed file the frame rate drops to
30 and the speed stays at 420. Those are the numbers measured for this plan on a
60 Hz browser; on a 120 Hz screen the staged file will read about 840 and 420 instead.

**The fix:** P5. Speeds per second, multiplied by dt, with dt capped.

**If it does not happen on the day:** open `example/catch-frame-rate.html`, say that
this version is staged to show a mistake that is common but did not happen this time,
and do the same measurement. Then show the three changed lines side by side with
`star-catcher.html`.

## Test it on camera

All of these were run against `example/star-catcher.html` in Chromium at 60 frames per
second; the results are what was seen.

1. Open the file and touch nothing for 5 seconds. Expected: stars fall, score stays 0
   (2 stars had gone past and 3 were in the air at 5 seconds; a star can land in the
   resting basket by chance, so 0 is likely, not certain).
2. Press I, hold the right arrow. Expected: "60 frames/s" and "basket 420 px/s", and
   the same line in the console.
3. Press F and hold the right arrow again. Expected: "30 frames/s (half rate)" and
   still "basket 420 px/s". Press F again to turn it off.
4. Try to break it: hold the right arrow for 3 seconds. Expected: the basket stops
   flush against the right edge and stays fully on screen (in the console,
   `__game.state.basket.x` is 752, which is 800 minus half the basket).
5. Try to break it harder: freeze the page. In the console run
   `const t = Date.now(); while (Date.now() - t < 2000) {}`. The page hangs for two
   seconds. Expected: when it comes back the stars carry on from where they were; they
   do not jump. (Measured: a star moved about 11 pixels across the freeze. Without the
   cap it would have moved 320.)
6. Move the mouse across the game, then, if you have a touch screen or your browser's
   device toolbar, tap on the right side. Expected: the basket goes to the pointer
   (a tap at 90% of the width put the basket at x = 720).
7. Open `example/catch-frame-rate.html` and repeat steps 2 and 3. Expected: 420 px/s,
   then 210 px/s with F on.

## The one idea

A game loop runs as often as the screen redraws, and screens are not all the same. So
never say "move 7 pixels each frame"; say "move 420 pixels each second" and let the
loop work out how much of a second just went by. It is the difference between paying
someone per day and paying them per visit: per visit only works out if everyone visits
equally often.

## Viewer challenge and next episode

Challenge: add a rare blue star that falls faster and is worth 5 points. First prompt:

> In my Star Catcher game, make about one star in ten a blue bonus star that falls 1.5
> times as fast and scores 5. Keep every speed in pixels per second multiplied by dt.
> Tell me which lines you changed.

Then check it the same way: press F and confirm the blue star's speed does not change.

Next episode: right now you cannot lose. We add lives, a speed that climbs, a game
over screen and a restart, and find out why the second game is often broken.

## Description, chapters, tags

- **Description:** Build a complete small game, Star Catcher, in one HTML file by
  asking an AI for it in four small steps and testing each one. Then find the bug most
  first games ship with: it runs at a different speed on different screens. You will
  measure it with one number and fix it with delta time.
- **Chapters:**
  - 0:00 The finished game
  - 0:30 Four small steps beat one big prompt
  - 1:45 Step 1: a basket and a game loop
  - 4:15 Step 2: falling stars
  - 6:15 Step 3: catching and score
  - 8:15 The catch: speed tied to frame rate
  - 11:30 Proving the fix
  - 13:15 The one idea and your challenge
- **Tags:** make a game with AI, javascript game tutorial, html canvas game, game loop,
  delta time, requestAnimationFrame, beginner game development, coding with AI

## Verification status

- **Run here:** `node --test example/tests/star-catcher.test.js` from this folder, in
  headless Chromium through Playwright: 9 tests, 9 pass. They cover: loads with no
  console errors; a catch scores 1; a near miss scores 0 and counts a miss; the basket
  stops at both edges; one simulated second covers 420 px (basket) and 160 px (star) at
  30, 60 and 120 steps per second; the staged file covers twice the distance at 120
  steps per second as at 60; with the real loop and a real held key the measured speed
  is about 420 px/s with and without F in the fixed file and halves with F in the
  staged file; the mouse moves the basket. Separately, the steps of "Test it on
  camera" were run once by script with real key and mouse input, with the results
  quoted there, except the near-miss step, which is covered by the unit test only. `screenshot.png` was taken from that run at 1280 by 720.
- **Not run:** a real 120 Hz or 144 Hz screen. The 120 case was simulated by stepping
  the game 120 times per second and by the F key at 60; confirm on a fast screen if
  you have one, and say on camera which you are showing. A real phone or tablet: touch
  was checked with Chromium's touch emulation only. Browsers other than Chromium.
  Sound: there is none in this episode.
- **Depends on the AI's answer:** all five prompts. Whether the first answer uses
  delta time decides whether segment 5 uses your file or the staged one. The readout
  from P4 will look different from the reference; what matters is that it measures
  real movement.
