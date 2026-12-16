// Tests for the password checker. Needs only Node (version 18 or newer).
// From the example folder run:
//   node --test tests/checker.test.js
//
// Each page keeps its logic between "// --- logic" and "// --- page".
// This file cuts that part out of the HTML and runs it, so the tests check
// the real page code, not a copy.

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

function loadCheckPassword(fileName) {
  const html = fs.readFileSync(path.join(__dirname, "..", fileName), "utf8");
  const start = html.indexOf("// --- logic");
  const end = html.indexOf("// --- page");
  assert.ok(start !== -1 && end > start, "logic markers not found in " + fileName);
  return new Function(html.slice(start, end) + "; return checkPassword;")();
}

const step1 = loadCheckPassword("step1-from-ai.html");
const final = loadCheckPassword("password-checker.html");

for (const [name, checkPassword] of [["step1-from-ai.html", step1], ["password-checker.html", final]]) {
  test(name + ": scores and labels", () => {
    assert.equal(checkPassword("").label, "Very weak");
    assert.equal(checkPassword("").score, 0);
    assert.equal(checkPassword("cat").label, "Very weak");
    assert.equal(checkPassword("sunshine").label, "Very weak"); // 8 letters, one rule
    assert.equal(checkPassword("Sunshine7").label, "Okay");
    assert.equal(checkPassword("Sunshine7!").label, "Good");
    assert.equal(checkPassword("correct horse battery staple").label, "Okay");
    assert.equal(checkPassword("Tr4vel-Mug-Lamp").label, "Strong");
  });

  test(name + ": shorter than 8 is capped at Very weak, with a warning", () => {
    const result = checkPassword("Ab1!xyz"); // 7 characters, four rules pass
    assert.equal(result.label, "Very weak");
    assert.equal(result.score, 1);
    assert.equal(result.warning, "Shorter than 8 characters.");
  });

  // The two claims that staged-wrong-explanation.md gets wrong.
  test(name + ": claim 6 is false, a space or an accented letter counts as a symbol", () => {
    assert.equal(checkPassword("abc def").checks[4].pass, true);
    assert.equal(checkPassword("café").checks[4].pass, true);
    assert.equal(checkPassword("abcdef").checks[4].pass, false);
    assert.equal(checkPassword("abc!def").checks[4].pass, true);
  });

  test(name + ": claim 8 is false, exactly 8 characters is not capped", () => {
    assert.equal(checkPassword("Abcdef1!").label, "Good");
    assert.equal(checkPassword("Abcde1!").label, "Very weak");
  });

  test(name + ": exactly 12 characters passes the length rule, 11 does not", () => {
    assert.equal(checkPassword("abcdefghijkl").checks[0].pass, true);
    assert.equal(checkPassword("abcdefghijk").checks[0].pass, false);
  });
}

test("before the hand-made change, a famous password with extras is called Strong", () => {
  assert.equal(step1("Password123!").label, "Strong");
  assert.equal(step1("Password123!").warning, "");
});

test("after the hand-made change, it is Very weak and says why", () => {
  const result = final("Password123!");
  assert.equal(result.label, "Very weak");
  assert.equal(result.warning, 'Built on "password", one of the most used passwords.');
  assert.equal(final("QWERTY-keyboard-2024").label, "Very weak");
  assert.equal(final("Tr4vel-Mug-Lamp").warning, "");
});

test("what the list cannot catch: swapped letters still fool it", () => {
  assert.equal(final("P@ssw0rd123!").label, "Strong");
});
