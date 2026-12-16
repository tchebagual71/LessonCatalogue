// Monkey bot: plays the game with random inputs over many seeded runs and
// reports anything that looks broken.
//
//   node monkey.js game.html                  200 runs of the good game
//   node monkey.js game-buggy.html            200 runs of the staged buggy copy
//   node monkey.js game-buggy.html --seed 41  replay one run (add HEADED=1 SLOWMO=40 to watch)
//   node monkey.js game.html --runs 1000      more runs
//
// Exit code 0 means no problems found, 1 means at least one.
const fs = require('node:fs');
const path = require('node:path');
const { EXAMPLE_DIR, openGame } = require('./tests/helpers');

const args = process.argv.slice(2);
const file = args.find(a => a.endsWith('.html')) || 'game.html';
const flag = (name, fallback) => {
  const i = args.indexOf(name);
  return i === -1 ? fallback : Number(args[i + 1]);
};
const RUNS = flag('--runs', 200);
const MAX_STEPS = flag('--steps', 600);
const ONE_SEED = flag('--seed', null);

// The bot's own seeded random numbers, so a failing run can be replayed exactly.
function makeRng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const INPUTS = ['left', 'right', 'up', 'down', null];

// Things that must be true after every step, whatever the player does.
function brokenRule(s, prev, cols, rows) {
  if (s.lives < 0) return 'lives went below zero (' + s.lives + ')';
  if (s.lives > 3) return 'lives went above 3 (' + s.lives + ')';
  if (s.over !== (s.lives === 0)) return 'over is ' + s.over + ' but lives is ' + s.lives;
  if (s.score < prev.score) return 'score went down (' + prev.score + ' to ' + s.score + ')';
  if (s.score % 10 !== 0) return 'score is not a multiple of 10 (' + s.score + ')';
  if (s.player.x < 0 || s.player.x >= cols || s.player.y < 0 || s.player.y >= rows) {
    return 'robot left the yard (' + s.player.x + ',' + s.player.y + ')';
  }
  if (s.battery.x < 0 || s.battery.x >= cols || s.battery.y < 0 || s.battery.y >= rows) {
    return 'battery outside the yard (' + s.battery.x + ',' + s.battery.y + ')';
  }
  return null;
}

async function playOneRun(page, problems, seed, size) {
  const rng = makeRng(seed);
  problems.length = 0;
  let prev = await page.evaluate((sd) => {
    window.__game.pause();
    window.__game.reset(sd);
    return window.__game.getState();
  }, seed);

  for (let n = 1; n <= MAX_STEPS; n++) {
    const dir = INPUTS[Math.floor(rng() * INPUTS.length)];
    let s;
    try {
      s = await page.evaluate((d) => {
        window.__game.input(d);
        return window.__game.step(1);
      }, dir);
    } catch (err) {
      return { seed, step: n, what: 'CRASH: ' + String(err.message).split('\n')[0] };
    }
    if (problems.length > 0) return { seed, step: n, what: problems[0] };
    const rule = brokenRule(s, prev, size.cols, size.rows);
    if (rule) return { seed, step: n, what: 'RULE BROKEN: ' + rule };
    if (s.over) break;        // a finished game is a finished run
    prev = s;
  }
  return null;
}

(async () => {
  const { browser, page, problems } = await openGame(file);
  const size = await page.evaluate(() => ({ cols: window.__game.COLS, rows: window.__game.ROWS }));
  const seeds = ONE_SEED !== null ? [ONE_SEED] : Array.from({ length: RUNS }, (_, i) => i + 1);
  const started = Date.now();
  const failures = [];

  for (const seed of seeds) {
    const failure = await playOneRun(page, problems, seed, size);
    if (failure) {
      failures.push(failure);
      console.log('seed ' + failure.seed + ', step ' + failure.step + ': ' + failure.what);
      if (failures.length === 1) {
        fs.mkdirSync(path.join(EXAMPLE_DIR, 'shots'), { recursive: true });
        const shot = path.join('shots', 'monkey-seed-' + failure.seed + '.png');
        await page.screenshot({ path: path.join(EXAMPLE_DIR, shot) });
        console.log('  screenshot: ' + shot);
        console.log('  replay:     node monkey.js ' + file + ' --seed ' + failure.seed);
      }
    }
  }

  const secs = ((Date.now() - started) / 1000).toFixed(1);
  console.log('');
  console.log(file + ': ' + seeds.length + ' run(s), up to ' + MAX_STEPS + ' steps each, ' + secs + ' s');
  console.log(failures.length === 0
    ? 'No problems found.'
    : failures.length + ' run(s) found a problem. Lowest seed: ' + failures[0].seed + '.');
  await browser.close();
  process.exit(failures.length === 0 ? 0 : 1);
})();
