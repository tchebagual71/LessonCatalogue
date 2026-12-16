// Run from the example folder:  node tests/moss-hopper.test.js
// Needs Node and the "playwright" package with its Chromium browser.
const { chromium } = require('playwright');
const path = require('path');
const assert = require('assert');

const fileUrl = (name) => 'file://' + path.resolve(__dirname, '..', name);
const DT = 1 / 60;

async function open(browser, name) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(fileUrl(name));
  await page.evaluate(() => { window.__game.auto = false; });
  return { page, errors };
}

// Runs a list of [seconds, {input}] stages and returns facts about the run.
function run(page, stages, dt = DT) {
  return page.evaluate(({ stages, dt }) => {
    const g = window.__game, p = g.state.player;
    let minY = p.y, maxX = p.x;
    for (const [seconds, input] of stages) {
      Object.assign(g.state.input, input);
      for (let t = 0; t < seconds - 1e-9; t += dt) {
        g.step(dt);
        minY = Math.min(minY, p.y); maxX = Math.max(maxX, p.x);
      }
    }
    return { x: p.x, y: p.y, vy: p.vy, onGround: p.onGround, falls: g.state.falls, minY, maxX };
  }, { stages, dt });
}
const reset = (page) => page.evaluate(() => {
  const g = window.__game; g.state.falls = 0; g.respawn();
  Object.assign(g.state.input, { left: false, right: false, jump: false });
});
const NONE = { left: false, right: false, jump: false };

const tests = [];
tests.files = new Map();
const test = (name, fn, file) => { tests.push([name, fn]); if (file) tests.files.set(fn, file); };

test('reference: settles on the ground at the spawn point', async ({ page }) => {
  const r = await run(page, [[1, NONE]]);
  assert.strictEqual(r.y, 380); assert.strictEqual(r.onGround, true); assert.strictEqual(r.falls, 0);
});

test('reference: a held jump is higher than a tapped jump', async ({ page }) => {
  await run(page, [[0.5, NONE]]);
  const held = await run(page, [[1.2, { jump: true }], [0.2, NONE]]);
  await reset(page); await run(page, [[0.5, NONE]]);
  const tap = await run(page, [[2 * DT, { jump: true }], [1.2, NONE]]);
  const heldRise = 380 - held.minY, tapRise = 380 - tap.minY;
  console.log(`    held jump rises ${heldRise.toFixed(1)} px, tapped jump rises ${tapRise.toFixed(1)} px`);
  assert.ok(heldRise > 95 && heldRise < 110, 'held rise ' + heldRise);
  assert.ok(tapRise > 15 && tapRise < 45, 'tap rise ' + tapRise);
  assert.strictEqual(held.onGround, true);
});

test('reference: holding jump does not bounce forever (one press, one jump)', async ({ page }) => {
  await run(page, [[0.5, NONE]]);
  const r = await run(page, [[3, { jump: true }]]);
  assert.strictEqual(r.onGround, true); assert.strictEqual(r.y, 380);
});

test('reference: coyote time lets you jump just after walking off an edge', async ({ page }) => {
  // Walk right off the left ground (ends at x=330), then press jump a few frames late.
  await run(page, [[0.5, NONE]]);
  const walked = await page.evaluate((dt) => {
    const g = window.__game, p = g.state.player;
    g.state.input.right = true;
    let n = 0;
    while (p.onGround || n < 5) { g.step(dt); n++; if (n > 2000) break; }
    let late = 0;
    while (late < 3) { g.step(dt); late++; }       // 3 more frames in the air = 0.05 s
    const yBefore = p.y;
    g.state.input.jump = true; g.step(dt);
    return { vy: p.vy, yBefore, x: p.x };
  }, DT);
  assert.ok(walked.vy < -500, 'expected a jump, vy=' + walked.vy);
  // And the same press 0.2 s after the edge must NOT jump.
  await reset(page); await run(page, [[0.5, NONE]]);
  const tooLate = await page.evaluate((dt) => {
    const g = window.__game, p = g.state.player;
    g.state.input.right = true;
    let n = 0;
    while (p.onGround || n < 5) { g.step(dt); n++; if (n > 2000) break; }
    for (let i = 0; i < 12; i++) g.step(dt);        // 0.2 s
    g.state.input.jump = true; g.step(dt);
    return p.vy;
  }, DT);
  assert.ok(tooLate > 0, 'expected no jump, vy=' + tooLate);
});

test('reference: jump buffer remembers a press made just before landing', async ({ page }) => {
  await run(page, [[0.5, NONE]]);
  const r = await page.evaluate((dt) => {
    const g = window.__game, p = g.state.player, inp = g.state.input;
    inp.jump = true; g.step(dt); g.step(dt); inp.jump = false;     // short hop
    let n = 0;
    while (!(p.vy > 0 && 380 - p.y < 12) && n < 600) { g.step(dt); n++; }  // falling, close to ground
    const height = 380 - p.y;
    inp.jump = true; g.step(dt);                                    // press early, still in the air
    const inAir = !p.onGround;
    let jumped = false;
    for (let i = 0; i < 10; i++) { g.step(dt); if (p.vy < -300) jumped = true; }
    return { height, inAir, jumped };
  }, DT);
  assert.strictEqual(r.inAir, true); assert.strictEqual(r.jumped, true);
});

test('reference: walking into the wall stops you beside it', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 560; p.y = 380; });
  const r = await run(page, [[1.5, { right: true }]]);
  console.log(`    after walking into the wall: x=${r.x}, y=${r.y}`);
  assert.strictEqual(r.x, 640 - 24); assert.strictEqual(r.y, 380);
});

test('reference: jumping at the wall while holding into it does not climb it', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 560; p.y = 380; });
  await run(page, [[1, { right: true }]]);
  let r;
  for (let i = 0; i < 6; i++) r = await run(page, [[0.3, { right: true, jump: true }], [0.5, { right: true, jump: false }]]);
  assert.strictEqual(r.x, 616); assert.strictEqual(r.y, 380);
});

test('reference: one very long frame does not put you through the floor', async ({ page }) => {
  await run(page, [[0.5, NONE]]);
  const r = await page.evaluate(() => { const g = window.__game; g.step(0.5); return { y: g.state.player.y, falls: g.state.falls }; });
  assert.deepStrictEqual(r, { y: 380, falls: 0 });
});

test('reference: lands on the thin platform at full falling speed', async ({ page }) => {
  // Dropped from far above the 8 px platform (x 480-610, y 180) at maximum falling speed.
  const r = await page.evaluate((dt) => {
    const g = window.__game, p = g.state.player;
    p.x = 530; p.y = -400; p.vy = g.constants.MAX_FALL;
    for (let i = 0; i < 120; i++) g.step(dt);
    return { y: p.y, onGround: p.onGround };
  }, 1 / 30);
  assert.deepStrictEqual(r, { y: 150, onGround: true });
});

test('reference: the route up works (ground, step, ledge, thin platform)', async ({ page }) => {
  await run(page, [[0.3, NONE]]);
  const r = await page.evaluate((dt) => {
    // A simple driver: walk right, jump whenever on the ground and under a target height.
    const g = window.__game, p = g.state.player, inp = g.state.input;
    const targets = [[205, 300], [360, 220], [545, 150]];   // centre x, standing y of each platform
    const reached = [];
    for (const [tx, ty] of targets) {
      let n = 0;
      while (n++ < 900) {
        const cx = p.x + p.w / 2;
        inp.right = cx < tx - 6; inp.left = cx > tx + 6;
        inp.jump = p.onGround && p.y > ty + 1 && Math.abs(cx - tx) < 150 ? !inp.jump : (p.vy < 0);
        g.step(dt);
        if (p.onGround && Math.abs(p.y - ty) < 0.01) break;
      }
      reached.push(p.onGround && Math.abs(p.y - ty) < 0.01);
    }
    return reached;
  }, DT);
  console.log('    reached step, ledge, thin platform:', r.join(', '));
  assert.deepStrictEqual(r, [true, true, true]);
});

test('reference: falling into the pit respawns and counts a fall', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 370; p.y = 380; });
  const r = await run(page, [[2, NONE]]);
  assert.strictEqual(r.falls, 1); assert.strictEqual(r.x, 40);
});

test('reference: real keyboard works and there are no console errors', async ({ page, errors }) => {
  await page.evaluate(() => { window.__game.auto = true; });
  await page.waitForTimeout(400);
  const x0 = await page.evaluate(() => window.__game.state.player.x);
  await page.keyboard.down('ArrowRight'); await page.waitForTimeout(400); await page.keyboard.up('ArrowRight');
  const x1 = await page.evaluate(() => window.__game.state.player.x);
  assert.ok(x1 > x0 + 40, `moved from ${x0} to ${x1}`);
  await page.keyboard.down('Space'); await page.waitForTimeout(120);
  const vy = await page.evaluate(() => window.__game.state.player.y);
  await page.keyboard.up('Space');
  assert.ok(vy < 380, 'jumped, y=' + vy);
  assert.deepStrictEqual(errors, []);
});

// ---- The staged catch must really show the bug ----
test('catch file: you walk straight through the wall', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 560; p.y = 380; p.vy = 0; });
  const r = await run(page, [[1.5, { right: true }]]);
  console.log(`    catch file, after walking at the wall: x=${r.x.toFixed(1)}, y=${r.y}`);
  assert.ok(r.x > 670, 'expected to pass through the wall (x 640-670), x=' + r.x);
}, 'catch-both-axes-at-once.html');

test('catch file: touching the side of the wall while falling puts you on top of it', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 530; p.y = 380; p.vy = 0; });
  await run(page, [[0.2, NONE]]);
  const r = await run(page, [[0.6, { right: true, jump: true }], [0.3, NONE]]);
  console.log(`    catch file, after jumping at the wall: x=${r.x.toFixed(1)}, y=${r.y}`);
  assert.strictEqual(r.y, 260); assert.strictEqual(r.onGround, true);
}, 'catch-both-axes-at-once.html');

test('reference: the same jump at the wall leaves you on the ground beside it', async ({ page }) => {
  await page.evaluate(() => { const p = window.__game.state.player; p.x = 530; p.y = 380; p.vy = 0; });
  await run(page, [[0.2, NONE]]);
  const r = await run(page, [[0.6, { right: true, jump: true }], [0.6, NONE]]);
  assert.strictEqual(r.y, 380); assert.strictEqual(r.x, 616);
});

test('catch file: one very long frame drops you through the floor', async ({ page }) => {
  await run(page, [[0.5, NONE]]);
  const r = await page.evaluate(() => {
    const g = window.__game, before = g.state.falls;
    g.step(0.5);
    return g.state.falls - before;
  });
  assert.strictEqual(r, 1);
}, 'catch-both-axes-at-once.html');

test('catch file: loads without console errors', async ({ page, errors }) => {
  await page.evaluate(() => { window.__game.auto = true; });
  await page.waitForTimeout(300);
  assert.deepStrictEqual(errors, []);
}, 'catch-both-axes-at-once.html');

// A real frozen frame: block the page for 0.6 s while the game runs by itself.
const freeze = (page) => page.evaluate(async () => {
  const g = window.__game; g.auto = true;
  await new Promise((r) => setTimeout(r, 300));
  const before = g.state.falls;
  const t = Date.now(); while (Date.now() - t < 600) { /* busy */ }
  await new Promise((r) => setTimeout(r, 300));
  return { fell: g.state.falls - before, y: g.state.player.y };
});
test('reference: a real 0.6 s freeze leaves you standing', async ({ page }) => {
  assert.deepStrictEqual(await freeze(page), { fell: 0, y: 380 });
});
test('catch file: a real 0.6 s freeze drops you through the floor', async ({ page }) => {
  const r = await freeze(page);
  assert.ok(r.fell >= 1, 'falls counted: ' + r.fell);
}, 'catch-both-axes-at-once.html');

(async () => {
  // test(name, fn, file) - the optional third argument picks the page.
  const browser = await chromium.launch();
  let failed = 0;
  for (const [name, fn] of tests) {
    const file = tests.files.get(fn) || 'moss-hopper.html';
    const ctx = await open(browser, file);
    try { await fn(ctx); console.log('ok   ' + name); }
    catch (e) { failed++; console.log('FAIL ' + name + '\n     ' + e.message); }
    await ctx.page.close();
  }
  await browser.close();
  console.log(`\n${tests.length - failed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
