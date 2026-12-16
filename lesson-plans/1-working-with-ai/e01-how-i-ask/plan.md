# S1E01: How I actually ask an AI for code

## At a glance

- **Promise:** after this the viewer can write a request with four parts (goal,
  context, constraints, how you will test it) and get working code on the first or
  second try instead of the fifth.
- **You build:** a bill splitter with tip, in one HTML file, whose shares always add up
  to the exact total.
- **Runtime target:** 10-12 minutes.
- **Viewer needs:** a web browser, a plain text editor, and any AI assistant. No
  earlier episodes.
- **Working titles:**
  - How I actually ask an AI for code
  - The 4-part prompt that gets working code
  - Same task, two prompts: why one works
- **Thumbnail idea:** the two results side by side: left card showing "33.33 x 3 =
  99.99" with a red cross, right card showing "33.34 / 33.33 / 33.33" with a green
  tick. Words: "SAME AI. BETTER ASK."

## Why this is worth an episode

Every later episode starts with a prompt, so this is the habit the rest of the show
stands on. The skill is not "magic words": it is noticing that anything you leave out,
the AI decides for you, silently. A viewer who never needs a bill splitter still walks
away with a four-line checklist that works for any request, code or not.

## New to you?

- **One HTML file.** A web page is a text file ending in `.html`. It can hold the
  layout (HTML), the looks (CSS, inside `<style>`) and the behaviour (JavaScript,
  inside `<script>`) all together. Double-click it and the browser runs it. Nothing is
  installed and nothing goes online. This is the easiest way to get something real from
  an AI, and Series 3 uses the same trick for games.
- **Why money goes wrong in code.** Computers store numbers like 0.1 in binary, where
  they cannot be written exactly, the same way 1/3 cannot be written exactly in
  decimals. In the browser console, `0.1 + 0.2` gives `0.30000000000000004`. The usual
  cure is to keep money as a whole number of the smallest unit (8640 cents, not 86.40)
  and only add the decimal point when you show it.
- **The lost cent.** 100.00 divided by 3 is 33.333... If the code rounds each share to
  two decimals it shows 33.33 three times, which is 99.99. One cent has gone missing.
  The fix is to split whole cents: everyone gets 3333, and the 1 cent left over goes to
  one person. `Math.floor` rounds down; the remainder is what is left over.
- **`toFixed(2)`** turns a number into text with two decimals. It is fine for showing a
  number and is where the lost cent usually comes from when it is used on each share.
- **The four parts.** Goal: what it is for and who uses it. Context: where it runs and
  what you already have. Constraints: the rules it must follow, including what it must
  not do. Test: one or two concrete inputs with the output you expect. The test part
  does the most work, because it forces the AI to check its own answer against a
  number, and it gives you something to check the moment the code arrives.
- **Try off camera:** send P1 and P2 to your assistant twice each. See how much the P1
  answers differ from each other and how little the P2 answers do. That difference is
  the episode.

## Before you film

- Text editor and browser installed. Any editor that saves plain text works; name the
  one you use and say the official site is where to get it.
- Make an empty folder, for example `bill-splitter/`, for the files you save on camera.
- Open `example/bill-splitter.html` once (double-click it) so you know the target.
  Open `example/screenshot.png` to see how it should look.
- Optional check that the reference is intact, from the `example/` folder:
  `node --test tests/logic.test.js` (needs Node; expect 10 passing).
- Start a fresh AI conversation with no earlier messages and no saved instructions that
  would change its answers. Start a second fresh one for the good prompt, so the vague
  attempt does not leak into it.
- Have `example/staged-vague-answer.html` ready in case the vague prompt gets a
  surprisingly good answer on the day.
- Browser zoom 150%, editor font 18 or larger, close other tabs and notifications.
- Have a plain text note open to type the four headings into.

## Cold open (first 30 seconds)

On screen: the finished bill splitter. Type `100`, tap 0% tip, set 3 people. The three
shares appear: 33.34, 33.33, 33.33, and the line "Shares add up to 100.00". Cut to the
other page with the same numbers: "Each person pays: 33.33".

Say: both of these came from the same AI, a minute apart. One loses a cent every time
three people split a hundred. The only difference is how I asked. Here is how I ask.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | AI chat, then the first page in the browser | This is how most people ask. It gives you something that runs, which is why it feels fine. Count the decisions it made for you: tip or no tip, what happens with bad input, how it rounds. | Send P1. Save the answer as `first-try.html`, open it. Try 100 and 3, then 100 and 0. |
| 2 | 1:45-3:00 | A text note with four headings | The AI did not fail; it guessed. Anything you leave out, it decides. Four parts: Goal, Context, Constraints, Test. | Type the four headings into the note. |
| 3 | 3:00-5:15 | The note filling in, one part at a time | Goal: one sentence, who uses it and when. Context: one file, no internet, phone-sized. Constraints: the rules, including the money rule. Test: real numbers with the answer you expect. | Fill in each part out loud. The finished note is P2. |
| 4 | 5:15-6:45 | New AI chat, answer arriving, file saved and opened | Read before you run: look for the word "cents" and for how it divides. You are not reading every line, you are looking for your constraints. | Send P2 in a fresh chat. Save as `bill-splitter.html`, open it. |
| 5 | 6:45-8:45 | The page, numbers going in | These are the tests you promised in the prompt, so run them. Then try to break it. | Do "Test it on camera" steps 1 to 7. |
| 6 | 8:45-10:15 | The lost cent on screen, then the fix prompt | Even a good prompt does not guarantee this. The test caught it, not me reading code. A fix request has the same shape: what I did, what I saw, what I expected. | If the answer has the lost cent, show it. If not, open the staged file and say it is staged. Send P3. |
| 7 | 10:15-11:15 | Both pages side by side, then the four headings | The one idea. Challenge. Next episode. | Say "The one idea". Show the challenge prompt on screen. |

## Prompts

**P1 (the vague one, on purpose)**

> Make me a bill splitter.

A typical answer is a small page or script with a total, a number of people and a
"split" button. It usually has no tip, no checks on what you type, and divides with
ordinary decimal numbers. `example/staged-vague-answer.html` is a fair example of the
kind. If your answer is better than that (some will be), do not fake it: point out
which decisions the AI made that you never asked for, and that a second try gives a
different set. Sending P1 twice and showing two different apps makes the point well.

**P2 (the four parts)**

> Goal: I want a bill splitter I can open on my phone at a restaurant. I type the bill
> total, pick a tip, set how many people are paying, and it shows what each person
> pays.
>
> Context: Make it one self-contained HTML file with the CSS and JavaScript inside it.
> No libraries, no internet needed. I will open it by double-clicking the file. I am a
> beginner, so use plain JavaScript with short comments.
>
> Constraints:
> - Tip buttons for 0%, 10%, 15% and 20%, plus a box for another percent. 15% is
>   selected at the start.
> - People is a whole number from 1 to 50, with minus and plus buttons.
> - The result updates as I type. No "calculate" button.
> - Keep all money as a whole number of cents inside the code. Never round each share
>   on its own. Every share is a whole number of cents and the shares must add up to
>   exactly the total. If it does not divide evenly, the first people in the list pay
>   one cent more.
> - Show the bill, the tip, the total, one line per person, and a line that says what
>   the shares add up to.
> - If I type something that is not a sensible amount (letters, a negative number,
>   more than two decimals, 0 people), show a clear message instead of a result. Never
>   show NaN or Infinity.
> - Do not show a currency symbol.
>
> How I will test it:
> - 86.40 with 15% tip between 4 people: tip 12.96, total 99.36, each pays 24.84.
> - 100.00 with 0% tip between 3 people: 33.34, 33.33, 33.33, adding up to 100.00.
> - 0 people, or "abc" as the bill: a message, not a number.
>
> Before you give me the code, check it against those three tests.

A good answer: one complete HTML file; money turned into whole cents early (look for
`* 100`, `cents`, or `Math.round`); a split that uses `Math.floor` and a remainder (or
`%`); a visible message for bad input. It does not need to match the reference line for
line. Layout, colours and wording will differ and that is fine. What must be true: all
three tests in the prompt give exactly the numbers you wrote. If one does not, that is
segment 6, not a problem.

If the answer is cut off part way, ask "continue from where you stopped" or ask for the
whole file again. If it gives several files, say "one file, as I asked" and point at the
Context part: this shows that constraints are something you can hold it to.

**P3 (the fix request, same shape)**

> I opened the page and typed 100 as the bill, 0% tip, 3 people. It shows 33.33 for
> each person, which adds up to 99.99. I expected 33.34, 33.33, 33.33, adding up to
> 100.00. Keep the money as whole cents, give the leftover cents one each to the first
> people, and give me the whole file again.

A good answer changes how the split is done (whole cents, leftover handed out) and
returns the complete file. If it only changes how the numbers are displayed, the 100
and 3 test will still fail: run it again and say so. If it apologises and returns code
with the same bug, paste the test result again. Do not argue with it; show it the
numbers.

## Reference solution

Files in `example/`:

- `bill-splitter.html`: the finished page. Double-click to open.
- `staged-vague-answer.html`: a staged answer to the vague prompt, with the lost cent
  and no input checks. For segments 1 and 6 if you need it.
- `tests/logic.test.js`: checks the money logic of `bill-splitter.html`. Run from
  `example/` with `node --test tests/logic.test.js`.
- `screenshot.png`: the page showing 100 between 3.

The part to point at on camera is the split. Everything is in cents by this point:

```js
function splitCents(totalCents, people) {
  const base = Math.floor(totalCents / people);
  const leftover = totalCents - base * people;
  const shares = [];
  for (let i = 0; i < people; i++) {
    shares.push(i < leftover ? base + 1 : base);
  }
  return shares;
}
```

- `base` is what everyone pays at least: 10000 cents between 3 is 3333.
- `leftover` is what that misses: 10000 minus 9999 is 1 cent.
- The loop gives the first `leftover` people one extra cent. Result: 3334, 3333, 3333.
- Nothing here can lose a cent, because nothing is rounded. That is the whole trick.

The other thing worth ten seconds: the bill text is turned into cents without ever
becoming a decimal number. `parseMoneyToCents("86.40")` reads the digits before and
after the point and returns 8640. Text that does not look like money returns `null`,
and the page shows a message.

Compare with the staged file, where the entire calculation is:

```js
const each = bill / people;
... "Each person pays: " + each.toFixed(2);
```

## The catch

**The lost cent.** Asked to split a bill, an AI very often divides and then rounds each
share to two decimals for display. It looks right for almost every input you would try
casually (86.40 between 4 is fine), and it is wrong whenever the total does not divide
evenly. This can happen even after a good prompt: the money rule in P2 makes it much
less likely, and the test in P2 is what catches it when it still happens.

How it looks: 100 between 3 shows 33.33 for everyone. Three times 33.33 is 99.99.

How to notice: you do not need to read the code. Run the second test from your own
prompt and add up the shares. Reading helps too: `toFixed(2)` applied to a single share,
or a division with no `Math.floor` or remainder anywhere, is the tell.

The fix: P3. Same shape as the first prompt: what I did, what I saw, what I expected.

**If it does not happen on the day:** open `example/staged-vague-answer.html`, type 100
and 3, press Split. It shows "Each person pays: 33.33". Then try 100 and 0 people: it
shows "Each person pays: Infinity". Say on camera that this file is staged: it is an
example of the common answer, not what your AI wrote today. Then show P3 as the prompt
you would send, without needing to send it.

## Test it on camera

All of these were run against `example/bill-splitter.html`. With the AI's version the
layout will differ; the numbers must not.

1. Bill `86.40`, tip 15%, 4 people. Expect: tip 12.96, total 99.36, four shares of
   24.84, "Shares add up to 99.36".
2. Bill `100`, tip 0%, 3 people. Expect: 33.34, 33.33, 33.33, "Shares add up to
   100.00".
3. Bill `100`, tip 20%, 7 people. Expect: total 120.00, two shares of 17.15 and five of
   17.14, adding up to 120.00.
4. Bill `20`, type `12.5` in the other-percent box, 3 people. Expect: tip 2.50, total
   22.50, three shares of 7.50.
5. Break it: people `0`. Expect the message "People must be a whole number from 1 to
   50." and no result. Same message for `2.5`.
6. Break it: bill `abc`, then `-20`, then `10.999`. Expect the message "Enter the bill
   as a number with at most two decimals, for example 86.40." each time.
7. Smallest case: bill `0.01`, tip 0%, 3 people. Expect 0.01, 0.00, 0.00, adding up to
   0.01.
8. For contrast, the staged file with 100 and 3: "Each person pays: 33.33". With 100
   and 0: "Each person pays: Infinity". With the bill left empty: "Each person pays:
   NaN".

## The one idea

Whatever you leave out of a request, the AI decides for you, and it does not tell you
what it decided. Asking for code is like ordering food for someone else: "get me
something" works, but you get what they felt like. Say what it is for, where it will
run, the rules, and how you will check it, and you get your order. The check is the
part people skip and the part that pays most.

## Viewer challenge and next episode

Challenge: make the split uneven. One person had the expensive dish, so let each person
have a weight. First prompt, with the four parts already in it:

> Goal: in my bill splitter (file below), let me give each person a share weight, so
> someone who ate more pays more. Context: same single HTML file, plain JavaScript.
> Constraints: weights are whole numbers from 1 to 5, default 1; money stays in whole
> cents; shares still add up to exactly the total. How I will test it: 100.00, no tip,
> two people with weights 2 and 1 must give 66.67 and 33.33.

Next episode: the code looks right, the answer looks right, and it is wrong on one day
every four years. How to catch what you cannot see by reading: never trust, always
test.

## Description, chapters, tags

- **Description:** The same AI gives two very different bill splitters depending on how
  you ask. This episode shows the four parts I put in every request for code (goal,
  context, constraints, and how I will test it) and builds a bill splitter in one HTML
  file that never loses a cent.
- **Chapters:**
  - `0:00 Same AI, two results`
  - `0:30 The vague prompt`
  - `1:45 What the AI had to guess`
  - `3:00 Writing the four parts`
  - `5:15 Sending it and reading the answer`
  - `6:45 Testing it for real`
  - `8:45 The lost cent`
  - `10:15 The one idea and your challenge`
- **Tags:** AI coding, prompt writing, learn to code, beginner JavaScript, HTML
  project, bill splitter, coding with AI, programming for beginners

## Verification status

- **Run here:**
  - `node --test tests/logic.test.js` in `example/` (Node 22): 10 tests, 10 passed.
    Covers parsing, tip, the split (including every total from 0.00 to 30.00 in steps
    of 0.07 between 1 to 50 people adding up exactly), and formatting.
  - `example/bill-splitter.html` opened in Chromium through Playwright at 1280x720:
    no console errors, no page errors, no network requests beyond the file itself.
    Steps 1 to 7 of "Test it on camera" were performed there and the expected results
    above are the values read from the page. Also checked: `12,50` (comma) is accepted
    as 12.50; a tip of `150` shows "Tip must be a number from 0 to 100."; clearing the
    other-percent box returns to the last tip button.
  - `example/staged-vague-answer.html` opened the same way: step 8 results (33.33,
    Infinity, NaN) are the values read from the page. No page errors.
  - `0.1 + 0.2` giving `0.30000000000000004` was checked in Node 22.
  - `screenshot.png` was taken from the reference page after step 2.
- **Not run:**
  - No prompt was sent to any AI assistant while writing this plan. P1, P2 and P3 are
    untested as prompts. Build it off camera first and adjust the talking points to
    what you actually get.
  - Not opened on a phone or in any browser other than Chromium. The page uses only
    basic features, but check it in the browser you will film in.
  - The viewer challenge (weights) was not built.
- **Depends on the AI's answer:** everything in segments 1, 4 and 6. The vague answer
  may or may not have the lost cent or the Infinity result; the good answer may or may
  not pass test 2 first time. The staged file covers both cases. Error message wording
  in steps 5 and 6 will differ from the reference.
