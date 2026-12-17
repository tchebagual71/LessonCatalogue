# S3E04: A maze from a grid of numbers

## At a glance

- **Promise:** you can describe a game level as a small grid of numbers, get an AI to
  build a game around your grid, and check that walls really stop the player.
- **You build:** "Lantern Maze", a top-down maze in one HTML file: a 20 by 15 tile map,
  a player that moves smoothly, walls that block, 7 lanterns to collect, an exit that
  opens when you have them all.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser and any text editor. S3E01 to S3E03 help (the game
  loop and drawing on a canvas were introduced there) but are not required.
- **Working titles:**
  - This whole game level is 300 numbers
  - Build a maze game from a grid of numbers (with AI)
  - Why your AI-made player walks into walls, and the fix
- **Thumbnail idea:** left half a block of 1s and 0s, right half the same shape as a
  glowing maze with the blue player in it. Words: "LEVEL = NUMBERS".

## Why this is worth an episode

The skill is representing a world as data, then making the AI work with your data
format instead of inventing its own. Once the level is a grid you own, you can change
the game by editing numbers, and every later feature (enemies next episode, level files
in S3E07) has something solid to read from. The same move works outside games: decide
the shape of your data first, and the code request becomes small and checkable.

## New to you?

- **Tile map.** The level is cut into squares ("tiles"), here 40 pixels each. Each tile
  is one number: 0 floor, 1 wall, 2 lantern, 3 exit, 4 player start. The list of what
  each number means is called the legend.
- **2D array.** A list of rows, and each row is a list of numbers. In JavaScript you
  read one tile as `MAP[row][col]`. Row comes first because the outer list is the rows.
  This is the opposite order to how you say a screen position (x then y), and it is the
  single most common place for a mix-up. Row goes with y (down), column goes with x
  (across).
- **Pixels to tiles.** The player's position is in pixels. To ask "which tile is under
  this pixel", divide by the tile size and round down: `col = Math.floor(x / 40)`,
  `row = Math.floor(y / 40)`. Pixel x = 95 is in column 2 (tiles are 0-39, 40-79,
  80-119).
- **Collision with a square.** The player is a 24 pixel square. A square can poke into a
  wall with any of its four corners, so a correct check asks about all four corner
  points. Checking one point (usually the top-left, because that is where x and y are)
  is the bug this episode stages.
- **One axis at a time.** Each frame you try the sideways move, keep it only if the
  square is clear, then try the up/down move the same way. That is what lets you slide
  along a wall when you hold two keys.
- **Delta time (dt).** The seconds since the last frame, about 0.0167 at 60 frames per
  second. Speed is in pixels per second, so the move each frame is `speed * dt`. The
  game caps dt at 1/30 so a paused tab cannot produce one huge jump through a wall.
- **Working copy.** Collecting a lantern changes its tile to floor. If you changed `MAP`
  itself, restart would have no lanterns left. So `reset()` copies the map row by row
  (`MAP.map(row => row.slice())`) and the game edits the copy.
- **Test hook.** The file ends by putting a small object on the page, `window.__game`,
  holding the game's state and its `step(dt)` function. The game does not need it to
  run. It is there for testing: an automated test, or you in the browser console, can
  read the state and move time forward by hand. Off camera, open the browser's
  developer console (F12, Console tab), type `__game.state.player` and press Enter to
  see the player's position.

## Before you film

- Editor on the left, browser on the right, font at least 18 pt. Close other tabs.
- Have `example/index.html` open in the browser once to check it runs: double-click the
  file. Nothing to install.
- Start the on-camera build from an empty file called `index.html` in a new folder.
- Have the `MAP` block from "Reference solution" ready to paste into prompt P1. The
  point of the episode is that the map is yours, so it is fine to paste it rather than
  type 300 numbers on camera.
- Have `example/catch-one-corner.html` open in a second tab in case the AI gets
  collision right first time.
- Optional, for you only: the robot tests need Node and the Playwright package with
  its Chromium browser. From `example/`: `node --test tests/maze.test.js`. You do not
  need them to film; they are how this plan was checked.

## Cold open (first 30 seconds)

The finished game, already moving: the blue square runs down a corridor, picks up a
lantern, the circle of light grows, the counter ticks to 7 / 7, the exit turns green,
"You made it out". Cut to the editor showing the `MAP` block. Point: "That whole level
is this block of numbers. Change a number, the level changes. Today we get an AI to
build the game around it, and we catch it when the player starts walking into walls."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | Editor with the `MAP` block and the legend comment | One number per tile; the legend; read it as `MAP[row][col]`, row first; you decide the format before asking for any code | Trace one row of numbers with the cursor and name what each is |
| 2 | 1:45-3:45 | AI chat, then the drawn maze in the browser | Give the AI your format, not "make a maze"; ask for drawing only; small steps are easier to check | Send P1, save the answer as `index.html`, open it. Compare the picture with the numbers: top-left tile, the start, the exit |
| 3 | 3:45-6:00 | Chat, then the player moving | Position in pixels, speed in pixels per second, dt; smaller than a tile so turning is easy | Send P2, reload, drive around with the arrow keys |
| 4 | 6:00-8:30 | The player against walls on all four sides; then the collision function | Test all four directions, not just the first one you try; read which points the code checks; four corners; one axis at a time | Do steps 1-2 of "Test it on camera". If the walls hold, switch to the staged file and say so. Send P3 if a fix is needed |
| 5 | 8:30-10:30 | Chat, then lanterns and the exit working | The map is also where pickups live; collecting edits a copy, not `MAP`; the exit is a wall until the count is full | Send P4, reload, collect two lanterns, press R, show they are back |
| 6 | 10:30-11:45 | Chat, then the dark version; the console | Light circle is one gradient drawn on top; the test hook and why it exists | Send P5, reload. Open the console, type `__game.state.lanterns` |
| 7 | 11:45-13:00 | Editor and browser side by side | Proof the level is data: edit numbers, reload; then break the data on purpose | Steps 4-6 of "Test it on camera" |
| 8 | 13:00-13:45 | The finished game | The one idea; the challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> I am making a top-down maze game called Lantern Maze in a single HTML file with a
> canvas, no libraries. The level is my own data format and I want you to use it
> exactly as it is. It is a 2D array called MAP, read as MAP[row][col]. Each number is
> one tile: 0 = floor, 1 = wall, 2 = lantern, 3 = exit, 4 = player start. Tiles are 40
> pixels, the map is 20 columns by 15 rows, so the canvas is 800 by 600.
>
> Step 1 only: draw the map. Walls, floor, lanterns and the exit should look different
> from each other. No player and no movement yet. Use named constants for the tile
> numbers and the tile size. Here is MAP:
>
> (paste the MAP block)

A good answer: one HTML file; your `MAP` unchanged; a `TILE = 40` constant; two nested
loops, rows outside and columns inside, drawing at `col * TILE, row * TILE`. If the
picture looks rotated or mirrored, the answer swapped row and column: ask "you are
reading MAP[col][row]; it must be MAP[row][col]". If it rewrote your map into its own
format (strings, objects), say "keep MAP exactly as I gave it" and resend.

**P2**

> Step 2: add the player. It is a 24 pixel square that starts centred on the tile
> marked 4 (then treat that tile as floor). Arrow keys and WASD move it smoothly at 170
> pixels per second, using the time between frames so the speed is the same on any
> screen. Walls block it. Holding two keys against a wall should slide along the wall,
> not stop. Moving diagonally must not be faster. Keep update and draw as separate
> functions. Give me the whole file.

A good answer: player x and y in pixels; a frame loop that works out dt; a function that
answers "would the square overlap a wall here"; the move applied to x and y separately.
Do not correct collision by reading yet. Test it first in segment 4. If the player
moves in tile-sized jumps, say "move in pixels, not a tile at a time".

**P3** (only if step 1 or 2 of "Test it on camera" fails)

> The player sinks into walls on some sides. Holding left and up stops correctly, but
> holding right or down lets the square go into the wall. Here is my collision
> function: (paste it). Tell me exactly which points of the 24 pixel square you check
> against MAP and how you turn a pixel into a row and a column. Then fix it so all four
> corners of the square are checked, and x and y moves are tried one at a time.

A good answer names the points it was checking (often just the top-left), then checks
four corners: `(x, y)`, `(x + 23, y)`, `(x, y + 23)`, `(x + 23, y + 23)`. Describe the
symptom you actually saw. If your symptom was different (stuck at corridor entrances,
or stops dead when touching a wall diagonally), say that instead; the cause is then
usually that x and y are moved together and both are cancelled.

**P4**

> Step 3: lanterns and the exit. When the middle of the player is on a lantern tile,
> collect it: the tile becomes floor and a counter goes up. Show "Lanterns 3 / 7" at the
> top. The exit blocks the player like a wall until every lantern is collected, then it
> opens, changes colour, and stepping on it wins: show a message with the time taken.
> R restarts everything, including the lanterns. Do not modify MAP when collecting;
> work on a copy that reset() makes. Give me the whole file.

A good answer: a `reset()` that copies the map and counts the lanterns from the data
(not a hard-coded 7); the collision check treating a shut exit as solid. If R does not
bring lanterns back, the copy is shallow: ask "copy each row, not just the outer array".

**P5**

> Two last things. First, make it dark: draw darkness over the whole canvas with a
> circle of light around the player, and make the circle bigger for every lantern
> collected. Second, for testing: put the state object, the step(dt) function and
> reset() on window.__game, with a flag auto that I can set to false to stop the game
> stepping itself, so a test or the console can step it by hand. Give me the whole file.

A good answer: one radial gradient drawn after the map and player and before the text;
a `window.__game` object. If it restructures the whole file to do this, ask it to keep
the existing functions and only add to them.

## Reference solution

Files in `example/`:

- `index.html`: the finished game. Open it in a browser (double-click).
- `catch-one-corner.html`: the same game with the staged collision bug.
- `screenshot.png`: the target look. `catch-screenshot.png`: the staged bug, with the
  player standing inside a wall.
- `tests/maze.test.js`: robot tests. From `example/`: `node --test tests/maze.test.js`

The parts to point at:

```js
// Which tile is under this pixel? Anything outside the map counts as wall.
function tileAt(px, py) {
  const col = Math.floor(px / TILE);
  const row = Math.floor(py / TILE);
  if (row < 0 || row >= ROWS || col < 0 || col >= COLS) return WALL;
  return state.level[row][col];           // row first, then column
}

function hitsWall(x, y) {
  const right = x + PLAYER_SIZE - 1;
  const bottom = y + PLAYER_SIZE - 1;
  return isSolid(tileAt(x, y)) ||          // top-left
         isSolid(tileAt(right, y)) ||      // top-right
         isSolid(tileAt(x, bottom)) ||     // bottom-left
         isSolid(tileAt(right, bottom));   // bottom-right
}
```

```js
const newX = p.x + dx * PLAYER_SPEED * dt;
if (!hitsWall(newX, p.y)) p.x = newX;
const newY = p.y + dy * PLAYER_SPEED * dt;
if (!hitsWall(p.x, newY)) p.y = newY;
```

- `tileAt` is the bridge between the two worlds: pixels in, a tile number out. Point at
  `[row][col]` and at the "outside counts as wall" line.
- `hitsWall` asks about four points. The `- 1` is because a 24 pixel square starting at
  x covers pixels x to x + 23.
- The move: x first, kept only if clear; then y. If one is blocked the other still
  happens, which is the slide.
- `isSolid` is where the exit rule lives: wall, or exit while it is shut.
- In `reset()`: `state.level = MAP.map(row => row.slice())` is the working copy.
- At the bottom: `window.__game`, the test hook. It is there for testing only.

## The catch

Collision that asks about the wrong place. The common form: the code tests only the
point (x, y), the top-left corner of the square, because that is the position it already
has. The player then stops correctly when moving left or up, and sinks into walls when
moving right or down. Other forms of the same mistake: `MAP[col][row]` instead of
`MAP[row][col]` (walls appear to be in the wrong places), or x and y moved together
(the player stops dead or catches on corridor entrances instead of sliding).

How to notice: test all four directions. It is easy to try "left", see it stop, and
move on. Hold each arrow key against a wall in turn and look at the edge of the square.
Then read the collision function and count the points it checks.

The fix: check all four corners, and move one axis at a time (prompt P3).

If it does not happen on the day: open `example/catch-one-corner.html` and say it is
staged. From the start tile, in that file:

- Hold Left, then Up: the square stops at the wall. Looks fine.
- Hold Right: it runs along the top corridor and ends with almost its whole body inside
  the wall at column 9 (x about 360 where a correct game stops at about 337).
- Press R, hold Down: it sinks into the wall below the corridor the same way.

Show `hitsWall` in that file: one line, one point. Then show the four-corner version.

## Test it on camera

Done against `example/index.html` unless stated. From the start tile each time (R).

1. Hold Left for a second, then Up. Expected: the square stops against each wall with
   no overlap and no visible gap bigger than a couple of pixels.
2. Hold Right until it stops, then press R and hold Down until it stops. Expected: it
   stops flush against the wall at the end of the top corridor (the wall in column 9),
   and flush against the wall below the left corridor. No part of the square is drawn
   over a wall. This is the step the staged file fails.
3. Hold Up and Right together from the start. Expected: Up is blocked, and the square
   still slides right along the top wall.
4. Collect the nearest lantern (three tiles right of the start). Expected: the counter
   reads "Lanterns 1 / 7" and the light circle is larger. Press R: counter back to
   0 / 7 and the lantern is back.
5. Edit the data. In the second row of `MAP`, change the tenth number from 1 to 2
   (a wall becomes a lantern). Save, reload. Expected: the counter reads 0 / 8, and
   holding Right from the start now runs through the gap and picks up 3 lanterns
   before stopping at the far wall. Undo the edit.
6. Break the data. Change the 4 (player start) to 0, save, reload. Expected: no error
   message anywhere; the player appears in the top-left corner inside the wall and
   cannot move. Point: the code trusts the data, so bad data fails silently. Undo it.
   (Deleting the last number of a row is another one: the player can then walk into
   the missing tile at the right edge.) This sets up the viewer challenge.
7. Optional: walk to the exit before collecting everything. Expected: it says SHUT and
   blocks like a wall. Collect all 7 and it opens.

## The one idea

Decide what your world looks like as data before you ask for any code. A tile map is a
seating chart: the chart is not the room, but everyone can read it, and moving a name on
the chart is far easier than moving furniture. When the AI works from your chart, you
can change the game without it, and you can check its code against something you
understand.

## Viewer challenge and next episode

Challenge: make the game tell you when the map is broken. First prompt:

> Add a validateMap() function that runs before the game starts and shows a clear
> message on the canvas if MAP has rows of different lengths, no player start, more
> than one player start, no exit, or no lanterns. Do not change MAP's format.

Next episode: the maze gets guards that patrol, spot you, chase you and give up, and
the AI's first attempt will walk straight through the walls you just built.

## Description, chapters, tags

- **Description:** Build a top-down maze game in one HTML file where the whole level is
  a grid of numbers you control. You give an AI assistant your data format, build the
  game in small steps, and catch the classic bug where the player sinks into walls
  because the code checks one corner instead of four.
- **Chapters:**
  - 0:00 The finished maze
  - 0:30 A level as a grid of numbers
  - 1:45 Drawing the map from your data
  - 3:45 A player that moves smoothly
  - 6:00 The wall bug and the four-corner fix
  - 8:30 Lanterns, the exit, restart
  - 10:30 Darkness and the test hook
  - 11:45 Editing and breaking the map
  - 13:00 The one idea and your challenge
- **Tags:** game development, javascript game, tile map, html canvas, coding with AI,
  collision detection, beginner coding, maze game

## Verification status

- **Run here:** `node --test tests/maze.test.js` from `example/`, in headless Chromium
  through Playwright: 8 tests, 8 passed. They cover: the page loads with no console
  errors and the map is 20 by 15 with one start, one exit and 7 lanterns; holding each
  direction stops within one pixel of the wall; about 3 minutes of scripted moves
  (10,000+ steps) with an independent four-corner check never overlaps a wall; diagonal
  push slides; the exit blocks until all lanterns are collected; a scripted player
  using only direction inputs collects all 7 lanterns and wins (25.2 game seconds) and
  `MAP` is unchanged afterwards; R restarts; a real key press moves the player; and
  the same wall check does catch `catch-one-corner.html` (first overlap after 163
  steps). Staged file measured by script: holding Right from the start ends at
  x = 359.7 (reference: 337.0), holding Down ends at y = 237.8, Left and Up stop
  correctly. "Test it on camera" steps 1 to 4 and 7 match those scripted runs. Steps 5
  and 6 were run by loading the file with that one edit: 8 lanterns and the player
  reaching x = 737 with 3 collected; with no start tile the player sits at (0, 0) and
  does not move, with no error; with a row one number short the player walks to
  x = 776. Screenshots were taken from these runs.
- **Not run:** nobody played it by hand with a keyboard; all movement was scripted
  inputs plus one real key-press check, so how it feels is yours to judge. Only
  headless Chromium was used; confirm it opens by double-click in the browser you film
  in. The prompts were not sent to any AI assistant.
- **Depends on the AI's answer:** everything in segments 2 to 6. In particular whether
  the collision bug appears by itself (then use it) or not (then use the staged file),
  the colours and look, and the names of functions. The numbers in "Test it on camera"
  are for the reference file; with your own build, check the behaviour, not the exact
  pixel values.
