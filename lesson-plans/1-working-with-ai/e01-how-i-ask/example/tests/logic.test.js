// Tests for the money logic inside bill-splitter.html.
// Needs only Node (version 18 or newer). From the example folder run:
//   node --test tests/logic.test.js
//
// The page keeps its logic between two comment lines ("// --- logic" and
// "// --- page"). This file cuts that part out of the HTML and runs it,
// so the tests check the real page code, not a copy.

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const html = fs.readFileSync(path.join(__dirname, "..", "bill-splitter.html"), "utf8");
const start = html.indexOf("// --- logic");
const end = html.indexOf("// --- page");
assert.ok(start !== -1 && end > start, "logic markers not found in bill-splitter.html");

const logic = new Function(
  html.slice(start, end) +
    "; return { parseMoneyToCents, parsePercent, parsePeople, tipInCents, splitCents, formatCents };"
)();

const sum = (list) => list.reduce((a, b) => a + b, 0);

test("money text becomes whole cents", () => {
  assert.equal(logic.parseMoneyToCents("86.40"), 8640);
  assert.equal(logic.parseMoneyToCents("86.4"), 8640);
  assert.equal(logic.parseMoneyToCents("100"), 10000);
  assert.equal(logic.parseMoneyToCents(" 0.07 "), 7);
  assert.equal(logic.parseMoneyToCents("12,50"), 1250);
});

test("bad money text is rejected", () => {
  for (const bad of ["", "abc", "-5", "1.234", "1e3", "12.", ".5", "1 000"]) {
    assert.equal(logic.parseMoneyToCents(bad), null, JSON.stringify(bad));
  }
});

test("people must be a whole number from 1 to 50", () => {
  assert.equal(logic.parsePeople("1"), 1);
  assert.equal(logic.parsePeople("50"), 50);
  for (const bad of ["0", "51", "2.5", "-1", "", "two"]) {
    assert.equal(logic.parsePeople(bad), null, JSON.stringify(bad));
  }
});

test("tip percent must be 0 to 100", () => {
  assert.equal(logic.parsePercent("0"), 0);
  assert.equal(logic.parsePercent("12.5"), 12.5);
  assert.equal(logic.parsePercent("100"), 100);
  for (const bad of ["101", "-1", "", "ten"]) {
    assert.equal(logic.parsePercent(bad), null, JSON.stringify(bad));
  }
});

test("tip is worked out in cents", () => {
  assert.equal(logic.tipInCents(8640, 15), 1296);
  assert.equal(logic.tipInCents(10000, 0), 0);
  assert.equal(logic.tipInCents(2000, 12.5), 250);
  assert.equal(logic.tipInCents(999, 10), 100); // 99.9 cents rounds to 100
});

test("the test from the prompt: 100.00 between 3", () => {
  assert.deepEqual(logic.splitCents(10000, 3), [3334, 3333, 3333]);
});

test("86.40 plus 15% between 4", () => {
  const total = 8640 + logic.tipInCents(8640, 15);
  assert.equal(total, 9936);
  assert.deepEqual(logic.splitCents(total, 4), [2484, 2484, 2484, 2484]);
});

test("one cent between three people", () => {
  assert.deepEqual(logic.splitCents(1, 3), [1, 0, 0]);
});

test("shares always add up to the total and differ by at most one cent", () => {
  for (let total = 0; total <= 3000; total += 7) {
    for (let people = 1; people <= 50; people++) {
      const shares = logic.splitCents(total, people);
      assert.equal(shares.length, people);
      assert.equal(sum(shares), total, total + " between " + people);
      assert.ok(Math.max(...shares) - Math.min(...shares) <= 1);
    }
  }
});

test("cents are shown with two decimals", () => {
  assert.equal(logic.formatCents(3334), "33.34");
  assert.equal(logic.formatCents(5), "0.05");
  assert.equal(logic.formatCents(10000), "100.00");
  assert.equal(logic.formatCents(0), "0.00");
});
