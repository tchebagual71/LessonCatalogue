// Checks for the trivia game's logic. No installs: needs only Node.
//
//   node tests/check_trivia.js                          (checks trivia.html)
//   node tests/check_trivia.js trivia-staged-bug.html
//
// It pulls the <script id="logic"> block out of the HTML file and runs it here.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const dir = path.resolve(__dirname, "..");
const file = path.join(dir, process.argv[2] || "trivia.html");
const match = fs.readFileSync(file, "utf8").match(/<script id="logic">([\s\S]*?)<\/script>/);
if (!match) { console.log('FAIL  no <script id="logic"> block found'); process.exit(1); }
const sandbox = {};
vm.createContext(sandbox);
vm.runInContext(match[1] + "\nthis.TriviaLogic = TriviaLogic;", sandbox);
const T = sandbox.TriviaLogic;
const readPack = (name) => JSON.parse(fs.readFileSync(path.join(dir, name), "utf8"));

let failed = 0;
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  if (!ok) failed++;
  console.log((ok ? "PASS  " : "FAIL  ") + name +
    (ok ? "" : "\n        expected " + JSON.stringify(expected) + "\n        got      " + JSON.stringify(actual)));
}
function checkTrue(name, ok, detail) {
  if (!ok) failed++;
  console.log((ok ? "PASS  " : "FAIL  ") + name + (detail ? "\n        " + detail : ""));
}

console.log("Checking " + path.basename(file) + "\n");

// ---- 1. Where does the right answer land? Ask the same question 4000 times.
{
  const rng = T.seededRng(12345);
  const q = { category: "Test", question: "Pick the right one", options: ["right", "wrong 1", "wrong 2", "wrong 3"], answer: "right" };
  const counts = [0, 0, 0, 0];
  let pointsAtRight = true, allPresent = true;
  for (let i = 0; i < 4000; i++) {
    const p = T.prepareQuestion(q, rng);
    counts[p.correctIndex]++;
    if (p.choices[p.correctIndex] !== "right") pointsAtRight = false;
    if (p.choices.slice().sort().join("|") !== q.options.slice().sort().join("|")) allPresent = false;
  }
  const share = counts.map((c) => Math.round(100 * c / 4000) + "%");
  checkTrue("the right answer lands in every position about equally often (each 20% to 30%)",
    counts.every((c) => c >= 800 && c <= 1200), "position A, B, C, D: " + share.join(", "));
  checkTrue("correctIndex always points at the right answer", pointsAtRight);
  checkTrue("every option is still there after shuffling", allPresent);
  check("the stored question is not changed by shuffling", q.options, ["right", "wrong 1", "wrong 2", "wrong 3"]);
}

// ---- 2. Is the shuffle fair? Every order of 3 things should turn up about 1 time in 6.
{
  const rng = T.seededRng(99);
  const seen = {};
  for (let i = 0; i < 6000; i++) {
    const key = T.shuffle(["a", "b", "c"], rng).join("");
    seen[key] = (seen[key] || 0) + 1;
  }
  const values = Object.values(seen);
  checkTrue("all 6 orders of 3 items appear, each 800 to 1200 times in 6000",
    values.length === 6 && values.every((v) => v >= 800 && v <= 1200), JSON.stringify(seen));
}

// ---- 3. The question files.
{
  const good = T.validatePack(readPack("questions.json"));
  check("questions.json has no errors", good.errors, []);
  check("questions.json gives 18 playable questions", good.questions.length, 18);
  checkTrue("questions.json warns that answers are not marked checked",
    good.warnings.some((w) => w.indexOf("18 of 18") === 0));

  const draft = T.validatePack(readPack("questions-ai-draft.json"));
  check("the AI draft has exactly 3 errors", draft.errors.length, 3);
  checkTrue("  - a repeated question (question 8 repeats 1)", draft.errors.some((e) => /^Question 8 .*repeats question 1/.test(e)));
  checkTrue("  - an answer that is not one of the options (question 6)", draft.errors.some((e) => /^Question 6 .*not one of its options/.test(e)));
  checkTrue("  - the same option twice (question 9)", draft.errors.some((e) => /^Question 9 .*same option twice/.test(e)));
  checkTrue("the AI draft gets a hint about the reworded repeat (question 7 and 5)",
    draft.warnings.some((w) => /^Question 7 .*same answer as question 5/.test(w)));
  check("a file with errors gives no playable questions", draft.questions.length, 0);
  checkTrue("the validator does NOT notice the wrong fact in question 2 (it cannot)",
    !draft.errors.concat(draft.warnings).some((m) => /^Question 2 /.test(m)));
}

// ---- 4. Odd files.
{
  check("no questions list", T.validatePack({ items: [] }).errors.length, 1);
  check("empty questions list", T.validatePack({ questions: [] }).errors.length, 1);
  check("not an object at all", T.validatePack(null).errors.length, 1);
  const one = (q) => T.validatePack({ questions: [q] });
  check("one option only is an error", one({ question: "Q?", options: ["a"], answer: "a", checked: true }).errors.length, 1);
  check("true/false questions are allowed", one({ category: "x", question: "Q?", options: ["True", "False"], answer: "True", checked: true }).errors, []);
  check("answer differs only by capital letter: error (must match exactly)",
    one({ category: "x", question: "Q?", options: ["Paris", "Rome"], answer: "paris", checked: true }).errors.length, 1);
  check("spaces around the answer are forgiven",
    one({ category: "x", question: "Q?", options: ["Paris", "Rome"], answer: " Paris ", checked: true }).errors, []);
  check("numbers as options work",
    one({ category: "x", question: "Q?", options: [1, 2], answer: 2, checked: true }).questions[0].answer, "2");
  check("a fully checked question gives no warnings",
    one({ category: "x", question: "Q?", options: ["a", "b"], answer: "a", checked: true }).warnings, []);
}

// ---- 5. Rounds, picking, ranking.
{
  check("18 questions, 4 teams: 4 full rounds", T.maxRounds(18, 4), 4);
  check("3 questions, 4 teams: no full round", T.maxRounds(3, 4), 0);
  const picked = T.pickQuestions([1, 2, 3, 4, 5, 6, 7, 8], 6, T.seededRng(5));
  check("picking 6 of 8 gives 6 different ones", new Set(picked).size, 6);
  check("same seed, same pick", T.pickQuestions([1, 2, 3, 4, 5, 6, 7, 8], 6, T.seededRng(5)), picked);

  const ranked = T.rankTeams([{ name: "A", score: 20, correct: 2 }, { name: "B", score: 30, correct: 3 }, { name: "C", score: 20, correct: 2 }, { name: "D", score: 0, correct: 0 }]);
  check("ranking: tied teams share a place and the next place is skipped",
    ranked.map((t) => t.name + t.place), ["B1", "A2", "C2", "D4"]);
  check("one winner", T.winnerText(ranked), "B wins!");
  check("two-way tie", T.winnerText(T.rankTeams([{ name: "A", score: 10 }, { name: "B", score: 10 }, { name: "C", score: 0 }])), "It is a tie between A and B.");
  check("three-way tie", T.winnerText(T.rankTeams([{ name: "A", score: 0 }, { name: "B", score: 0 }, { name: "C", score: 0 }])), "It is a tie between A, B and C.");
}

console.log("\n" + (failed === 0 ? "All checks passed." : failed + " check(s) FAILED."));
process.exit(failed === 0 ? 0 : 1);
