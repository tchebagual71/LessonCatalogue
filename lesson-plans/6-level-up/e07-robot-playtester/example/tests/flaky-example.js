// STAGED for S6E07: the flaky way to test a game. Do not copy this.
//
// It lets the live game run, sleeps, and hopes the right number of steps
// happened. The game takes one step every 140 ms, so 5 steps "should" take
// 700 ms. What you actually get depends on when the browser drew its first
// frame and how busy the computer is.
//
//   node tests/flaky-example.js          20 attempts, sleeping 720 ms each
//   node tests/flaky-example.js 700      sleep exactly 700 ms
//   node tests/flaky-example.js 750 40   sleep 750 ms, 40 attempts
const { openGame } = require('./helpers');

const SLEEP_MS = Number(process.argv[2] || 720);
const ATTEMPTS = Number(process.argv[3] || 20);

(async () => {
  const { browser, page } = await openGame('game.html');
  const started = Date.now();
  let passed = 0;
  const seenTicks = [];

  for (let i = 0; i < ATTEMPTS; i++) {
    await page.evaluate(() => { window.__game.reset(7); window.__game.resume(); });
    await page.waitForTimeout(SLEEP_MS);                  // sleep and hope
    const s = await page.evaluate(() => window.__game.getState());
    seenTicks.push(s.tick);
    if (s.tick === 5) passed++;                           // "that is 5 steps"
  }

  console.log('slept ' + SLEEP_MS + ' ms, expected tick 5, saw: ' + seenTicks.join(' '));
  console.log(passed + ' of ' + ATTEMPTS + ' attempts passed, ' +
    ((Date.now() - started) / 1000).toFixed(1) + ' s of waiting');
  await browser.close();
  process.exit(passed === ATTEMPTS ? 0 : 1);
})();
