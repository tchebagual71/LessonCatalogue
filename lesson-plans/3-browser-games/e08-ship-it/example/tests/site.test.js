// Run from the example folder:  node tests/site.test.js
// Needs Node and the "playwright" package with its Chromium browser.
//
// It starts a small web server on this computer that serves the example folder, so the
// site lives at /moss-hopper-site/ : an address with a folder name in it, the same shape
// a GitHub Pages project site has. File names are matched exactly, capitals included.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const EXAMPLE = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript',
                '.svg': 'image/svg+xml', '.json': 'application/json', '.md': 'text/plain' };

// Exact-case lookup, so this behaves like a web host even on Windows or macOS.
function exactPath(root, urlPath) {
  let at = root;
  for (const part of decodeURIComponent(urlPath).split('/').filter(Boolean)) {
    if (part === '..' || !fs.existsSync(at) || !fs.readdirSync(at).includes(part)) return null;
    at = path.join(at, part);
  }
  if (fs.statSync(at).isDirectory()) {
    if (!fs.readdirSync(at).includes('index.html')) return null;
    at = path.join(at, 'index.html');
  }
  return at;
}

function serve(root) {
  const server = http.createServer((req, res) => {
    const file = exactPath(root, req.url.split('?')[0]);
    if (!file) { res.writeHead(404); res.end('not found'); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

async function load(browser, url, options = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1, ...options });
  const page = await context.newPage();
  const errors = [], failed = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('response', (r) => { if (r.status() >= 400) failed.push(r.status() + ' ' + new URL(r.url()).pathname); });
  page.on('requestfailed', (r) => failed.push('failed ' + r.url().replace(/^file:\/\/.*example/, 'file:...')));
  await page.goto(url);
  await page.waitForTimeout(300);
  return { page, errors, failed, context };
}
const hasGame = (page) => page.evaluate(() => typeof window.__game === 'object');

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

test('good site, opened as a file (double-click): game runs, nothing missing', async ({ browser }) => {
  const { page, errors, failed } = await load(browser, 'file://' + path.join(EXAMPLE, 'moss-hopper-site', 'index.html'));
  assert.strictEqual(await hasGame(page), true);
  assert.deepStrictEqual([errors, failed], [[], []]);
});

test('good site, served under a folder name like a project site: game runs, nothing missing', async ({ browser, base }) => {
  const { page, errors, failed } = await load(browser, base + '/moss-hopper-site/');
  assert.strictEqual(await hasGame(page), true);
  assert.deepStrictEqual([errors, failed], [[], []]);
  assert.strictEqual(await page.evaluate(() => document.querySelector('header img').naturalWidth > 0), true);
  await page.click('#menu button >> nth=0');
  await page.keyboard.down('ArrowRight'); await page.waitForTimeout(300); await page.keyboard.up('ArrowRight');
  assert.ok(await page.evaluate(() => window.__game.state.player.x) > 60);
  await page.screenshot({ path: path.join(EXAMPLE, 'screenshot.png') });
});

test('good site: a robot finishes level 1 (the split into files did not break the game)', async ({ browser, base }) => {
  const { page } = await load(browser, base + '/moss-hopper-site/');
  const won = await page.evaluate(() => {
    const g = window.__game, s = g.state, p = s.player, inp = s.input;
    g.auto = false; g.loadLevel(0);
    let lastX = -1;
    for (let i = 0; i < 1200 && s.mode === 'play'; i++) {
      inp.right = true;
      const nearEdge = p.x + p.w / 2 >= 298 && p.x < 330;
      const stuck = p.onGround && Math.abs(p.x - lastX) < 0.01;
      lastX = p.x;
      inp.jump = p.onGround ? ((nearEdge || stuck) && !inp.jump) : p.vy < 0;
      g.step(1 / 60);
    }
    return s.mode === 'won';
  });
  assert.strictEqual(won, true);
});

test('good site on a phone-sized touch screen: fits, touch buttons show and work', async ({ browser, base }) => {
  for (const viewport of [{ width: 390, height: 844 }, { width: 844, height: 390 }]) {
    const { page, errors, failed, context } = await load(browser, base + '/moss-hopper-site/',
      { viewport, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
    assert.strictEqual(await page.isVisible('#touch'), true, 'touch buttons visible');
    assert.strictEqual(await page.isVisible('.keys-help'), false);
    const fit = await page.evaluate(() => {
      const c = document.getElementById('game').getBoundingClientRect();
      const t = document.getElementById('touch').getBoundingClientRect();
      return { canvasW: Math.round(c.width), canvasH: Math.round(c.height), right: c.right, touchBottom: t.bottom,
               sideScroll: document.documentElement.scrollWidth > innerWidth, w: innerWidth, h: innerHeight };
    });
    console.log(`    ${viewport.width}x${viewport.height}: canvas ${fit.canvasW}x${fit.canvasH}, buttons end at y=${Math.round(fit.touchBottom)}`);
    assert.ok(fit.right <= fit.w + 0.5 && !fit.sideScroll, 'no sideways scrolling');
    assert.ok(fit.touchBottom <= fit.h + 0.5, 'buttons are on screen');
    await page.tap('#menu button >> nth=0');
    assert.strictEqual(await page.evaluate(() => window.__game.state.mode), 'play');
    await page.waitForTimeout(300);
    const x0 = await page.evaluate(() => window.__game.state.player.x);
    await page.dispatchEvent('#touch [data-key=right]', 'pointerdown');
    await page.waitForTimeout(300);
    await page.dispatchEvent('#touch [data-key=right]', 'pointerup');
    const x1 = await page.evaluate(() => window.__game.state.player.x);
    assert.ok(x1 > x0 + 30, `moved from ${x0} to ${x1}`);
    await page.waitForTimeout(100);
    assert.strictEqual(await page.evaluate(() => window.__game.state.player.x), x1, 'stops on release');
    await page.dispatchEvent('#touch [data-key=jump]', 'pointerdown');
    await page.waitForTimeout(120);
    assert.ok(await page.evaluate(() => window.__game.state.player.y) < 380, 'jumped');
    await page.dispatchEvent('#touch [data-key=jump]', 'pointerup');
    if (viewport.width < viewport.height) await page.screenshot({ path: path.join(EXAMPLE, 'screenshot-phone.png') });
    assert.deepStrictEqual([errors, failed], [[], []]);
    await context.close();
  }
});

test('good site on a desktop: touch buttons are hidden', async ({ browser, base }) => {
  const { page } = await load(browser, base + '/moss-hopper-site/');
  assert.strictEqual(await page.isVisible('#touch'), false);
  assert.strictEqual(await page.isVisible('.keys-help'), true);
});

// ---- The staged catch must really show the problem ----
test('catch site under a folder name: the script and the icon are 404, there is no game', async ({ browser, base }) => {
  const { page, failed } = await load(browser, base + '/catch-broken-paths/');
  console.log('    ' + failed.join(' | '));
  assert.ok(failed.includes('404 /js/game.js'));
  assert.ok(failed.includes('404 /catch-broken-paths/img/Icon.svg'));
  assert.strictEqual(await hasGame(page), false);
  assert.strictEqual(await page.$$eval('#menu button', (b) => b.length), 0);
  await page.screenshot({ path: path.join(EXAMPLE, 'screenshot-catch.png') });
});

test('catch site served from its own folder (a local preview server): the slash path works, which is why it gets missed', async ({ browser }) => {
  const own = await serve(path.join(EXAMPLE, 'catch-broken-paths'));
  const { page, failed } = await load(browser, `http://127.0.0.1:${own.address().port}/`);
  console.log('    ' + failed.join(' | '));
  assert.strictEqual(await hasGame(page), true);
  assert.deepStrictEqual(failed, ['404 /img/Icon.svg']);   // exact-case server; Windows/macOS would find it
  own.close();
});

test('catch site opened as a file: the slash path fails at once', async ({ browser }) => {
  const { page } = await load(browser, 'file://' + path.join(EXAMPLE, 'catch-broken-paths', 'index.html'));
  assert.strictEqual(await hasGame(page), false);
});

(async () => {
  const browser = await chromium.launch();
  const server = await serve(EXAMPLE);
  const base = `http://127.0.0.1:${server.address().port}`;
  let failedCount = 0;
  for (const [name, fn] of tests) {
    try { await fn({ browser, base }); console.log('ok   ' + name); }
    catch (e) { failedCount++; console.log('FAIL ' + name + '\n     ' + e.message); }
  }
  await browser.close(); server.close();
  console.log(`\n${tests.length - failedCount} passed, ${failedCount} failed`);
  process.exit(failedCount ? 1 : 0);
})();
