// Browser tests for Star Catcher, episode 3.
// Run from the episode folder:   node --test example/tests/star-catcher.test.js
// Needs Node 18+ and Playwright with Chromium.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const GAME = pathToFileURL(path.join(__dirname, '..', 'star-catcher.html')).href;
const CATCH = pathToFileURL(path.join(__dirname, '..', 'catch-silent-audio.html')).href;

let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

async function open(url, contextOptions = {}, initScript = null) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, ...contextOptions });
  if (initScript) await context.addInitScript(initScript);
  const page = await context.newPage();
  const errors = [];
  const warnings = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text());
    if (m.type() === 'warning') warnings.push(m.text());
  });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => window.__game);
  await page.evaluate(() => {
    __game.manual = true;
    window.t = {
      noRandomStars() { __game.state.spawnTimer = -1e9; },
      catchOne() {
        const s = __game.state;
        const before = s.score;
        __game.spawnStar(s.basket.x, s.basket.y - 60);
        for (let i = 0; i < 600 && s.score === before; i++) __game.step(1 / 60);
      },
      missOne() {
        const s = __game.state;
        const before = s.lives;
        __game.spawnStar(s.basket.x < 400 ? 780 : 20, 430);
        for (let i = 0; i < 600 && s.lives === before; i++) __game.step(1 / 60);
      },
      wait(seconds) { for (let i = 0; i < Math.round(seconds * 60); i++) __game.step(1 / 60); },
      audioState() { return __game.audio.ctx ? __game.audio.ctx.state : 'none'; },
      // Listen to the game's output for a while and return the loudest sample (0 = silence).
      async loudest(ms) {
        const a = __game.audio;
        if (!a.ctx) return 0;
        if (!window.listener) { window.listener = a.ctx.createAnalyser(); a.master.connect(window.listener); }
        const buf = new Float32Array(window.listener.fftSize);
        let max = 0;
        const end = performance.now() + ms;
        while (performance.now() < end) {
          window.listener.getFloatTimeDomainData(buf);
          for (const v of buf) max = Math.max(max, Math.abs(v));
          await new Promise((r) => setTimeout(r, 10));
        }
        return max;
      },
    };
  });
  return { page, errors, warnings, context };
}

test('no AudioContext exists until the first key or click, and the console is clean', async () => {
  const { page, errors, warnings } = await open(GAME);
  await page.waitForTimeout(300);
  assert.equal(await page.evaluate(() => t.audioState()), 'none');
  assert.deepEqual(errors, []);
  assert.deepEqual(warnings, []);
  await page.close();
});

test('the first key press creates a running AudioContext and the start jingle is audible', async () => {
  const { page, errors, warnings } = await open(GAME);
  await page.keyboard.press('Space');
  const r = await page.evaluate(async () => ({
    mode: __game.state.mode,
    played: __game.audio.played,
    loudest: await t.loudest(600),
    audio: t.audioState(),
  }));
  assert.equal(r.mode, 'playing');
  assert.equal(r.audio, 'running');
  assert.equal(r.played, 3);
  assert.ok(r.loudest > 0.05, `loudest sample was ${r.loudest}`);
  assert.deepEqual(errors, []);
  assert.deepEqual(warnings, []);
  await page.close();
});

test('a click also unlocks sound', async () => {
  const { page } = await open(GAME);
  const box = await page.locator('#game').boundingBox();
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
  const r = await page.evaluate(() => ({ mode: __game.state.mode, audio: t.audioState() }));
  assert.deepEqual(r, { mode: 'playing', audio: 'running' });
  await page.close();
});

test('staged catch: context made at load is suspended, silent, and the browser warns', async () => {
  const { page, warnings, errors } = await open(CATCH);
  const r = await page.evaluate(async () => ({
    audio: t.audioState(),
    played: __game.audio.played,        // the code believes it played three notes
    loudest: await t.loudest(600),
    time: __game.audio.ctx.currentTime, // the audio clock has not started
  }));
  assert.deepEqual(r, { audio: 'suspended', played: 3, loudest: 0, time: 0 });
  assert.ok(warnings.some((w) => w.includes('AudioContext was not allowed to start')), warnings.join('\n'));
  assert.deepEqual(errors, []);
  await page.close();
});

test('a catch makes sparks and a note; sparks are gone within a second', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  const r = await page.evaluate(() => {
    t.noRandomStars();
    const playedBefore = __game.audio.played;
    t.catchOne();
    const s = __game.state;
    const now = { particles: s.particles.length, combo: s.combo, notes: __game.audio.played - playedBefore };
    t.catchOne();
    const combo2 = s.combo;
    t.wait(1);
    return { now, combo2, later: s.particles.length };
  });
  assert.deepEqual(r.now, { particles: 14, combo: 1, notes: 1 });
  assert.equal(r.combo2, 2);
  assert.equal(r.later, 0);
  await page.close();
});

test('a miss shakes for 0.3 seconds, plays a note and resets the combo', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  const r = await page.evaluate(() => {
    t.noRandomStars();
    t.catchOne(); t.catchOne();
    const playedBefore = __game.audio.played;
    t.missOne();
    const s = __game.state;
    // The step that sees the miss also runs 1/60 s of the shake, so round it.
    const now = { shake: Math.round(s.shake * 10) / 10, combo: s.combo, lives: s.lives, notes: __game.audio.played - playedBefore };
    t.wait(0.2);
    const mid = s.shake;
    t.wait(0.2);
    return { now, mid, end: s.shake };
  });
  assert.deepEqual(r.now, { shake: 0.3, combo: 0, lives: 2, notes: 1 });
  assert.ok(r.mid > 0 && r.mid < 0.3);
  assert.equal(r.end, 0);
  await page.close();
});

test('the shake really moves the picture, and reduce-motion turns it off', async () => {
  // Compare the canvas while shaking with the same frame when not shaking.
  async function differs(contextOptions) {
    const { page } = await open(GAME, contextOptions);
    await page.keyboard.press('Space');
    const out = await page.evaluate(async () => {
      t.noRandomStars();
      const nextFrame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      const canvas = document.getElementById('game');
      await nextFrame();
      const still = canvas.toDataURL();
      __game.state.shake = 0.3;
      await nextFrame();
      const shaking = canvas.toDataURL();
      return { moved: still !== shaking, reduced: __game.effects.reducedMotion };
    });
    await page.close();
    return out;
  }
  assert.deepEqual(await differs({}), { moved: true, reduced: false });
  // With reduce-motion the ground still flashes red, so pixels differ; check the flag
  // and that the star field did not move.
  const { page } = await open(GAME, { reducedMotion: 'reduce' });
  await page.keyboard.press('Space');
  const r = await page.evaluate(async () => {
    t.noRandomStars();
    const nextFrame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const g = document.getElementById('game').getContext('2d');
    const sky = () => Array.from(g.getImageData(0, 60, 800, 300).data).reduce((a, b) => (a * 31 + b) % 1000003, 7);
    await nextFrame();
    const still = sky();
    __game.state.shake = 0.3;
    await nextFrame();
    return { reduced: __game.effects.reducedMotion, same: still === sky() };
  });
  assert.deepEqual(r, { reduced: true, same: true });
  await page.close();
});

test('P pauses and resumes; nothing moves while paused', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  await page.evaluate(() => { t.noRandomStars(); t.catchOne(); __game.spawnStar(200, 100); });
  await page.keyboard.press('KeyP');
  const paused = await page.evaluate(() => {
    const s = __game.state;
    const before = { y: s.stars[0].y, particles: s.particles.length, py: s.particles[0].y };
    __game.input.right = true;
    const x = s.basket.x;
    t.wait(2);
    __game.input.right = false;
    return {
      mode: s.mode,
      starMoved: s.stars[0].y !== before.y,
      particlesMoved: s.particles.length !== before.particles || s.particles[0].y !== before.py,
      basketMoved: s.basket.x !== x,
    };
  });
  assert.deepEqual(paused, { mode: 'paused', starMoved: false, particlesMoved: false, basketMoved: false });

  await page.keyboard.press('KeyP');
  const resumed = await page.evaluate(() => {
    const s = __game.state;
    const y = s.stars[0].y;
    t.wait(0.1);
    return { mode: s.mode, starMoved: s.stars[0].y > y };
  });
  assert.deepEqual(resumed, { mode: 'playing', starMoved: true });

  await page.keyboard.press('Escape');
  assert.equal(await page.evaluate(() => __game.state.mode), 'paused');
  await page.keyboard.press('Space');
  assert.equal(await page.evaluate(() => __game.state.mode), 'playing');
  await page.close();
});

test('P does nothing on the title and game over screens', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('KeyP');
  assert.equal(await page.evaluate(() => __game.state.mode), 'title');
  await page.keyboard.press('Space');
  await page.evaluate(() => { t.noRandomStars(); for (let i = 0; i < 3; i++) t.missOne(); });
  await page.keyboard.press('KeyP');
  assert.equal(await page.evaluate(() => __game.state.mode), 'gameover');
  await page.close();
});

test('the on-screen pause button works with a click or tap', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  const box = await page.locator('#game').boundingBox();
  const x = box.x + box.width / 2;
  const y = box.y + box.height * (28 / 450);
  await page.mouse.click(x, y);
  assert.equal(await page.evaluate(() => __game.state.mode), 'paused');
  await page.mouse.click(x, y + 200);
  assert.equal(await page.evaluate(() => __game.state.mode), 'playing');
  await page.close();
});

test('switching to another tab pauses the game', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  await page.evaluate(() => {
    Object.defineProperty(document, 'hidden', { value: true, configurable: true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  assert.equal(await page.evaluate(() => __game.state.mode), 'paused');
  await page.close();
});

test('M mutes: catches still score but no notes are made', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  await page.keyboard.press('KeyM');
  const r = await page.evaluate(() => {
    t.noRandomStars();
    const before = __game.audio.played;
    t.catchOne(); t.missOne();
    return { muted: __game.audio.muted, notes: __game.audio.played - before, score: __game.state.score };
  });
  assert.deepEqual(r, { muted: true, notes: 0, score: 1 });
  await page.close();
});

test('restart still gives a completely fresh round, effects included', async () => {
  const { page } = await open(GAME);
  await page.keyboard.press('Space');
  const r = await page.evaluate(() => {
    t.noRandomStars();
    for (let i = 0; i < 12; i++) t.catchOne();
    __game.spawnStar(300, 40);
    for (let i = 0; i < 3; i++) t.missOne();
    const s = __game.state;
    const over = { mode: s.mode, shaking: s.shake > 0, fallSpeed: s.fallSpeed, stars: s.stars.length };
    t.wait(0.7);
    __game.pressGo();
    const n = __game.state;
    return {
      over,
      again: {
        mode: n.mode, score: n.score, lives: n.lives, stars: n.stars.length, fallSpeed: n.fallSpeed,
        spawnEvery: n.spawnEvery, combo: n.combo, particles: n.particles.length, shake: n.shake,
      },
      best: __game.best,
    };
  });
  assert.deepEqual(r.over, { mode: 'gameover', shaking: true, fallSpeed: 246, stars: 1 });
  assert.deepEqual(r.again, {
    mode: 'playing', score: 0, lives: 3, stars: 0, fallSpeed: 150,
    spawnEvery: 1, combo: 0, particles: 0, shake: 0,
  });
  assert.equal(r.best, 12);
  await page.close();
});

test('a browser with no Web Audio at all still plays the game', async () => {
  const { page, errors } = await open(GAME, {}, () => {
    delete window.AudioContext;
    delete window.webkitAudioContext;
  });
  await page.keyboard.press('Space');
  const r = await page.evaluate(() => {
    t.noRandomStars();
    t.catchOne(); t.missOne();
    return { score: __game.state.score, lives: __game.state.lives, audio: t.audioState() };
  });
  assert.deepEqual(r, { score: 1, lives: 2, audio: 'none' });
  assert.deepEqual(errors, []);
  await page.close();
});

test('ten seconds of real play with the real loop: no errors, sparks stay bounded', async () => {
  const { page, errors, warnings } = await open(GAME);
  await page.evaluate(() => { __game.manual = false; });
  await page.keyboard.press('Space');
  await page.keyboard.down('ArrowRight');
  await page.waitForTimeout(1500);
  await page.keyboard.up('ArrowRight');
  await page.keyboard.down('ArrowLeft');
  await page.waitForTimeout(3000);
  await page.keyboard.up('ArrowLeft');
  await page.waitForTimeout(5500);
  const r = await page.evaluate(() => ({ particles: __game.state.particles.length, mode: __game.state.mode }));
  assert.ok(r.particles <= 14 * 4, `particles: ${r.particles}`);
  assert.ok(['playing', 'gameover'].includes(r.mode));
  assert.deepEqual(errors, []);
  assert.deepEqual(warnings, []);
  await page.close();
});
