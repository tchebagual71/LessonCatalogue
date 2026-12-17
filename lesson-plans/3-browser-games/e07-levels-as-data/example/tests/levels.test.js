// Run from the example folder:  node tests/levels.test.js
// Needs Node and the "playwright" package with its Chromium browser.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const assert = require('assert');

const fileUrl = (name) => 'file://' + path.resolve(__dirname, '..', name);
const BAD_LEVEL = JSON.parse(fs.readFileSync(path.resolve(__dirname, '..', 'catch-unbeatable-level.json'), 'utf8'));
const DT = 1 / 60;

async function open(browser, name) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(fileUrl(name));
  return { page, errors };
}
const manual = (page) => page.evaluate(() => { window.__game.auto = false; });

// A simple robot player. It follows a list of platforms: walk toward the next one,
// jump at the edge of the one it is standing on, and jump if it gets stuck.
// Returns true if it touches the flag within the time limit.
function robotPlays(page, levelIndex, route, seconds = 40) {
  return page.evaluate(({ levelIndex, route, seconds, dt }) => {
    const g = window.__game, s = g.state, p = s.player, inp = s.input;
    if (!g.loadLevel(levelIndex)) return { won: false, why: 'level refused' };
    Object.assign(inp, { left: false, right: false, jump: false });
    const plats = s.platforms;
    const standingOn = () => plats.findIndex((q) =>
      Math.abs(q.y - (p.y + p.h)) < 0.01 && p.x + p.w > q.x && p.x < q.x + q.w);
    let lastX = p.x, stuck = 0;
    for (let t = 0; t < seconds; t += dt) {
      const on = p.onGround ? standingOn() : -1;
      const at = on < 0 ? -1 : route.lastIndexOf(on);
      let targetX = s.goal.x, want = false;
      if (on >= 0) {
        const next = at >= 0 && at < route.length - 1 ? plats[route[at + 1]] : null;
        const cur = plats[on];
        if (next) {
          targetX = next.x + next.w / 2;
          const right = targetX > p.x + p.w / 2;
          // Jump when the leading foot is about to leave the platform.
          want = right ? p.x + p.w / 2 >= cur.x + cur.w - 2 : p.x + p.w / 2 <= cur.x + 2;
          // A platform that is higher but close: jump as soon as we are near it.
          if (next.y < cur.y && Math.abs(targetX - (p.x + p.w / 2)) < next.w / 2 + 60) want = true;
        }
        if (stuck > 3) want = true;
      } else {
        targetX = s._aim !== undefined ? s._aim : targetX;   // in the air: keep the last aim
      }
      if (on >= 0) s._aim = targetX;
      const cx = p.x + p.w / 2;
      inp.right = cx < targetX - 4; inp.left = cx > targetX + 4;
      inp.jump = p.onGround ? (want && !inp.jump) : p.vy < 0;
      g.step(dt);
      stuck = (p.onGround && (inp.left || inp.right) && Math.abs(p.x - lastX) < 0.01) ? stuck + 1 : 0;
      lastX = p.x;
      if (s.mode === 'won') { delete s._aim; return { won: true, time: +t.toFixed(2), falls: s.falls }; }
    }
    delete s._aim;
    return { won: false, why: 'time ran out', falls: s.falls, x: p.x, y: p.y };
  }, { levelIndex, route, seconds, dt: DT });
}

// The best sideways distance a perfect player can clear on flat ground, found by
// trying every take-off moment (including late jumps that use coyote time).
function bestFlatGap(page) {
  return page.evaluate((dt) => {
    const g = window.__game, s = g.state, p = s.player, inp = s.input;
    const clears = (gap) => {
      const level = { name: 't', spawn: { x: 100, y: 300 }, goal: { x: 790, y: 300 },
        platforms: [{ x: 0, y: 300, w: 200, h: 20 }, { x: 200 + gap, y: 300, w: 800 - 200 - gap, h: 20 }] };
      for (let late = 0; late <= 10; late++) {
        s.platforms = level.platforms; s.spawn = level.spawn; s.goal = level.goal; s.mode = 'play';
        g.respawn(); Object.assign(inp, { left: false, right: false, jump: false });
        for (let i = 0; i < 30; i++) g.step(dt);
        inp.right = true;
        let n = 0;
        while (p.onGround && n++ < 2000) g.step(dt / 4);       // walk until just off the edge
        for (let i = 0; i < late; i++) g.step(dt / 4);
        inp.jump = true;
        const startFalls = s.falls;
        for (let i = 0; i < 600 && s.mode === 'play'; i++) {
          g.step(dt);
          if (p.onGround && p.x > 200) return true;
          if (s.falls > startFalls) break;
        }
      }
      return false;
    };
    let best = 0;
    for (let gap = 100; gap <= 400; gap += 2) if (clears(gap)) best = gap;
    return best;
  }, DT);
}

const tests = [];
tests.files = new Map();
const test = (name, fn, file) => { tests.push([name, fn]); if (file) tests.files.set(fn, file); };

test('all three built-in levels pass the validator', async ({ page }) => {
  const reports = await page.evaluate(() => window.__game.reports);
  assert.strictEqual(reports.length, 3);
  for (const r of reports) assert.deepStrictEqual(r.problems, []);
  console.log('    routes: ' + reports.map((r) => r.path.map((i) => i + 1).join('>')).join('   '));
});

test('a robot player finishes every built-in level along the validator\'s route', async ({ page }) => {
  await manual(page);
  const reports = await page.evaluate(() => window.__game.reports);
  for (let i = 0; i < reports.length; i++) {
    const r = await robotPlays(page, i, reports[i].path);
    console.log(`    level ${i + 1}: ${JSON.stringify(r)}`);
    assert.strictEqual(r.won, true);
  }
});

test('validator numbers: safe jump height and safe flat jump', async ({ page }) => {
  const r = await page.evaluate(() => {
    const g = window.__game;
    return { h: g.maxJumpHeight(), flat: g.jumpReach(0), safety: g.constants.SAFETY };
  });
  console.log(`    full jump rises ${r.h.toFixed(1)} px, flat reach ${r.flat.toFixed(1)} px, ` +
              `safe values ${Math.floor(r.h * r.safety)} and ${Math.floor(r.flat * r.safety)} px`);
  assert.ok(Math.abs(r.h - 106.78) < 0.01); assert.ok(Math.abs(r.flat - 151.56) < 0.01);
});

test('the validator is on the safe side of the real physics', async ({ page }) => {
  await manual(page);
  const best = await bestFlatGap(page);
  const safe = await page.evaluate(() => window.__game.jumpReach(0) * window.__game.constants.SAFETY);
  console.log(`    widest flat gap a perfect player clears: ${best} px; validator allows ${Math.floor(safe)} px`);
  assert.ok(best >= safe, 'validator allows more than the game can do');
  assert.ok(best < 280, 'the staged level would be possible: ' + best);
});

test('the staged level is rejected with a message that names the gap', async ({ page }) => {
  const r = await page.evaluate((lvl) => window.__game.validateLevel(lvl), BAD_LEVEL);
  console.log('    ' + r.problems.join(' | '));
  assert.strictEqual(r.ok, false);
  assert.match(r.problems[0], /cannot be reached/);
  assert.match(r.problems[0], /platform 2 to platform 3 is 280 px/);
});

test('validator catches the other common faults in generated levels', async ({ page }) => {
  const r = await page.evaluate((bad) => {
    const v = window.__game.validateLevel, copy = () => JSON.parse(JSON.stringify(window.__game.levels[1]));
    const out = {};
    let l = copy(); l.goal.y = 60; out.floatingGoal = v(l).problems;
    l = copy(); l.platforms[4].y = 80; l.goal.y = 80; out.tooHigh = v(l).problems;
    l = copy(); l.platforms[2].w = '110'; out.textNumber = v(l).problems;
    l = copy(); l.platforms[1].x = 760; out.outside = v(l).problems;
    l = copy(); l.spawn = { x: 195, y: 410 }; l.platforms[1].y = 395; out.insidePlatform = v(l).problems;
    l = copy(); delete l.platforms; out.noPlatforms = v(l).problems;
    out.notObject = v(null).problems;
    return out;
  });
  for (const [k, v] of Object.entries(r)) console.log(`    ${k}: ${v.join(' | ')}`);
  assert.match(r.floatingGoal[0], /goal is not standing/);
  assert.match(r.tooHigh[0], /px above platform/);
  assert.match(r.textNumber[0], /Platform 3 needs numbers/);
  assert.match(r.outside[0], /Platform 2 sticks out/);
  assert.match(r.insidePlatform[0], /start inside a platform/);
  assert.match(r.noPlatforms[0], /"platforms" must be a list/);
  assert.match(r.notObject[0], /not an object/);
});

test('menu: click a level, play with the keyboard, Esc returns to level select', async ({ page, errors }) => {
  const labels = await page.$$eval('#menu button', (bs) => bs.map((b) => b.textContent));
  assert.deepStrictEqual(labels, ['1. First Steps', '2. The Climb', '3. Stepping Stones']);
  await page.click('#menu button >> nth=1');
  assert.strictEqual(await page.evaluate(() => window.__game.state.mode + window.__game.state.level), 'play1');
  assert.strictEqual(await page.isVisible('#menu'), false);
  await page.waitForTimeout(300);
  const x0 = await page.evaluate(() => window.__game.state.player.x);
  await page.keyboard.down('ArrowRight'); await page.waitForTimeout(300); await page.keyboard.up('ArrowRight');
  assert.ok(await page.evaluate(() => window.__game.state.player.x) > x0 + 30);
  await page.keyboard.press('Escape');
  assert.strictEqual(await page.isVisible('#menu'), true);
  assert.deepStrictEqual(errors, []);
});

test('winning shows "Level complete" and Next level loads the next one', async ({ page, errors }) => {
  await page.click('#menu button >> nth=0');
  await page.evaluate(() => { const s = window.__game.state; s.player.x = s.goal.x - 60; s.player.y = s.goal.y - 30; });
  await page.keyboard.down('ArrowRight');
  await page.waitForFunction(() => window.__game.state.mode === 'won', null, { timeout: 5000 });
  await page.keyboard.up('ArrowRight');
  assert.strictEqual(await page.textContent('#menu h1'), 'Level complete');
  await page.click('#menu button:has-text("Next level")');
  assert.strictEqual(await page.evaluate(() => window.__game.state.mode + window.__game.state.level), 'play1');
  assert.deepStrictEqual(errors, []);
});

test('a pasted-in bad level shows as disabled with its reason; the others still work', async ({ page, errors }) => {
  // Rebuild the page with the staged level added to the JSON block, as the presenter will.
  const html = fs.readFileSync(path.resolve(__dirname, '..', 'moss-hopper.html'), 'utf8');
  const marker = '\n]\n</script>';
  assert.ok(html.includes(marker));
  await page.goto('about:blank');
  await page.setContent(html.replace(marker, ',\n' + JSON.stringify(BAD_LEVEL) + marker));
  const buttons = await page.$$eval('#menu button', (bs) => bs.map((b) => [b.textContent, b.disabled]));
  assert.deepStrictEqual(buttons[3], ['4. Sky Bridge', true]);
  assert.deepStrictEqual(buttons.slice(0, 3).map((b) => b[1]), [false, false, false]);
  assert.match(await page.textContent('#menu .problems'), /280 px/);
  assert.strictEqual(await page.evaluate(() => window.__game.loadLevel(3)), false);
  assert.deepStrictEqual(errors, []);
});

test('broken JSON (a trailing comma) is reported on the menu instead of a blank page', async ({ page, errors }) => {
  const html = fs.readFileSync(path.resolve(__dirname, '..', 'moss-hopper.html'), 'utf8');
  await page.goto('about:blank');
  await page.setContent(html.replace('\n]\n</script>', ',\n]\n</script>'));
  assert.match(await page.textContent('#menu .problems'), /not valid JSON/);
  assert.deepStrictEqual(errors, []);
});

test('the repaired Sky Bridge (one platform added in the gap) passes and the robot finishes it', async ({ page }) => {
  await manual(page);
  const fixed = JSON.parse(JSON.stringify(BAD_LEVEL));
  fixed.platforms.splice(2, 0, { x: 420, y: 350, w: 90, h: 14 });
  const report = await page.evaluate((lvl) => {
    const g = window.__game, r = g.validateLevel(lvl);
    g.levels.push(lvl); g.reports.push(r);
    return r;
  }, fixed);
  assert.deepStrictEqual(report.problems, []);
  assert.deepStrictEqual(report.path, [0, 1, 2, 3, 4]);
  const r = await robotPlays(page, 3, report.path);
  console.log('    ' + JSON.stringify(r));
  assert.strictEqual(r.won, true);
});

// ---- The staged catch must really show the problem ----
test('catch file: Sky Bridge is offered and loads, with no warning', async ({ page, errors }) => {
  const buttons = await page.$$eval('#menu button', (bs) => bs.map((b) => [b.textContent, b.disabled]));
  assert.deepStrictEqual(buttons[3], ['4. Sky Bridge', false]);
  assert.strictEqual(await page.$('#menu .problems'), null);
  await page.click('#menu button >> nth=3');
  assert.strictEqual(await page.evaluate(() => window.__game.state.mode + window.__game.state.level), 'play3');
  assert.deepStrictEqual(errors, []);
}, 'catch-no-validator.html');

test('catch file: the robot player cannot finish Sky Bridge, it keeps falling', async ({ page }) => {
  await manual(page);
  const r = await robotPlays(page, 3, [0, 1, 2, 3], 30);
  console.log('    ' + JSON.stringify(r));
  assert.strictEqual(r.won, false); assert.ok(r.falls >= 3);
}, 'catch-no-validator.html');

test('catch file: the robot still finishes levels 1 to 3 (so the robot is not the problem)', async ({ page }) => {
  await manual(page);
  const routes = [[0, 1], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4]];
  for (let i = 0; i < 3; i++) assert.strictEqual((await robotPlays(page, i, routes[i])).won, true);
}, 'catch-no-validator.html');

(async () => {
  const browser = await chromium.launch();
  let failed = 0;
  for (const [name, fn] of tests) {
    const ctx = await open(browser, tests.files.get(fn) || 'moss-hopper.html');
    try { await fn(ctx); console.log('ok   ' + name); }
    catch (e) { failed++; console.log('FAIL ' + name + '\n     ' + e.message); }
    await ctx.page.close();
  }
  await browser.close();
  console.log(`\n${tests.length - failed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
