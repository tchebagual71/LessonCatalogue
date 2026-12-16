// Optional end-to-end check in a real browser. Needs Playwright (not needed to follow
// the episode):   node tests/browser_check.js [file.html]
// Runs the page in the Los Angeles time zone with the test clock (?now=) and clicks
// through the main jobs: add, tick, reload, evening view, missed day, export, import.

const path = require("path");
const fs = require("fs");
const os = require("os");
const { chromium } = require("playwright");

const fileName = process.argv[2] || "habit-tracker.html";
const pageUrl = "file://" + path.resolve(__dirname, "..", fileName);
const sample = path.resolve(__dirname, "..", "sample-backup.json");

let failed = 0;
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  if (!ok) failed++;
  console.log((ok ? "PASS  " : "FAIL  ") + name + (ok ? "" : "  expected " + JSON.stringify(expected) + ", got " + JSON.stringify(actual)));
}

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1,
    timezoneId: "America/Los_Angeles", acceptDownloads: true
  });
  const page = await context.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));

  // Give the browser a moment to write localStorage to disk before leaving the page.
  // Without this the next page load can, now and then, start before the write lands.
  const go = async (url) => { await page.waitForTimeout(500); await page.goto(url); };
  const streak = () => page.locator(".habit .current b").first().textContent();
  const best = () => page.locator(".habit .best b").first().textContent();
  const pressed = () => page.locator(".habit .tick").first().getAttribute("aria-pressed");

  // Morning of 10 March: add a habit and tick it.
  await go(pageUrl + "?now=2026-03-10T08:00");
  check("starts empty", await page.locator("#empty").isVisible(), true);
  await page.fill("#new-name", "Read <b>10</b> pages");
  await page.click("#add-form button");
  check("habit name is shown as plain text, not HTML", await page.locator(".habit-name").textContent(), "Read <b>10</b> pages");
  check("30 cells in the grid", await page.locator(".habit .cell").count(), 30);
  await page.click(".habit .tick");
  check("after ticking: streak 1", await streak(), "1");

  // Same day, 8:30 in the evening (already 11 March in UTC).
  await go(pageUrl + "?now=2026-03-10T20:30");
  check("evening of the same day: still ticked", await pressed(), "true");
  check("evening of the same day: streak 1", await streak(), "1");

  // Next morning: not ticked yet, streak still alive.
  await go(pageUrl + "?now=2026-03-11T09:00");
  check("next morning: not ticked yet", await pressed(), "false");
  check("next morning: streak still 1", await streak(), "1");
  await page.click(".habit .tick");
  check("ticked on day 2: streak 2", await streak(), "2");

  // Two days later with nothing ticked in between: the streak is over.
  await go(pageUrl + "?now=2026-03-13T09:00");
  check("after a missed day: streak 0", await streak(), "0");
  check("after a missed day: best is still 2", await best(), "2");

  // Fill in the missed day from the grid.
  await page.click('.habit .cell[data-day="2026-03-12"]');
  check("missed day filled in from the grid: streak 3 (10th, 11th, 12th; today pending)", await streak(), "3");

  // Export, wipe, import.
  const [download] = await Promise.all([page.waitForEvent("download"), page.click("#export-btn")]);
  const saved = path.join(os.tmpdir(), "habit-export-" + Date.now() + ".json");
  await download.saveAs(saved);
  const exported = JSON.parse(fs.readFileSync(saved, "utf8"));
  check("export file name", download.suggestedFilename(), "habits-2026-03-13.json");
  check("export holds the ticked days", exported.habits[0].done, ["2026-03-10", "2026-03-11", "2026-03-12"]);

  const bad = path.join(os.tmpdir(), "habit-bad-" + Date.now() + ".json");
  fs.writeFileSync(bad, '{"habits":[{"name":"x","done":["yesterday"]}]}');
  await page.setInputFiles("#import-file", bad);
  await page.waitForFunction(() => document.getElementById("status").textContent !== "");
  check("bad import is refused and says so", (await page.locator("#status").textContent()).startsWith("Nothing was changed."), true);
  check("bad import left the habit alone", await page.locator(".habit").count(), 1);

  await page.setInputFiles("#import-file", sample);
  await page.waitForSelector("#import-confirm:not([hidden])");
  await page.click("#import-no");
  check("import cancelled: still 1 habit", await page.locator(".habit").count(), 1);
  await page.setInputFiles("#import-file", sample);
  await page.waitForSelector("#import-confirm:not([hidden])");
  await page.click("#import-yes");
  check("import replaced the list: 3 habits", await page.locator(".habit").count(), 3);

  // Sample data at its own date, and the screenshot.
  await go(pageUrl + "?now=2026-03-10T18:00");
  const streaks = await page.locator(".habit .current b").allTextContents();
  const bests = await page.locator(".habit .best b").allTextContents();
  check("sample data current streaks", streaks, ["12", "3", "5"]);
  check("sample data best streaks", bests, ["12", "6", "5"]);
  if (process.argv[3] === "--screenshot") {
    await page.screenshot({ path: path.resolve(__dirname, "..", "screenshot.png") });
    console.log("      screenshot.png written");
  }

  // Remove needs two clicks.
  await page.click(".habit .remove");
  check("one click on Remove does not remove", await page.locator(".habit").count(), 3);
  await page.click(".habit .remove");
  check("second click removes", await page.locator(".habit").count(), 2);
  await page.waitForTimeout(500);
  await page.reload();
  check("still 2 habits after reload", await page.locator(".habit").count(), 2);

  check("no console errors", errors, []);
  await browser.close();
  console.log("\n" + (failed === 0 ? "All browser checks passed." : failed + " browser check(s) FAILED."));
  process.exit(failed === 0 ? 0 : 1);
})();
