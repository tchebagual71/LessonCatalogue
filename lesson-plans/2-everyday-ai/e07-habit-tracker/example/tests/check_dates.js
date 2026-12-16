// Date checks for the habit tracker. No installs: needs only Node.
//
//   node tests/check_dates.js                              (checks habit-tracker.html)
//   node tests/check_dates.js habit-tracker-staged-bug.html
//
// It pulls the <script id="logic"> block out of the HTML file and runs it here,
// pretending the computer is in different time zones.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const file = path.resolve(__dirname, "..", process.argv[2] || "habit-tracker.html");
const html = fs.readFileSync(file, "utf8");
const match = html.match(/<script id="logic">([\s\S]*?)<\/script>/);
if (!match) {
  console.log('FAIL  no <script id="logic"> block found in ' + path.basename(file));
  process.exit(1);
}

// Run the logic block in a fresh sandbox while the machine "is" in time zone tz.
function loadLogic(tz) {
  process.env.TZ = tz;
  const sandbox = {};
  vm.createContext(sandbox);
  vm.runInContext(match[1] + "\nthis.HabitLogic = HabitLogic;", sandbox);
  return { L: sandbox.HabitLogic, at: (text) => vm.runInContext("new Date(" + JSON.stringify(text) + ")", sandbox) };
}

let failed = 0;
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  if (!ok) failed++;
  console.log((ok ? "PASS  " : "FAIL  ") + name +
    (ok ? "" : "\n        expected " + JSON.stringify(expected) + "\n        got      " + JSON.stringify(actual)));
}

console.log("Checking " + path.basename(file) + "\n");

// ---- 1. What day is it? A text like "2026-03-10T20:30" with no zone means local time.
{
  const { L, at } = loadLogic("America/Los_Angeles");
  check("Los Angeles, 8:30 in the evening on 10 March is still 10 March",
    L.dayKey(at("2026-03-10T20:30")), "2026-03-10");
  check("Los Angeles, 9:00 the next morning is 11 March",
    L.dayKey(at("2026-03-11T09:00")), "2026-03-11");
}
{
  const { L, at } = loadLogic("Australia/Sydney");
  check("Sydney, 7:00 in the morning on 11 March is 11 March",
    L.dayKey(at("2026-03-11T07:00")), "2026-03-11");
}
{
  const { L, at } = loadLogic("Europe/Berlin");
  check("Berlin, half past midnight on 11 March is 11 March",
    L.dayKey(at("2026-03-11T00:30")), "2026-03-11");
  check("one minute before midnight and one minute after are different days",
    [L.dayKey(at("2026-03-10T23:59")), L.dayKey(at("2026-03-11T00:01"))],
    ["2026-03-10", "2026-03-11"]);
}

// ---- 2. A real evening: ticked this morning, looked at again tonight.
{
  const { L, at } = loadLogic("America/Los_Angeles");
  const morning = L.dayKey(at("2026-03-10T08:00"));
  const evening = L.dayKey(at("2026-03-10T20:30"));
  const done = L.toggleDay([], morning);
  check("ticked at 8 in the morning, still shows as done at 8:30 that evening",
    done.includes(evening), true);
}

// ---- 3. Moving between days, including the days the clocks change.
{
  const { L } = loadLogic("America/New_York");
  check("day after 7 March 2026 (clocks go forward on the 8th)", L.addDays("2026-03-07", 1), "2026-03-08");
  check("day after 8 March 2026", L.addDays("2026-03-08", 1), "2026-03-09");
  check("day after 31 October 2026 (clocks go back on 1 November)", L.addDays("2026-10-31", 1), "2026-11-01");
  check("day after 1 November 2026", L.addDays("2026-11-01", 1), "2026-11-02");
  check("day before 1 March 2028 (leap year)", L.addDays("2028-03-01", -1), "2028-02-29");
  check("day after 31 December", L.addDays("2026-12-31", 1), "2027-01-01");
  check("last 3 days ending 1 March 2026", L.lastDays("2026-03-01", 3), ["2026-02-27", "2026-02-28", "2026-03-01"]);
  check("30-day grid has 30 different days", new Set(L.lastDays("2026-11-15", 30)).size, 30);
}

// ---- 4. Streaks.
{
  const { L } = loadLogic("America/New_York");
  const today = "2026-03-10";
  check("no ticks: streak 0", L.currentStreak([], today), 0);
  check("3 days in a row ending today: streak 3",
    L.currentStreak(["2026-03-08", "2026-03-09", "2026-03-10"], today), 3);
  check("3 days ending yesterday, today not ticked yet: streak still 3",
    L.currentStreak(["2026-03-07", "2026-03-08", "2026-03-09"], today), 3);
  check("3 days ending two days ago (yesterday missed): streak 0",
    L.currentStreak(["2026-03-06", "2026-03-07", "2026-03-08"], today), 0);
  check("a gap in the middle only counts the part after the gap",
    L.currentStreak(["2026-03-05", "2026-03-06", "2026-03-09", "2026-03-10"], today), 2);
  check("streak across the clock change on 8 March",
    L.currentStreak(["2026-03-06", "2026-03-07", "2026-03-08", "2026-03-09", "2026-03-10"], today), 5);
  check("streak across a month end",
    L.currentStreak(["2026-02-27", "2026-02-28", "2026-03-01"], "2026-03-01"), 3);
  check("best streak finds the longest run, not the latest",
    L.bestStreak(["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04", "2026-03-09", "2026-03-10"]), 4);
  check("best streak ignores the same day listed twice",
    L.bestStreak(["2026-03-09", "2026-03-09", "2026-03-10"]), 2);
  check("ticking a day twice removes it again",
    L.toggleDay(L.toggleDay(["2026-03-09"], "2026-03-10"), "2026-03-10"), ["2026-03-09"]);
}

// ---- 5. Backup files.
{
  const { L } = loadLogic("America/New_York");
  const good = JSON.stringify({ version: 1, habits: [{ id: "a", name: "Read", done: ["2026-03-10", "2026-03-09", "2026-03-10"] }] });
  const parsed = L.parseBackup(good);
  check("a good backup is accepted, days sorted, repeats dropped",
    parsed.ok && parsed.data.habits[0].done, ["2026-03-09", "2026-03-10"]);
  check("a file that is not JSON is refused", L.parseBackup("hello").ok, false);
  check("a file with no habits list is refused", L.parseBackup('{"items": []}').ok, false);
  check("a date that does not exist (30 February) is refused",
    L.parseBackup('{"habits":[{"name":"Read","done":["2026-02-30"]}]}').ok, false);
  check("a habit with no name is refused",
    L.parseBackup('{"habits":[{"name":"  ","done":[]}]}').ok, false);
}

console.log("\n" + (failed === 0 ? "All checks passed." : failed + " check(s) FAILED."));
process.exit(failed === 0 ? 0 : 1);
