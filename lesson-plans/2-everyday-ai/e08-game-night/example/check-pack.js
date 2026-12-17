// Check a question file without opening the game. Needs only Node.
//
//   node check-pack.js questions.json
//
// It uses the same validatePack() the game uses, read straight out of trivia.html,
// so the two can never disagree. Exit code 0 = no errors, 1 = errors.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const packPath = process.argv[2];
if (!packPath) { console.log("Usage: node check-pack.js <question file.json>"); process.exit(2); }

const html = fs.readFileSync(path.join(__dirname, "trivia.html"), "utf8");
const logic = html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
const sandbox = {};
vm.createContext(sandbox);
vm.runInContext(logic + "\nthis.TriviaLogic = TriviaLogic;", sandbox);

let pack;
try { pack = JSON.parse(fs.readFileSync(packPath, "utf8")); }
catch (e) { console.log("ERROR  " + path.basename(packPath) + " is not valid JSON: " + e.message); process.exit(1); }

const result = sandbox.TriviaLogic.validatePack(pack);
console.log(path.basename(packPath) + ": " + (Array.isArray(pack.questions) ? pack.questions.length : 0) + " questions");
result.errors.forEach((line) => console.log("ERROR  " + line));
result.warnings.forEach((line) => console.log("LOOK   " + line));
console.log(result.errors.length === 0
  ? "No errors. " + result.warnings.length + " thing(s) to look at. This checks the file's shape, not whether the answers are true."
  : result.errors.length + " error(s). The game will not start with this file.");
process.exit(result.errors.length === 0 ? 0 : 1);
