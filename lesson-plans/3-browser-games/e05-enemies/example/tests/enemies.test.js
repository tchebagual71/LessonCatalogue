// Robot tests for Lantern Maze with enemies. Run from the example folder:
//   node --test tests/enemies.test.js
// They open the game in a real (headless) browser and drive it through
// window.__game, the small test hook at the bottom of the game file.
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const GAME = path.resolve(__dirname, '..', 'index.html');
const STAGED = path.resolve(__dirname, '..', 'catch-straight-line-chase.html');

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

// edit: optional function that changes the file's text before it is loaded.
async function open(file, edit) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));
  if (edit) await page.setContent(edit(fs.readFileSync(file, 'utf8')));
  else await page.goto('file://' + file);
  await page.waitForFunction(() => window.__game && window.__game.state.total > 0);
  await page.evaluate(() => {
    const g = window.__game, T = g.TILE, S = g.PLAYER_SIZE;
    g.auto = false;
    g.reset();
    // Helpers for the tests, added to the page (not part of the game).
    window.T = {
      put(col, row) {                       // stand the player in the middle of a tile
        g.state.player.x = col * T + (T - S) / 2;
        g.state.player.y = row * T + (T - S) / 2;
      },
      run(seconds, each) {                  // step at 60 frames a second
        const n = Math.round(seconds * 60);
        for (let i = 0; i < n; i++) { g.step(1 / 60); if (each && each(i) === false) return i + 1; }
        return n;
      },
      inWall(e) {                           // is the middle of this enemy in a wall tile?
        const t = (g.state.level[Math.floor(e.y / T)] || [])[Math.floor(e.x / T)];
        return t === undefined || t === 1;
      },
      onLine(e) {                           // on a corridor centre line (x or y in mid-tile)?
        return Math.abs((e.x % T) - T / 2) < 1e-6 || Math.abs((e.y % T) - T / 2) < 1e-6;
      },
    };
  });
  return { page, errors };
}

// The corner chase used on the reference and on both staged versions.
// Enemy 0 starts at tile (5,7). The player shows up in its corridor at (9,7),
// then hides at (7,9): two tiles down and round a corner, behind a wall.
function cornerChase() {
  const g = window.__game, s = g.state, T = window.T;
  g.reset();
  s.enemies.length = 1;
  const e = s.enemies[0];
  T.put(9, 7);
  g.step(1 / 60);
  const sawYou = e.state;
  T.put(7, 9);
  // "Stuck" = still chasing, but staying within 6 pixels of one spot.
  let inWall = false, offLine = false, anchor = [e.x, e.y], stillFor = 0, longestStill = 0;
  const chaseRows = new Set();              // rows of tiles it was on while chasing
  const frames = T.run(8, () => {
    if (T.inWall(e)) inWall = true;
    if (!T.onLine(e)) offLine = true;
    if (e.state === 'chase') chaseRows.add(Math.floor(e.y / 40));
    if (e.state === 'chase' && Math.hypot(e.x - anchor[0], e.y - anchor[1]) < 6) stillFor++;
    else { stillFor = 0; anchor = [e.x, e.y]; }
    longestStill = Math.max(longestStill, stillFor);
    if (s.caught) return false;
  });
  return { sawYou, caught: s.caught, seconds: frames / 60, inWall, offLine,
           longestStillSeconds: longestStill / 60, chaseRows: [...chaseRows], endState: e.state,
           end: [Math.round(e.x), Math.round(e.y)] };
}

test('loads with no console errors; three enemies start on their routes', async () => {
  const { page, errors } = await open(GAME);
  const r = await page.evaluate(() => window.__game.state.enemies.map(e =>
    [Math.floor(e.x / 40), Math.floor(e.y / 40), e.state]));
  assert.deepStrictEqual(r, [[5, 7, 'patrol'], [18, 1, 'patrol'], [7, 9, 'patrol']]);
  await page.waitForTimeout(300);
  assert.deepStrictEqual(errors, []);
  await page.close();
});

test('breadth-first search numbers every tile correctly', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, d = g.distanceMap(1, 1), L = g.state.level;
    const problems = [];
    for (let row = 0; row < d.length; row++) for (let col = 0; col < d[0].length; col++) {
      const walkable = L[row][col] !== 1 && L[row][col] !== 3;
      const v = d[row][col];
      if (!walkable) { if (v !== -1) problems.push(['wall numbered', col, row, v]); continue; }
      if (v < 0) { problems.push(['floor not reached', col, row]); continue; }
      const near = [[1, 0], [-1, 0], [0, 1], [0, -1]]
        .map(([a, b]) => (d[row + b] || [])[col + a]).filter(n => n !== undefined && n >= 0);
      const smallest = Math.min(...near);
      if (v === 0 ? (col !== 1 || row !== 1) : smallest !== v - 1) problems.push(['bad number', col, row, v]);
    }
    return { problems, to81: d[1][8], to15: d[5][1], to1813: d[12][18], exit: d[13][18],
             step: g.nextStep(8, 1, d), stepAtTarget: g.nextStep(1, 1, d) };
  });
  assert.deepStrictEqual(r.problems, []);
  assert.strictEqual(r.to81, 7);            // straight along the top corridor
  assert.strictEqual(r.to15, 4);            // straight down the left corridor
  assert.strictEqual(r.exit, -1);           // enemies may not stand on the exit
  assert.deepStrictEqual(r.step, { col: 7, row: 1 });
  assert.strictEqual(r.stepAtTarget, null);
  console.log('    steps from the start tile to tile (18,12): ' + r.to1813);
  await page.close();
});

test('patrol: 2 minutes unseen, never in a wall, always on a corridor line', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = window.T;
    // The player waits at the start tile. No patrol route can see that tile.
    const visited = s.enemies.map(e => e.route.map(() => false));
    let inWall = false, offLine = false, states = new Set();
    T.run(120, () => {
      s.enemies.forEach((e, i) => {
        if (T.inWall(e)) inWall = true;
        if (!T.onLine(e)) offLine = true;
        states.add(e.state);
        e.route.forEach(([c, r], k) => { if (Math.hypot(e.x - (c * 40 + 20), e.y - (r * 40 + 20)) < 2) visited[i][k] = true; });
      });
    });
    return { inWall, offLine, states: [...states], visited, caught: s.caught };
  });
  assert.strictEqual(r.inWall, false);
  assert.strictEqual(r.offLine, false);
  assert.deepStrictEqual(r.states, ['patrol']);
  assert.ok(r.visited.flat().every(Boolean), 'every route tile visited: ' + JSON.stringify(r.visited));
  assert.strictEqual(r.caught, false);
  await page.close();
});

test('sight: sees along a corridor, not through a wall, not too far', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = window.T;
    const e = s.enemies[0];                  // standing on tile (5,7)
    const see = (c, r) => { T.put(c, r); return g.canSee(e); };
    return {
      sameRowNear: see(9, 7),                // 4 tiles along the corridor
      sameRowEdge: see(11, 7),               // 6 tiles: the limit
      sameRowFar: see(12, 7),                // 7 tiles: too far
      wallBetween: see(3, 7),                // 2 tiles away but tile (4,7) is a wall
      sameColumn: see(5, 9),                 // 2 tiles down an open column
      roundCorner: see(7, 9),                // different row and column
    };
  });
  assert.deepStrictEqual(r, { sameRowNear: true, sameRowEdge: true, sameRowFar: false,
                              wallBetween: false, sameColumn: true, roundCorner: false });
  await page.close();
});

test('state machine: patrol -> chase -> return -> patrol, with the right timing', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = window.T;
    s.enemies.length = 1;
    const e = s.enemies[0];
    const log = [['start', e.state]];
    T.put(9, 7);                             // step into its corridor
    g.step(1 / 60);
    log.push(['seen', e.state]);
    T.put(1, 1);                             // vanish to the far corner
    let prev = e.state, t = 0;
    const changes = [];
    let inWall = false, offLine = false;
    T.run(40, () => {
      t += 1 / 60;
      if (e.state !== prev) { changes.push([prev + '->' + e.state, Math.round(t * 100) / 100,
                                            Math.floor(e.x / 40), Math.floor(e.y / 40)]); prev = e.state; }
      if (T.inWall(e)) inWall = true;
      if (!T.onLine(e)) offLine = true;
    });
    const onRouteTile = e.route.some(([c, r]) => c === changes[1][2] && r === changes[1][3]);
    return { log, changes, inWall, offLine, onRouteTile, end: e.state, caught: s.caught };
  });
  assert.deepStrictEqual(r.log, [['start', 'patrol'], ['seen', 'chase']]);
  assert.strictEqual(r.changes.length, 2, JSON.stringify(r.changes));
  assert.strictEqual(r.changes[0][0], 'chase->return');
  assert.ok(Math.abs(r.changes[0][1] - 2.5) < 0.05, 'gives up after 2.5 s, got ' + r.changes[0][1]);
  assert.strictEqual(r.changes[1][0], 'return->patrol');
  assert.strictEqual(r.onRouteTile, true, 'switches back to patrol on a route tile');
  assert.strictEqual(r.inWall, false);
  assert.strictEqual(r.offLine, false);
  assert.strictEqual(r.caught, false);
  console.log('    transitions: ' + JSON.stringify(r.changes));
  await page.close();
});

test('chase goes round the corner and catches a player hiding behind a wall', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(cornerChase);
  assert.strictEqual(r.sawYou, 'chase');
  assert.strictEqual(r.inWall, false);
  assert.strictEqual(r.offLine, false);
  assert.strictEqual(r.caught, true);
  assert.ok(r.longestStillSeconds < 0.2, 'never stuck: ' + r.longestStillSeconds);
  console.log('    caught after ' + r.seconds.toFixed(2) + ' s');
  // The game is frozen on "Caught" until R.
  const frozen = await page.evaluate(() => {
    const s = window.__game.state, before = s.time;
    window.__game.step(1 / 60);
    return s.time === before;
  });
  assert.strictEqual(frozen, true);
  await page.keyboard.press('KeyR');
  const again = await page.evaluate(() => [__game.state.caught, __game.state.enemies.length]);
  assert.deepStrictEqual(again, [false, 3]);
  await page.close();
});

test('the player can outrun a chaser down a straight corridor', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = window.T;
    s.enemies.length = 1;
    const e = s.enemies[0];
    T.put(8, 7);                              // 3 tiles in front of it
    s.input.right = true;                     // run right along row 7 (open to column 14)
    const gap0 = s.player.x - e.x;
    T.run(1.2);
    return { state: e.state, gap0, gap1: s.player.x - e.x, caught: s.caught };
  });
  assert.strictEqual(r.state, 'chase');
  assert.ok(r.gap1 > r.gap0, 'gap grew from ' + r.gap0 + ' to ' + r.gap1);
  assert.strictEqual(r.caught, false);
  await page.close();
});

test('everything together: a robot player runs for 3 minutes, enemies stay legal', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = window.T, S = g.PLAYER_SIZE;
    let inWall = false, offLine = false, playerInWall = false, catches = 0, wins = 0;
    const seen = new Set();
    let seed = 99;
    const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
    let frames = 0;
    for (let move = 0; move < 600; move++) {
      const i = s.input;
      i.up = i.down = i.left = i.right = false;
      const a = rnd(); if (a < 0.4) i.right = true; else if (a < 0.8) i.left = true;
      const b = rnd(); if (b < 0.4) i.down = true; else if (b < 0.8) i.up = true;
      for (let f = 0; f < 18; f++) {
        g.step(1 / 60); frames++;
        for (const e of s.enemies) {
          seen.add(e.state);
          if (T.inWall(e)) inWall = true;
          if (!T.onLine(e)) offLine = true;
        }
        if (g.hitsWall(s.player.x, s.player.y)) playerInWall = true;
        if (s.caught) { catches++; g.reset(); }
        if (s.won) { wins++; g.reset(); }
      }
    }
    return { inWall, offLine, playerInWall, catches, wins, states: [...seen].sort(), seconds: frames / 60 };
  });
  assert.strictEqual(r.inWall, false);
  assert.strictEqual(r.offLine, false);
  assert.strictEqual(r.playerInWall, false);
  assert.ok(r.states.includes('chase'), 'the robot was chased at least once: ' + r.states);
  console.log('    ' + r.seconds + ' game seconds, caught ' + r.catches + ' times, states seen: ' + r.states);
  await page.close();
});

test('B toggles the path numbers; real keys still move the player', async () => {
  const { page, errors } = await open(GAME);
  await page.evaluate(() => { window.__game.auto = true; });
  await page.keyboard.press('KeyB');
  assert.strictEqual(await page.evaluate(() => __game.state.showPaths), true);
  const x0 = await page.evaluate(() => __game.state.player.x);
  await page.keyboard.down('ArrowRight');
  await page.waitForTimeout(400);
  await page.keyboard.up('ArrowRight');
  assert.ok(await page.evaluate(() => __game.state.player.x) > x0 + 20);
  assert.deepStrictEqual(errors, []);
  await page.close();
});

test('staged bug IS caught: the straight-line chaser walks through a wall', async () => {
  const { page } = await open(STAGED);
  const r = await page.evaluate(cornerChase);
  assert.strictEqual(r.sawYou, 'chase');
  assert.strictEqual(r.inWall, true, JSON.stringify(r));
  console.log('    staged, through walls: ' + JSON.stringify(r));
  await page.close();
});

test('staged "quick fix" IS caught: stops at walls, then never reaches the player', async () => {
  const { page } = await open(STAGED, html => {
    assert.ok(html.includes('const CHASE_STOPS_AT_WALLS = false;'));
    return html.replace('const CHASE_STOPS_AT_WALLS = false;', 'const CHASE_STOPS_AT_WALLS = true;');
  });
  const r = await page.evaluate(cornerChase);
  assert.strictEqual(r.sawYou, 'chase');
  assert.strictEqual(r.inWall, false, JSON.stringify(r));
  assert.strictEqual(r.caught, false, JSON.stringify(r));
  // The player is on row 9. The chaser never leaves its own corridor, row 7:
  // it slides along the wall until it is level with the player and pushes there.
  assert.deepStrictEqual(r.chaseRows, [7], JSON.stringify(r));
  assert.ok(r.longestStillSeconds > 0.5, 'pressed against the wall: ' + JSON.stringify(r));
  console.log('    staged, stops at walls: ' + JSON.stringify(r));
  await page.close();
});

test('the level can be won: a scripted player gets all 7 lanterns and the exit', async () => {
  const { page } = await open(GAME);
  // The robot only presses direction keys (through state.input). It plans a
  // route to the nearest lantern that keeps away from enemies: 1 tile from a
  // patrolling one, 4 tiles from a chasing one. It is not clever; it shows that
  // the level is fair, not how a person would play.
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = g.TILE, S = g.PLAYER_SIZE;
    g.reset();
    const N = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    const walk = (c, r) => { const t = (s.level[r] || [])[c]; return t !== undefined && t !== 1 && (t !== 3 || s.exitOpen); };
    let frames = 0, chases = 0, wasChased = false;
    while (frames < 60 * 300 && !s.won && !s.caught) {
      const pc = Math.floor((s.player.x + S / 2) / T), pr = Math.floor((s.player.y + S / 2) / T);
      const here = pc + ',' + pr;
      const danger = new Set();
      for (const e of s.enemies) {
        const d = g.distanceMap(Math.floor(e.x / T), Math.floor(e.y / T));
        const limit = e.state === 'chase' ? 4 : 1;
        for (let r = 0; r < d.length; r++) for (let c = 0; c < d[0].length; c++) {
          if (d[r][c] >= 0 && d[r][c] <= limit) danger.add(c + ',' + r);
        }
      }
      const want = s.exitOpen ? 3 : 2;
      const from = new Map([[here, null]]);
      const queue = [[pc, pr]];
      let goal = null;
      while (queue.length) {
        const [c, r] = queue.shift();
        if (s.level[r][c] === want) { goal = c + ',' + r; break; }
        for (const [dc, dr] of N) {
          const nc = c + dc, nr = r + dr, k = nc + ',' + nr;
          if (!walk(nc, nr) || from.has(k) || danger.has(k)) continue;
          from.set(k, c + ',' + r);
          queue.push([nc, nr]);
        }
      }
      let next = null;
      if (goal) {
        let k = goal;
        while (from.get(k) && from.get(k) !== here) k = from.get(k);
        if (k !== here) next = k.split(',').map(Number);
      } else if (danger.has(here)) {            // no safe route: step away from the enemies
        let best = -1;
        for (const [dc, dr] of N) {
          const nc = pc + dc, nr = pr + dr;
          if (!walk(nc, nr)) continue;
          const score = Math.min(...s.enemies.map(e => Math.abs(e.x / T - nc - 0.5) + Math.abs(e.y / T - nr - 0.5))) +
                        (danger.has(nc + ',' + nr) ? 0 : 100);
          if (score > best) { best = score; next = [nc, nr]; }
        }
      }
      const [tc, tr] = next || [pc, pr];
      const dx = tc * T + (T - S) / 2 - s.player.x, dy = tr * T + (T - S) / 2 - s.player.y;
      s.input.right = dx >= 2; s.input.left = dx <= -2; s.input.down = dy >= 2; s.input.up = dy <= -2;
      g.step(1 / 60); frames++;
      const chased = s.enemies.some(e => e.state === 'chase');
      if (chased && !wasChased) chases++;
      wasChased = chased;
    }
    return { won: s.won, caught: s.caught, lanterns: s.lanterns, seconds: frames / 60, chases };
  });
  assert.strictEqual(r.won, true, JSON.stringify(r));
  assert.strictEqual(r.lanterns, 7);
  console.log('    won in ' + r.seconds.toFixed(1) + ' game seconds, chased ' + r.chases + ' times');
  await page.close();
});
