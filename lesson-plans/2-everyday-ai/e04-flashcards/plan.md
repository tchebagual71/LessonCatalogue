# S2E04: Turn your notes into a quiz

## At a glance

- **Promise:** after this the viewer can build their own flashcard app in one file,
  have an AI turn their notes into cards, and check those cards so they do not
  memorise something the AI got wrong.
- **You build:** `flashcards.html`: paste or load cards in a plain text format, quiz
  yourself, mark each card right or missed, missed cards come back sooner, and
  progress is saved in the browser. With your notes pasted in, it holds back any card
  whose source sentence is not in the notes.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser, a plain text editor, any AI assistant. No installs.
  No earlier episodes needed; S1E02 (never trust, always test) is the same habit.
- **Working titles:**
  - Turn your notes into flashcards with AI (then check them)
  - I built a flashcard app in one file, and the AI lied on card 3
  - Study with AI without memorising its mistakes
- **Thumbnail idea:** one large flashcard: "Which port does HTTPS use?" and the
  answer "80" circled in red. Words: "CONFIDENTLY WRONG".

## Why this is worth an episode

Flashcards are where an AI mistake does the most damage: the whole point of a card is
to burn its answer into your memory, and you made the card because you do not know
the subject yet. The skill underneath is making the AI show where each claim came
from, and checking the claim against the source and not against how sure it sounds.
That applies to any summary, any answer about a document, any set of facts.

## New to you?

- **localStorage.** A small storage box every browser gives each website (or each
  local file). It holds text under a name, and it is still there after you close the
  tab. The app keeps one entry, `flashcards.v1`. Only text can go in, so the app turns
  its data into text with `JSON.stringify` and back with `JSON.parse`. You can look
  at it: open the browser's developer tools (F12), "Application" tab (called
  "Storage" in some browsers), "Local Storage".
- **What localStorage is not.** It is not an account and not a backup. It lives in
  that one browser on that one computer. Clearing browsing data deletes it. A private
  window forgets it when closed. Another browser does not see it.
- **Opened as a file.** Double-clicking the file opens it with an address that starts
  with `file:`. Saving works that way in normal use, but browsers treat local files
  more strictly than websites. In the automated browser used to check this example,
  a page opened as a file lost its saved data on about 1 reload in 15; served from
  the computer it never did. If your browser forgets between reloads, open a terminal
  in `example/`, run `python -m http.server 8000`, and open `localhost:8000/flashcards.html`
  in the browser. Test your own setup before filming.
- **Why missed cards come back.** Seeing a card again shortly after you got it wrong
  is what makes it stick; cards you know need less of your time. This app uses the
  simplest version of that: the cards are a pile (programmers say "queue"). A card you
  get right leaves the pile. A card you miss goes back in, three cards down. The round
  ends when the pile is empty. Between rounds it remembers a "streak" per card (how
  many times in a row you got it right) and starts the next round with the lowest
  streaks. Proper spaced-repetition apps space cards over days; that is the viewer
  challenge.
- **You mark yourself.** The app does not judge your answer. You say it out loud or
  in your head, reveal, and press "I got it" or "I missed it". That is how paper
  flashcards work, and it avoids the app rejecting a correct answer over a typo.
- **The card format.** Plain text: a `Q:` line, an `A:` line, an optional `S:` line
  (the source sentence), a blank line between cards. Chosen because an AI can write
  it reliably and you can fix it in any text editor.
- **The source check, and its limit.** With your notes pasted in, the app looks for
  each card's `S:` sentence inside the notes, ignoring capitals and extra spaces. If
  it is not there, the card is held out of the quiz. This catches cards built on
  something the AI added from elsewhere or reworded. It cannot catch a card whose
  sentence is real but whose answer does not match it. That one needs your eyes, and
  the review table puts the answer and the sentence side by side to make it quick.
- **textContent, not innerHTML.** When the page shows a card it sets `textContent`,
  which treats the card as plain text. `innerHTML` would treat it as page code, and a
  card containing `<` could then change the page. Worth one sentence on camera.

## Before you film

- Any current browser. No installs.
- Open `example/flashcards.html` (double-click, or serve the folder as described
  above). Click "Use sample", then "Start quiz", and play one round to learn the
  keys: Space shows the answer, 1 is "got it", 2 is "missed it".
- Have these open in the editor: `notes.txt`, `cards-good.txt`,
  `cards-from-ai-staged.txt`.
- Build your own version with P1 off camera first. Then run P2 on `notes.txt` with
  your AI and read what it gives you, so you know before filming whether it makes a
  mistake by itself.
- Reset before each take: click "Reset progress", clear both text boxes, click "Load
  cards". Or use a fresh private window (it starts empty).
- Optional: with Node and the Playwright package installed,
  `node tests/test_flashcards.js` from `example/` runs the checks. Expect
  `13 checks passed`.
- Browser zoom 125% or more so the question text is readable. Close other tabs.
- The notes are about how the web works. They are real facts, kept basic. Say they
  are your sample notes; the viewer will use their own.

## Cold open (first 30 seconds)

Screen: the quiz, already loaded with the eight cards. Answer one, press 1. On the
next, press 2 ("missed it"). Three cards later the missed one is back. Then cut to
the review table with the staged cards: one row highlighted "NOT in notes", and point
at card 3, answer "80", marked "found in notes". Say: I built this in one file, an AI
wrote the cards from my notes, and one of these cards is wrong in a way the app
cannot see. Finding that card is the real lesson.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | `cards-good.txt` in the editor | What a card is: Q, A, and S for the sentence it came from; plain text so you and the AI can both write it; what the app will do | Scroll the file. Read one card aloud |
| 2 | 1:30-3:30 | AI chat with P1; the answer saved and opened | One file, no installs; describe behaviour, not code; ask for the rule for missed cards in numbers; ask for saving; ask that card text is shown as text | Paste P1. Save as `flashcards.html`. Open it. Click "Use sample" |
| 3 | 3:30-5:15 | The quiz running; then the page reloaded | You mark yourself; miss one on purpose and count the cards until it returns; finish the round; reload: the counts are still there and the missed card is first next time | Play the sample round: right, missed, right, right, then the missed card again. Reload. Start again |
| 4 | 5:15-6:45 | The code: `answer`, `orderForRound`, `save`; then developer tools showing the saved entry | The pile; where a missed card is put back; the streak; localStorage holds text, so JSON in and out; what it is not (no account, one browser) | Scroll to the three functions. Open developer tools, show `flashcards.v1` |
| 5 | 6:45-8:15 | `notes.txt`; AI chat with P2 and its answer | Now the useful part: cards from your own notes; ask for the exact sentence each answer came from; "only from my notes" | Paste P2 with the notes under it. Copy the answer |
| 6 | 8:15-10:45 | Review table with notes loaded: one amber row, the rest green | The catch. Held-back card: its "source" is not in the notes. Then read down the green rows: card 3 says HTTPS uses port 80, and the sentence beside it is about HTTP. Green means the sentence exists, not that the answer is right | Load `notes.txt` and the cards (your AI's, or `cards-from-ai-staged.txt`, saying it is staged). Read the summary line aloud. Find card 3 |
| 7 | 10:45-12:00 | Cards box being edited; table all green; then junk pasted in | Fix card 3 from the notes; delete the card that is not from the notes; load again: 8 ready. Then break it: paste notes into the cards box | Edit, "Load cards". Then paste two lines of plain text, "Load cards": two messages, quiz button off |
| 8 | 12:00-13:00 | The quiz with the corrected deck | The one idea; challenge; next episode | Start the quiz. End on a card |

## Prompts

**P1** (the app)

> Build a flashcard app as one HTML file, flashcards.html, with the CSS and
> JavaScript inside it. No libraries, no network.
>
> Cards come from plain text that I paste into a box or load from a .txt file. One
> card is a line starting "Q:" and a line starting "A:", with an optional line
> starting "S:" for the sentence in my notes that the answer came from. Cards are
> separated by a blank line. If the text has lines that do not fit, or a question
> with no answer, skip them and tell me which line numbers, do not crash.
>
> There is a second box where I can paste my notes. If notes are there, check that
> each card's S: sentence appears in the notes, ignoring capitals and extra spaces.
> Show all cards in a table with question, answer, source sentence and the result of
> that check, and leave any card that fails out of the quiz.
>
> The quiz shows one question at a time. I press a button or Space to see the answer,
> then mark it "I got it" (key 1) or "I missed it" (key 2). A card I get right leaves
> the round. A card I miss comes back after 3 other cards. The round ends when no
> cards are left, with a count of how many I missed. Keep, for each card, how many
> times I got it right and missed it, and start the next round with the cards I am
> weakest on. Do not shuffle, so I can predict the order while testing.
>
> Save the cards, the notes and the counts in localStorage so they are there when I
> reopen the page, and cope with saved data that is missing or damaged. Add a "Reset
> progress" button that asks first. Show card text as plain text, never as HTML.
> Keep the logic (reading cards, checking a source, choosing what comes next) in
> functions that do not touch the page, so they can be tested.

A good answer has: a parser that reports problems by line number; a check that
normalises both texts before comparing; a quiz that keeps a list of remaining cards
and re-inserts a missed one; `localStorage` with `JSON.stringify`/`JSON.parse` inside
`try`; `textContent` for card text. The look will differ from the reference and so
will details such as what counts as "weakest". What must be true before you film
with it: miss a card with at least four others left and it is back after exactly
three; reload and the counts are still there; paste `<b>hi</b>` as a question and you
see those characters, not bold text. If any of those fail, tell the AI exactly what
you did and what you saw, or use the reference file.

**P2** (cards from your notes; paste the notes under it)

> Turn the notes below into flashcards for me to study from. Use exactly this format,
> with a blank line between cards and nothing else in your reply:
>
> Q: the question
> A: the answer, as short as it can be
> S: the one sentence from my notes that the answer comes from, copied exactly
>
> Rules: use only what is in my notes. Do not add facts from anywhere else, even if
> they are true. One fact per card. If something in the notes is unclear, leave it
> out. Do not make the S: line by rewording; copy it.
>
> My notes:

A good answer is 8 to 14 cards in the format, each with an `S:` line that is a real
sentence from the notes. Paste it into the Cards box with the notes in the Notes box
and press "Load cards". Whatever the AI gives you, do the two checks in segment 6:
look at any held-back rows, then read every answer against its sentence. If the app
reports lines it could not read, the AI added a heading or numbering: delete those
lines or ask it to resend in the exact format. If every card is right, say so on
camera, then show the staged file.

## Reference solution

Files in `example/`:

- `flashcards.html`: the app. One file, about 390 lines, no dependencies.
- `notes.txt`: the sample notes (basic facts about how the web works).
- `cards-good.txt`: eight correct cards made from those notes.
- `cards-from-ai-staged.txt`: the staged AI answer for the catch. Nine cards, two of
  them bad.
- `screenshot.png`: the quiz with an answer shown. `screenshot-catch.png`: the review
  table with the staged cards (scrolled to the table).
- `tests/test_flashcards.js`: browser checks. `node tests/test_flashcards.js` from
  `example/`. Needs Node and Playwright; the presenter does not need it to film.

To run the app: open `flashcards.html` in a browser.

The part to point at, the pile:

```js
const COME_BACK_AFTER = 3;   // a missed card returns after this many other cards

function answer(queue, stats, gotIt) {
  const [card, ...rest] = queue;
  const s = stats[card.q] || (stats[card.q] = { right: 0, wrong: 0, streak: 0 });
  if (gotIt) { s.right += 1; s.streak += 1; return rest; }
  s.wrong += 1; s.streak = 0;
  const at = Math.min(COME_BACK_AFTER, rest.length);
  return [...rest.slice(0, at), card, ...rest.slice(at)];
}
```

- `queue` is the pile; the first card is the one on screen. `rest` is everything
  under it.
- Got it: the function returns `rest`. The card is simply not in the pile any more.
- Missed: the last line builds a new pile with the card slotted in after three
  others. `Math.min` covers the end of a round, when fewer than three are left.
- `stats` is what gets saved. `streak` back to 0 on a miss is what puts the card at
  the front of the next round (`orderForRound` sorts by it).

The source check:

```js
function checkCard(card, notes) {
  if (normalise(notes) === "") return "no-notes";
  let quote = normalise(card.s).replace(/^["']+|["'.]+$/g, "");
  if (quote === "") return "no-source";
  return normalise(notes).includes(quote) ? "ok" : "not-in-notes";
}
```

- `normalise` lower-cases, turns curly quotes into plain ones and squeezes spaces, so
  a line break in your notes does not cause a false alarm.
- It is a plain "is this text inside that text" test. It knows nothing about meaning.
  Say that out loud: it is the reason for the catch.

## The catch

Asked to make study cards, an AI writes some that are wrong, in the same confident
format as the right ones. Two kinds are common.

1. **A card that is not from your notes.** The AI knows the subject and adds a
   related fact, or rewords a sentence and presents it as a quote. In the staged
   file this is the last card, about status code 503, with a "source" sentence that
   appears nowhere in `notes.txt`. The fact may even be true. It is still not from
   your notes, you cannot check it against them, and it is not what you set out to
   learn. The app catches this kind: the row turns amber, says "NOT in notes", and
   the card is left out of the quiz.
2. **A real sentence, the wrong answer.** Two similar facts sit next to each other
   in the notes and the card mixes them up. Staged card 3: "Which port does HTTPS
   normally use?", answer "80", source "HTTP normally uses port 80." The sentence is
   real, so the app marks it "found in notes". The answer is wrong: the notes say
   HTTPS uses 443. This is the dangerous one, because it passes the automatic check.

How to notice: load the cards with the notes. Deal with amber rows first. Then read
every row, answer against source sentence, asking "does this sentence answer this
question?". Card 3's sentence is about HTTP and the question is about HTTPS. With
eight cards this takes under a minute. The summary line above the table says it:
a found source only proves the sentence exists.

The fix: correct the card in the Cards box from your notes (`A: 443` and
`S: HTTPS normally uses port 443.`), delete the card that is not from the notes, and
press "Load cards". Or go back to the AI: "Card 3 is wrong. My notes say HTTPS uses
port 443. Recheck every card against the notes and resend all of them." Then check
again; a resend can introduce new mistakes.

If it does not happen on the day: use `cards-from-ai-staged.txt`. Say on camera that
you wrote this file to show the two kinds of mistake, and that the AI's own answer
that day happened to be clean, if it was.

## Test it on camera

Results below are what the reference produced when this plan was written.

1. Open the app, click "Use sample". Summary: "4 cards read. 4 ready for the quiz."
   The button reads "Start quiz (4 cards)".
2. Start. First question: "Which port does HTTPS normally use?" Press 1 before
   revealing: nothing happens. Press Space: "443". Press 1.
3. On "Which request method sends data to the server?" press Space, then 2. Answer
   the next two (404, 500) with Space, 1. The POST question is back. The line above
   the card reads "3 of 4 done this round. Missed so far: 1. Cards left in the
   pile: 1." Get it right: "4 cards. You missed 1 time; those cards came back until
   you got them. They will be first next round."
4. Reload the page. The table is still there. The POST row shows "1 / 1" under
   "Right / missed", the first row "1 / 0".
5. Load `notes.txt` with the Notes file button and `cards-good.txt` with the Cards
   file button: "8 cards read. 8 ready for the quiz." Start, get the first right,
   miss the second, get the next three right: the missed card is back, after exactly
   three others.
6. The catch. Load `cards-from-ai-staged.txt` (notes still loaded): "9 cards read. 8
   ready for the quiz, 1 held back until the source is fixed or the card is
   removed." Row 9 (503) is amber, "NOT in notes". Row 3 reads: question about
   HTTPS, answer "80", source "HTTP normally uses port 80.", "found in notes".
7. Fix row 3 and delete card 9 in the Cards box, "Load cards": "8 cards read. 8
   ready for the quiz."
8. Inputs chosen to break it. Paste two lines of ordinary text into the Cards box:
   two messages ("Line 1: does not start with Q:, A: or S:, so it was ignored."),
   and "Start quiz" is greyed out. Then a card with `Q: <img src=x onerror=alert(1)>`
   and `A: <b>bold</b>`: the table shows those characters as text; no image, no
   pop-up.
9. "Reset progress", confirm: every row shows "new". The cards are still there.

## The one idea

When an AI makes study material, make it show the sentence each fact came from, then
check the fact against that sentence yourself. A program can confirm the sentence
exists; only a reader can confirm it says what the card claims. It is like marking
homework with the textbook open: you do not ask the student whether they are sure,
you look at the page.

## Viewer challenge and next episode

Challenge: spread the practice over days. First prompt to try:

> Change my flashcard app so that cards are scheduled by date. Each card has a box
> from 1 to 5. Box 1 is due every day, box 2 every 2 days, box 3 every 4 days, box 4
> every 8, box 5 every 16. Getting a card right moves it up a box; missing it sends it
> back to box 1. A round only includes cards that are due today. Save each card's box
> and next due date in localStorage, and keep reading my old saved data without
> losing it. Show me how to test it without waiting days.

Next episode: planning a trip with an AI, in a town that does not exist, to see
exactly which facts it invents and how to catch a schedule that cannot work.

## Description, chapters, tags

- **Description:** Build a flashcard app in a single HTML file: load cards from plain
  text, quiz yourself, and the cards you miss come back sooner, with progress saved in
  your browser. Then have an AI turn your notes into cards and learn to check them,
  because one card with a confidently wrong answer is worse than no card.
- **Chapters:**
  - `0:00 Missed cards come back`
  - `0:30 What a card looks like`
  - `1:30 Asking the AI for the app`
  - `3:30 A round, and what it remembers`
  - `5:15 How the pile and the saving work`
  - `6:45 Cards from your own notes`
  - `8:15 The card that is confidently wrong`
  - `10:45 Fixing the cards, breaking the app`
  - `12:00 The one idea`
- **Tags:** flashcards, study with ai, javascript, html, localstorage, ai coding,
  beginners, learn to code

## Verification status

- **Run here:** `node tests/test_flashcards.js` from `example/`, in headless Chromium
  through Playwright with Node 22: 13 checks passed, run 15 times in a row without a
  failure, no console errors. The test serves the page from the local machine
  (127.0.0.1) and covers every step in "Test it on camera" except step 7's hand
  edit, which it covers by loading `cards-good.txt` (the same text as the staged file
  with those two edits made). The exact summary lines, progress line and row contents
  quoted in the steps are asserted in the test. Both screenshots were taken by it at
  1280x720 and looked at.
- **Not run:** saving when the page is opened as a file was not reliable in this
  automated browser: about 1 reload in 15 came back with the saved data gone, in a
  fresh browser profile each time. It was not possible to tell here whether a normal
  desktop browser does the same. Before filming, open the file your usual way, play a
  round, reload ten times, and confirm the counts stay; if not, serve the folder as
  described in "New to you?". The file-picker buttons were driven by the test, not
  clicked by a person. Not opened in Firefox or Safari. The developer-tools view of
  the saved entry in segment 4 was not looked at. P1 and P2 were not sent to an AI.
- **Depends on the AI's answer:** the app from P1 (look, wording of messages, what
  "weakest first" means). The cards from P2: how many, and whether any is wrong.
  Segment 6 works with any answer because the two checks are the same; the staged
  file guarantees both kinds of mistake are on screen.
