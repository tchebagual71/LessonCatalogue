// Robot tests for Lantern Maze. Run from the example folder:
//   node --test tests/maze.test.js
// They open the game in a real (headless) browser and drive it through
// window.__game, the small test hook at the bottom of the game file.
const { test, before, after } = require('node:test');
const assert = require('node:assert');
const path = require('node:path');
const { chromium } = require('playwright');

const GAME = 'file://' + path.resolve(__dirname, '..', 'index.html');
const STAGED = 'file://' + path.resolve(__dirname, '..', 'catch-one-corner.html');

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

async function open(url) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => window.__game && window.__game.state.total > 0);
  await page.evaluate(() => { window.__game.auto = false; window.__game.reset(); });
  return { page, errors };
}

// Runs inside the page. Pushes the player around with a fixed list of moves and
// reports the first moment any corner of the player's square is inside a wall.
// It does its own corner check, so it does not trust the game's hitsWall.
function wallWalk() {
  const g = window.__game, s = g.state, T = g.TILE, S = g.PLAYER_SIZE;
  const solidAt = (px, py) => {
    const c = Math.floor(px / T), r = Math.floor(py / T);
    const t = (s.level[r] || [])[c];
    return t === undefined || t === 1 || (t === 3 && !s.exitOpen);
  };
  const overlapping = () => {
    const p = s.player;
    return solidAt(p.x, p.y) || solidAt(p.x + S - 1, p.y) ||
           solidAt(p.x, p.y + S - 1) || solidAt(p.x + S - 1, p.y + S - 1);
  };
  let seed = 12345;                                   // same "random" moves every run
  const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  let steps = 0;
  for (let move = 0; move < 400; move++) {
    const i = s.input;
    i.up = i.down = i.left = i.right = false;
    const a = rnd();
    if (a < 0.4) i.right = true; else if (a < 0.8) i.left = true;
    const b = rnd();
    if (b < 0.4) i.down = true; else if (b < 0.8) i.up = true;
    const frames = 10 + Math.floor(rnd() * 50);
    for (let f = 0; f < frames; f++) {
      g.step(1 / 60);
      steps++;
      if (overlapping()) return { overlap: true, steps, x: s.player.x, y: s.player.y };
    }
  }
  return { overlap: false, steps };
}

test('loads with no console errors and a sane map', async () => {
  const { page, errors } = await open(GAME);
  const info = await page.evaluate(() => {
    const g = window.__game;
    return {
      rows: g.MAP.length,
      widths: [...new Set(g.MAP.map(r => r.length))],
      starts: g.MAP.flat().filter(t => t === 4).length,
      exits: g.MAP.flat().filter(t => t === 3).length,
      lanterns: g.MAP.flat().filter(t => t === 2).length,
      total: g.state.total,
    };
  });
  assert.deepStrictEqual(info.widths, [20], 'every row has the same number of columns');
  assert.strictEqual(info.rows, 15);
  assert.strictEqual(info.starts, 1);
  assert.strictEqual(info.exits, 1);
  assert.strictEqual(info.lanterns, 7);
  assert.strictEqual(info.total, 7);
  await page.waitForTimeout(300);                      // let a few real frames draw
  assert.deepStrictEqual(errors, []);
  await page.close();
});

test('holding one direction stops flush against the wall', async () => {
  const { page } = await open(GAME);
  // Start tile is column 1, row 1. Right is open for a while; left and up are walls.
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state;
    const run = (dir, frames) => {
      g.reset();
      s.input[dir] = true;
      for (let f = 0; f < frames; f++) g.step(1 / 60);
      return { x: s.player.x, y: s.player.y };
    };
    return { left: run('left', 120), up: run('up', 120), right: run('right', 300), down: run('down', 300) };
  });
  assert.ok(r.left.x >= 40 && r.left.x < 48, 'left wall at x=40, got ' + r.left.x);
  assert.ok(r.up.y >= 40 && r.up.y < 48, 'top wall at y=40, got ' + r.up.y);
  // The game checks the last pixel of the square (x + 23), so allow under 1 pixel.
  // Right: open floor until the wall in column 9 (x=360). Player is 24 wide.
  assert.ok(r.right.x + 23 < 360 && r.right.x + 24 > 352, 'right wall at x=360, got ' + r.right.x);
  // Down: column 1 is open until row 5; row 6 is wall (y=240).
  assert.ok(r.down.y + 23 < 240 && r.down.y + 24 > 232, 'wall below at y=240, got ' + r.down.y);
  await page.close();
});

test('the player never overlaps a wall (about 3 minutes of scripted moves)', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(wallWalk);
  assert.strictEqual(r.overlap, false, 'overlapped a wall at ' + JSON.stringify(r));
  assert.ok(r.steps > 10000);
  await page.close();
});

test('pushing diagonally into a wall slides along it', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state;
    g.reset();
    s.input.up = true; s.input.right = true;           // up is wall, right is open
    const x0 = s.player.x;
    for (let f = 0; f < 60; f++) g.step(1 / 60);
    return { moved: s.player.x - x0, y: s.player.y };
  });
  assert.ok(r.moved > 100, 'should slide right, moved ' + r.moved);
  await page.close();
});

test('the exit is shut until every lantern is collected', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = g.TILE;
    g.reset();
    s.player.x = 18 * T + 8; s.player.y = 12 * T + 8;  // the tile above the exit
    s.input.down = true;
    for (let f = 0; f < 120; f++) g.step(1 / 60);
    return { won: s.won, y: s.player.y, open: s.exitOpen };
  });
  assert.strictEqual(r.won, false);
  assert.strictEqual(r.open, false);
  assert.ok(r.y + 23 < 13 * 40, 'stopped above the exit tile, y=' + r.y);
  await page.close();
});

test('a robot can collect all 7 lanterns and win', async () => {
  const { page } = await open(GAME);
  const r = await page.evaluate(() => {
    const g = window.__game, s = g.state, T = g.TILE, S = g.PLAYER_SIZE;
    g.reset();
    const cell = () => [Math.floor((s.player.x + S / 2) / T), Math.floor((s.player.y + S / 2) / T)];
    // Shortest path by breadth-first search to the nearest tile of the wanted kind.
    const pathTo = wanted => {
      const [sc, sr] = cell();
      const from = new Map([[sc + ',' + sr, null]]);
      const queue = [[sc, sr]];
      while (queue.length) {
        const [c, r] = queue.shift();
        if (s.level[r][c] === wanted) {
          const path = [];
          for (let k = c + ',' + r; k; k = from.get(k)) path.unshift(k.split(',').map(Number));
          return path;
        }
        for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const nc = c + dc, nr = r + dr, t = (s.level[nr] || [])[nc];
          if (t === undefined || t === 1 || (t === 3 && wanted !== 3)) continue;
          if (!from.has(nc + ',' + nr)) { from.set(nc + ',' + nr, c + ',' + r); queue.push([nc, nr]); }
        }
      }
      return null;
    };
    let frames = 0;
    const walk = path => {
      for (const [c, r] of path) {
        const tx = c * T + (T - S) / 2, ty = r * T + (T - S) / 2;
        for (let guard = 0; guard < 600; guard++) {
          const dx = tx - s.player.x, dy = ty - s.player.y;
          if (Math.abs(dx) < 3 && Math.abs(dy) < 3) break;
          s.input.right = dx >= 3; s.input.left = dx <= -3;
          s.input.down = dy >= 3; s.input.up = dy <= -3;
          g.step(1 / 60); frames++;
          if (s.won) return;
        }
      }
    };
    const openAfter = [];
    while (s.lanterns < s.total) {
      const path = pathTo(2);
      if (!path) return { error: 'no path to a lantern' };
      walk(path);
      openAfter.push(s.exitOpen);
    }
    const pathOut = pathTo(3);
    if (!pathOut) return { error: 'no path to the exit' };
    walk(pathOut);
    return { won: s.won, lanterns: s.lanterns, openAfter, seconds: frames / 60,
             mapStillHasLanterns: g.MAP.flat().filter(t => t === 2).length };
  });
  assert.strictEqual(r.error, undefined);
  assert.strictEqual(r.lanterns, 7);
  assert.deepStrictEqual(r.openAfter, [false, false, false, false, false, false, true]);
  assert.strictEqual(r.won, true);
  assert.strictEqual(r.mapStillHasLanterns, 7, 'collecting must not change MAP itself');
  console.log('    robot finished in ' + r.seconds.toFixed(1) + ' game seconds');
  // R restarts with everything back.
  await page.keyboard.press('KeyR');
  const again = await page.evaluate(() => ({ won: __game.state.won, l: __game.state.lanterns, t: __game.state.total }));
  assert.deepStrictEqual(again, { won: false, l: 0, t: 7 });
  await page.close();
});

test('real key presses move the player', async () => {
  const { page } = await open(GAME);
  await page.evaluate(() => { window.__game.auto = true; });
  const x0 = await page.evaluate(() => __game.state.player.x);
  await page.keyboard.down('ArrowRight');
  await page.waitForTimeout(400);
  await page.keyboard.up('ArrowRight');
  const x1 = await page.evaluate(() => __game.state.player.x);
  assert.ok(x1 > x0 + 20, 'moved right from ' + x0 + ' to ' + x1);
  await page.close();
});

test('the staged bug file IS caught by the same wall check', async () => {
  const { page } = await open(STAGED);
  const r = await page.evaluate(wallWalk);
  assert.strictEqual(r.overlap, true, 'the one-corner version should overlap a wall');
  console.log('    staged bug overlapped a wall after ' + r.steps + ' steps');
  await page.close();
});
