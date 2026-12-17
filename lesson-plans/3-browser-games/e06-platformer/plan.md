# S3E06: Jumping feels: gravity and collisions

## At a glance

- **Promise:** you can get an AI to build platformer movement, tune how the jump feels
  with a handful of named numbers, and test whether walls and floors really hold.
- **You build:** "Moss Hopper", a platformer in one HTML file: run, a jump whose height
  depends on how long you hold the key, forgiving edges, platforms, a wall and a pit.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser and any text editor. S3E04 helps (it introduced moving
  one axis at a time and delta time) but is not required.
- **Working titles:**
  - Why some jumps feel good: 7 numbers
  - Build a platformer jump with AI, then tune it
  - Your AI-made platformer has holes in the floor
- **Thumbnail idea:** the green blob in mid-air above a pit, with three labelled arrows
  on the jump arc. Words: "7 NUMBERS".

## Why this is worth an episode

"Make the jump feel better" is not something an AI can act on. "Halve the gravity" is.
The skill is turning a feeling into a named number, changing one number at a time, and
asking the AI for one behaviour at a time so you always know which change caused what.
That habit carries to anything you tune: a budget rule, a difficulty curve, a page
layout. The second half is the test every platformer needs and most AI answers skip:
walk into a wall, and freeze the page for half a second.

## New to you?

- **Velocity and gravity.** The player has a speed sideways (`vx`) and a speed up or
  down (`vy`), in pixels per second. On a canvas y grows downward, so going up is a
  negative `vy`. Gravity is a number added to `vy` all the time. A jump is nothing more
  than setting `vy` to a big negative number once; gravity turns the rise into a fall.
- **The two sums worth knowing.** A full jump rises `JUMP_SPEED * JUMP_SPEED / (2 *
  GRAVITY)` pixels: with 620 and 1800 that is 106.8. Time in the air on flat ground is
  `2 * JUMP_SPEED / GRAVITY`, 0.69 seconds, so a running jump covers about 0.69 * 220 =
  152 pixels. You do not need to say the formulas on camera, but they tell you what a
  change will do before you make it: halve gravity and the jump is twice as high and
  twice as long.
- **Variable jump height.** Hold the key for a full jump, tap for a hop. The usual way:
  if the key is not held while the player is still rising, cut the upward speed once
  (here, keep 40 percent of it: `JUMP_CUT = 0.4`).
- **Coyote time.** For a short moment after walking off an edge (0.10 s here) a jump
  still counts. Players press jump a few frames late all the time; without this the
  game feels like it ignores them. Named after the cartoon coyote who hangs in the air
  before falling.
- **Jump buffer.** The mirror image: a jump pressed slightly before landing (within
  0.12 s) is remembered and happens on landing. Without it, pressing a touch early does
  nothing.
- **AABB.** "Axis-aligned bounding box": every object is treated as an upright
  rectangle. Two rectangles overlap if they overlap sideways and up-and-down. That one
  four-part test is `overlaps(a, b)` in the code.
- **Axis-separated collision.** Move sideways, fix any overlap by pushing the player
  back out sideways. Then move up or down, fix any overlap by pushing out up or down.
  Because only one direction changed each time, you always know which way to push. If
  both moves happen first and you fix afterwards, the code has to guess whether you hit
  a floor or a wall, and it guesses wrong. S3E04 used the same idea in the maze; with
  gravity the wrong guess is much easier to see.
- **Tunnelling.** Movement happens in jumps of `speed * dt`. If one jump is longer than
  the thing in the way, the player is on one side in one frame and on the other side in
  the next, and no overlap is ever seen. At 60 frames a second and normal speeds that
  does not happen here. It happens when a frame is long: the tab was in the background,
  the computer hiccupped, the page just loaded.
- **Substeps.** The cure used here: never move for more than 1/120 s in one go. A long
  frame is cut into slices and each slice is checked. Plus two caps: a frame longer than
  0.05 s is treated as 0.05 s, and falling speed stops growing at `MAX_FALL`.
- **Test hook.** As in S3E04, the file ends with `window.__game`: the game's `state`, a
  `step(dt)` function and an `auto` switch. The game does not need it. It lets a test
  script, or you in the browser console (F12, Console tab), move time by hand. Try off
  camera: `__game.state.player`, then `__game.auto = false`, then `__game.step(0.5)`.

## Before you film

- Editor on the left, browser on the right, font at least 18 pt. Close other tabs.
- Double-click `example/moss-hopper.html` once to check it runs. Nothing to install.
- Start the on-camera build from an empty file `moss-hopper.html` in a new folder.
- Have `example/catch-both-axes-at-once.html` open in a second tab for the catch.
- Play the reference for two minutes so your hands know the route: ground, low
  platform, middle platform, thin platform at the top.
- Know where the browser console is (F12, Console tab). You type three short lines
  into it in segment 6.
- Optional, for you only: the robot tests need Node and the Playwright package with
  its Chromium browser. From `example/`: `node tests/moss-hopper.test.js`. You do not
  need them to film; they are how this plan was checked.

## Cold open (first 30 seconds)

The finished game, full screen. Run right, tap jump for a small hop, hold it for a full
jump onto the first platform, climb to the thin platform at the top, drop back down.
Then walk off the ledge above the pit and jump late, on purpose, and make it. Say: "That
last jump should not have worked. I had already left the platform. The game let me,
because of one number, and there are seven of these numbers. Today we build this and you
learn what each one does."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Finished game | The late jump; seven numbers | Cold open |
| 2 | 0:30-2:15 | Chat, then the first version running | A jump is one speed plus gravity; ask for names at the top so you can tune without reading the code; ask for one thing, not the whole wish list | Send P1, save the answer, open the file |
| 3 | 2:15-4:15 | Top of the file, game beside it | Read the constants aloud; change one, reload, play, put it back; two at once teaches you nothing | Set `GRAVITY` to 900, play. Restore. Set `JUMP_SPEED` to 800, play. Restore |
| 4 | 4:15-6:00 | Chat, then tap versus hold | Every jump is the same height and that feels stiff; one change, one request | Send P2, reload, tap then hold |
| 5 | 6:00-8:15 | Chat, then the ledge above the pit | Coyote time and jump buffer in one sentence each; they are kindness to the player, not cheating; prove a number matters by setting it to 0 | Send P3, reload. Late jump off the ledge. Set `COYOTE_TIME` to 0, try again, restore |
| 6 | 8:15-11:15 | The wall; the console; then the code | Two tests every platformer needs; what the staged file does; why: both moves first, one fix after; the fix is one axis at a time and small slices | Walk into the wall. Console freeze test. Show the catch file failing both. Send P4, retest |
| 7 | 11:15-12:45 | Finished game, console open | Run the proof list, including the thin platform | "Test it on camera" steps 1 to 7 |
| 8 | 12:45-13:30 | Finished game | The one idea; challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> Make a small platformer called Moss Hopper in a single HTML file with a canvas 800
> wide and 450 tall. No libraries, no images, no sound. The player is a 24 by 30
> rectangle that runs left and right with the arrow keys or A and D and jumps with
> Space. Use gravity and a jump speed, with movement based on the time since the last
> frame. Platforms are a list of rectangles {x, y, w, h}: two pieces of ground with a
> pit between them, three floating platforms that climb like steps (make the top one
> only 8 pixels thick), and one wall too tall to jump over. Falling below the screen
> puts the player back at the start and adds 1 to a "Falls" counter on screen. R
> restarts.
> Put every number that affects how movement feels in named constants at the very top
> with a short comment each: GRAVITY, MOVE_SPEED, JUMP_SPEED, MAX_FALL. Only a simple
> jump for now: I will ask for improvements one at a time.
> At the end, add a test hook: window.__game with the state object, a step(dt) function
> that advances the game by dt seconds, and a flag auto that I can set to false to stop
> the game advancing by itself.

A good answer: one file that runs on double-click; the constants really are at the top
and really are used (search the file for a stray `0.5` or `9.8` inside the update
code); a `step(dt)` that the frame loop also calls. If the numbers feel wrong, do not
ask the AI to "make it feel better": paste the reference values (1800, 220, 620, 900)
and move on. If it adds coyote time or double jumps unasked, that is fine, say so and
adjust the later prompts.

**P2**

> One change only: variable jump height. If I let go of the jump key while the player
> is still moving up, cut the upward speed so a tap is a small hop and a hold is a full
> jump. Add one named constant JUMP_CUT at the top for how much upward speed is kept.
> Holding the key down must not make the player jump again on landing: one press, one
> jump. Change nothing else and show me the lines you changed.

A good answer changes a few lines and adds `JUMP_CUT`. Check two things by playing:
tap is clearly lower than hold, and holding Space does not bounce forever. If it
bounces, tell it exactly that: "holding the key repeats the jump; it should need a new
press".

**P3**

> One change only: add coyote time and a jump buffer. Coyote time: for a short time
> after walking off an edge, a jump still works. Jump buffer: a jump pressed shortly
> before landing happens on landing. Add two named constants at the top, COYOTE_TIME
> and JUMP_BUFFER, in seconds. A jump must still be impossible in mid-air after that
> time has passed, and there must be no double jump. Change nothing else and show me
> the lines you changed.

A good answer uses two small timers that count down. Check: jump late off the ledge
above the pit (works), then set `COYOTE_TIME = 0` and try again (does not). If you can
now jump twice in the air, the coyote timer is not being cleared when a jump starts:
say that to the AI in those words.

**P4** (the catch; send after showing the two failures)

> Two bugs. 1: when I walk or jump into the side of the wall I do not stop beside it.
> 2: if one frame takes half a second (I tested with __game.step(0.5)) the player goes
> through the floor.
> Fix the collision this way: move on the x axis, then push the player out of any
> platform sideways; then move on the y axis, then push the player out up or down, and
> only that second pass decides whether the player is on the ground. Make step(dt) cut
> the time into slices of at most 1/120 of a second, and treat a real frame longer than
> 0.05 seconds as 0.05. Keep MAX_FALL as the limit on falling speed. Change nothing
> else and show me the lines you changed.

A good answer has two separate loops over the platforms, one after each move. If your
AI's first version already did this, send nothing: run the two tests, say it passed,
and show the staged file instead.

## Reference solution

`example/` contains:

- `moss-hopper.html`: the finished game. Double-click it.
- `catch-both-axes-at-once.html`: the staged broken version for the catch.
- `tests/moss-hopper.test.js`: robot tests for both files (`node
  tests/moss-hopper.test.js`, from `example/`).
- `screenshot.png`: what the finished game looks like.

The top of the file is the part the viewer should remember:

```js
const GRAVITY     = 1800;  // pixels per second, added to falling speed every second
const MOVE_SPEED  = 220;   // pixels per second, left and right
const JUMP_SPEED  = 620;   // upward speed at the moment you jump
const JUMP_CUT    = 0.4;   // part of the upward speed you keep if you let go early
const COYOTE_TIME = 0.10;  // seconds after walking off an edge when a jump still counts
const JUMP_BUFFER = 0.12;  // seconds a jump press is remembered before you land
const MAX_FALL    = 900;   // fastest falling speed, pixels per second
```

The jump rules, inside `tick(h)` where `h` is one slice of time:

```js
p.coyote = p.onGround ? COYOTE_TIME : Math.max(0, p.coyote - h);

if (input.jump && !p.jumpWasDown) p.buffer = JUMP_BUFFER;
else p.buffer = Math.max(0, p.buffer - h);
p.jumpWasDown = input.jump;

if (p.buffer > 0 && p.coyote > 0) {
  p.vy = -JUMP_SPEED;
  p.buffer = 0; p.coyote = 0; p.cutDone = false;
}

if (p.vy < 0 && !input.jump && !p.cutDone) {
  p.vy *= JUMP_CUT;
  p.cutDone = true;
}
```

Point at: the coyote timer is refilled while standing and drains in the air. A fresh
press (down now, not down last time) fills the buffer. A jump happens when both timers
are above zero, and both are emptied so it cannot happen twice. The last block is
variable height: rising, key not held, not already cut.

The collision, the part the catch is about:

```js
p.x += p.vx * h;
for (const s of state.platforms) {
  if (!overlaps(p, s)) continue;
  if (p.vx > 0) p.x = s.x - p.w;
  else if (p.vx < 0) p.x = s.x + s.w;
}

p.y += p.vy * h;
p.onGround = false;
for (const s of state.platforms) {
  if (!overlaps(p, s)) continue;
  if (p.vy > 0) { p.y = s.y - p.h; p.onGround = true; }
  else if (p.vy < 0) p.y = s.y + s.h;
  p.vy = 0;
}
```

Point at: two moves, two loops. After the first loop the player is never inside
anything sideways, so any overlap found by the second loop must be a floor or a
ceiling. And `step(dt)`, which cuts time into slices:

```js
function step(dt) {
  while (dt > 1e-9) {
    const h = Math.min(dt, SUBSTEP);
    tick(h);
    dt -= h;
  }
}
```

## The catch

AI-written platformers often move the player on both axes, then run one collision fix
that only looks at the up-or-down speed: falling means "landed on top", rising means
"bumped your head". Touching the *side* of something is then treated as one of those
two. And the frame time is used as it comes, with no limit.

How it looks, in `example/catch-both-axes-at-once.html` (results from the robot tests):

- Walk right along the ground into the wall: you pass straight through it and stop at
  the right edge of the screen (x 776, where the working game stops you at x 616).
- Jump at the wall so you touch its side on the way down: you are placed on top of it
  (y 260), a wall you cannot jump onto.
- One half-second frame: the player goes through the floor and "Falls" goes up by 1.
  Because the page's first frame after loading can be long, this file sometimes opens
  with "Falls: 1" already showing. If you see that, point at it.

Other shapes of the same mistake you may get from your AI: sticking to the side of a
wall while holding toward it, being able to jump again off a wall, or being pushed
sideways off a ledge you landed on. The cause is the same: one fix for two directions.

How to notice, without reading code:

1. Walk into the wall. You must stop beside it.
2. Jump at the wall and keep holding toward it. You must slide down beside it.
3. In the console type `__game.auto = false` then `__game.step(0.5)` then
   `__game.state.falls`. It must still say 0. (Switching to another tab for a few
   seconds and coming back is the everyday way this happens; the console line is the
   version that was tested for this plan.)

How to notice by reading: look for `p.x +=` and `p.y +=` next to each other with a
single loop over the platforms after them, and a frame loop that passes the raw time
difference to the update with no `Math.min`.

The fix is P4: one axis at a time, small slices, a cap on frame time.

Be straight about the thin platform: at 60 frames a second the player moves at most 15
pixels a frame at `MAX_FALL`, and the player is 30 pixels tall, so even the 8-pixel
platform is never skipped at normal speed. It is the long frame that skips it.

If it does not happen on the day: open `example/catch-both-axes-at-once.html`, say "my
AI got this right today, so here is a version I prepared that makes the usual mistake",
and run the three checks on it. Then run them on your own file.

## Test it on camera

Use the finished game. Expected results are what the robot tests saw on the reference.

1. Stand still after loading. The player rests on the ground, "Falls: 0".
2. Tap Space, then hold Space. The tap is a small hop (about 32 pixels), the hold is a
   full jump (about 104 pixels, roughly three and a half times the player's height).
3. Hold Space for three seconds. One jump, then the player stands still. No bouncing.
4. Climb: ground, low platform, middle platform, thin platform. You can stand on the
   thin one.
5. Walk right into the wall. You stop beside it. Jump while holding right, several
   times. You never get on top of it and never get stuck in it.
6. Walk off the left ground into the pit. You reappear at the start, "Falls: 1".
7. The input chosen to break it: open the console, type `__game.auto = false`, then
   `__game.step(0.5)`, then `__game.state.player.y`. It prints 380: still standing on
   the ground after a half-second frame. Type `__game.auto = true` to carry on.
   Run the same three lines in the catch file's tab: `__game.state.falls` has gone up.

## The one idea

Feel is numbers. When something feels off, find the number, give it a name, and change
that one thing. It is like seasoning a soup: add one thing, taste, then decide. If you
add salt, pepper and lemon together you cannot tell which one ruined it, and the same
goes for asking an AI for three changes in one message.

## Viewer challenge and next episode

Add a double jump with its own number. First prompt:

> One change only: allow one extra jump in mid-air. Add a named constant
> AIR_JUMPS = 1 at the top, and a constant AIR_JUMP_SPEED for how strong it is. The
> extra jump is used up until the player lands again. Coyote time jumps do not use it
> up. Change nothing else and show me the lines you changed.

Then test it the same way: can you ever get a third jump?

Next episode: the platforms move out of the code into a block of data, so a new level
is a few lines of text, the game gets a goal flag and a level select, and we ask the AI
to design levels and check whether they can be finished.

## Description, chapters, tags

- **Description:** Build platformer movement in one HTML file with an AI assistant:
  gravity, a jump that depends on how long you hold the key, coyote time and a jump
  buffer, each controlled by a named number you can tune. Then two tests that expose the
  collision bug AI-written platformers often ship with, and the fix.
- **Chapters:**
  - 0:00 The jump that should not work
  - 0:30 First version from one prompt
  - 2:15 Tuning one number at a time
  - 4:15 Tap for a hop, hold for a jump
  - 6:00 Coyote time and jump buffer
  - 8:15 The catch: walls and long frames
  - 11:15 Testing it
  - 12:45 The one idea and your challenge
- **Tags:** platformer tutorial, javascript game, coyote time, jump buffer, game feel,
  coding with AI, html canvas, collision detection

## Verification status

- **Run here:** `node tests/moss-hopper.test.js` from `example/`, in headless Chromium
  through Playwright: 19 passed, 0 failed, three runs in a row. On
  `moss-hopper.html`: rests at the start; held jump rises 104.2 px and a two-frame tap
  32.4 px; holding jump gives one jump; a jump pressed 0.05 s after leaving an edge
  works and 0.2 s after does not; a press made just before landing jumps on landing;
  walking into the wall stops at x 616; repeated jumps against the wall never climb it;
  `step(0.5)` leaves the player at y 380 with 0 falls; a real 0.6 s freeze of the page
  leaves the player standing; a drop at `MAX_FALL` with 1/30 s steps lands on the 8 px
  platform; a simple driver climbs ground, low, middle and thin platforms; the pit
  respawns and counts a fall; (separately, by a one-off script) a jump pressed four
  frames after walking off the ledge above the pit clears the pit, as in the cold
  open; real key presses move and jump; no console errors. On
  `catch-both-axes-at-once.html`: walks through the wall to x 776; a jump at the wall
  ends on top of it at y 260; `step(0.5)` and a real 0.6 s freeze each add a fall; no
  console errors. `screenshot.png` was taken from the reference at 1280 by 720.
- **Not run:** nobody has played it by hand, so "feels good" is a judgement you make
  off camera; the constants are common starting values, not tuned by a person.
  Switching browser tabs to cause a long frame was not run (a headless browser does not
  behave like a real background tab); the console line and the page freeze stand in for
  it. The tuning demonstrations in segment 3 (`GRAVITY` 900, `JUMP_SPEED` 800) and
  `COYOTE_TIME = 0` in segment 5 were not run; try them before filming. The viewer
  challenge (double jump) was not built. Only Chromium was used; open the file once in
  the browser you film with.
- **Depends on the AI's answer:** everything from P1 to P4. Your AI's numbers, level
  layout and variable names will differ, so the positions quoted above (616, 380, 260)
  belong to the reference file only. Whether the catch appears by itself varies; the
  staged file is there for when it does not.
