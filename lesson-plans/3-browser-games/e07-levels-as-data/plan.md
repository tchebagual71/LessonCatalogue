# S3E07: Levels as data

## At a glance

- **Promise:** you can move a game's content out of its code into a small data format
  you design, get an AI to write new content in that format, and catch the content that
  cannot work before a player does.
- **You build:** Moss Hopper with three levels stored as JSON inside the page, a goal
  flag, a level select screen, and a validator that refuses a level whose jumps are
  impossible and says which jump.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** a web browser, a text editor, and the `moss-hopper.html` from S3E06
  (or the copy in that episode's `example/`).
- **Working titles:**
  - I asked AI for game levels. One was impossible
  - New levels without new code: levels as data
  - Teach your game to check its own levels
- **Thumbnail idea:** a level with a huge gap in the middle, a red measuring line across
  it labelled "280", the blob looking at it from the edge. Words: "CAN'T BE DONE".

## Why this is worth an episode

Two skills. First, separating data from code: once a level is a few lines of text, new
content needs no programming and cannot break the game's logic. Second, and more
general: when an AI produces content in bulk (levels, quiz questions, product
descriptions, test data), you do not check it by eye, you write a small checker and let
that read all of it. The AI is good at producing things in your format and has no idea
whether your player can jump 280 pixels.

## New to you?

- **Data versus code.** Code says what to do. Data says what there is. In S3E06 the
  platforms were a list inside the program. Here they move to a separate block that
  contains only facts: names, positions, sizes. The game reads whatever is in the block.
- **JSON.** A plain-text way to write data: `{ }` around an object with named values,
  `[ ]` around a list, names and text in double quotes, numbers bare. It is strict: no
  comments, no single quotes, and no comma after the last item. A stray last comma is
  the most common reason pasted JSON fails.
- **JSON inside an HTML page.** A `<script type="application/json" id="levels">` tag.
  The browser does not run it, because the type is not JavaScript. The game reads its
  text and turns it into objects with `JSON.parse`. This keeps everything in one file
  that still opens with a double-click. (Loading a separate `levels.json` file needs a
  web server, because browsers block a page opened from disk from reading other files.)
- **Schema.** The agreed shape of the data: which names exist and what they mean. Ours:
  a level has `name`, `spawn` {x, y}, `goal` {x, y} and `platforms`, a list of
  {x, y, w, h}. The world is 800 by 450, y grows downward, and `spawn` and `goal` are
  points on top of a platform, so their y equals that platform's y. Writing the schema
  down in words is what lets you hand it to an AI.
- **Validator.** A function that takes one level and returns a list of problems, empty
  if the level is fine. It checks shape first (are the numbers numbers), then sense
  (is the goal standing on something), then whether the level can be finished.
- **Reachability.** Think of each platform as a dot. Draw an arrow from A to B if one
  jump can get you from A to B. The level can be finished if you can follow arrows from
  the spawn platform to the goal platform. Following arrows outward from a start is
  called a breadth-first search; in the code it is the short loop with a `queue`.
- **Where the jump limit comes from.** The same constants as last episode. A full jump
  rises `JUMP_SPEED² / (2 × GRAVITY)` = 106.8 pixels. To land on something `rise`
  pixels higher, the player is in the air for `(JUMP_SPEED + √(JUMP_SPEED² − 2 ×
  GRAVITY × rise)) / GRAVITY` seconds, and covers `MOVE_SPEED` times that sideways: 151.6
  pixels on the flat. The validator allows 90 percent of both (`SAFETY = 0.9`): 96 up,
  136 across on the flat. Change a feel constant and the limits follow by themselves.
- **"Rough" is the honest word.** The check ignores anything in the way of a jump, such
  as a platform directly overhead, so it can pass a level that is blocked. It is also
  cautious: a robot player with perfect timing cleared a 184 pixel flat gap, the
  validator allows 136. A cautious check that sometimes says no to a possible level is
  the right way round. Only playing proves a level is fun.

## Before you film

- Editor left, browser right, font at least 18 pt.
- Copy `moss-hopper.html` from S3E06's `example/` into a new folder. That is the
  starting point on camera.
- Double-click this episode's `example/moss-hopper.html` once to check it runs.
- Have `example/catch-unbeatable-level.json` open in the editor, ready to paste, and
  `example/catch-no-validator.html` open in a second browser tab.
- Look at `example/screenshot-level-select.png`: that is the moment the episode builds
  to.
- Optional, for you only: `node tests/levels.test.js` from `example/` (Node plus the
  Playwright package with its Chromium browser).

## Cold open (first 30 seconds)

The level select with four entries. Three are green. The fourth, "Sky Bridge", is grey
with a line under it: "The goal cannot be reached from the spawn point. Closest miss:
the gap from platform 2 to platform 3 is 280 px; a safe jump there covers 136 px." Click
level 2, climb to the flag, "Level complete". Say: "An AI designed that fourth level for
me. It looks fine and cannot be finished. The game worked that out by itself, before
anyone played it. Here is how."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Level select with the grey level | The game found the bad level itself | Cold open |
| 2 | 0:30-2:00 | S3E06's file, the `PLATFORMS` list | To add a level today you edit the program; decide the data shape yourself before asking | Scroll to `PLATFORMS`. Say the schema aloud |
| 3 | 2:00-4:30 | Chat, then the new JSON block and the menu | The game now reads whatever is in the block; a goal and a way to pick a level | Send P1, reload, play level 1 to the flag |
| 4 | 4:30-6:00 | The JSON block | Add a level by hand to prove no code is needed; the strictness of JSON | Copy level 1, rename it, move one platform, reload |
| 5 | 6:00-8:00 | Chat, then a generated level in the game | Give the AI the format and the limits; it follows the format and still gets it wrong | Send P2, paste a level in, play it. If all are fine, paste the staged level and say it is staged |
| 6 | 8:00-11:15 | Chat, then the validator code, then the menu | Do not check generated content by eye; shape, sense, reachability; the limits come from the feel constants | Send P3, reload. The bad level turns grey with a reason |
| 7 | 11:15-12:45 | Chat, then the repaired level | Hand the validator's message back to the AI; play the repaired level | Send P4, paste, reload, finish the level |
| 8 | 12:45-14:00 | Game and editor | The proof list, including broken JSON | "Test it on camera" steps |
| 9 | 14:00-14:45 | Level select | The one idea; challenge; next episode | Say "The one idea" |

## Prompts

**P1** (paste your `moss-hopper.html` with it)

> This is my platformer. Change it so levels are data, not code. Put the levels in a
> <script type="application/json" id="levels"> block: a list of level objects, each
> with "name", "spawn" {x, y}, "goal" {x, y} and "platforms", a list of {x, y, w, h}.
> The world is 800 by 450 and y grows downward. "spawn" and "goal" are points on top of
> a platform (their y equals that platform's y); the player appears standing on the
> spawn point and a flag stands on the goal point. Convert my current platforms into
> level 1 and add two more simple levels.
> Add a level select screen with one button per level, shown at the start and when I
> press Esc. Touching the flag shows "Level complete" with a "Next level" button and a
> "Level select" button. Add a loadLevel(i) function and expose it, the levels, and the
> existing state and step(dt) on window.__game. Do not change any movement code or any
> of the constants at the top.

A good answer: the platform list is gone from the JavaScript; adding an object to the
JSON adds a button with no other edit; the feel constants are untouched (compare the
top of the file with last episode's). If it puts the levels in a JavaScript array
instead of a JSON block, that works too, but ask for the JSON block: strict data with
no code in it is the point. The reference rearranged the level-1 layout rather than
converting S3E06's platforms one for one; either is fine.

**P2**

> Write 3 new levels for this game in exactly this JSON format, as a list I can paste
> in. Format: {"name", "spawn": {x, y}, "goal": {x, y}, "platforms": [{x, y, w, h}]}.
> World 800 by 450, y grows downward, x and y of a platform are its top-left corner.
> spawn and goal must be points on top of a platform. The player is 24 wide and 30
> tall, jumps at most 96 pixels up, and clears a gap of at most 136 pixels on the
> flat, less when jumping upward. Make them different from each other: one climb, one
> with pits, one with small platforms. Output only the JSON.

A good answer is valid JSON in the right shape. Do not expect every level to be
finishable even though you gave the limits: models place platforms by what looks
right, not by measuring. Paste them in and play. Typical faults: one gap far too wide,
a goal floating above its platform, a platform partly off the screen, a last comma that
breaks the whole block.

**P3**

> Add a function validateLevel(level) that returns {ok, problems, path}, where problems
> is a list of plain-English sentences. Check, in this order: the level has a name,
> spawn, goal and a non-empty platforms list, and every number is a number; every
> platform has a size and is inside the 800 by 450 world; spawn and goal each stand on
> top of a platform; the player would not start inside a platform; and the goal can be
> reached from the spawn platform by jumps.
> For reachability, treat platforms as points on a graph. A jump from platform A to B
> is possible if B is no more than SAFETY times the maximum jump height above A, and
> the sideways gap between them is no more than SAFETY times the distance a full jump
> covers for that height difference. Work both limits out from GRAVITY, JUMP_SPEED and
> MOVE_SPEED, do not hard-code them, with SAFETY = 0.9. If the goal cannot be reached,
> say which jump was the closest miss and by how much.
> Validate every level when the page loads. On the level select, show a failed level as
> a disabled button with its problems underneath, and make loadLevel refuse it. If the
> JSON itself cannot be parsed, show that on the level select instead of a blank page.

A good answer derives the limits from the constants (search for `JUMP_SPEED` inside
the validator; if you find `96` or `136` typed in instead, ask it to compute them). It
must name the failing jump: "level invalid" with no reason is not good enough to act
on. Ask it to say what the check ignores; the true answer is "obstacles in the way of a
jump".

**P4**

> My validator says this about the level below: "The goal cannot be reached from the
> spawn point. Closest miss: the gap from platform 2 to platform 3 is 280 px; a safe
> jump there covers 136 px." Fix the level with the smallest change. Keep the format.
> Output only the JSON for this level.
> (paste the level)

A good answer adds one platform in the gap or moves one. Paste it in and reload: the
validator is the judge, not the AI's word. In the reference test the repair was one
platform added at x 420, y 350, 90 wide.

## Reference solution

`example/` contains:

- `moss-hopper.html`: the finished game with three levels. Double-click it.
- `catch-unbeatable-level.json`: "Sky Bridge", the level to paste in for the catch.
- `catch-no-validator.html`: the staged version: Sky Bridge is level 4 and nothing
  checks it.
- `tests/levels.test.js`: robot tests (`node tests/levels.test.js`, from `example/`).
- `screenshot.png` (level 2 being played) and `screenshot-level-select.png` (Sky Bridge
  refused).

A level, as data:

```json
{
  "name": "Stepping Stones",
  "spawn": { "x": 50, "y": 410 },
  "goal":  { "x": 750, "y": 260 },
  "platforms": [
    { "x": 0,   "y": 410, "w": 140, "h": 40 },
    { "x": 230, "y": 380, "w": 70,  "h": 14 },
    { "x": 390, "y": 340, "w": 70,  "h": 14 },
    { "x": 550, "y": 300, "w": 70,  "h": 14 },
    { "x": 690, "y": 260, "w": 110, "h": 14 }
  ]
}
```

The whole jump rule the validator uses:

```js
const SAFETY = 0.9;

function maxJumpHeight() { return JUMP_SPEED * JUMP_SPEED / (2 * GRAVITY); }

function jumpReach(rise) {
  const under = JUMP_SPEED * JUMP_SPEED - 2 * GRAVITY * rise;
  if (under < 0) return 0;
  const airTime = (JUMP_SPEED + Math.sqrt(under)) / GRAVITY;
  return MOVE_SPEED * airTime;
}

function canJump(a, b) {
  const rise = a.y - b.y;
  if (rise > maxJumpHeight() * SAFETY) return false;
  return gapBetween(a, b) <= jumpReach(rise) * SAFETY;
}
```

Point at: no magic numbers. `rise` is positive when b is higher, because y grows
downward. Then the search, inside `validateLevel`:

```js
const cameFrom = new Map([[start, -1]]);
const queue = [start];
while (queue.length) {
  const a = queue.shift();
  plats.forEach((s, b) => {
    if (!cameFrom.has(b) && canJump(plats[a], s)) { cameFrom.set(b, a); queue.push(b); }
  });
}
```

Point at: start with the spawn platform; take a platform off the list, add every
platform one jump away that has not been seen; stop when the list is empty. If the goal
platform was never seen, the level cannot be finished. `cameFrom` also gives the route,
which the robot test follows.

The test hook grew: `window.__game` now also has `loadLevel`, `validateLevel`,
`levels`, `reports`, `maxJumpHeight` and `jumpReach`. In the console,
`__game.reports` shows every level's verdict.

## The catch

Ask an AI for levels and it returns well-formed JSON that looks like a level. Whether
the jumps are possible is arithmetic it mostly does not do, even when the limits are in
the prompt. The usual result is one gap that is far too wide. A player finds it by
failing the same jump twenty times and deciding your game is broken.

How it looks: `example/catch-unbeatable-level.json`. Platform 2 ends at x 320, platform
3 starts at x 600. The gap is 280 pixels. In `catch-no-validator.html` it is level 4:
the button is green, the level loads, and the robot player fell 13 times in 30 seconds
without crossing. The robot's perfect-timing limit on the flat is 184 pixels.

How to notice by testing: play it. Walk to the right end of the second platform and
jump. You land in the pit every time.

How to notice by reading: you will not, reliably, in a list of coordinates. That is the
point. Subtract by hand once on camera (600 minus 320 is 280, the limit is 136) to show
what the validator automates.

The fix has two parts. P3: the validator, so the game refuses the level and says why.
P4: hand the validator's sentence back to the AI and re-check its answer.

If it does not happen on the day (your P2 levels all pass): paste
`catch-unbeatable-level.json` in as a fourth level, and say "the levels I got today
happen to be fine, so here is one from an earlier attempt that I kept because it is
broken". For the "before" picture, use the `catch-no-validator.html` tab.

## Test it on camera

Expected results are what the robot tests saw on the reference.

1. Open the game. Three green buttons: First Steps, The Climb, Stepping Stones.
2. Click "2. The Climb", climb to the flag. "Level complete" appears with the level name
   and your falls. Click "Next level": level 3 starts. Press Esc: level select.
3. In the editor, add a comma after the last `}` of the level list and paste the
   contents of `catch-unbeatable-level.json` before the closing `]`. Reload. A fourth
   button, "4. Sky Bridge", is grey, with: "The goal cannot be reached from the spawn
   point. Closest miss: the gap from platform 2 to platform 3 is 280 px; a safe jump
   there covers 136 px." The other three still work.
4. In Sky Bridge, add `{ "x": 420, "y": 350, "w": 90, "h": 14 },` as the third
   platform. Reload. The button is green. Play it to the flag.
5. Inputs chosen to break it. Change the goal's y in level 2 from 120 to 60 and reload:
   "The goal is not standing on top of a platform." Put it back.
6. Leave a comma after the very last level (`},` then `]`). Reload. The menu shows "The
   level data is not valid JSON" followed by the browser's own description, and no
   level buttons. The page is not blank. Remove the comma.
7. Console: `__game.reports` lists one verdict per level, and
   `__game.jumpReach(0)` prints 151.55...: the flat jump distance worked out from the
   constants.

## The one idea

Keep what the game *is* apart from what the game *does*, and check the first with the
second. It is a recipe book and a cook: new recipes need no new cook, but a sensible
cook reads a recipe before starting and says "this needs an oven we do not have". When
an AI writes your recipes by the dozen, that read-through has to be code.

## Viewer challenge and next episode

Add a second kind of content with its own check: collectable seeds. First prompt:

> Add an optional "seeds" list to the level format: points {x, y} the player collects by
> touching. Show "Seeds 2/5" on screen, and the flag only counts when all are collected.
> Extend validateLevel: every seed must be inside the world, not inside a platform, and
> no more than the safe jump height above some platform the player can reach. Levels
> without "seeds" must still work.

Then ask the AI for a level with seeds and see what your validator says about it.

Next episode: the game goes online. A real web address you can send to a friend, what
breaks between your computer and the web, and what happens when you open it on a phone.

## Description, chapters, tags

- **Description:** Moss Hopper gets real levels: stored as a block of JSON, picked from
  a level select, each with a goal flag. Then an AI designs new levels in that format,
  one of them cannot be finished, and we write a small validator that works out from
  the jump numbers which levels are possible and says exactly which jump fails.
- **Chapters:**
  - 0:00 The level the game refused
  - 0:30 Why levels should not be code
  - 2:00 Levels in JSON, a flag, a level select
  - 4:30 A new level with no new code
  - 6:00 AI-made levels, and the broken one
  - 8:00 A validator that knows how far you can jump
  - 11:15 Getting the AI to repair its level
  - 12:45 Testing it
  - 14:00 The one idea and your challenge
- **Tags:** level design, json, data driven design, platformer tutorial, javascript
  game, coding with AI, validation, game development

## Verification status

- **Run here:** `node tests/levels.test.js` from `example/`, headless Chromium through
  Playwright: 14 passed, 0 failed. On `moss-hopper.html`: all three levels validate
  (routes 1>2, 1>2>3>4>5, 1>2>3>4>5); a simple robot player following those routes
  finishes each level in about 3 seconds of game time with 0 falls; jump height 106.8
  px and flat reach 151.6 px, safe values 96 and 136; a search over take-off timing
  found the widest flat gap the game physics clears is 184 px, above the validator's
  136 and below Sky Bridge's 280; Sky Bridge is rejected with the message quoted above;
  a floating goal, a platform 105 px above the last, a number written as text, a
  platform off the screen, a spawn inside a platform, a missing platform list and a
  non-object are each reported; clicking a level, keyboard play, Esc, "Level complete"
  and "Next level" work with real clicks and keys; Sky Bridge pasted into the JSON
  block shows grey with its reason and `loadLevel` refuses it; a trailing comma shows
  the "not valid JSON" message; Sky Bridge with one platform added validates and the
  robot finishes it; no console errors. On `catch-no-validator.html`: Sky Bridge is
  offered with no warning and loads; the robot fails it (13 falls in 30 s) while still
  finishing levels 1 to 3. Both screenshots were taken at 1280 by 720.
- **Not run:** no person has played the levels; the robot proves they can be finished,
  not that they are fun. Steps 3, 4 and 6 of "Test it on camera" were run by a script
  editing the page text, not by hand in an editor. Step 5 was run with y 60 on a copy of
  the level inside the test, not by editing the file. The validator's blind spot
  (something blocking a jump) is described, not demonstrated. P1 to P4 were not sent to
  any AI: the claim that generated levels often contain an impossible jump is from
  experience of this kind of task, and the staged level is hand-written to show it. The
  viewer challenge (seeds) was not built. Chromium only.
- **Depends on the AI's answer:** the levels from P2 (how many are broken, and how);
  the wording of your validator's messages; the names of the functions. If your
  validator words its message differently, read out yours, not the one in this plan.
