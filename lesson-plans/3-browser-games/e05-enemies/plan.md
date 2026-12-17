# S3E05: Enemies that think (a little)

## At a glance

- **Promise:** you can describe how a game character behaves as a short list of states
  and the events that switch between them, get an AI to build exactly that, and make
  the character find its way round walls instead of through them.
- **You build:** Lantern Maze from S3E04 with three guards that patrol a route, chase
  you when they see you down a corridor, give up after 2.5 seconds, and walk home.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** a web browser, a text editor, and the finished file from S3E04
  (or `example/index.html` from that episode's folder).
- **Working titles:**
  - Game AI is three words and four arrows
  - Enemies that patrol, chase and give up (built with AI)
  - Why your AI-made enemy walks through walls, and how to fix it
- **Thumbnail idea:** a red guard square with a "!" over it, half inside a wall, and the
  blue player hiding round the corner. Words: "IT WALKS THROUGH WALLS".

## Why this is worth an episode

The skill is writing down behaviour as states and transitions before asking for code.
"Make the enemy smart" gets you a pile of if-statements nobody can check; "patrol,
chase, return, and here is exactly what switches between them" gets you something you
can test one arrow at a time. The second half teaches breadth-first search, the
simplest correct way to find a path on a grid, which shows up far outside games:
route planners, flood fill in paint programs, "how many clicks from this page to that
one".

## New to you?

- **State machine.** A character is always in exactly one state, and each state has one
  job. Here: `patrol` (walk the route), `chase` (go to the player), `return` (walk back
  to the route). A transition is a rule that moves it from one state to another. Draw
  it as boxes and arrows; this game has three boxes and four arrows:

  | From | To | When |
  |---|---|---|
  | patrol | chase | it sees the player |
  | chase | return | it has not seen the player for 2.5 seconds |
  | return | chase | it sees the player again |
  | return | patrol | it is back on a tile of its route |

  The test of a good table: for every state, can you say what happens for every event?
  The row people forget is "sees the player while returning".
- **Line of sight.** How the guard "sees". The simple version used here: the guard and
  the player are in the same row or the same column of tiles, at most 6 tiles apart,
  with no wall tile between them. It cannot see diagonally or round corners.
- **Why chasing is harder than it sounds.** "Move towards the player" is two lines of
  code: take the direction from guard to player and step along it. That direction is a
  straight line and knows nothing about walls. The guard either crosses walls, or, if
  you add wall collision, pushes against one for ever. To get round a wall it needs a
  path, and a path comes from the map.
- **Breadth-first search (BFS).** Imagine pouring water onto the player's tile. After
  one moment the water has reached the tiles next to it; write 1 on those. A moment
  later it reaches their neighbours; write 2. Keep going until every floor tile has a
  number. Water does not go through walls, so the numbers go round them. Each number is
  the count of steps from that tile to the player by the shortest route. A guard
  standing on a tile numbered 9 looks at its four neighbours, steps onto the one
  numbered 8, then 7, and so on down to 0. It never needs the whole route in its head,
  only "which neighbour has the smaller number".
- **The queue.** How the code does the "water". It keeps a list of tiles waiting to
  spread. It always takes the oldest tile from the front, numbers that tile's
  un-numbered neighbours one higher, and adds them to the back. Oldest first is what
  makes the numbers come out as shortest distances. That is the whole algorithm.
- **Tile-to-tile movement.** A guard always walks from the middle of one tile to the
  middle of a neighbouring tile and only chooses a new direction when it arrives. Since
  it only ever picks floor tiles, it cannot end up in a wall. The player still moves
  freely in pixels, as in S3E04.
- **Test hook.** As in S3E04, the file puts `window.__game` on the page (state,
  `step(dt)`, `reset()`, and now `distanceMap` and `canSee`). It is there for testing,
  not for the game. Off camera, open the console and type `__game.state.enemies[0]` to
  see a guard's state, position and target tile.
- **Try off camera:** open `example/index.html`, press B, and walk around. The green
  numbers are the BFS result from your tile. Watch them rebuild as you move, and watch
  a chasing guard step down the numbers.

## Before you film

- Editor left, browser right, font at least 18 pt. Close other tabs.
- Copy the finished `index.html` from S3E04 into a new folder. That is the starting
  point on camera. Nothing to install.
- Open `example/index.html` (double-click) to check the finished version runs.
- Have `example/catch-straight-line-chase.html` open in another tab for the catch, and
  know where the line `const CHASE_STOPS_AT_WALLS = false;` is in that file.
- Prepare the state table from "New to you?" as a slide or on paper; you show it before
  any prompt.
- Practise the hiding route in "Test it on camera" step 3 two or three times. It needs
  a little timing.
- Optional, for you only: robot tests need Node and the Playwright package with its
  Chromium browser. From `example/`: `node --test tests/enemies.test.js`.

## Cold open (first 30 seconds)

The finished game. A pair of yellow eyes moves along a dark corridor. The player steps
into the corridor, the guard turns red with a "!" above it and comes after you. You run
round a corner; it follows round the corner. You get away, a "?" appears, and it walks
back to its route. Point: "This guard knows three things: patrol, chase, go home.
Today we write that down first, then get an AI to build it, and then fix the moment it
walks straight through a wall."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | Last episode's game, then its `MAP` | Where we left off; the map is data, guards will be data too: a route is a list of tiles | Show the S3E04 file running, scroll to `MAP` |
| 2 | 1:30-3:15 | The state table (slide or paper), then the chat | Three states, four arrows; one job per state; write it before asking for code; ask the AI to find holes, not to code | Show the table. Send P1 and read out one gap it finds |
| 3 | 3:15-5:15 | Chat, then guards walking their routes | Routes in your format, `[col, row]`; walk middle of tile to middle of tile; test one state before adding the next | Send P2, reload, watch all three guards for one full lap |
| 4 | 5:15-7:00 | Chat, then a guard turning red and chasing | Sight is same row or column, no wall between; the table goes into the prompt word for word; "!" and "?" show the state on screen | Send P3, reload, step into a corridor a guard is in |
| 5 | 7:00-9:00 | A guard crossing a wall; then the same guard pressing against one | Straight-line chase ignores the map; adding collision is not a fix; read the chase code: is `MAP` mentioned in it at all? | Step 3 of "Test it on camera". If the chase is already correct, use the staged file and say so. Then flip the constant and repeat |
| 6 | 9:00-12:00 | Chat, then the maze covered in green numbers | BFS as water spreading; numbers go round walls; the guard steps to the smaller number; the queue, oldest first | Send P4, reload, press B. Walk and let the numbers change. Point at a guard's tile and count down to you |
| 7 | 12:00-13:30 | The corner chase and the escape, in the fixed game | Every arrow of the table tested on screen; you are faster than a guard, so getting away is possible | Send P5 if "caught" is not in yet. Steps 3 to 6 of "Test it on camera" |
| 8 | 13:30-14:30 | The finished game with numbers on | The one idea; the challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> I have a tile maze game (file below) and I want to add guards. Before any code, check
> my design. A guard is always in one of three states. patrol: walk between the tiles
> of its route, in order, for ever. chase: go to the player. return: walk back to its
> route. Transitions: patrol to chase when it sees the player; chase to return when it
> has not seen the player for 2.5 seconds; return to chase when it sees the player
> again; return to patrol when it is standing on a tile of its route. "Sees" means same
> row or same column of tiles, at most 6 tiles apart, no wall tile between.
>
> Do not write code yet. Tell me: is there any state where something can happen that my
> rules do not cover? Is anything ambiguous? Ask me what you need to know.
>
> (paste the S3E04 file)

A good answer restates the machine and raises real questions, for example: what happens
when a guard touches the player; how fast each state moves; whether a chasing guard
knows where you are while it cannot see you; what a guard does if the player is on a
tile it cannot reach. Answer them out loud (answers used by the reference: touching
means caught, press R; speeds 70, 135 and 90 pixels per second against the player's
170; a chasing guard keeps heading for where you really are until the 2.5 seconds run
out, as if it can hear you). If it writes code anyway, ignore the code and use the
questions.

**P2**

> Step 1: patrol only. Guards are data, like the map: an array called ENEMIES where each
> guard has a route, a list of [col, row] tiles, for example
> { route: [[5, 7], [14, 7]] }. A guard starts on its first route tile, walks to each
> route tile in order and then back to the first, at 70 pixels per second. It moves
> from the middle of a tile to the middle of a neighbouring tile and only picks a new
> direction when it reaches the middle. It must never be on a wall tile. Draw each
> guard as a 26 pixel square. No sight, no chasing yet. Use these routes:
> [[5, 7], [14, 7]], then [[18, 1], [18, 5], [14, 5]], then [[7, 9], [11, 9], [11, 13]].
> Give me the whole file.

A good answer: `ENEMIES` in your format; each guard with a position, a state field
already set to `'patrol'`, and a target tile; guards that stay centred in corridors. If
a guard cuts a corner diagonally through a wall, the answer is moving straight between
route tiles: say "route tiles are not always next to each other; walk tile by tile
along the corridors". The reference handles this with the BFS from P4, so if the AI
struggles here, do P4 first and come back.

**P3**

> Step 2: sight and the three states, exactly as in my table: (paste the four
> transitions from P1). Add a function canSee(enemy). Put every state change in one
> function so I can read all the transitions in one place. Chase speed 135, return
> speed 90. Show the state on screen: a chasing guard is red with a "!" above it, a
> returning guard has a "?" above it. If a guard touches the player the game stops and
> shows "Caught", and R restarts. Give me the whole file.

A good answer: one function with the four transitions and nothing else in it; a timer
that resets whenever the guard sees you. This prompt deliberately says "go to the
player" and nothing about how. Many answers will chase in a straight line. That is the
catch; test for it in segment 5 before reading the code.

**P4**

> The chasing guard ignores the map: it heads straight for the player and goes through
> walls (or, with collision, pushes against a wall). Chasing must use the tile map.
> Write a breadth-first search: distanceMap(targetCol, targetRow) returns a grid the
> same shape as MAP where each walkable tile holds the number of steps to the target
> and walls hold -1. Then nextStep(col, row, dist) returns the neighbouring tile whose
> number is one smaller. A chasing guard, each time it reaches the middle of a tile,
> takes the next step towards the player's tile. Use the same two functions for
> returning to the route and for patrolling between route tiles. Add a B key that draws
> the numbers from the player's tile on every floor tile. Explain the search to me in
> plain words, as if I had never heard of it. Give me the whole file.

A good answer: a queue that starts with the target tile at 0; a loop that takes from
the front, looks at four neighbours, numbers the un-numbered walkable ones one higher
and adds them to the back; guards that move only between neighbouring tiles in every
state. Any correct shortest-path method is fine (it may search from the guard instead
of from the player, or name a different algorithm); what must be true is that a guard
is never on a wall tile and does reach you round a corner. If you got no number
overlay, ask for it again by itself: it is the picture that explains the episode.

**P5**

> Last step, for testing: put the state object (including the enemies array), step(dt),
> reset(), distanceMap and canSee on window.__game, with a flag auto that I can set to
> false so a test or the console can step the game by hand. Change nothing else.

A good answer adds a few lines at the bottom of the file and touches nothing else.

## Reference solution

Files in `example/`:

- `index.html`: the finished game. It is the S3E04 file with sections added: enemy
  data and constants at the top, section 4 "ENEMIES", a few lines in `step`, `draw`
  and the key handler. Open it in a browser.
- `catch-straight-line-chase.html`: the staged bug. One constant in it,
  `CHASE_STOPS_AT_WALLS`, switches between "walks through walls" (false) and "pushes
  against walls" (true).
- `screenshot.png`: a chase in progress. `paths-screenshot.png`: the same moment with
  the B numbers on. `catch-screenshot.png`: the staged guard inside a wall.
- `tests/enemies.test.js`: robot tests. From `example/`:
  `node --test tests/enemies.test.js`

The search:

```js
function distanceMap(targetCol, targetRow) {
  const dist = MAP.map(row => row.map(() => -1));
  if (!canWalk(targetCol, targetRow)) return dist;
  dist[targetRow][targetCol] = 0;
  const queue = [[targetCol, targetRow]];      // tiles waiting to spread further
  while (queue.length > 0) {
    const [col, row] = queue.shift();          // take the OLDEST tile in the queue
    for (const [dc, dr] of NEIGHBOURS) {
      const nc = col + dc, nr = row + dr;
      if (canWalk(nc, nr) && dist[nr][nc] === -1) {     // walkable and not numbered yet
        dist[nr][nc] = dist[row][col] + 1;
        queue.push([nc, nr]);
      }
    }
  }
  return dist;
}
```

- Line 1 makes a grid of -1, meaning "not reached". Walls stay -1 for ever.
- The target gets 0 and goes in the queue.
- `queue.shift()` takes from the front, `queue.push` adds to the back. That order is
  the "water": all the 1s are handled before any 2.
- `dist[nr][nc] === -1` stops a tile being numbered twice, which also stops the loop
  running for ever.

The state machine, all in one place:

```js
function updateEnemyState(enemy, dt) {
  const sees = canSee(enemy);
  if (enemy.state === 'patrol') {
    if (sees) { enemy.state = 'chase'; enemy.lostFor = 0; }
  } else if (enemy.state === 'chase') {
    if (sees) enemy.lostFor = 0;
    else enemy.lostFor += dt;
    if (enemy.lostFor >= GIVE_UP_AFTER) enemy.state = 'return';
  } else if (enemy.state === 'return') {
    if (sees) { enemy.state = 'chase'; enemy.lostFor = 0; }
    else if (atWaypoint(enemy)) enemy.state = 'patrol';
  }
}
```

Hold the table next to it: each row of the table is one line here. Then point at
`chooseNextTile` (the only difference between states is the target: the player's tile
when chasing, a route tile otherwise) and `moveEnemy` (walk to the middle of the target
tile; on arrival, ask for the next tile).

## The catch

A chase that ignores the tile map. Asked to "chase the player", an AI very often writes
the two-line version: direction from guard to player, step along it. Nothing in those
lines mentions the map, so the guard crosses walls. Point this out and the usual
"quick fix" is to give the guard the player's wall collision. Now it cannot enter
walls, and it also cannot get round them: it slides along until it is level with you
and pushes against the wall between you.

How to notice: get seen, then put a wall between you and the guard and stand still
(step 3 below). A correct guard arrives by the corridor. A broken one arrives through
the wall, or does not arrive. Then read the chase code and look for the map: if the
chase never reads `MAP` (or the level copy), it cannot know about walls.

The fix: path-finding on the grid (prompt P4), and tile-to-tile movement in every state.

If it does not happen on the day: open `example/catch-straight-line-chase.html` and say
it is staged. Do step 3 in it: the guard leaves its corridor diagonally, crosses the
wall tiles between you and catches you. Then change `CHASE_STOPS_AT_WALLS` to `true`,
save, reload and do step 3 again: the guard walks up into the dead-end pocket beside
your hiding place, pushes against the wall for 2.5 seconds, shows "?" and goes home.
You were one wall away and safe. Show `chaseInAStraightLine` in the file and note that
the unfixed half never mentions the map.

## Test it on camera

Done against `example/index.html` unless stated. Guard 1 is the one that patrols the
long middle corridor (row 7, between column 5 and column 14).

1. Stay on the start tile and watch for a full lap. Expected: three pairs of eyes move
   along corridors, turning only at tile centres, never entering a wall, no "!" or "?".
   Nothing can see the start tile.
2. Press B. Expected: a green number on every floor tile, 0 hidden under you, rising
   by one per tile along corridors; no numbers on walls or on the exit. Walk a few
   tiles: the numbers rebuild from your new tile.
3. The corner chase. Go right along the top corridor to its end, down 2,
   left 2, down 2. You are now in a corner pocket (tile column 6, row 5); the long
   corridor is two rows below you behind a wall. Wait until guard 1's eyes are 3 or 4
   tiles to the right of the pocket and moving away. Step left one tile and down two
   into its corridor. Expected: it turns red with "!". Go straight back: up two, right
   one, and stand still. Expected: the guard comes along the corridor, up the side
   passage and into your pocket, never touching a wall, and "Caught" appears about 2
   seconds after you stopped. In the staged file the same moves end with the guard
   cutting through the wall in under half a second.
4. Press R. Repeat step 3 but do not stop in the pocket: carry on the way you came
   (up 2, right 2, up 2, then left along the top corridor to the start). Expected: the
   gap grows (you move at 170, it chases at 135); roughly 2.5 seconds after you left
   its corridor the "!" becomes "?" (it got as far as the side passage), it walks back
   to its corridor, the "?" disappears and it patrols again.
5. Sight through a wall, the input chosen to break it. From the start: down 4, right 2,
   down 2. You are in the short corridor at the left end of row 7, with one wall tile
   between you and guard 1's corridor. Wait there while guard 1 comes to its left end.
   Expected: no "!". It is two tiles away and cannot see you. (Do not walk on to the
   bottom-left area afterwards without looking: guard 1 can see down the column from
   its left end.)
6. Outrun it in the open. Step into guard 1's corridor three or four tiles in front of
   it and run along the corridor away from it. Expected: "!" at once, and the gap
   widens.
7. Optional: with B on during a chase, read the number under the guard and watch it
   step to the smaller neighbour each tile.

## The one idea

Write the behaviour down as states and arrows before you ask for code: one job per
state, one rule per arrow. It is like the card a security guard is given on the first
day: walk this round; if you see someone, follow them; if you lose them for a while, go
back to your round. A stranger can read that card and check the guard against it, and
you can check the code against your table the same way, one arrow at a time.

## Viewer challenge and next episode

Challenge: add a fourth state. First prompt:

> Add a "search" state between chase and return. When a guard loses sight of the
> player for 2.5 seconds it walks to the tile where it last saw the player, waits there
> for 2 seconds looking around, and only then returns. Before writing code, give me
> the updated table of states and transitions so I can check it.

Next episode: a new game, "Moss Hopper", and the hardest thing to get right in any
platformer: a jump that feels good.

## Description, chapters, tags

- **Description:** Add guards to a maze game: they patrol a route, chase you when they
  see you, give up and go home. You write the behaviour as a small table of states
  first, then have an AI build it, and fix the classic failure where the chasing enemy
  walks through walls, using breadth-first search explained in plain words.
- **Chapters:**
  - 0:00 Guards that patrol, chase and give up
  - 0:30 Where we left off
  - 1:30 Three states, four arrows
  - 3:15 Patrol routes as data
  - 5:15 Sight and the state machine
  - 7:00 The guard that walks through walls
  - 9:00 Breadth-first search in plain words
  - 12:00 Testing every arrow
  - 13:30 The one idea and your challenge
- **Tags:** game ai, state machine, pathfinding, breadth first search, javascript game,
  coding with AI, enemy ai, html canvas

## Verification status

- **Run here:** `node --test tests/enemies.test.js` from `example/`, in headless
  Chromium through Playwright: 12 tests, 12 passed. They cover: loads with no console
  errors, three guards on their first route tiles; `distanceMap` numbers every
  walkable tile correctly (each tile has a neighbour exactly one smaller, walls and the
  exit are -1, spot values checked); 2 minutes of patrol with the player unseen: every
  route tile visited, never on a wall tile, always on a corridor centre line, state
  stays `patrol`; sight: seen at 4 and 6 tiles along a corridor, not at 7, not through
  a wall 2 tiles away, not round a corner; the transitions in order with timing (gave
  up 2.52 seconds after losing sight, back on patrol on a route tile 3.35 seconds
  later); the corner chase with a teleported player (caught after 2.18 seconds, never
  in a wall); the player outruns a chaser in a straight corridor; 3 minutes of random
  player moves with all guards: no guard on a wall tile, player never in a wall;
  B toggles the overlay and a real key press moves the player; a scripted player using
  only direction inputs wins the level (36.9 game seconds, chased 5 times), so the
  level can be won; and both staged versions are caught by the same corner chase (wall
  crossed with the constant false; with it true the guard never leaves its row and
  never reaches the player).
  "Test it on camera" step 3 was also run as scripted direction inputs (not teleports)
  on all three versions, with the trigger when guard 1 was passing column 9 moving
  right: reference caught 2.0 seconds after the player stopped, no wall touched;
  staged file caught 0.4 seconds after, guard inside wall tile (7,6); with the constant
  true not caught, the guard pressed against the wall in the pocket at column 8, went
  to `return` and then `patrol`. Step 4 was run the same way on the reference: "?"
  2.6 seconds after leaving the corridor, with the guard in the side passage about 4
  tiles behind, patrolling again 5.7 seconds after that, not caught. Steps 1, 2, 5 and
  6 correspond to the automated tests above rather than to a scripted copy of the exact
  walk described.
- **Not run:** nobody played it by hand with a keyboard, so the timing in step 3 (when
  to step out) and the difficulty are yours to judge; if the guard is nearer or further
  than 5 tiles when it sees you, the "about 2 seconds" changes. The walking directions
  in steps 3 to 5 were written from the map; the routes in steps 3 and 4 were driven by
  script, step 5's exact walk was not (its sight check was, with a placed player). Only headless Chromium was used. The prompts were not sent to any AI
  assistant.
- **Depends on the AI's answer:** whether the first chase is the straight-line one
  (likely, not certain); how its path-finding is written and named; whether its guard
  heads for your real position or your last seen position while it cannot see you,
  which changes what happens in steps 3 and 4; speeds and timings if you did not give
  the numbers.
