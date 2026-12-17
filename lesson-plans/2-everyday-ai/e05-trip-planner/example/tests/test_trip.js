// Checks trip.html in a real browser.
// Run from the example folder:  node tests/test_trip.js
// Needs Node and the Playwright package with its Chromium browser.
const { chromium } = require("playwright");
const http = require("http");
const path = require("path");
const fs = require("fs");
const assert = require("assert");

const dir = path.resolve(__dirname, "..");
const read = name => fs.readFileSync(path.join(dir, name), "utf8");

(async () => {
  // Served from this computer (127.0.0.1): saved data is more dependable there than
  // for a page opened as a file in headless Chromium.
  const server = http.createServer((req, res) => {
    res.setHeader("content-type", "text/html; charset=utf-8");
    res.end(read("trip.html"));
  }).listen(0, "127.0.0.1");
  await new Promise(r => server.on("listening", r));
  const url = `http://127.0.0.1:${server.address().port}/`;

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", e => errors.push(String(e)));
  page.on("dialog", d => d.accept());
  let passed = 0;
  const ok = name => { passed += 1; console.log("ok  " + name); };
  const status = () => page.locator("#status").innerText();
  const problems = sel => page.locator(sel + " li").allInnerTexts();
  const load = async name => { await page.fill("#plan-text", read(name)); await page.click("#check-btn"); };

  await page.goto(url);

  // --- logic ---
  const logic = await page.evaluate(() => {
    const T = window.TRIP;
    const messy = T.parsePlan("09:00 | Early | 30 | 0 | ? | 5\n**Day 1:**\nnot a stop\n25:00 | A | 30 | 0 | ? | 5\n" +
      "09:00 | B | zero | 0 | ? | 5\n09:00 | C | 30 | cheap | ? | 5\n09:00 | D | 30 | 2 | nine to five | 5\n" +
      "09:00 | E | 30 | ? | ? | ?\n10:00 | F | 30 | free | 9:00-17:00 | 10\n");
    return {
      t: [T.toMinutes("09:30"), T.toMinutes("9:05"), T.toMinutes("24:00"), T.toMinutes("9.30"), T.toClock(605)],
      messyStops: messy.days[0].stops.map(s => [s.place, s.priceKnown, s.hoursKnown, s.travelKnown, s.price]),
      messyProblems: messy.problems.length,
      pack: [T.packingList(2, "wet").includes("2 extra pairs of socks"), T.packingList(2, "mild").includes("Laundry bag"),
             T.packingList(5, "cold").includes("Laundry bag"), T.packingList(3, "hot")[2]],
      prompt: T.buildPrompt({ town: "Tidewick", days: 2, pace: "steady", budget: 40, weather: "mild", musts: ["Gull Rock Lighthouse"] }),
    };
  });
  assert.deepStrictEqual(logic.t, [570, 545, null, null, "10:05"]);
  assert.deepStrictEqual(logic.messyStops, [["E", false, false, false, null], ["F", true, true, true, 0]]);
  assert.strictEqual(logic.messyProblems, 6);
  assert.deepStrictEqual(logic.pack, [true, false, true, "4 pairs of socks"]);
  assert.match(logic.prompt, /2-day visit to Tidewick/); assert.match(logic.prompt, /no more than 7 hours/);
  assert.match(logic.prompt, /write \? in its place/);
  ok("times, messy plan text (6 problems reported, 2 stops kept), packing rules, prompt text");

  // --- the staged AI plan ---
  await load("ai-plan-staged.txt");
  assert.match(await status(), /^DRAFT: do not book anything from this yet\./);
  assert.match(await status(), /0 of 28 facts checked\. 1 timing problem\. Activities cost 36 of your 40 budget\./);
  const day2 = await problems("#days-out .panel:nth-child(2) ul.problems");
  assert.deepStrictEqual(day2, ["Lantern Pier: Kelp Garden ends at 11:00 and the trip takes 25 min, so you cannot be there before 11:25. The plan says 11:10."]);
  assert.deepStrictEqual(await problems("#days-out .panel:nth-child(1) ul.problems"), []);
  assert.deepStrictEqual(await problems("#trip-problems"), []);
  assert.strictEqual(await page.locator(".fact").count(), 28);
  assert.strictEqual(await page.locator(".fact.checked").count(), 0);
  ok("staged plan: 28 facts all unverified; the impossible 11:10 arrival is caught; day 1 looks fine");
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: path.join(dir, "screenshot.png") });

  // --- correcting a wrong fact uncovers a second timing problem ---
  await page.fill("#plan-text", read("ai-plan-staged.txt").replace("10:00-18:00", "10:00-16:00"));
  await page.click("#check-btn");
  assert.deepStrictEqual(await problems("#days-out .panel:nth-child(1) ul.problems"),
    ["Saltglass Museum: you would leave at 16:20 but it closes at 16:00."]);
  ok("museum closing time corrected to 16:00: the 14:50 visit is now flagged");

  // --- ticks, and a tick is dropped when its fact changes ---
  await load("plan-checked.txt");
  assert.match(await status(), /0 of 24 facts checked\. 0 timing problems\. Activities cost 31 of your 40 budget\./);
  assert.match(await status(), /^DRAFT/);
  const boxes = page.locator(".fact input");
  await page.locator(".fact", { hasText: "costs 9" }).locator("input").check();
  assert.match(await status(), /1 of 24 facts checked/);
  await page.fill("#plan-text", read("plan-checked.txt").replace("| 9 |", "| 11 |"));
  await page.click("#check-btn");
  assert.match(await status(), /0 of 24 facts checked/);
  assert.ok(await page.locator(".fact", { hasText: "costs 11 (unverified)" }).count() === 1);
  await load("plan-checked.txt");
  assert.match(await status(), /1 of 24 facts checked/);
  ok("a tick belongs to the exact fact: change the price and it is unverified again");

  for (let i = 0; i < 24; i++) await boxes.nth(i).check();
  assert.match(await status(), /^READY: every fact checked by you, and the timing works\./);
  assert.match(await status(), /24 of 24 facts checked/);
  ok("READY only when all 24 facts are ticked and there are no problems");

  // --- saved ---
  await page.locator("#packing input").first().check();
  await page.reload();
  assert.match(await status(), /^READY/);
  assert.ok(await page.locator("#packing input").first().isChecked());
  assert.strictEqual(await page.inputValue("#plan-text"), read("plan-checked.txt"));
  ok("plan, ticks and packed items survive a reload");

  // --- your own inputs drive the checks ---
  await page.selectOption("#pace", "relaxed");
  assert.match((await problems("#days-out .panel:nth-child(1) ul.problems")).join(" "), /This day is 6 h 30 min door to door\. Your pace allows 5 h\./);
  assert.match(await status(), /^DRAFT/);
  await page.selectOption("#pace", "steady");
  await page.fill("#budget", "30"); await page.fill("#days", "3");
  await page.fill("#musts", "Gull Rock Lighthouse\nKelp Garden\nGlass Beach");
  await page.click("#check-btn");
  assert.deepStrictEqual(await problems("#trip-problems"),
    ["You asked for 3 days; the plan has 2.", "Activities cost 31; your budget is 30.", "Must-do missing from the plan: Glass Beach."]);
  await page.selectOption("#weather", "wet");
  assert.ok((await page.locator("#packing").innerText()).includes("Rain jacket"));
  assert.ok((await page.locator("#packing").innerText()).includes("3 tops"));
  ok("pace, budget, days, must-dos and weather each change the result");

  // --- unknowns and input chosen to break it ---
  await page.fill("#plan-text", "Day 1\n09:00 | Kelp Garden | 60 | ? | ? | ?");
  await page.click("#check-btn");
  assert.strictEqual(await page.locator(".fact.unknown").count(), 3);
  assert.match(await status(), /\(3 unknown\)/);
  await page.locator(".fact input").first().check();
  assert.match(await status(), /^DRAFT/);
  ok("a ? is shown as unknown and can never be ticked, so the plan stays a draft");

  await page.fill("#plan-text", "Here is your plan! Enjoy <img src=x onerror=alert(1)>\nDay 1\n09:00 | <b>Pier</b> | 60 | 0 | 06:00-22:00 | 10\n| | | | |");
  await page.click("#check-btn");
  assert.strictEqual(await page.locator("#days-out img, #days-out b, #trip-problems img").count(), 0);
  assert.strictEqual((await problems("#trip-problems")).filter(p => p.startsWith("Line")).length, 2);
  await page.fill("#plan-text", "");
  await page.fill("#days", "-3"); await page.fill("#budget", "lots").catch(() => {});
  await page.click("#check-btn");
  assert.ok(await page.locator("#status").isHidden() || /^DRAFT/.test(await status()));
  ok("chatty text, HTML in a place name, empty plan, negative days: messages, no crash");

  await page.evaluate(k => localStorage.setItem(k, "{broken"), "trip-planner.v1");
  await page.reload();
  await load("plan-checked.txt");
  assert.match(await status(), /0 of 24 facts checked/);
  ok("damaged saved data: the page still starts");

  assert.deepStrictEqual(errors, []);
  ok("no console errors");
  await browser.close();
  server.close();
  console.log(`\n${passed} checks passed`);
})().catch(e => { console.error("FAILED:", e.message); process.exit(1); });
