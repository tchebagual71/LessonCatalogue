# S1E03: Make it explain code you did not write

## At a glance

- **Promise:** after this the viewer can take code they did not write, get an
  explanation they can check, and prove they understand it by changing it themselves.
- **You build:** a password-strength checker in one HTML page, explained line by line,
  then improved by hand with a rule the AI's version did not have.
- **Runtime target:** 10-12 minutes.
- **Viewer needs:** a web browser, a text editor, any AI assistant. S1E01 (how to ask)
  and S1E02 (testing) help but are not required.
- **Working titles:**
  - Make the AI explain code you did not write
  - The AI explained my code. One line of the explanation was wrong
  - Understand any code: explain, explain back, change it
- **Thumbnail idea:** the checker showing "Password123!" rated "Strong" with a big
  question mark over it. Words: "WHY DOES IT SAY THAT?"

## Why this is worth an episode

Working code you cannot explain is borrowed, not owned: you cannot fix it, extend it,
or tell when it is lying to you. The method here has three steps (get a checkable
explanation, say it back in your own words, make one change with your own hands) and
it works on any code in any language. The uncomfortable part, which is the reason to
film it, is that an explanation is also AI output and can be wrong in the same
confident way code can.

## New to you?

- **Regular expression (regex).** A small pattern language for text. In JavaScript a
  regex is written between slashes: `/[a-z]/`. `pattern.test(text)` gives `true` when
  the pattern is found anywhere in the text.
- **Square brackets** mean "one character from this set". `[a-z]` is any one lowercase
  letter from a to z. `[0-9]` is any one digit. `[A-Za-z0-9]` is any one unaccented
  letter or digit.
- **The `^` that causes the trouble.** Inside square brackets, as the first thing, `^`
  means "not": `[^A-Za-z0-9]` is any one character that is not an unaccented letter or
  a digit. A space is such a character. So is `é`, and so is an emoji. Outside
  brackets, `^` means something else entirely (the start of the text). Mixing those
  two up is a classic source of wrong explanations.
- **`>=` and `<`.** `length >= 12` is true for 12 and up. `length < 8` is true for 7
  and down; exactly 8 is not less than 8. "At least", "more than", "or fewer" are
  where spoken explanations slip by one.
- **`Math.min(a, b)`** returns the smaller number. `Math.min(score, 1)` is a cap: the
  score cannot end up above 1. It does not set the score to 1; a 0 stays 0.
- **`.filter(...).length`** keeps the items of a list that pass a test, then counts
  them.
- **`.length` on text** counts JavaScript's storage units, not what you would call
  characters. Most characters are one unit; most emoji are two. Six smiley emoji have
  a length of 12, so they pass an "at least 12 characters" rule. You do not need this
  for the episode, but it is a good example of code doing what it says rather than
  what the label says.
- **The browser console.** Every desktop browser has developer tools with a Console
  tab where you can type JavaScript and see the result. It is usually opened with F12,
  or from the browser menu under developer tools. On a page you have open, the
  console can call that page's functions: with the checker open,
  `checkPassword("abc def")` runs the real code. This is the tool for testing a claim
  in five seconds.
- **What this checker is and is not.** Rule counting (has a capital, has a digit) is
  how many sign-up forms judge passwords, and it is a weak measure: "Password123!"
  passes every rule. What makes a password strong in practice is length and not being
  guessable or reused. The episode says this out loud. It also tells viewers not to
  type real passwords into checkers they find online; this one runs only in the page,
  and for filming you use made-up passwords anyway.
- **Try off camera:** open `example/step1-from-ai.html`, open the console, and run the
  five lines in the answer key at the bottom of `example/staged-wrong-explanation.md`.

## Before you film

- Browser and text editor. Find out how to open the console in your browser and
  practise once; make its font large (zoom the developer tools with the usual zoom
  shortcut while they have focus).
- Make an empty working folder, for example `checker/`.
- Open `example/password-checker.html` to see the finished page and
  `example/screenshot.png` for the target look. Tick "Show what I type".
- Optional check that the reference is intact, from `example/`:
  `node --test tests/checker.test.js` (needs Node; expect 13 passing).
- Read `example/staged-wrong-explanation.md` including the answer key, so you can
  spot the two wrong claims without looking.
- Fresh AI conversation.
- Decide your made-up passwords in advance and use only those on camera:
  `sunshine`, `Sunshine7`, `Sunshine7!`, `Tr4vel-Mug-Lamp`, `abc def`, `Abcdef1!`,
  `Password123!`, `P@ssw0rd123!`. Never type a real one.
- Browser zoom 150%, editor font 18 or larger, notifications off.

## Cold open (first 30 seconds)

On screen: the checker from the AI (`step1-from-ai.html`). Type `Password123!` with
"Show what I type" ticked. Five green ticks, a full bar, "Strong".

Say: an AI wrote this in ten seconds and it runs. It also just told me that
"Password123!" is a strong password. I cannot fix that, because I do not know why it
said it. So before I use this code, I am going to make the AI explain it, check the
explanation, and then change it myself.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | AI chat, then the page in the browser | Getting it is the easy part. Try a few passwords: the bar moves, the ticks change. Then open the file: thirty lines you did not write. | Send P1. Save as `password-checker.html` in your folder, open it, type `sunshine`, `Sunshine7`, `Tr4vel-Mug-Lamp`. |
| 2 | 1:45-3:30 | The explanation, numbered, next to the code | Ask for an explanation you can check: one numbered claim per line, each with an input and the result it predicts. Read it against the code, pointing at each line. | Send P2. Read claims aloud for the five rules and the short-password rule. |
| 3 | 3:30-5:00 | You typing your own version of the explanation | Saying it back is where you find out what you did not follow. Be specific and include your guesses. A wrong guess corrected here is the cheapest mistake you will ever make. | Send P3 with your own words. Read the corrections. |
| 4 | 5:00-7:15 | Browser console next to the page | An explanation is AI output too. Each claim came with a prediction, so run the predictions. Start with the ones that sounded most certain. Two of them do not hold. | Open the console. Run the checks in "Test it on camera" steps 2 to 5. If the AI's explanation was all correct, say so, then show the staged one and say it is staged. |
| 5 | 7:15-9:30 | Editor: the function, your cursor, your typing | Now prove it. The checker calls "Password123!" strong. Add a rule by hand: no AI for this part. If you understood the explanation you know where the rule goes and which line it must come after. | Type the list and the loop from "Reference solution". Save, reload. |
| 6 | 9:30-10:30 | The page with the new rule working, then one it misses | It catches "Password123!" now. It does not catch "P@ssw0rd123!". Say what this kind of checker cannot do. | Do "Test it on camera" steps 6 to 9. |
| 7 | 10:30-11:15 | The three steps as text on screen | The one idea. Challenge. Next episode. | Say "The one idea". |

## Prompts

**P1 (get the code)**

> Goal: a password-strength checker I can open in a browser to see how sign-up forms
> judge passwords.
>
> Context: one self-contained HTML file, CSS and plain JavaScript inside it, no
> libraries, nothing sent or saved anywhere. I am a beginner.
>
> Constraints:
> - A password box with a "show what I type" checkbox, a coloured strength bar, a
>   word for the strength, and a checklist of rules with a tick or cross for each.
> - Put the logic in one function, `checkPassword(password)`, separate from the code
>   that updates the page. It returns an object with `score` (0 to 5), `label`,
>   `checks` (a list of `{ label, pass }`) and `warning` (text, empty when there is
>   none).
> - Five rules, one point each: at least 12 characters; a lowercase letter; an
>   uppercase letter; a digit; a symbol. Use one short regular expression per
>   character rule.
> - If the password is shorter than 8 characters, cap the score at 1 and set the
>   warning to "Shorter than 8 characters."
> - Labels by score: 0 and 1 "Very weak", 2 "Weak", 3 "Okay", 4 "Good", 5 "Strong".
> - Update as I type.
>
> How I will test it: "sunshine" is Very weak, "Sunshine7" is Okay, "Sunshine7!" is
> Good, "Tr4vel-Mug-Lamp" is Strong, "Ab1!xyz" is Very weak with the warning.

A good answer: one HTML file with a `checkPassword` function that can be called from
the console, five rule lines, and a cap for short passwords. The regular expressions
may be written differently from the reference (`/\d/` for a digit, `/[^\w\s]/` or a
list of punctuation for a symbol). That is fine and makes segment 4 more interesting:
whatever it wrote for "symbol", find out by testing whether a space counts. If
`checkPassword` is not reachable from the console (for example the code is wrapped in
a module or another function), ask: "Make `checkPassword` a normal top-level function
so I can call it from the browser console." If the answer drifts far from this shape,
film with `example/step1-from-ai.html` and say it is the version you got when you
prepared.

**P2 (an explanation you can check)**

> Explain the `checkPassword` function in the file below, line by line, for a
> beginner. Rules for the explanation:
> - One numbered claim per line of code. Say what the line does, not what it is for.
> - For every regular expression, say exactly which characters match and which do
>   not, including what happens with a space and with an accented letter such as é.
> - For every comparison (`>=`, `<`), say what happens at the exact boundary number.
> - After each claim, give one line I can paste into the browser console and the
>   result you predict, so I can check you.
> - If you are not sure about something, say so instead of guessing.
>
> [paste the whole file]

A good answer is a numbered list where every item has a concrete prediction, for
example "`checkPassword("abc def").checks[4].pass` gives `true`". The predictions are
the point: an explanation without them cannot be checked, only believed. If it gives a
general summary instead ("this function evaluates password strength using several
criteria"), reply: "That is a summary. I asked for one numbered claim per line with a
console check for each." Compare what you get with the correct walkthrough in
"Reference solution".

**P3 (explain it back)**

Write this in your own words on camera. An example of the shape, with one honest guess
left in:

> Here is my understanding of `checkPassword`. Tell me exactly where I am wrong or
> vague. Do not be polite about it and do not re-explain the parts I got right.
>
> It makes a list of five yes/no rules. The score is how many are yes. The symbol
> rule looks for punctuation like ! or ?. If the password is 8 characters or shorter
> the score becomes 1. Then it picks a word from the list using the score as the
> position.

A good answer corrects at least: "8 or shorter" (it is shorter than 8, so exactly 8 is
not capped) and "becomes 1" (it is capped at 1; 0 stays 0). It may or may not pick up
"punctuation": if it lets that through, you have just watched it agree with a wrong
statement, which is worth saying on camera and is the lead-in to segment 4. Whatever
it says, the console decides, not the conversation.

## Reference solution

Files in `example/`:

- `step1-from-ai.html`: the checker as it stands after P1, before your change.
- `password-checker.html`: the finished page, with the rule you add by hand.
- `staged-wrong-explanation.md`: a staged explanation with two wrong claims and an
  answer key at the bottom.
- `tests/checker.test.js`: checks both pages' logic, including the two claims the
  staged explanation gets wrong. Run from `example/` with
  `node --test tests/checker.test.js`.
- `screenshot.png`: the finished page rating `Password123!`.

Open either page by double-clicking it.

The function after P1, with the correct explanation for you to hold the AI's against:

```js
const LABELS = ["Very weak", "Very weak", "Weak", "Okay", "Good", "Strong"];

function checkPassword(password) {
  const checks = [
    { label: "At least 12 characters", pass: password.length >= 12 },
    { label: "A lowercase letter", pass: /[a-z]/.test(password) },
    { label: "An uppercase letter", pass: /[A-Z]/.test(password) },
    { label: "A digit", pass: /[0-9]/.test(password) },
    { label: "A symbol", pass: /[^A-Za-z0-9]/.test(password) },
  ];

  let score = checks.filter(function (check) { return check.pass; }).length;

  let warning = "";
  if (password.length < 8) {
    score = Math.min(score, 1);
    warning = "Shorter than 8 characters.";
  }

  return { score: score, label: LABELS[score], checks: checks, warning: warning };
}
```

- `checks` is a list of five objects. `pass` is worked out right there, so each is
  already `true` or `false`.
- `password.length >= 12`: true at exactly 12 and above; false at 11.
- `/[a-z]/`, `/[A-Z]/`, `/[0-9]/`: true if at least one such character appears
  anywhere. Accented letters do not match `[a-z]` or `[A-Z]`.
- `/[^A-Za-z0-9]/`: true if at least one character is anything other than an
  unaccented letter or a digit. That includes `!` and `?`, and also a space, `é`, and
  emoji. The label says "A symbol"; the code says "anything else".
- `checks.filter(...).length`: how many of the five passed, 0 to 5.
- `if (password.length < 8)`: 7 or fewer. Exactly 8 skips this block.
- `Math.min(score, 1)`: a cap. 4 becomes 1; 0 stays 0.
- `LABELS[score]`: the word at that position in the list; positions start at 0.

The change you make by hand in segment 5. Above the function:

```js
const COMMON_PARTS = ["password", "qwerty", "123456", "letmein", "abc123", "iloveyou"];
```

Inside the function, after the short-password block and before `return`:

```js
  const lower = password.toLowerCase();
  for (const part of COMMON_PARTS) {
    if (lower.includes(part)) {
      score = Math.min(score, 1);
      warning = 'Built on "' + part + '", one of the most used passwords.';
    }
  }
```

- `toLowerCase()` so that `PASSWORD` and `Password` are caught too.
- `includes(part)` is true when the piece appears anywhere inside.
- It reuses `Math.min` and `warning`, which you now understand because you had them
  explained. That is why this change is small.
- Where it goes matters: after `score` exists, before `return`. Put it above
  `let score` and typing a password containing one of the pieces stops with
  `ReferenceError: Cannot access 'score' before initialization` in the console. If
  that happens on camera, keep it; reading error messages is next episode's subject.

## The catch

**A confident explanation that is wrong.** Asked to explain code, an AI produces fluent
text that describes what code like this usually does, or what the label says it does,
which is not always what this code does. The places it slips are predictable: what a
regular expression matches at its edges (spaces, accents), and comparisons at the
boundary number ("8 or fewer" for `< 8`).

How it looks: exactly like a correct explanation. Same tone, same numbering. In
`example/staged-wrong-explanation.md`, claim 6 says spaces and accented letters do not
count as symbols, and claim 8 says a password of 8 characters or fewer is always
"Very weak". Both are false for this code.

How to notice: turn the claim into a prediction and run it in the console. Claim 6
predicts `checkPassword("abc def").checks[4].pass` is `false`; it is `true`. Claim 8
predicts `checkPassword("Abcdef1!").label` is `"Very weak"`; it is `"Good"`. This is
why P2 demands a console line with every claim: a claim with a prediction can be
caught, a claim without one can only be believed.

The fix: tell the AI what you ran and what came back, and ask it to correct the
explanation: "You said a space does not count as a symbol. I ran
`checkPassword("abc def").checks[4].pass` and got `true`. Correct claim 6 and tell me
what `^` means inside square brackets." Then decide whether the code or the label
should change; here the honest label would be "Something other than a letter or
digit".

**If it does not happen on the day:** a careful explanation from P2 may get every
claim right, and its predictions will all hold. Run two or three of them anyway and
say they held. Then open `example/staged-wrong-explanation.md` (stop scrolling before
the answer key), say that it is staged: an example of what a wrong explanation looks
like, written for this episode. Ask the viewer to pick the wrong claims before you
test them.

## Test it on camera

All results were produced with the files in `example/`, in Chromium, typing into the
page or calling `checkPassword` in the page's context.

1. In `step1-from-ai.html`, with "Show what I type" ticked: `sunshine` gives
   "Very weak" (one tick); `Sunshine7` gives "Okay"; `Sunshine7!` gives "Good";
   `Tr4vel-Mug-Lamp` gives "Strong" with five ticks.
2. Console: `checkPassword("abc def").checks[4].pass`. Expect `true`. The space
   counted as a symbol.
3. Console: `checkPassword("café").checks[4].pass`. Expect `true`. Then
   `checkPassword("abcdef").checks[4].pass`. Expect `false`.
4. Console: `checkPassword("Abcdef1!").label`. Expect `"Good"`. Eight characters is
   not capped.
5. Console: `checkPassword("Abcde1!").label`. Expect `"Very weak"`. Seven characters
   is. On the page, the same password shows the warning "Shorter than 8 characters."
6. Break it, before your change: type `Password123!` into `step1-from-ai.html`. Expect
   "Strong", five ticks, no warning.
7. After your change (`password-checker.html`): `Password123!` gives "Very weak" with
   the warning `Built on "password", one of the most used passwords.` The five ticks
   stay green, which is the point: it passes every rule and is still weak.
8. Check you broke nothing: `Tr4vel-Mug-Lamp` still gives "Strong" with no warning;
   `Sunshine7!` still gives "Good".
9. Break it again, honestly: `P@ssw0rd123!` gives "Strong". The list does not catch
   swapped letters. Also try `correct horse battery staple`: "Okay", three ticks,
   though it is far longer than anything above.

## The one idea

Understanding code is something you do, not something you are told. Getting an
explanation is like being shown a route on a map; explaining it back is describing the
route to someone else; making a change is walking it without the map. And the map can
be wrong, so check it against the ground: every claim about code can be turned into
something you run.

## Viewer challenge and next episode

Challenge: the label "A symbol" is not what the code checks. Decide what you want (for
example, a space should not count) and change it yourself first. Then ask the AI to
review your change rather than write it:

> Here is my `checkPassword` function. I changed the symbol rule so that a space does
> not count. Do not rewrite it. Tell me whether my change does what I intended, and
> give me three console lines with the results you predict so I can check.

Next episode: a Python word counter that crashes with a red error. The debug loop: how
to get from an error message to a fix you have checked, without guessing.

## Description, chapters, tags

- **Description:** An AI wrote a password-strength checker for me in seconds, and it
  called "Password123!" strong. This episode shows how I make an AI explain code line
  by line in a way I can check, how I caught an explanation that was wrong, and how I
  proved I understood the code by changing it myself.
- **Chapters:**
  - `0:00 It works, and I cannot say why`
  - `0:30 Getting the code`
  - `1:45 An explanation you can check`
  - `3:30 Explaining it back`
  - `5:00 Testing the explanation`
  - `7:15 Changing it by hand`
  - `9:30 What it still misses`
  - `10:30 The one idea and your challenge`
- **Tags:** AI coding, understand code, JavaScript for beginners, regular expressions,
  password checker, learn to code, coding with AI, browser console

## Verification status

- **Run here:**
  - `node --test tests/checker.test.js` in `example/` (Node 22): 13 tests, 13 passed.
    They load the logic out of both HTML files and cover the labels, the short
    password cap, the 12-character boundary, both false claims from the staged
    explanation, and the before and after of the hand-made change.
  - Both pages opened in Chromium through Playwright at 1280x720: no console errors,
    no page errors, no network requests beyond the file itself. The "Show what I
    type" checkbox switches the box between hidden and visible text.
  - Steps 1 to 9 of "Test it on camera" were performed there (typing into the page;
    the console lines were evaluated in the page's context, which is what the console
    does). The expected results are the values read back.
  - Also evaluated in the page: `"😀".length` is 2, and six of that emoji are rated
    "Weak" with the "At least 12 characters" and "A symbol" rules ticked.
  - `screenshot.png` was taken from `password-checker.html` with `Password123!`
    typed and "Show what I type" ticked.
- **Not run:**
  - No prompt was sent to any AI assistant. P1 to P3 are untested as prompts, and the
    staged explanation was written by hand for this plan.
  - The console lines were not typed into a real developer-tools window by a person,
    and the shortcut for opening the console was not checked in any particular
    browser. Confirm both in the browser you film in.
  - Putting the new rule above `let score` was run only as a cut-down copy of the
    function in Node 22, where it raised
    `ReferenceError: Cannot access 'score' before initialization`. It was not tried
    in the page itself.
  - The viewer challenge was not built.
- **Depends on the AI's answer:** the exact regular expressions in P1's answer (so
  whether a space counts as a symbol in your version; test it, do not assume), whether
  P2's explanation contains any wrong claim, and what P3's reply corrects. Step
  numbers 2 to 5 assume the symbol rule is the fifth item in `checks`; adjust the
  index if your version orders them differently.
