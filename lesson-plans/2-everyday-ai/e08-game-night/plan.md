# S2E08: Game night trivia machine

## At a glance

- **Promise:** you can run a trivia night from one web page and a question file you
  wrote, and you know how to let AI draft the questions without letting it embarrass
  you in front of the room.
- **You build:** a single HTML page that loads a plain JSON question file and runs a
  game: teams take turns, a timer counts down, points add up, a scoreboard after each
  round and a final one that handles ties. Plus a checker for the question file.
- **Runtime target:** 13-14 minutes.
- **Viewer needs:** a web browser and a text editor. Node is optional, for the two
  one-command checks. No earlier episode required.
- **Working titles:**
  - I let AI write my trivia night. Three answers were wrong
  - Build a trivia game for game night (one file, your own questions)
  - AI wrote the quiz and the right answer was always A
- **Thumbnail idea:** the question screen with four answer buttons, answer "A" glowing
  green on three stacked copies of the screen. Words: "ALWAYS A?"

## Why this is worth an episode

Two skills in one build. First, keeping content (the questions) apart from code (the
game), so anyone can make a new pack without touching the program. Second, and more
useful in the long run: sorting what a program can check from what only a person can.
A checker can prove a question file is well formed. It cannot know how many moons Mars
has. AI drafts fast and gets facts wrong with a straight face, so the viewer leaves with
a routine: machine-check the shape, human-check the facts, and mark what was checked.

## New to you?

**A JSON question file.** JSON is plain text that programs can read. Square brackets
hold a list, curly brackets hold labelled values, text goes in double quotes, items are
separated by commas, and there is no comma after the last item. One question looks like
this:

```json
{
  "category": "Science",
  "question": "How many moons does Mars have?",
  "options": ["2", "0", "1", "4"],
  "answer": "2",
  "checked": false
}
```

The most common mistakes when editing by hand: a missing comma between two questions, a
comma after the last one, and curly "smart" quotes pasted from a word processor. The
game reports the line number when the file will not parse.

**Why the answer is stored as text, not as "B" or a number.** If the file said
`"answer": 1` (the second option), the game would have to keep track of where that
option went after shuffling, and a person editing the options could silently change the
answer. Storing the answer's own text means the options can be in any order in the file
and on screen. The price is that the text must match one option exactly, and the
checker enforces that.

**Why the page asks you to choose the file.** A page opened by double-clicking a file
on your disk is not allowed to read other files by itself; browsers block that so a
downloaded page cannot go through your documents. If the AI's version loads the
questions with `fetch("questions.json")`, it will work for people who run a local web
server and fail for everyone who double-clicks, with an error about CORS or a blocked
request in the developer tools console (F12). The fix is a "Choose file" button: you
pick the file, and the browser hands the page its text. That is what the reference
does.

**A fair shuffle.** The standard method is called Fisher-Yates: walk the list from the
end; for each position, swap it with a randomly chosen position at or before it. Every
possible order is then equally likely. Two shortcuts AI likes are worse:

- `list.sort(() => Math.random() - 0.5)` looks clever and is biased: some orders come
  up more than others, and how much depends on the browser.
- Picking the random position from "strictly before" instead of "at or before" (a
  missing `+ 1`) means nothing ever stays where it was. If the right answer is listed
  first in the file, it then never appears as A.

**Seeded randomness.** `Math.random()` gives different numbers on every run, which makes
a shuffle hard to test. A seeded generator is a small function that produces a
random-looking but repeatable series from a starting number, the seed. The game takes
its random numbers from one function, `rng`. Normally that is `Math.random`; open the
page with `?seed=7` on the end of the address and the same questions come up in the
same order every time. Same idea as the settable clock in the previous episode.

**What a checker can and cannot do.** It can find: a repeated question, an answer that
is not among the options, the same option twice, missing parts. It can give a hint
about a question asked twice in different words (two questions with the same answer).
It cannot find a wrong fact or a question with two right answers. For those there is a
`"checked"` flag on each question: it starts `false`, and you set it to `true` only
after you have confirmed the answer in a source you trust. The game tells you how many
are still unchecked.

**Try off camera:** open `example/trivia.html`, choose `example/questions.json`, play a
two-team game. Then open `questions.json` in your editor, change one question, save,
choose the file again.

## Before you film

- A browser and a text editor. For the two checks, Node from the official Node.js site
  (the LTS installer).
- The starter questions in `example/questions.json` were written from general knowledge
  and are all marked `"checked": false`. Before filming, confirm each of the 18 answers
  in a reference you trust (an encyclopedia, an atlas) and change `false` to `true` as
  you go. Then the cold open shows a clean "18 questions ready" with no warnings, and
  you can honestly say you checked them.
- Make an empty folder, for example `game-night`. Copy in `example/questions.json`,
  `example/questions-ai-draft.json`, `example/check-pack.js` and the `example/tests`
  folder. You will save the AI's page there as `trivia.html`.
- See the target: open `example/trivia.html`, click "Choose question file", pick
  `questions.json`, name two teams, 2 rounds, 15 seconds, Start.
  `example/screenshot.png` shows the question screen. (One team in the screenshot has
  angle brackets in its name. That is the test proving names are shown as plain text.)
- Have a reference ready to look things up on camera for the fact-check segment. A
  printed encyclopedia or atlas on the desk looks better than another browser tab.
- Reset between takes: reload the page. The game keeps nothing between visits.
- Browser zoom 125%, editor font 18 or more, bookmarks bar hidden. The game is made to
  be read from across a room, so it films well full screen.
- Run `node tests/check_trivia.js` and `node check-pack.js questions-ai-draft.json`
  inside `example/` once so you know the output.

## Cold open (first 30 seconds)

On screen: the question screen, full screen, timer bar draining. Click the right
answer: it goes green, "Correct. +10 for Team 1." Click through to the scoreboard.
Say: this is one web page and a text file of questions; tonight four friends are
coming over. Cut to the question file with ten questions an AI wrote. Say: the AI wrote
these in ten seconds. Three of them are wrong, one has two right answers, and in the
first version of the game the answer was always A. Here is how to catch all of that
before your friends do.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | `questions.json` in the editor | Questions live in a file, not in the code. Read one question aloud. The answer is stored as text; `checked` starts false | Scroll the file, point at one question's five parts |
| 2 | 1:30-4:00 | AI chat, then the game | The prompt describes the file first, then the game. Ask for a file picker, not a fetch, and say why | Send P1, save as `trivia.html`, open, choose `questions.json`, play two questions |
| 3 | 4:00-5:15 | Editor and game side by side | Anyone can make a pack. Break the file on purpose and read the error | Add your own question, reload the file. Then delete one comma: step 8 |
| 4 | 5:15-7:30 | The game, then the terminal | Play five questions and write down the letter of the right answer each time. Then count 4000 at once | Steps 5 and 6. If the AI's shuffle is fine, switch to `trivia-staged-bug.html` and say it is staged. Send P2 |
| 5 | 7:30-9:15 | AI chat, then the terminal | Now the questions. Ask for a draft in our exact format. Run the checker before reading a single question | Send P3 (or open `questions-ai-draft.json`), run `node check-pack.js` on it: step 7 |
| 6 | 9:15-12:00 | The draft file, a reference book, AI chat | The checker passed the Mars question. It cannot know. Ask the AI where it is least sure, then look things up yourself | Send P4, check three questions in your reference, fix them, set `checked` to true, rerun the checker |
| 7 | 12:00-13:15 | The game, full screen | A whole fast game: a right answer, a wrong one, the timer running out, a tie | Steps 2-4 |
| 8 | 13:15-14:00 | Final scoreboard | The one idea. End of this series, what comes next | Say the closing lines |

## Prompts

**P1 (the game)**

> Build a trivia game for a group sharing one screen, as one self-contained HTML file
> (inline CSS and JavaScript, no libraries, no network requests).
>
> Questions come from a JSON file that I edit by hand. Format:
> `{ "title": "...", "questions": [ { "category": "...", "question": "...",
> "options": ["...", "...", "...", "..."], "answer": "...", "checked": false } ] }`.
> "answer" is the exact text of the correct option. "checked" means a person has
> confirmed the answer. Options can number 2 to 6.
>
> I will open the page by double-clicking it, so do not use fetch to load the file.
> Give me a "Choose question file" button that reads the file I pick.
>
> When a file is loaded, check it and show the result on the page:
> - Errors, which stop the game from starting: not valid JSON (show the parser's
>   message), no questions, a question with missing text, fewer than 2 or more than 6
>   options, an empty option, the same option twice, an answer that is not exactly one
>   of the options, the same question twice (ignore capitals and punctuation).
> - Things to look at, which do not stop the game: two questions with the same answer
>   (maybe the same question reworded), a missing category, and how many questions are
>   not marked checked.
>
> The game: 2 to 6 named teams. I choose the number of rounds and the seconds per
> question. In each round every team gets one question; no question is used twice.
> Show whose turn it is, the category, the question, and the options in a freshly
> shuffled order as big buttons labelled A, B, C... with a countdown. Clicking the right
> answer scores 10 points. A wrong answer or running out of time scores 0 and shows the
> right answer. After each round show a scoreboard; at the end show final places, with
> tied teams sharing a place, and say who won or that it is a tie.
>
> Structure: put everything that does not touch the page in `<script id="logic">` as
> one object `TriviaLogic` with `validatePack(pack)` returning
> `{ errors, warnings, questions }`, `shuffle(list, rng)` returning a new list,
> `prepareQuestion(question, rng)` returning `{ choices, correctIndex }`,
> `rankTeams(teams)` and `seededRng(seed)`. All randomness goes through an `rng`
> function: `Math.random` normally, a seeded one when the address ends with `?seed=7`.
> Show all text from the file and all team names with textContent, never innerHTML.
>
> Give me the whole file.

A good answer contains: one HTML file; a file picker, not a `fetch`; a validation
report on the page with a disabled Start button while there are errors; a `TriviaLogic`
object with those function names; one place where the random source is chosen.

If the answer is different: looks and wording do not matter. If it used `fetch`, open
the page, show the console error, and ask for the file picker: that is a useful minute
of footage. If the function names differ, ask for a rename so `tests/check_trivia.js`
and `check-pack.js` can read it; both pull the logic block out of `trivia.html` by its
`id`. If the validation is thinner than asked, compare with step 7: the reference finds
3 errors and 2 things to look at in the staged draft.

**P2 (the shuffle fix, after you have seen the bug)**

> I played six questions and the right answer was button A every time. My question
> file lists the right answer first, but the game is supposed to shuffle. Find out why
> the shuffled order is not what ends up on screen and fix it. `prepareQuestion` must
> return the choices in the shuffled order and `correctIndex` must be where the right
> answer ended up in that same list. Use a Fisher-Yates shuffle that returns a new
> list. Tell me what was wrong in one sentence.

A good answer names the cause (in the staged file: it shuffles a copy and then shows
the original list) and changes `prepareQuestion` so the same shuffled list is used for
both the buttons and the index. Confirm with step 6, not by eye.

**P3 (draft a question pack)**

> Write a trivia pack of 10 questions on space and Earth for adults and teenagers, in
> exactly this JSON format: [paste one question from `questions.json` and the outer
> `{ "title": ..., "questions": [...] }` shape]. Four options each. "answer" must be
> the exact text of one option. Set "checked" to false on every question; I will check
> them myself. Only questions with one indisputable answer: nothing that depends on a
> definition, on the year, or on who is counting. Give me only the JSON.

A good answer is JSON that the checker accepts or nearly accepts. Expect at least one
of: a repeated or reworded question, an answer whose text is slightly different from
its option, the right answer in the same position every time, a "fact" that is a
well-known mistake. Whatever you get, run the checker before you read it. If the draft
is clean on the day, use `example/questions-ai-draft.json` and say it is staged.

**P4 (ask it where it is least sure)**

> Here is the pack you wrote: [paste]. Go through it as a strict quiz editor. For each
> question tell me: (1) the single fact that makes the answer right, in one sentence;
> (2) whether any other listed option could also be defended, and why; (3) whether the
> answer depends on a definition or could have changed over time; (4) how sure you are:
> high, medium or low. Then list the questions I should look up first. Do not change
> the pack.

A good answer flags the definition-dependent and two-answer questions and gives you
one checkable sentence per question. Say this on camera: an AI reviewing its own work
is not proof of anything. It is a to-do list for your own checking, in a sensible
order. The `checked` flag only goes to `true` after you have looked it up yourself.

## Reference solution

Files in `example/`:

- `trivia.html`: the working game. Open it in a browser, choose a question file.
- `questions.json`: the starter pack, 18 questions in three categories, all
  `"checked": false` until you confirm them.
- `questions-ai-draft.json`: a staged AI-style draft of 10 questions with planted
  problems (listed under "The catch").
- `questions-ai-draft-fixed.json`: the same draft after the fixes in segment 6, 8
  questions. A fallback if the live fixing goes wrong.
- `trivia-staged-bug.html`: the game with the shuffle bug, for the catch.
- `check-pack.js`: checks a question file from the terminal:
  `node check-pack.js questions.json`. It reads `validatePack` out of `trivia.html`, so
  the terminal and the game always agree.
- `tests/check_trivia.js`: 32 checks of the logic: `node tests/check_trivia.js` (add a
  file name to check another copy).
- `tests/browser_check.js`: optional full game played in a real browser. It needs the
  Playwright test library, which the episode does not use; you can ignore it.
- `screenshot.png`: the target.

The lines to point at:

```js
// A fair shuffle (Fisher-Yates). Returns a NEW list; the one passed in is untouched.
function shuffle(list, rng) {
  const out = list.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1)); // 0..i, including i itself
    const tmp = out[i]; out[i] = out[j]; out[j] = tmp;
  }
  return out;
}

function prepareQuestion(q, rng) {
  const choices = shuffle(q.options, rng);
  return { category: q.category, question: q.question, choices: choices, correctIndex: choices.indexOf(q.answer) };
}
```

- `list.slice()` makes a copy, so the stored question keeps its order.
- `(i + 1)`: the random position may be `i` itself, meaning "stay where you are".
  Without the `+ 1` nothing can ever stay put.
- `prepareQuestion`: `choices` is used twice, once as what goes on screen and once to
  find where the answer landed. The staged bug is these two lines disagreeing.
- `rng` is passed in. The game hands it `Math.random`; the test hands it a seeded
  generator and asks the same question 4000 times.

In `validatePack`, point at `normalize` (lower case, punctuation stripped, so "Which
planet is closest to the Sun?" and "which planet is closest to the sun" count as the
same question), at the exact-match rule for the answer, and at the last warning, which
counts questions that are not marked checked. In the page block, point at `finish()`:
its first line ignores a second click or the timer firing after an answer, so a team
cannot score twice.

## The catch

Three failures, one in the code and two in the content.

**1. The right answer is always in the same place.** People, and AI, write the correct
option first. If the shuffle is missing, biased or (as staged here) done to a copy that
is then thrown away, the answer is always A and the room works it out by the third
question. How to notice: play five or six questions and write down the letter each
time; or run `node tests/check_trivia.js`, which asks one question 4000 times and
prints the share for each position. Working game: 25%, 25%, 26%, 24%. Staged bug:
100%, 0%, 0%, 0%. Fix: P2.

**2. Repeats and broken entries in the pack.** `node check-pack.js
questions-ai-draft.json` (or loading the file in the game) reports:

- Question 6: the answer "The Pacific" is not one of its options (the option says
  "Pacific Ocean").
- Question 8 repeats question 1 (same words, different capitals and no question mark).
- Question 9 has the same option twice.
- To look at: question 7 has the same answer as question 5. It is the gold question
  again in other words.
- To look at: 10 of 10 questions are not marked checked.

Fix: correct the answer text, delete the two repeats, replace the doubled option.

**3. Wrong facts and two right answers, which no checker can see.** The same draft
passes these without a word:

- Question 2 says Mars has 1 moon. It has two, Phobos and Deimos.
- Question 3 says the largest desert in the world is the Sahara. By the usual
  definition (very little rain or snow) the largest is Antarctica, which is also among
  the options; the Sahara is the largest hot desert. Either change the answer or change
  the question to "largest hot desert".
- Question 4 asks which country has a red and white flag and answers Poland. Indonesia
  is also among the options and its flag is red and white too. Reword it so only one
  option fits: "two horizontal stripes, white on top and red below" is Poland
  (Indonesia has red on top).

Look these three up yourself on camera rather than taking this plan's word for it; that
is the point of the segment. How to notice in general: P4 to get a list of where to
look first, then your own reference, then `"checked": true`.

**If it does not happen on the day:** for the shuffle, use
`example/trivia-staged-bug.html` with `questions.json`. For the pack, use
`example/questions-ai-draft.json`. Say on camera that both are staged, built from
mistakes AI really makes on this task: copies thrown away after shuffling, repeated
questions, answer text that does not match, and popular misconceptions given as facts.

## Test it on camera

Done against `example/trivia.html` in a real browser (see Verification status). Which
questions come up is random unless you add `?seed=7` to the address.

1. Open `trivia.html`. Expected: "Start game" is greyed out. Choose `questions.json`.
   Expected: `questions.json ("Starter pack"): 18 questions ready.` and, until you have
   marked them checked, one line under "Have a look at these": 18 of 18 questions are
   not marked checked.
2. Keep two teams, set rounds to 2 and seconds to 15. Expected note: "4 of 18 unused
   questions will be asked." Start. Expected: "Round 1 of 2 · question 1 of 4" and
   "Team 1, this one is yours". Click the right answer. Expected: it turns green,
   "Correct. +10 for Team 1.", button "Next question". For Team 2 click a wrong answer.
   Expected: your click red, the right one green, "Not this time. The answer was ...",
   button "Show scores". Scoreboard: "After round 1 of 2", Team 1 in place 1 with 10,
   Team 2 in place 2 with 0.
3. Start round 2 and do not click anything. Expected: after 15 seconds, "Time is up.
   The answer was ..." and no points.
4. Team 2 answers correctly. "Show scores". Expected: "Final scores", "It is a tie
   between Team 1 and Team 2.", both teams in place 1 with 10. Click "New game".
   Expected: back at setup, and the note now counts 14 unused questions.
5. Play six questions and note the letter of the right answer each time. Expected: a
   mix (with `?seed=7` and three teams the run here gave C D D B A A). On the staged
   file: A every time.
6. `node tests/check_trivia.js`. Expected: 32 lines starting PASS, "All checks
   passed.", and the position line reads 25%, 25%, 26%, 24%.
   `node tests/check_trivia.js trivia-staged-bug.html`: one FAIL, with 100%, 0%, 0%, 0%.
7. `node check-pack.js questions-ai-draft.json`. Expected: 3 lines starting ERROR, 2
   starting LOOK, "3 error(s). The game will not start with this file." Choose the same
   file in the game. Expected: "3 problem(s) to fix before you can play." and Start
   stays greyed out.
8. The input chosen to break it: in a copy of `questions.json`, delete the comma at the
   end of the first `"category": "Science",` line and choose that file. Expected: "1
   problem(s) to fix before you can play." and "This file is not valid JSON: Expected
   ',' or '}' after property value in JSON at position 86 (line 6 column 7)". The
   wording of that message comes from the browser and differs between browsers.
9. After fixing the draft (or with `questions-ai-draft-fixed.json`): choose it.
   Expected: "8 questions ready.", no errors, Start available, and one line saying 8 of
   8 are not marked checked, until you set them to true.

## The one idea

A program can check that an answer is well formed. Only a person with a source can
check that it is true. It is the difference between a spell checker and a fact checker:
a sentence can be spelled perfectly and still be wrong. Use AI and code for the first
kind of checking as much as you like, keep the second kind for yourself, and write down
which answers you have confirmed.

## Viewer challenge and next episode

Challenge: add a picture round or a "steal". The steal is the smaller change: when a
team answers wrongly, the next team may try the same question for half points. First
prompt:

> Add a steal rule to my trivia game. When a team gives a wrong answer (not when time
> runs out), do not reveal the right answer yet: the next team gets one try at the same
> question with the wrong option greyed out and a fresh timer, for 5 points. After
> that, reveal the answer and carry on with the normal turn order. Put the scoring rule
> in `TriviaLogic` as a function I can test, and tell me three situations I should play
> through to check it, including a two-team game and a steal on the last question of a
> round.

Next episode: that was the last of the everyday builds. The next series starts making
games from nothing: your first game in the browser, "Star Catcher", in one HTML file
and about fifteen minutes. If you could follow this page, you can follow that one.

## Description, chapters, tags

- **Description:** Build a trivia game for your next game night: one web page, teams, a
  timer, a scoreboard, and questions in a plain file you can edit. Then let AI draft a
  question pack and catch what it gets wrong: repeated questions, an answer that is
  always A, a wrong "fact" and a question with two right answers.
- **Chapters:**
  - `0:00 A trivia night in one page`
  - `0:30 Questions live in a file`
  - `1:30 The build prompt`
  - `4:00 Make your own questions, break the file on purpose`
  - `5:15 Why is the answer always A?`
  - `7:30 Let AI draft a pack, then check it`
  - `9:15 The mistakes a checker cannot see`
  - `12:00 A full game`
  - `13:15 The one idea, and what is next`
- **Tags:** trivia game, game night, build with AI, javascript, JSON, fact checking AI,
  beginner coding, shuffle algorithm

## Verification status

- **Run here:**
  - `node tests/check_trivia.js` (Node 22, Linux): 32 of 32 pass on `trivia.html`;
    position shares 25%, 25%, 26%, 24% over 4000 runs with a fixed seed. On
    `trivia-staged-bug.html`: 1 fail (100%, 0%, 0%, 0%), 31 pass.
  - `node check-pack.js questions.json`: no errors, 1 line to look at (18 of 18
    unchecked). `node check-pack.js questions-ai-draft.json`: the 3 errors and 2 lines
    to look at quoted above, exit code 1. `node check-pack.js
    questions-ai-draft-fixed.json`: no errors, 1 line to look at.
  - `node tests/browser_check.js` (headless Chromium through Playwright, `?seed=7`):
    32 of 32 pass on the working page: a three-team, two-round game with a right
    answer, a wrong answer, a timeout (the page clock moved forward 15 seconds by the
    test), the round scoreboard, a three-way tie, a new game using only unused
    questions, the draft file refused, a team name containing HTML shown as plain text,
    no console errors. On the staged page the same script fails 1 check: the right
    answer was A six times out of six.
  - Steps 1-4 and 7-9 of "Test it on camera" were also run literally in headless
    Chromium (two teams, 2 rounds, 15 seconds, no seed); the expected texts in those
    steps are what the page showed.
  - `screenshot.png` was taken by `browser_check.js`: 1280x720, first question, 11
    seconds left.
- **Not run:**
  - No AI assistant was used here, so P1-P4 have not been sent to one. The draft pack
    is hand-written to imitate an AI draft. Send P1 and P3 off camera first.
  - The facts in `questions.json`, and the corrections under "The catch" (Mars has two
    moons; Antarctica is the largest desert; the flags of Poland and Indonesia), were
    written from general knowledge and not looked up while writing. That is why every
    question is marked `"checked": false`. Confirm all of them in a reference before
    filming.
  - Firefox and Safari were not run; only Chromium. The JSON error text in step 8 is
    Chromium's.
  - The timer was tested by moving the page clock, not by waiting 15 real seconds, and
    the game was not played by a real group reading from across a room. Do one real
    run-through with the timer.
  - `check-pack.js` and `check_trivia.js` were run on Linux only.
- **Depends on the AI's answer:** whether the shuffle bug appears (if not, use the
  staged file and say so); whether P1 uses `fetch` (if so, show the error and ask for
  the file picker); what is wrong with the P3 draft, which will differ every time; how
  useful P4's list is; all button and message wording, which in the steps above is the
  reference page's.
