// Checks flashcards.html in a real browser.
// Run from the example folder:  node tests/test_flashcards.js
// Needs Node and the Playwright package with its Chromium browser.
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");
const assert = require("assert");

const dir = path.resolve(__dirname, "..");
const http = require("http");
const read = name => fs.readFileSync(path.join(dir, name), "utf8");

(async () => {
  // The page is served from this computer (127.0.0.1) instead of opened as a file.
  // Opened as a file, headless Chromium lost the saved data on about 1 reload in 15
  // when this was written; served like this it never did.
  const server = http.createServer((req, res) => {
    res.setHeader("content-type", "text/html; charset=utf-8");
    res.end(read("flashcards.html"));
  }).listen(0, "127.0.0.1");
  await new Promise(r => server.on("listening", r));
  const url = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", e => errors.push(String(e)));
  page.on("dialog", d => d.accept());
  let passed = 0;
  const ok = (name) => { passed += 1; console.log("ok  " + name); };
  const text = id => page.locator("#" + id).innerText();
  const answerCard = async (gotIt) => {
    await page.keyboard.press("Space");
    await page.click(gotIt ? "#right-btn" : "#wrong-btn");
  };

  const reload = () => page.reload();

  await page.goto(url);

  // --- logic functions ---
  const parsed = await page.evaluate(t => window.FC.parseCards(t), read("cards-good.txt"));
  assert.strictEqual(parsed.cards.length, 8); assert.deepStrictEqual(parsed.problems, []);
  ok("cards-good.txt parses to 8 cards, no problems");

  const messy = await page.evaluate(() => window.FC.parseCards(
    "hello\nA: orphan\nQ: one\nA: 1\n\nQ: no answer\n\nQ: one\nA: again\nq : lower\na: fine\nA: extra\nQ:\n"));
  assert.deepStrictEqual(messy.cards.map(c => c.q), ["one", "lower"]);
  assert.strictEqual(messy.problems.length, 6);
  ok("messy text: 2 cards kept, 6 problems reported, no crash");

  const checks = await page.evaluate(() => {
    const notes = "HTTP normally uses port 80.  HTTPS normally\nuses port 443.";
    const c = s => window.FC.checkCard({ q: "q", a: "a", s }, notes);
    return [c("https normally uses port 443."), c("“HTTPS normally uses port 443”"), c("HTTPS uses port 443"), c(""),
            window.FC.checkCard({ q: "q", a: "a", s: "x" }, "  ")];
  });
  assert.deepStrictEqual(checks, ["ok", "ok", "not-in-notes", "no-source", "no-notes"]);
  ok("source check: exact sentence ok, reworded sentence flagged");

  const sched = await page.evaluate(() => {
    const cards = ["a", "b", "c", "d", "e"].map(q => ({ q, a: "x", s: "" }));
    const stats = {};
    let queue = window.FC.orderForRound(cards, stats);
    queue = window.FC.answer(queue, stats, false);            // miss a
    const afterMiss = queue.map(c => c.q).join("");
    queue = window.FC.answer(queue, stats, true);             // b right
    const short = window.FC.answer([cards[0], cards[1]], {}, false).map(c => c.q).join("");
    const next = window.FC.orderForRound(cards, { a: { streak: 2 }, b: { streak: 0 }, c: { streak: 1 } }).map(c => c.q).join("");
    return { afterMiss, afterRight: queue.map(c => c.q).join(""), short, next, stats };
  });
  assert.strictEqual(sched.afterMiss, "bcdae");
  assert.strictEqual(sched.afterRight, "cdae");
  assert.strictEqual(sched.short, "ba");
  assert.strictEqual(sched.next, "bdeca");
  assert.deepStrictEqual(sched.stats.a, { right: 0, wrong: 1, streak: 0 });
  ok("a missed card comes back after 3 others; next round starts with the weakest cards");

  // --- sample deck, a full round ---
  await page.click("#sample-btn");
  assert.match(await text("summary"), /^4 cards read\. 4 ready for the quiz\./);
  assert.strictEqual(await text("start-btn"), "Start quiz (4 cards)");
  await page.click("#start-btn");
  assert.strictEqual(await text("q"), "Which port does HTTPS normally use?");
  assert.ok(await page.locator("#answer-block").isHidden());
  await page.keyboard.press("1");                              // ignored before the answer is shown
  assert.strictEqual(await text("q"), "Which port does HTTPS normally use?");
  await page.keyboard.press("Space");
  assert.strictEqual(await text("a"), "443");
  await page.keyboard.press("1");
  assert.strictEqual(await text("q"), "Which request method sends data to the server?");
  await answerCard(false);                                     // miss POST
  await answerCard(true);                                      // 404
  await answerCard(true);                                      // 500
  assert.strictEqual(await text("q"), "Which request method sends data to the server?");
  assert.match(await text("progress"), /^3 of 4 done this round\. Missed so far: 1\. Cards left in the pile: 1\./);
  await answerCard(true);
  assert.match(await text("done-text"), /^4 cards\. You missed 1 time;/);
  ok("sample round: missed card returns, round ends with the right count");

  // --- progress survives a reload ---
  await reload();
  const rows = await page.locator("#review tbody tr").allInnerTexts();
  assert.strictEqual(rows.length, 4);
  assert.match(rows[1], /1 \/ 1$/); assert.match(rows[0], /1 \/ 0$/);
  await page.click("#start-btn");
  assert.strictEqual(await text("q"), "Which port does HTTPS normally use?");   // all streaks are 1 now: file order
  await answerCard(false);
  await reload();
  await page.click("#start-btn");
  assert.strictEqual(await text("q"), "Which port does HTTPS normally use?");   // streak 0: first
  await answerCard(true);
  assert.strictEqual(await text("q"), "Which request method sends data to the server?");
  ok("progress is saved: counts and order survive closing the page");

  // --- reset ---
  await page.click("#tab-cards");
  await page.click("#reset-btn");
  assert.ok((await page.locator("#review tbody tr").allInnerTexts()).every(r => /new$/.test(r)));
  ok("reset clears the counts and keeps the cards");

  // --- the staged AI answer, checked against the notes ---
  await page.setInputFiles("#notes-file", path.join(dir, "notes.txt"));
  await page.setInputFiles("#cards-file", path.join(dir, "cards-from-ai-staged.txt"));
  await page.waitForFunction(() => document.querySelectorAll("#review tbody tr").length === 9);
  assert.match(await text("summary"), /^9 cards read\. 8 ready for the quiz, 1 held back/);
  const staged = await page.locator("#review tbody tr").allInnerTexts();
  assert.match(staged[8], /503/); assert.match(staged[8], /NOT in notes/);
  assert.match(staged[2], /Which port does HTTPS normally use\?\s+80\s+HTTP normally uses port 80\.\s+found in notes/);
  assert.strictEqual(await page.locator("#review tbody tr.held").count(), 1);
  ok("staged AI cards: invented source is held back; the wrong answer (port 80) is NOT flagged, you must read it");
  await page.screenshot({ path: path.join(dir, "screenshot-catch.png") });

  await page.setInputFiles("#cards-file", path.join(dir, "cards-good.txt"));
  await page.waitForFunction(() => document.querySelectorAll("#review tbody tr").length === 8);
  assert.match(await text("summary"), /^8 cards read\. 8 ready for the quiz\./);
  ok("cards-good.txt against notes.txt: all 8 sources found");

  // 8 cards: a missed card comes back after exactly 3 others
  await page.click("#start-btn");
  await answerCard(true);
  const missed = await text("q");
  await answerCard(false);
  await answerCard(true); await answerCard(true); await answerCard(true);
  assert.strictEqual(await text("q"), missed);
  ok("with 8 cards the missed card is back after 3 others");
  await page.keyboard.press("Space");
  await page.screenshot({ path: path.join(dir, "screenshot.png") });

  // --- inputs chosen to break it ---
  await page.click("#tab-cards");
  await page.fill("#cards-text", "just some notes pasted in the wrong box\nwith no cards at all");
  await page.click("#load-btn");
  assert.strictEqual(await page.locator("#problems li").count(), 2);
  assert.ok(await page.locator("#start-btn").isDisabled());
  await page.fill("#cards-text", "Q: <img src=x onerror=alert(1)>\nA: <b>bold</b>");
  await page.fill("#notes-text", "");
  await page.click("#load-btn");
  assert.strictEqual(await page.locator("#review img, #review b").count(), 0);
  assert.match((await page.locator("#review tbody tr").allInnerTexts())[0], /<img src=x/);
  ok("wrong text gives messages, not a crash; HTML in a card is shown as text");

  await page.evaluate(k => localStorage.setItem(k, "{not json"), "flashcards.v1");
  await reload();
  await page.click("#sample-btn");
  assert.match(await text("summary"), /^4 cards read/);
  ok("damaged saved data: the page still starts");

  assert.deepStrictEqual(errors, []);
  ok("no console errors");
  await browser.close();
  server.close();
  console.log(`\n${passed} checks passed`);
})().catch(e => { console.error("FAILED:", e.message); process.exit(1); });
