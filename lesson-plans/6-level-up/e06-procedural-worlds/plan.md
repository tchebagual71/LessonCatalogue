# S6E06: Worlds from a seed

## At a glance

- **Promise:** You can generate game maps from a seed, so one short word always rebuilds
  the same world, and you can prove every map is playable before a player sees it.
- **You build:** A dungeon generator in one HTML file: rooms and corridors on a grid, a
  seed box, and a flood-fill check that every room and the exit can be reached.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** A browser and a text editor. S3E04 (a maze from a grid of numbers)
  helps, because the map is the same kind of grid.
- **Working titles:**
  - One word builds a whole dungeon (and always the same one)
  - Procedural dungeons from a seed, with proof they are playable
  - Why your "random" map is different every time, and how to fix it
- **Thumbnail idea:** Two identical dungeon maps side by side with the same seed word
  above each, and a third, different map with a different word. Words: "SAME SEED, SAME
  WORLD".

## Why this is worth an episode

Procedural generation is how a small team gets endless levels, and the idea underneath
it, randomness you can replay, is useful far outside games: reproducible tests,
shareable puzzles, bug reports that say "seed 4127" and nothing more. The second skill
is checking generated content with code. A generator that is right 95 times in 100
ships broken levels, and you only find them by testing many seeds, not by looking at
one.

## New to you?

**Procedural generation** means the level is made by code following rules, with random
choices, instead of drawn by hand. Same rules, different random choices, different
level.

**Random numbers in a computer are not random.** A random number generator is a small
piece of arithmetic that takes a number, scrambles it, and returns a result that looks
unpredictable. Then it scrambles again for the next one. The number it starts from is
the **seed**. Start from the same seed and you get exactly the same sequence, every
time, on every computer. That is a feature: the whole dungeon is decided by the seed,
so the seed *is* the dungeon. Share the word, share the world.

**`Math.random` cannot be seeded.** JavaScript's built-in random function picks its own
starting point and gives you no way to set it. So for anything you want to replay, you
write your own generator. It is about eight lines. The one in the example is a
well-known public-domain one called mulberry32: add a constant, multiply and shift the
bits a few times, divide to get a number from 0 up to (not including) 1. You do not
need to follow the bit operations; you need to know that it keeps one number of state
and that the same start gives the same sequence. The viewer should not invent their own
arithmetic here: home-made scramblers often produce visible patterns.

**Turning a word into a seed.** The generator wants a number, people like words. A
**hash** function turns any text into a number, the same number for the same text. The
example uses FNV-1a: start from a constant, and for each character, mix it in and
multiply. `hashSeed("lantern")` is 2825673007, always.

**The rule that makes it work:** every random choice in the generator must come from
the seeded generator, in the same order every time. One stray `Math.random()` anywhere
in the generation code, one random choice that depends on the clock or on how fast the
player clicked, and the same seed stops giving the same map. The order matters too: if
you later add a new random choice in the middle, every seed's map changes from that
point on (fine while building, something to know once people have saved seeds).

**Two classic ways to build a dungeon:**

- **Rooms and corridors** (this episode's method). Fill the grid with wall. Try random
  rectangles; keep each one that does not touch an earlier one. Then dig corridors
  between room centres. Looks built: halls and chambers.
- **Cellular-automata caves** (mention only). Fill the grid randomly, about 45% wall.
  Then repeat four or five times: each tile becomes wall if most of its eight
  neighbours are wall, otherwise floor. The noise smooths into natural-looking caves.
  It needs the connectivity check even more, because it regularly leaves sealed
  pockets; the usual fix is to keep the biggest connected region and fill in the rest.

**Flood fill** is how you ask "what can the player reach?" Start at one floor tile.
Mark it. Look at its four neighbours; every floor tile not yet marked gets marked and
added to a to-do list. Repeat until the list is empty. Everything marked is reachable,
everything else is not. If you also store "steps from the start" as you go (each new
tile is its neighbour's count plus one), you get the walking distance to every tile for
free. This is called breadth-first search; the paint bucket in a drawing program is the
same algorithm. The example uses the distances twice: to put the exit in the room
farthest from the start, and to colour the map.

**Why maps come out broken.** The natural-sounding rule "connect each room to its
nearest room" is wrong. Two rooms that are each other's nearest neighbour connect to
each other and to nothing else. You get islands. The fix used here: keep a "joined"
group that starts with one room, and repeatedly connect the nearest not-yet-joined room
to a room that is already in the group. The group can only grow, so nothing is left
out. (You have just built what textbooks call a minimum spanning tree, by Prim's
method. You do not need the name on camera.)

**Try off camera first:** open `example/dungeon.html`, type a few seeds, tick "Show
distance from start". Then open `example/catch_islands.html` and click Generate
several times on one seed.

## Before you film

- A browser and an editor. No installs. Open `example/dungeon.html` by double-clicking
  it; it works from the file system.
- To run the automated check you need Node.js (from the official Node.js site) and
  Playwright (`npm install playwright`, then `npx playwright install chromium`). From
  `example/`: `node tests/dungeon.test.js`. It prints 14 `ok` lines. You can film the
  episode without this; the console one-liners in "Test it on camera" do the same
  checks by hand.
- Have the browser's developer console ready (F12, Console tab) and zoomed so text is
  readable on video.
- Window layout: browser at about 1280 wide so the map and the status line under it are
  both visible; `example/screenshot.png` shows the target.
- Seed box reset to `lantern`. Distance box unticked.
- Tabs ready: `dungeon.html`, `catch_islands.html`, the editor at `generate`.

## Cold open (first 30 seconds)

The page with seed `lantern` showing. Type `river`, Enter: a new dungeon. Type
`lantern` again: the first dungeon is back, tile for tile. Tick "Show distance from
start": the map shades from the start to the exit. Say: "That word is the whole level.
I can send it to you in a text message and you get this exact dungeon. And this line
under the map says the code has walked every room and checked that you can reach the
exit. Both of those are easy to get wrong, and today's AI-written first draft got both
wrong."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | Finished page, several seeds | Level made by rules plus random choices. Same seed, same map; new seed, new map. Status line is a check, not decoration | Type `lantern`, `river`, `42`, `lantern`. Click New seed twice |
| 2 | 1:45-3:45 | Console, then `hashSeed` and `makeRng` in the editor | Computer randomness is arithmetic from a starting number. Built-in random has no seed setting, so we carry our own. A word becomes a number by hashing | In the console run the two `makeRng(1)` lines from test step 3. Prompt P1 |
| 3 | 3:45-6:00 | First generated page from the AI, or `catch_islands.html` | Rooms: random rectangles, skip overlaps. Corridors: L-shapes between centres. It looks right on the first seed | Open the AI's file (or the staged one, say so). Seed `42`: looks fine |
| 4 | 6:00-8:00 | Same page, clicking Generate on one seed | Catch 1: same seed, different map. Something is not using the seed. Find it by searching the file | Seed `lantern`, click Generate four times. Search the file for `Math.random`. Run the trap from test step 6 |
| 5 | 8:00-10:30 | Flood fill code; red rooms on the staged page | Catch 2: islands. Flood fill: spread from the start, count what you reach. Red tiles are floor nobody can walk to. One seed looked fine; a thousand seeds tell the truth | Prompt P2. Run the 1000-seed one-liner on the staged page (test step 7) |
| 6 | 10:30-12:15 | `generate` in `dungeon.html`, the "joined" loop | Why nearest-neighbour makes islands. Fix: grow one joined group. Exit goes in the farthest room, using the distances we already have | Prompt P3. Run the one-liner again on `dungeon.html`: 0 |
| 7 | 12:15-13:15 | Distance view; brief mention of caves | Same check works for any generator. Caves by cellular automata need it more. The one idea. Challenge and next episode | Tick the distance box, try two seeds, close |

## Prompts

**P1: the generator and the seed**

> Make one self-contained HTML file, `dungeon.html`, with inline CSS and JavaScript, no
> libraries, no network. It generates a dungeon on a 64 by 40 tile grid and draws it on
> a canvas, 14 pixels per tile, dark theme.
>
> Controls: a text box for the seed (default `lantern`), a Generate button (Enter in
> the box does the same), and a New seed button that puts a new seed in the box and
> generates.
>
> The seed is text. Hash it to a 32-bit number with FNV-1a, and use the mulberry32
> generator for all randomness. `Math.random` must not appear anywhere in the file. The
> same seed must always produce exactly the same map. New seed may use the clock to
> pick the seed, but nothing inside the generator may.
>
> Method: start with all walls. Pick how many rooms to aim for (6 to 11). Try up to 80
> random rectangles, 5-11 wide and 4-8 tall, at least one tile from the edge; keep one
> only if it does not touch a room already placed. Connect rooms with L-shaped
> corridors between room centres. Put the start `S` in the first room and an exit `E`
> in another room.
>
> Structure: a pure function `generate(seedText)` that returns
> `{seed, w, h, tiles, rooms, start, exit}` and touches nothing on the page, a function
> `mapToText(map)` that returns the map as lines of `#`, `.`, `S`, `E`, and separate
> drawing code. Expose them as `window.Dungeon` so I can call them from the console.

A good answer has `generate` separate from drawing, takes every random number from one
seeded function, and exposes `window.Dungeon`. Whatever generator and hash the AI
picks, two things must be true: `Dungeon.mapToText(Dungeon.generate("a"))` run twice
gives identical text, and searching the file for `Math.random` finds nothing. The
prompt deliberately does not say *how* to choose which rooms to connect: that is where
the second catch comes from. If the AI's maps look different from the reference, that
is expected; any different order of random choices gives different maps for the same
seed.

**P2: the check**

> Add a connectivity check to `dungeon.html`. Write `floodFill(tiles, from)` using
> breadth-first search over floor tiles, four directions, returning an array with the
> number of steps from `from` to every tile and -1 for tiles never reached. Write
> `check(map)` that returns `{ok, rooms, unreachableRooms, exitReachable, floor,
> reached, farthest, exitSteps, dist}`, where `ok` is true only if every room centre,
> the exit, and every floor tile is reachable from the start. Show a status line under
> the canvas: green with the room count and the steps to the exit when ok; red and
> starting with "BROKEN MAP" when not. Draw unreachable floor tiles in red. Add a
> checkbox "Show distance from start" that colours floor tiles by distance. Add `check`
> and `floodFill` to `window.Dungeon`. Do not change `generate` yet.

A good answer does not "fix" the generator in this step. You want the check first, so
you can see the problem and then see it go away. If the AI changed `generate` anyway,
keep its check and go on; the test in step 7 tells you whether the generator is right.
A flood fill that uses recursion can crash on big open maps; a queue (as asked) cannot.

**P3: fix the generator using the check**

> `check` reports broken maps: on many seeds some rooms are cut off. [paste the result
> of the 1000-seed loop] The corridors connect each room to its nearest room, which
> makes separate groups. Change the corridor step: keep a list of joined rooms that
> starts with room 0; repeatedly find the pair (unjoined room, joined room) with the
> smallest distance between centres, dig that corridor, and move the room to the joined
> list, until none are left. Then use `floodFill` from the start to put the exit in the
> room whose centre is the most steps away. Keep every random choice on the seeded
> generator.

A good answer changes only the corridor and exit steps. After it, the 1000-seed loop
must return 0. If your AI's first draft from P1 already connected rooms in a chain
(each room to the previous one), it has no islands; say so, and use
`catch_islands.html` to show the failure, because the nearest-neighbour version is the
one people reach for when they want better-looking corridors.

## Reference solution

Files in `example/`:

- `dungeon.html`: the finished generator, check and page. 248 lines.
- `catch_islands.html`: STAGED. The same page with two bugs put back in: corridors go
  to the nearest neighbour, and the corridor bend is chosen with `Math.random`.
- `tests/dungeon.test.js`: browser test of both files.
- `screenshot.png`: seed `lantern` with the distance view on.
  `catch_screenshot.png`: a broken map on the staged page.

Run it: open `dungeon.html` in a browser. Tests: `node tests/dungeon.test.js` from
`example/`.

The seeded generator:

```js
function hashSeed(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}
function makeRng(seedNumber) {
  let a = seedNumber >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

Point at: `a` is the only memory the generator has. `makeRng` returns a function, so
`rng()` is used exactly where `Math.random()` would be. `>>> 0` keeps numbers as
unsigned 32-bit; `Math.imul` is 32-bit multiplication. Treat the rest as a recipe.

The corridor step:

```js
  const joined = [0];
  const waiting = rooms.map((_, i) => i).slice(1);
  while (waiting.length) {
    let best = null;
    for (const a of waiting) for (const b of joined) {
      const d = Math.abs(rooms[a].cx - rooms[b].cx) + Math.abs(rooms[a].cy - rooms[b].cy);
      if (!best || d < best.d) best = { a, b, d };
    }
    carveCorridor(tiles, rooms[best.a], rooms[best.b], rng() < 0.5);
    joined.push(best.a);
    waiting.splice(waiting.indexOf(best.a), 1);
  }
```

Point at: `for (const b of joined)`. The other end of every corridor is a room that is
already connected to room 0. That one word is the difference from the broken version,
which loops over all rooms. `rng() < 0.5` picks which way the L bends.

The flood fill:

```js
function floodFill(tiles, from) {
  const dist = new Int32Array(W * H).fill(-1);
  const queue = [from.y * W + from.x];
  dist[queue[0]] = 0;
  for (let head = 0; head < queue.length; head++) {
    const at = queue[head], x = at % W, y = (at - x) / W;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const next = ny * W + nx;
      if (tiles[next] !== FLOOR || dist[next] !== -1) continue;
      dist[next] = dist[at] + 1;
      queue.push(next);
    }
  }
  return dist;
}
```

Point at: the queue is the to-do list; `head` walks along it while new tiles are added
at the end. `dist[next] !== -1` means "already visited", which is what stops it going
round in circles. Tiles are stored in one long array; `y * W + x` is the position of
tile (x, y).

`newSeed()` uses `Date.now()` to pick a seed. That is allowed and worth one sentence:
choosing a seed can be as random as you like, because the seed is then shown in the
box. What must never be random is anything after the seed.

## The catch

Two real mistakes, both common on this exact task. Film both; they are caught by
different checks.

**Catch 1: "seeded" code that still calls `Math.random`.** The AI writes a seeded
generator, uses it for the rooms, and then in one helper (shuffling, picking a corridor
bend, choosing a door) writes `Math.random()` out of habit. It also happens later, when
you ask for a new feature and the new code does not know about your generator.

- *How it looks:* nothing looks wrong. Maps are generated, seeds change the map.
- *How to notice:* generate the same seed twice and compare. On screen: click Generate
  again without touching the seed; if anything moves, it is broken. In the console:
  `Dungeon.mapToText(Dungeon.generate("lantern")) === Dungeon.mapToText(Dungeon.generate("lantern"))`
  must be `true`. Then find it: search the file for `Math.random`. To be certain, set a
  trap in the console, `Math.random = () => { throw new Error("stray Math.random"); }`,
  and click Generate: a correct generator does not notice, a broken one throws an error
  that names the line.
- *Fix:* replace the call with the seeded `rng()`. Pass `rng` into any helper that
  needs randomness.

**Catch 2: maps you cannot finish.** Rooms connected to their nearest neighbour form
separate groups, and the exit lands in a group the player cannot reach.

- *How it looks:* on some seeds, fine. On others, two or three clusters of rooms with
  no corridor between them. Easy to miss if you try three seeds and all three happen to
  be whole; on the staged page seeds `42` and `harbour` are.
- *How to notice:* the flood fill. The status line turns red and says BROKEN MAP, and
  unreachable floor is drawn red. Then stop looking at single maps and count:
  `let bad = 0; for (let i = 0; i < 1000; i++) if (!Dungeon.check(Dungeon.generate("seed-" + i)).ok) bad++; bad`
- *Fix:* grow one joined group (P3). An alternative you can mention: generate, check,
  and if the check fails, generate again from seed + "-retry1". That works for any
  generator, including caves, and is still deterministic because the retry seed is
  derived from the original one.

**If it does not happen on the day:** open `example/catch_islands.html` and say it is
staged: "this is the reference with the two most common mistakes put back in". It has
bug A (nearest neighbour) and bug B (`Math.random` for the corridor bend), marked in
comments. What you will see, as run while writing this plan:

- Seed `lantern`, Generate clicked repeatedly: corridors change between clicks. The
  console comparison above returns `false`.
- Seed `lantern`: `BROKEN MAP. 5 of 8 rooms cut off, exit unreachable.` Seed `river`:
  `4 of 10 rooms cut off.` Seeds `42` and `harbour`: reported as fine. (Because of bug
  B the counts can differ on some clicks; that is the other bug showing.)
- The 1000-seed loop returned 919 each time it was run here: roughly nine maps in ten
  are broken. (Bug B moves corridor bends, which could in principle change the count
  by joining two groups by accident; treat 919 as approximate.)
- With the trap set, clicking Generate leaves the old map on screen and the console
  shows `Error: stray Math.random`.

## Test it on camera

All on `dungeon.html` unless stated. Results are from the reference solution.

1. Open the page. Expected: a map, and the green line `Seed "lantern": 8 rooms, all
   reachable. Exit is 91 steps from the start.`
2. Type `river`, press Enter: a different map, `10 rooms`, `110 steps`. Type `lantern`
   again: the first map returns exactly. Seed `42`: `7 rooms`, `82 steps`.
3. Console: `r = Dungeon.makeRng(1); [r(), r(), r()]` and run it twice. Expected both
   times: numbers starting `0.6271`, `0.0027`, `0.5274`. `Dungeon.hashSeed("lantern")`
   gives `2825673007`.
4. Console:
   `Dungeon.mapToText(Dungeon.generate("lantern")) === Dungeon.mapToText(Dungeon.generate("lantern"))`
   Expected: `true`. Run `console.log(Dungeon.mapToText(Dungeon.generate("lantern")))`
   to show the map as text.
5. Reload the page, type `lantern`. Expected: the same map as step 1 (compare with
   `screenshot.png`).
6. Chosen to break it. Console: `Math.random = () => { throw new Error("stray Math.random"); }`
   then generate seed `42`. Expected: works as before, `7 rooms ... 82 steps`, no error.
   Reload the page afterwards to restore `Math.random`.
7. Chosen to break it. Console:
   `let bad = 0; for (let i = 0; i < 1000; i++) if (!Dungeon.check(Dungeon.generate("seed-" + i)).ok) bad++; bad`
   Expected: `0`. Same line on `catch_islands.html`: 919.
8. Click New seed. Expected: a number appears in the seed box with a new map. Copy the
   number, generate `lantern`, paste the number back: the same new map returns.
9. Tick "Show distance from start". Expected: tiles shade from blue at `S` to brown at
   the far end; `E` sits in the darkest room; the map itself does not change.
10. Optional: `node tests/dungeon.test.js`. Expected: 14 lines starting `ok`, then
    `14 checks passed`.

## The one idea

A seed is like a recipe card: follow the same card with the same steps and you get the
same cake, so you only need to hand someone the card. That only holds if every step is
on the card; one "add something, whatever" and no two cakes match. And since a
generator makes more levels than you will ever look at, let code walk each one for you:
if a flood from the start does not reach the exit, the player will not either.

## Viewer challenge and next episode

Build the other method. First prompt:

> Add a second generator to `dungeon.html`, chosen by a dropdown: caves by cellular
> automata. Fill the grid with about 45% wall using the same seeded generator, keep the
> border solid, then run 5 smoothing passes where a tile becomes wall if 5 or more of
> its 8 neighbours are wall. Use the existing `floodFill` to find the largest connected
> area of floor, fill every other floor tile back in, and place the start and the exit
> inside it with the exit as far from the start as possible. `check` must pass on 1000
> seeds, and `Math.random` must not appear in the file.

Next episode: the checks here ran on the map. Next, a robot plays the whole game in a
real browser and tells you what broke.

## Description, chapters, tags

- **Description:** Build a dungeon generator in a single HTML file where one seed word
  always produces the same map. You see how seeded random numbers work and why the
  browser's built-in random function cannot do it, then use a flood fill to prove every
  room and the exit are reachable, and catch the two mistakes an AI-written generator
  usually has.
- **Chapters:**
  - `0:00 One word, one dungeon`
  - `0:30 Same seed, same map`
  - `1:45 Random numbers you can replay`
  - `3:45 Rooms and corridors`
  - `6:00 Catch 1: same seed, different map`
  - `8:00 Catch 2: islands, and the flood fill`
  - `10:30 Fixing the corridors`
  - `12:15 The one idea and your challenge`
- **Tags:** procedural generation, dungeon generator, seeded random, JavaScript canvas,
  flood fill, game development, roguelike map, coding with AI

## Verification status

- **Run here:** `node tests/dungeon.test.js` in Chromium through Playwright: 14 checks
  passed. On `dungeon.html`: loads and draws with no console errors; same seed typed
  twice through the page gives the identical map and a different seed differs; Enter
  generates; same seed after a full reload is identical; 200 seeds generated twice each
  with 0 mismatches; 200 seeds give 200 distinct maps; `generate` makes 0 calls to
  `Math.random` and the text does not appear in the file; 1000 seeds all pass `check`
  (6 to 11 rooms per map, exit never on the start tile); New seed shows a seed that
  rebuilds its map; the distance view does not change the map. On
  `catch_islands.html`: `check` reports broken maps (919 of 1000 seeds, exit sealed off in
  565 of them), the same seed generated twice differs (191 of 200 seeds in the last
  run), and the page shows BROKEN MAP. Every console line in "Test it on camera" steps
  3, 4, 6 and 7 was run in the same browser with the results quoted; the status lines
  quoted for seeds `lantern`, `river`, `42` and `harbour` were read from the page.
- **Not run:** Other browsers (Firefox, Safari). The code uses only long-standing
  canvas and typed-array features, but open the page once in the browser you film in.
  Steps 5, 8 and 9 were covered by the automated test rather than done by hand in a
  visible window; the colours described in step 9 are from `screenshot.png`. The
  viewer-challenge cave generator was not built. The install commands for Node.js and
  Playwright were not run here (both were already present).
- **Depends on the AI's answer:** everything from P1: page look, the exact maps (a
  different order of random choices gives different maps for the same seed, so the
  numbers in "Test it on camera" apply to the reference file only), and whether the
  first draft has either bug. What must hold for any answer: same seed twice is
  identical, no `Math.random` in the file, and the 1000-seed loop returns 0.
