// Browser tests for Star Catcher, episode 2.
// Run from the episode folder:   node --test example/tests/star-catcher.test.js
// Needs Node 18+ and Playwright with Chromium.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const GAME = pathToFileURL(path.join(__dirname, '..', 'star-catcher.html')).href;
const CATCH = pathToFileURL(path.join(__dirname, '..', 'catch-stale-restart.html')).href;

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

// Each call gets a fresh browser context, so localStorage starts empty.
async function open(url) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await context.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => window.__game);
  await page.evaluate(() => { __game.manual = true; });
  return { page, errors, context };
}

// Helpers that run inside the page. Installed once per page.
async function installHelpers(page) {
  await page.evaluate(() => {
    window.t = {
      noRandomStars() { __game.state.spawnTimer = -1e9; },
      // Drop one star straight into the basket and step until it is caught.
      catchOne() {
        const s = __game.state;
        __game.spawnStar(s.basket.x, s.basket.y - 60);
        for (let i = 0; i < 600 && s.stars.length; i++) __game.step(1 / 60);
      },
      // Drop one star far from the basket and step until it is gone.
      missOne() {
        const s = __game.state;
        const before = s.lives;
        __game.spawnStar(s.basket.x < 400 ? 780 : 20, 430);
        for (let i = 0; i < 600 && s.lives === before; i++) __game.step(1 / 60);
      },
      // Play a round: catch n stars, leave two stars in the air, then miss three.
      playRound(n) {
        __game.pressGo();
        t.noRandomStars();
        for (let i = 0; i < n; i++) t.catchOne();
        __game.spawnStar(300, 40);
        __game.spawnStar(500, 80);
        for (let i = 0; i < 3; i++) t.missOne();
      },
      wait(seconds) { for (let i = 0; i < seconds * 60; i++) __game.step(1 / 60); },
      snapshot() {
        const s = __game.state;
        return {
          mode: s.mode, score: s.score, lives: s.lives, stars: s.stars.length,
          fallSpeed: s.fallSpeed, spawnEvery: s.spawnEvery, spawnTimer: s.spawnTimer,
          basketX: s.basket.x, best: __game.best,
        };
      },
    };
  });
}

const FRESH = {
  mode: 'playing', score: 0, lives: 3, stars: 0,
  fallSpeed: 150, spawnEvery: 1, spawnTimer: 0, basketX: 400,
};

test('starts on the title screen and nothing moves until you press go', async () => {
  const { page, errors } = await open(GAME);
  const before = await page.evaluate(() => {
    for (let i = 0; i < 300; i++) __game.step(1 / 60);
    return { mode: __game.state.mode, stars: __game.state.stars.length };
  });
  assert.deepEqual(before, { mode: 'title', stars: 0 });
  const after = await page.evaluate(() => { __game.pressGo(); return __game.state.mode; });
  assert.equal(after, 'playing');
  assert.deepEqual(errors, []);
  await page.close();
});

test('three misses end the round; catches do not cost lives', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const log = await page.evaluate(() => {
    __game.pressGo();
    t.noRandomStars();
    const out = [];
    t.catchOne(); out.push([__game.state.lives, __game.state.mode]);
    t.missOne(); out.push([__game.state.lives, __game.state.mode]);
    t.missOne(); out.push([__game.state.lives, __game.state.mode]);
    t.missOne(); out.push([__game.state.lives, __game.state.mode]);
    return out;
  });
  assert.deepEqual(log, [[3, 'playing'], [2, 'playing'], [1, 'playing'], [0, 'gameover']]);
  await page.close();
});

test('each catch makes it harder, up to a limit', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const r = await page.evaluate(() => {
    __game.pressGo();
    t.noRandomStars();
    const start = t.snapshot();
    for (let i = 0; i < 5; i++) t.catchOne();
    const after5 = t.snapshot();
    for (let i = 0; i < 200; i++) t.catchOne();
    return { start, after5, capped: t.snapshot() };
  });
  assert.equal(r.start.fallSpeed, 150);
  assert.equal(r.after5.fallSpeed, 190);
  assert.ok(r.after5.spawnEvery < r.start.spawnEvery);
  assert.equal(r.capped.fallSpeed, 460);
  assert.equal(r.capped.spawnEvery, 0.45);
  assert.equal(r.capped.score, 205);
  await page.close();
});

test('nothing moves on the game over screen', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const r = await page.evaluate(() => {
    t.playRound(4);
    const ys = __game.state.stars.map((s) => s.y);
    t.wait(2);
    return { before: ys, after: __game.state.stars.map((s) => s.y), mode: __game.state.mode };
  });
  assert.equal(r.mode, 'gameover');
  assert.equal(r.before.length, 2);
  assert.deepEqual(r.after, r.before);
  await page.close();
});

test('restart gives a completely fresh round', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const r = await page.evaluate(() => {
    t.playRound(12);
    const over = t.snapshot();
    t.wait(1);
    __game.pressGo();
    return { over, again: t.snapshot() };
  });
  assert.equal(r.over.mode, 'gameover');
  assert.equal(r.over.score, 12);
  assert.equal(r.over.fallSpeed, 246);
  assert.equal(r.over.stars, 2);
  const { best, ...again } = r.again;
  assert.deepEqual(again, FRESH);
  assert.equal(best, 12, 'best is the one thing that survives');
  await page.close();
});

test('staged catch: the broken restart keeps old stars and old speed', async () => {
  const { page, errors } = await open(CATCH);
  await installHelpers(page);
  const r = await page.evaluate(() => {
    t.playRound(12);
    t.wait(1);
    __game.pressGo();
    return t.snapshot();
  });
  // The numbers in the corner look right...
  assert.equal(r.mode, 'playing');
  assert.equal(r.score, 0);
  assert.equal(r.lives, 3);
  // ...and the rest is left over from the last round.
  assert.equal(r.stars, 2);
  assert.equal(r.fallSpeed, 246);
  assert.ok(r.spawnEvery < 0.7);
  assert.deepEqual(errors, []);
  await page.close();
});

test('the game over screen ignores go for the first 0.6 seconds', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const r = await page.evaluate(() => {
    t.playRound(1);
    __game.pressGo();
    const early = __game.state.mode;
    t.wait(0.7);
    __game.pressGo();
    return { early, later: __game.state.mode };
  });
  assert.deepEqual(r, { early: 'gameover', later: 'playing' });
  await page.close();
});

test('best score is saved and is still there after a reload', async () => {
  const { page } = await open(GAME);
  await installHelpers(page);
  const first = await page.evaluate(() => {
    t.playRound(7);
    return { best: __game.best, newBest: __game.state.newBest, stored: localStorage.getItem('starCatcher.best') };
  });
  assert.deepEqual(first, { best: 7, newBest: true, stored: '7' });

  await page.reload();
  await page.waitForFunction(() => window.__game);
  await page.evaluate(() => { __game.manual = true; });
  await installHelpers(page);
  const second = await page.evaluate(() => {
    const loaded = __game.best;
    t.playRound(3);   // a worse round must not lower it
    return { loaded, best: __game.best, newBest: __game.state.newBest, stored: localStorage.getItem('starCatcher.best') };
  });
  assert.deepEqual(second, { loaded: 7, best: 7, newBest: false, stored: '7' });
  await page.close();
});

test('junk in storage does not break the game', async () => {
  const { page, errors } = await open(GAME);
  await page.evaluate(() => localStorage.setItem('starCatcher.best', 'banana'));
  await page.reload();
  await page.waitForFunction(() => window.__game);
  assert.equal(await page.evaluate(() => __game.best), 0);
  assert.deepEqual(errors, []);
  await page.close();
});

test('real keyboard and mouse: Space starts, the mouse moves the basket, a click restarts', async () => {
  const { page, errors } = await open(GAME);
  await installHelpers(page);
  await page.keyboard.press('Space');
  assert.equal(await page.evaluate(() => __game.state.mode), 'playing');

  const box = await page.locator('#game').boundingBox();
  await page.mouse.move(box.x + box.width * 0.75, box.y + box.height * 0.5);
  const x = await page.evaluate(() => __game.state.basket.x);
  assert.ok(Math.abs(x - 600) < 2, `basket x is ${x}`);

  await page.evaluate(() => { t.noRandomStars(); for (let i = 0; i < 3; i++) t.missOne(); t.wait(1); });
  assert.equal(await page.evaluate(() => __game.state.mode), 'gameover');
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
  const s = await page.evaluate(() => t.snapshot());
  assert.equal(s.mode, 'playing');
  assert.equal(s.lives, 3);
  assert.deepEqual(errors, []);
  await page.close();
});

test('next star is always within reach of the last one', async () => {
  const { page } = await open(GAME);
  const worst = await page.evaluate(() => {
    __game.pressGo();
    const s = __game.state;
    s.lives = 1e9;
    let worst = 0, lastX = s.lastSpawnX, seen = new Set();
    for (let i = 0; i < 60 * 120; i++) {
      const before = s.stars.length;
      const allowed = 420 * s.spawnEvery;
      __game.step(1 / 60);
      const newest = s.stars[s.stars.length - 1];
      if (newest && !seen.has(newest)) {
        seen.add(newest);
        worst = Math.max(worst, Math.abs(newest.x - lastX) / allowed);
        lastX = newest.x;
      }
    }
    return { worst, spawned: seen.size };
  });
  assert.ok(worst.spawned > 100);
  assert.ok(worst.worst <= 0.8 + 1e-9, `worst ratio ${worst.worst}`);
  await page.close();
});
