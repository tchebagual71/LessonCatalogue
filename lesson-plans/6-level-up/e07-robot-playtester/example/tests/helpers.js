// Shared setup for the test scripts: open the game in a browser we control.
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const EXAMPLE_DIR = path.join(__dirname, '..');

function gameUrl(file) {
  return pathToFileURL(path.join(EXAMPLE_DIR, file || 'game.html')).href;
}

// Opens the game and collects anything the page complains about.
// Set HEADED=1 to watch the browser window; SLOWMO=100 to slow each action down.
async function openGame(file) {
  const browser = await chromium.launch({
    headless: !process.env.HEADED,
    slowMo: Number(process.env.SLOWMO || 0)
  });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const problems = [];
  page.on('console', msg => { if (msg.type() === 'error') problems.push('console error: ' + msg.text()); });
  page.on('pageerror', err => problems.push('page error: ' + err.message));
  await page.goto(gameUrl(file));
  await page.waitForFunction(() => window.__game !== undefined);
  return { browser, page, problems };
}

module.exports = { EXAMPLE_DIR, gameUrl, openGame };
