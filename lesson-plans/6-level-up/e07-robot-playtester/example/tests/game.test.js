// The robot playtester. Run from the example folder with:  node --test
// (GAME=game-buggy.html node --test  runs the same tests against the buggy copy.)
//
// Every test pauses the live game and then moves it forward one step at a time
// with __game.step(). No test waits for real time to pass.
const { test, before, after, beforeEach } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { EXAMPLE_DIR, openGame } = require('./helpers');

const SHOTS = path.join(EXAMPLE_DIR, 'shots');
let browser, page, problems;

before(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  ({ browser, page, problems } = await openGame(process.env.GAME || 'game.html'));
});

after(async () => {
  await browser.close();
});

beforeEach(async () => {
  await page.evaluate(() => { window.__game.pause(); window.__game.reset(7); });
});

const getState = () => page.evaluate(() => window.__game.getState());
const step = (n) => page.evaluate((k) => window.__game.step(k), n);

test('a new game starts with score 0, 3 lives, robot in the middle', async () => {
  const s = await getState();
  assert.equal(s.score, 0);
  assert.equal(s.lives, 3);
  assert.equal(s.over, false);
  assert.deepEqual(s.player, { x: 4, y: 3 });
  assert.equal(await page.textContent('#score'), '0');
  assert.equal(await page.textContent('#lives'), '♥♥♥');
  await page.screenshot({ path: path.join(SHOTS, '01-start.png') });
});

test('the real arrow keys move the robot one cell per step', async () => {
  await page.keyboard.down('ArrowRight');
  let s = await step(1);
  assert.deepEqual(s.player, { x: 5, y: 3 });
  s = await step(2);
  assert.deepEqual(s.player, { x: 7, y: 3 }, 'holding the key keeps moving');
  await page.keyboard.up('ArrowRight');
  s = await step(1);
  assert.deepEqual(s.player, { x: 7, y: 3 }, 'releasing the key stops');
});

test('the robot cannot leave the yard', async () => {
  for (let i = 0; i < 20; i++) {
    await page.evaluate(() => window.__game.input('left'));
    await step(1);
  }
  const s = await getState();
  assert.equal(s.player.x, 0);
});

test('walking onto the battery scores 10 and a new battery appears', async () => {
  // A tiny bot: read the state, step toward the battery, repeat.
  let s = await getState();
  const first = s.battery;
  for (let i = 0; i < 30 && s.score === 0 && !s.over; i++) {
    let dir = null;
    if (s.battery.x < s.player.x) dir = 'left';
    else if (s.battery.x > s.player.x) dir = 'right';
    else if (s.battery.y < s.player.y) dir = 'up';
    else if (s.battery.y > s.player.y) dir = 'down';
    await page.evaluate((d) => window.__game.input(d), dir);
    s = await step(1);
  }
  assert.equal(s.score, 10);
  assert.notDeepEqual(s.battery, s.player, 'the new battery is somewhere else');
  assert.equal(await page.textContent('#score'), '10');
  assert.ok(first, 'there was a battery to begin with');
});

test('standing still loses lives one at a time, then the game is over', async () => {
  let s = await getState();
  let lastLives = s.lives;
  const seen = [s.lives];
  for (let i = 0; i < 3000 && !s.over; i++) {
    s = await step(1);
    assert.ok(s.lives === lastLives || s.lives === lastLives - 1, 'lives only drop by one');
    assert.ok(s.lives >= 0, 'lives never go below zero');
    if (s.lives !== lastLives) seen.push(s.lives);
    lastLives = s.lives;
  }
  assert.deepEqual(seen, [3, 2, 1, 0]);
  assert.equal(s.over, true);
  assert.equal(await page.textContent('#lives'), '');
  await page.screenshot({ path: path.join(SHOTS, '02-game-over.png') });

  // Game over means frozen: more steps change nothing.
  const frozen = await step(25);
  assert.deepEqual(frozen, s);
});

test('R restarts after game over', async () => {
  let s = await getState();
  for (let i = 0; i < 3000 && !s.over; i++) s = await step(1);
  assert.equal(s.over, true);
  await page.keyboard.press('r');
  s = await getState();
  assert.equal(s.over, false);
  assert.equal(s.lives, 3);
  assert.equal(s.score, 0);
  assert.equal(s.tick, 0);
});

test('same seed, same game', async () => {
  const play = async () => {
    await page.evaluate(() => window.__game.reset(1234));
    const moves = ['left', 'up', null, 'right', 'down', 'down', null, 'left'];
    for (let i = 0; i < 200; i++) {
      await page.evaluate((d) => window.__game.input(d), moves[i % moves.length]);
      await step(1);
    }
    return getState();
  };
  assert.deepEqual(await play(), await play());
});

test('the page reported no errors during any of this', async () => {
  // Runs last. The list has been collecting since the page opened.
  await step(300);
  assert.deepEqual(problems, []);
});
