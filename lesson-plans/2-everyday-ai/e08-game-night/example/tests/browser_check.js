// Optional end-to-end check in a real browser. Needs Playwright (not needed to follow
// the episode):   node tests/browser_check.js [file.html] [--screenshot]
// Plays a whole 3-team, 2-round game: right answer, wrong answer, time running out,
// scoreboards, a tie, and a file with errors that must not start a game.

const path = require("path");
const { chromium } = require("playwright");

const dir = path.resolve(__dirname, "..");
const fileName = process.argv[2] && !process.argv[2].startsWith("--") ? process.argv[2] : "trivia.html";
const wantShot = process.argv.includes("--screenshot");
const pageUrl = "file://" + path.join(dir, fileName) + "?seed=7";

let failed = 0;
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  if (!ok) failed++;
  console.log((ok ? "PASS  " : "FAIL  ") + name + (ok ? "" : "  expected " + JSON.stringify(expected) + ", got " + JSON.stringify(actual)));
}

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.clock.install();          // lets the test move the page's clock forward
  await page.goto(pageUrl);

  const text = (sel) => page.locator(sel).textContent();
  const visible = (sel) => page.locator(sel).isVisible();
  const loadPack = async (name) => {
    await page.setInputFiles("#pack-file", path.join(dir, name));
    await page.waitForFunction((n) => document.getElementById("pack-summary").textContent.startsWith(n), name);
  };
  // The file lists the right answer first, so the test can look it up there.
  const answers = {};
  for (const q of require(path.join(dir, "questions.json")).questions) answers[q.question] = q.answer;
  const rightIndex = async () => {
    const right = answers[await text("#question-text")];
    const shown = await page.locator(".choice .text").allTextContents();
    return shown.indexOf(right);
  };

  // ---- Setup
  check("Start is disabled before a file is loaded", await page.locator("#start").isDisabled(), true);
  await loadPack("questions-ai-draft.json");
  check("draft file: 3 errors listed", await page.locator("#report .errors li").count(), 3);
  check("draft file: Start stays disabled", await page.locator("#start").isDisabled(), true);
  await loadPack("questions.json");
  check("good file: summary", await text("#pack-summary"), 'questions.json ("Starter pack"): 18 questions ready.');
  check("good file: no errors, 1 warning", [await page.locator("#report .errors li").count(), await page.locator("#report .warnings li").count()], [0, 1]);
  await page.click("#add-team");
  await page.locator("#teams input").nth(0).fill("Night Owls");
  await page.locator("#teams input").nth(1).fill("Quizzy <i>Rascals</i>");
  await page.locator("#teams input").nth(2).fill("Table Three");
  await page.fill("#rounds", "9");
  check("too many rounds: Start disabled with a reason",
    [await page.locator("#start").isDisabled(), await text("#rules-note")],
    [true, "This file has enough unused questions for 6 round(s) with 3 teams."]);
  await page.fill("#rounds", "2");
  await page.fill("#seconds", "15");
  check("2 rounds, 3 teams: note", await text("#rules-note"), "6 of 18 unused questions will be asked.");
  await page.click("#start");

  // ---- Round 1
  check("question screen shows", await visible("#screen-question"), true);
  check("progress line", await text("#progress"), "Round 1 of 2 · question 1 of 6");
  check("first turn", await text("#turn"), "Night Owls, this one is yours");
  check("4 choices", await page.locator(".choice").count(), 4);
  const seenPositions = [];
  const asked = [await text("#question-text")];
  if (wantShot) { await page.clock.runFor(4000); await page.screenshot({ path: path.join(dir, "screenshot.png") }); console.log("      screenshot.png written"); }

  // Q1: Night Owls answer correctly.
  let r = await rightIndex(); seenPositions.push(r);
  await page.locator(".choice").nth(r).click();
  check("right answer: verdict", await text("#verdict"), "Correct. +10 for Night Owls.");
  check("right answer: button goes green", await page.locator(".choice.correct").count(), 1);
  await page.locator(".choice").nth((r + 1) % 4).click({ force: true }).catch(() => {});
  check("clicking again after answering changes nothing", await page.locator("#live-scores .chip").first().textContent(), "Night Owls: 10");
  await page.click("#next");

  // Q2: second team answers wrongly.
  check("second turn: name shown as plain text", await text("#turn"), "Quizzy <i>Rascals</i>, this one is yours");
  asked.push(await text("#question-text"));
  r = await rightIndex(); seenPositions.push(r);
  await page.locator(".choice").nth((r + 1) % 4).click();
  check("wrong answer: verdict names the right one", (await text("#verdict")).startsWith("Not this time. The answer was " + "ABCD"[r] + ": "), true);
  check("wrong answer: one red, one green", [await page.locator(".choice.wrong").count(), await page.locator(".choice.correct").count()], [1, 1]);
  await page.click("#next");

  // Q3: Table Three run out of time.
  asked.push(await text("#question-text"));
  r = await rightIndex(); seenPositions.push(r);
  await page.clock.runFor(14000);
  check("after 14 of 15 seconds: still open, 1 s left", [await visible("#next"), await text("#timer-text")], [false, "1 s"]);
  await page.clock.runFor(1500);
  check("after 15 seconds: time is up", (await text("#verdict")).startsWith("Time is up. The answer was "), true);
  check("last question of the round: button says Show scores", await text("#next"), "Show scores");
  await page.click("#next");

  // ---- Scoreboard after round 1
  check("scoreboard title", await text("#scores-title"), "After round 1 of 2");
  check("scoreboard rows (place, team, correct, points)",
    await page.locator("#scores-body tr").evaluateAll((rows) => rows.map((r) => Array.from(r.cells).map((c) => c.textContent).join(" | "))),
    ["1 | Night Owls | 1 | 10", "2 | Quizzy <i>Rascals</i> | 0 | 0", "2 | Table Three | 0 | 0"]);
  check("no winner line between rounds", await visible("#winner"), false);
  await page.click("#continue");

  // ---- Round 2: Night Owls wrong, the Rascals right, Table Three right.
  check("round 2 progress", await text("#progress"), "Round 2 of 2 · question 4 of 6");
  for (const correct of [false, true, true]) {
    asked.push(await text("#question-text"));
    r = await rightIndex(); seenPositions.push(r);
    await page.locator(".choice").nth(correct ? r : (r + 2) % 4).click();
    await page.click("#next");
  }
  check("6 different questions were asked", new Set(asked).size, 6);
  check("final title", await text("#scores-title"), "Final scores");
  check("three-way tie is announced", await text("#winner"), "It is a tie between Night Owls, Quizzy <i>Rascals</i> and Table Three.");
  console.log("      right answer was in position: " + seenPositions.map((p) => "ABCD"[p]).join(" "));
  check("the right answer was not in the same position all 6 times", new Set(seenPositions).size > 1, true);

  // ---- New game uses the questions that are left
  await page.click("#continue");
  check("back on setup, team names kept", await page.locator("#teams input").nth(0).inputValue(), "Night Owls");
  check("unused questions counted down", await text("#rules-note"), "6 of 12 unused questions will be asked.");
  await page.fill("#rounds", "5");
  check("only 4 rounds left", await text("#rules-note"), "This file has enough unused questions for 4 round(s) with 3 teams.");

  check("no console errors", errors, []);
  await browser.close();
  console.log("\n" + (failed === 0 ? "All browser checks passed." : failed + " browser check(s) FAILED."));
  process.exit(failed === 0 ? 0 : 1);
})();
