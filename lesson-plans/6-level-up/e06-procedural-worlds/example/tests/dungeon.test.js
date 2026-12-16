// Checks dungeon.html in a real browser, and proves catch_islands.html is broken.
// Run from example/:   node tests/dungeon.test.js
const path = require("path");
const fs = require("fs");
const assert = require("assert");
const { chromium } = require("playwright");

const dir = path.resolve(__dirname, "..");
const url = name => "file://" + path.join(dir, name);
const SEEDS = 1000;

async function open(browser, name) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", e => errors.push(String(e)));
  await page.goto(url(name));
  return { page, errors };
}

// Run the generator and the check over many seeds inside the page.
const survey = (page, count) => page.evaluate(count => {
  const D = window.Dungeon;
  const out = { bad: [], minRooms: 99, maxRooms: 0, exitAtStart: 0 };
  for (let i = 0; i < count; i++) {
    const map = D.generate("seed-" + i);
    const r = D.check(map);
    if (!r.ok) out.bad.push({ seed: "seed-" + i, cutOff: r.unreachableRooms.length, exit: r.exitReachable });
    out.minRooms = Math.min(out.minRooms, r.rooms);
    out.maxRooms = Math.max(out.maxRooms, r.rooms);
    if (map.exit.x === map.start.x && map.exit.y === map.start.y) out.exitAtStart++;
  }
  return out;
}, count);

(async () => {
  const browser = await chromium.launch();
  let passed = 0;
  const ok = (name, detail = "") => { passed++; console.log("ok   " + name + (detail ? "  (" + detail + ")" : "")); };

  // ------------------------------------------------------------ reference
  const { page, errors } = await open(browser, "dungeon.html");

  const first = await page.evaluate(() => Dungeon.mapToText(Dungeon.current().map));
  assert.ok(first.includes("S") && first.includes("E") && first.includes("."));
  const lit = await page.evaluate(() => {
    const c = document.getElementById("view");
    const d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
    let n = 0;
    for (let i = 0; i < d.length; i += 4) if (d[i] > 150) n++;
    return n;
  });
  assert.ok(lit > 5000, "canvas looks blank");
  ok("page loads and draws a map", lit + " bright pixels");

  // Same seed through the real UI, twice, with another seed in between.
  const viaUi = async seed => {
    await page.fill("#seed", seed);
    await page.click("#go");
    return page.evaluate(() => Dungeon.mapToText(Dungeon.current().map));
  };
  const a1 = await viaUi("harbour");
  const b = await viaUi("harbour2");
  const a2 = await viaUi("harbour");
  assert.strictEqual(a1, a2);
  assert.notStrictEqual(a1, b);
  ok("same seed typed twice gives the identical map; a different seed differs");

  await page.fill("#seed", "enter-key");
  await page.press("#seed", "Enter");
  assert.ok((await page.textContent("#status")).includes('"enter-key"'));
  ok("Enter in the seed box generates");

  // Same seed after a full reload (nothing left over from before).
  await page.reload();
  const a3 = await viaUi("harbour");
  assert.strictEqual(a1, a3);
  ok("same seed after reloading the page gives the identical map");

  // 200 seeds, generated twice each, compared tile by tile.
  const mismatches = await page.evaluate(() => {
    let n = 0;
    for (let i = 0; i < 200; i++)
      if (Dungeon.mapToText(Dungeon.generate("d" + i)) !== Dungeon.mapToText(Dungeon.generate("d" + i))) n++;
    return n;
  });
  assert.strictEqual(mismatches, 0);
  ok("200 seeds generated twice each: 0 mismatches");

  const distinct = await page.evaluate(() => {
    const seen = new Set();
    for (let i = 0; i < 200; i++) seen.add(Dungeon.mapToText(Dungeon.generate("d" + i)));
    return seen.size;
  });
  assert.strictEqual(distinct, 200);
  ok("200 different seeds give 200 different maps");

  // The generator must not touch Math.random at all.
  const noBuiltIn = await page.evaluate(() => {
    const real = Math.random;
    let calls = 0;
    Math.random = () => { calls++; return real(); };
    for (let i = 0; i < 50; i++) Dungeon.generate("m" + i);
    Math.random = real;
    return calls;
  });
  assert.strictEqual(noBuiltIn, 0);
  assert.ok(!fs.readFileSync(path.join(dir, "dungeon.html"), "utf8").includes("Math.random"));
  ok("generate() makes 0 calls to Math.random, and the file never mentions it");

  const good = await survey(page, SEEDS);
  assert.deepStrictEqual(good.bad, []);
  assert.ok(good.minRooms >= 4, "too few rooms: " + good.minRooms);
  assert.strictEqual(good.exitAtStart, 0);
  ok(`${SEEDS} seeds: every room and the exit reachable`, `rooms per map ${good.minRooms}-${good.maxRooms}`);

  // New seed button: changes the seed, shows it, and that seed reproduces the map.
  await page.click("#new");
  const shown = await page.inputValue("#seed");
  const fromButton = await page.evaluate(() => Dungeon.mapToText(Dungeon.current().map));
  assert.notStrictEqual(shown, "harbour");
  assert.strictEqual(await viaUi(shown), fromButton);
  ok("New seed shows the seed it picked, and typing that seed rebuilds the same map", "seed " + shown);

  await page.check("#dist");
  assert.strictEqual(await page.evaluate(() => Dungeon.mapToText(Dungeon.current().map)), fromButton);
  ok("distance view recolours without changing the map");

  await page.uncheck("#dist");
  await viaUi("lantern");
  await page.check("#dist");
  await page.screenshot({ path: path.join(dir, "screenshot.png") });
  assert.deepStrictEqual(errors, []);
  ok("no console errors", "screenshot.png saved");
  await page.close();

  // ------------------------------------------------------ the staged catch
  const staged = await open(browser, "catch_islands.html");
  const broken = await survey(staged.page, SEEDS);
  assert.ok(broken.bad.length > 0, "staged file should produce broken maps");
  const sealed = broken.bad.filter(m => !m.exit).length;
  assert.ok(sealed > 0, "staged file should seal off the exit on some seeds");
  ok("catch_islands.html: flood fill catches broken maps",
     `${broken.bad.length} of ${SEEDS} seeds broken, exit sealed off in ${sealed}; first: ${broken.bad[0].seed}`);

  const drift = await staged.page.evaluate(() => {
    let n = 0;
    for (let i = 0; i < 200; i++)
      if (Dungeon.mapToText(Dungeon.generate("d" + i)) !== Dungeon.mapToText(Dungeon.generate("d" + i))) n++;
    return n;
  });
  assert.ok(drift > 0);
  ok("catch_islands.html: same seed twice does NOT match", `${drift} of 200 seeds differed`);

  await staged.page.fill("#seed", broken.bad.find(m => !m.exit).seed);
  await staged.page.click("#go");
  assert.ok((await staged.page.textContent("#status")).includes("BROKEN MAP"));
  await staged.page.screenshot({ path: path.join(dir, "catch_screenshot.png") });
  assert.deepStrictEqual(staged.errors, []);
  ok("catch_islands.html: the page itself reports BROKEN MAP", "catch_screenshot.png saved");

  await browser.close();
  console.log(`\n${passed} checks passed`);
})().catch(error => { console.error("FAILED:", error.message); process.exit(1); });
