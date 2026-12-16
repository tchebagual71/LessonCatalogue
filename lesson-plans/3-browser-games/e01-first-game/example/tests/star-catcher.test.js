// Browser tests for Star Catcher, episode 1.
// Run from the episode folder:   node --test example/tests/
// Needs Node 18+ and Playwright with Chromium.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const GAME = pathToFileURL(path.join(__dirname, '..', 'star-catcher.html')).href;
const CATCH = pathToFileURL(path.join(__dirname, '..', 'catch-frame-rate.html')).href;

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

async function open(url) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => window.__game);
  return { page, errors };
}

// Take over from the real loop and stop random stars from appearing.
async function manual(page) {
  await page.evaluate(() => {
    __game.manual = true;
    __game.state.stars.length = 0;
    __game.state.spawnTimer = -1e9;
  });
}

// Simulate `seconds` of play as `fps` equal steps while holding right.
// Returns how far the basket and one star moved.
async function distanceAfter(page, seconds, fps) {
  return page.evaluate(({ seconds, fps }) => {
    const s = __game.state;
    s.stars.length = 0;
    s.basket.x = 100;
    __game.spawnStar(700, 0);
    __game.input.right = true;
    for (let i = 0; i < seconds * fps; i++) __game.step(1 / fps);
    __game.input.right = false;
    return { basket: s.basket.x - 100, star: s.stars[0].y };
  }, { seconds, fps });
}

test('loads and runs for a second with no console errors', async () => {
  const { page, errors } = await open(GAME);
  await page.waitForTimeout(1000);
  const stars = await page.evaluate(() => __game.state.stars.length);
  assert.ok(stars >= 1, 'a star should have appeared within a second');
  assert.deepEqual(errors, []);
  await page.close();
});

test('a star that lands in the basket adds one point', async () => {
  const { page } = await open(GAME);
  await manual(page);
  const result = await page.evaluate(() => {
    const s = __game.state;
    __game.spawnStar(s.basket.x, 0);
    for (let i = 0; i < 600 && s.stars.length; i++) __game.step(1 / 60);
    return { score: s.score, missed: s.missed, stars: s.stars.length };
  });
  assert.deepEqual(result, { score: 1, missed: 0, stars: 0 });
  await page.close();
});

test('a star that falls beside the basket is a miss, not a point', async () => {
  const { page } = await open(GAME);
  await manual(page);
  const result = await page.evaluate(() => {
    const s = __game.state;
    s.basket.x = 100;
    __game.spawnStar(700, 0);
    for (let i = 0; i < 600 && s.stars.length; i++) __game.step(1 / 60);
    return { score: s.score, missed: s.missed, stars: s.stars.length };
  });
  assert.deepEqual(result, { score: 0, missed: 1, stars: 0 });
  await page.close();
});

test('the basket cannot leave the screen', async () => {
  const { page } = await open(GAME);
  await manual(page);
  const xs = await page.evaluate(() => {
    const s = __game.state;
    __game.input.left = true;
    for (let i = 0; i < 300; i++) __game.step(1 / 60);
    const left = s.basket.x;
    __game.input.left = false;
    __game.input.right = true;
    for (let i = 0; i < 300; i++) __game.step(1 / 60);
    return { left, right: s.basket.x, w: s.basket.w };
  });
  assert.equal(xs.left, xs.w / 2);
  assert.equal(xs.right, 800 - xs.w / 2);
  await page.close();
});

test('one second is the same distance at 30, 60 and 120 frames per second', async () => {
  const { page } = await open(GAME);
  await manual(page);
  for (const fps of [30, 60, 120]) {
    const d = await distanceAfter(page, 1, fps);
    assert.ok(Math.abs(d.basket - 420) < 0.001, `basket at ${fps} fps moved ${d.basket}`);
    assert.ok(Math.abs(d.star - 160) < 0.001, `star at ${fps} fps moved ${d.star}`);
  }
  await page.close();
});

test('staged catch: the per-frame version doubles its speed at 120 fps', async () => {
  const { page, errors } = await open(CATCH);
  await manual(page);
  // Half a second, so the faster run does not reach the wall.
  const at60 = await distanceAfter(page, 0.5, 60);
  const at120 = await distanceAfter(page, 0.5, 120);
  assert.ok(Math.abs(at60.basket - 210) < 0.001, `60 fps: ${at60.basket}`);
  assert.ok(Math.abs(at120.basket - 420) < 0.001, `120 fps: ${at120.basket}`);
  assert.ok(Math.abs(at120.star - 2 * at60.star) < 0.001);
  assert.deepEqual(errors, []);
  await page.close();
});

// The next two use the real loop and the real keyboard, in real time.
async function measuredSpeed(page, halfRate) {
  await page.evaluate((halfRate) => {
    __game.debug.show = true;
    __game.debug.halfRate = halfRate;
    __game.state.basket.x = 60;
  }, halfRate);
  await page.keyboard.down('ArrowRight');
  await page.waitForTimeout(900);
  const reading = await page.evaluate(() => ({ speed: __game.debug.speed, fps: __game.debug.fps }));
  await page.keyboard.up('ArrowRight');
  return reading;
}

test('real keyboard: measured speed stays near 420 px/s when frames are skipped', async () => {
  const { page } = await open(GAME);
  const full = await measuredSpeed(page, false);
  const half = await measuredSpeed(page, true);
  assert.ok(Math.abs(full.speed - 420) < 45, `full rate: ${JSON.stringify(full)}`);
  assert.ok(Math.abs(half.speed - 420) < 45, `half rate: ${JSON.stringify(half)}`);
  assert.ok(half.fps < full.fps * 0.7, 'the F toggle should really lower the frame rate');
  await page.close();
});

test('staged catch, real keyboard: skipping frames makes the basket about half as fast', async () => {
  const { page } = await open(CATCH);
  const full = await measuredSpeed(page, false);
  const half = await measuredSpeed(page, true);
  const ratio = half.speed / full.speed;
  assert.ok(ratio > 0.4 && ratio < 0.6, `full ${JSON.stringify(full)} half ${JSON.stringify(half)}`);
  await page.close();
});

test('mouse or finger: the basket goes to where the pointer is', async () => {
  const { page } = await open(GAME);
  await manual(page);
  const box = await page.locator('#game').boundingBox();
  await page.mouse.move(box.x + box.width * 0.25, box.y + box.height * 0.5);
  const x = await page.evaluate(() => __game.state.basket.x);
  assert.ok(Math.abs(x - 200) < 2, `basket x is ${x}`);
  await page.close();
});
