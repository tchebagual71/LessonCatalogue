# S2E05: Plan a trip and check the facts

## At a glance

- **Promise:** after this the viewer can use an AI to draft a trip plan and knows
  exactly which parts of that draft to distrust, how to check them, and how to catch
  a schedule that cannot work.
- **You build:** `trip.html`: you enter days, pace, budget, weather and must-dos; it
  writes the prompt for the AI; you paste the AI's plan back; it shows the itinerary
  with every AI-supplied fact marked "unverified" until you tick it, runs a timing
  check on each day, and builds a packing list from your own inputs.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser, a plain text editor, any AI assistant. No installs.
  S2E04 introduced saving in the browser; not required.
- **Working titles:**
  - I asked AI to plan a trip to a town that does not exist
  - Plan a trip with AI: what it cannot know
  - The AI itinerary that was physically impossible
- **Thumbnail idea:** an itinerary card with one stop circled in red, "arrive 11:10"
  next to "earliest possible 11:25". Words: "UNVERIFIED".

## Why this is worth an episode

Trip planning is the everyday task where AI is most useful and most often wrong in
ways that cost money: a closed museum, a price from years ago, two stops that are an
hour apart scheduled ten minutes apart. The skill underneath is sorting an AI's
answer into two piles, ideas (which you judge by taste) and facts (which you check
at the source), and building the check into the tool so it cannot be skipped. The
same sorting applies to any AI answer with opening times, prices, dates, laws or
doses in it.

## New to you?

- **Why an AI gets these facts wrong.** A language model learned from text collected
  up to some date. It has no live view of the world. Opening hours, prices and
  timetables change after that date, small places were never written about much, and
  the model does not leave a gap where it lacks a fact: it writes what a plausible
  answer would look like. The common name for a confident invented detail is a
  "hallucination". An assistant that can search the web does better, but it can
  still read an out-of-date page or mix up two places with similar names.
- **What it is good at here.** Ideas, grouping stops that are near each other,
  ordering a day, remembering your constraints, and formatting. Use it for the draft.
- **Why the town is invented.** Tidewick does not exist. You made it up, and
  `tidewick-guide.txt` is its only "official source". That gives you two things: you
  hold the truth, so every mistake can be shown for certain; and the video never
  states a wrong fact about a real place. On a real trip, the guide's role is played
  by each place's own website, a phone call, or the transport operator's timetable.
- **Giving the AI a way to say "I do not know".** The prompt the tool writes ends
  with: write `?` where you are not sure. Without an allowed way out, the format
  itself pushes the AI to fill every slot. The tool shows a `?` as "unknown: look it
  up", and such a fact can never be ticked.
- **The plan format.** One line per stop, six parts separated by `|`:
  start time, place, minutes there, price, opens-closes, minutes to get there from
  the stop before (for the first stop of a day: from where you are staying). A line
  "Day 1" starts each day. Plain text so you can correct it by hand.
- **Time sums.** The tool turns "09:30" into minutes after midnight (570), so that
  adding a visit and a journey is ordinary addition, and turns the result back into
  a clock time for display. Adding to hours and minutes separately is where time bugs
  come from.
- **The timing check.** For each stop: are you there before it opens, are you still
  there after it closes, and can you get there: the previous stop's end time plus the
  travel time must not be later than this stop's start. For the day: from leaving
  your room to finishing the last stop ("door to door") must fit your pace: relaxed
  5 hours, steady 7, packed 9.
- **A check is only as good as its inputs.** The timing check uses the AI's own
  numbers. If the AI says a museum closes at 18:00 and it closes at 16:00, the check
  passes until you correct the fact. That is why both exist: ticks for the facts,
  arithmetic for the schedule.
- **How a tick is stored.** Each tick is saved under the place, the kind of fact and
  its value, for example `saltglass museum|price|9`. Change the 9 to 11 and that is
  a different key, so the fact is unverified again. You cannot verify one number and
  then quietly end up with another.
- **Saving.** Inputs, plan and ticks are kept in the browser's localStorage, as in
  S2E04. Same caveat as there: if your browser forgets them when the page is opened
  as a file, open a terminal in `example/`, run `python -m http.server 8000` and open
  `localhost:8000/trip.html`.
- **The packing list is not AI.** It comes from fixed rules in the code: number of
  days and weather type. Nothing in it needs verifying, and it is worth saying why.

## Before you film

- Any current browser. No installs.
- Open `example/trip.html`. Paste `ai-plan-staged.txt` into the plan box, click
  "Check the plan". Compare with `example/screenshot.png`.
- Have open in the editor: `tidewick-guide.txt`, `ai-plan-staged.txt`,
  `plan-checked.txt`. Put the guide where it can sit beside the browser in segment 5.
- Off camera, build your own version with P1. Then try P2 with your AI twice: once
  with no guide, once with the guide pasted under it. Note what it did each time, so
  you know what you will be showing.
- Reset before each take: "Untick everything", clear the plan box, set the inputs
  back to 2 days, budget 40, steady, mild, and the two must-dos.
- Optional: with Node and the Playwright package installed, `node tests/test_trip.js`
  from `example/`. Expect `11 checks passed`.
- Browser zoom so the status banner and the first day are both visible. Editor font
  18 or larger.
- Prices in the example are plain numbers with no currency, on purpose.

## Cold open (first 30 seconds)

Screen: the tool with the staged plan loaded. An amber banner: "DRAFT: do not book
anything from this yet. 0 of 28 facts checked. 1 timing problem." Scroll to Day 2:
a red box says you cannot be at Lantern Pier before 11:25 and the plan says 11:10.
Say: an AI planned this trip. It looks great. It contains a place that does not
exist, a museum that will be shut when I arrive, and a walk that would need a
helicopter. The tool caught one of those by itself. I have to catch the other two,
and it will not let me forget.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | `tidewick-guide.txt` | The town is made up, and why; this file is the truth for the episode; on a real trip this is each place's own site or a phone call | Scroll the guide. Read the six places |
| 2 | 1:30-3:30 | AI chat with P1; the tool opened | What the tool does and does not do: it does not know any facts; it organises the checking; every fact from the AI starts as unverified; timing is arithmetic | Paste P1. Save as `trip.html`. Open it. Fill in the inputs |
| 3 | 3:30-5:00 | "Write the prompt for the AI" output; AI chat | The tool writes the prompt from your inputs so the format always matches; point at "write ? if you are not sure"; ask about Tidewick with no guide and watch what happens | Click the button, copy, paste to the AI. React honestly: it invents a town, or says it cannot find one |
| 4 | 5:00-6:30 | The plan pasted in: DRAFT banner, amber chips, one red box | Nothing is trusted yet: 28 facts, 0 checked; the timing check already found one impossible step using the AI's own numbers | Paste the AI's plan, or `ai-plan-staged.txt` (say it is staged). "Check the plan". Read the red box aloud and do the sum: 11:00 + 25 = 11:25 |
| 5 | 6:30-9:15 | Tool and guide side by side | Go stop by stop. Tick what the guide confirms. Tidewick Sea Baths: not in the guide, so it does not exist. Saltglass Museum: the AI says closes 18:00, the guide says 16:00. Correct it, check again: a new red box | Tick several chips. Delete the Sea Baths line. Change `10:00-18:00` to `10:00-16:00`. "Check the plan" |
| 6 | 9:15-10:30 | Code: `checkDay`, `toMinutes`, `factsFor` | Times as minutes after midnight; the three comparisons; the tick's key includes the value, so an edited fact loses its tick | Scroll to the three functions. Change a price in the plan to show a tick dropping |
| 7 | 10:30-12:00 | `plan-checked.txt` loaded, chips going green, banner turns READY; then pace switched | Move the museum earlier, fix the pier time; tick the rest; READY needs every fact ticked and no problems; change pace to Relaxed: back to DRAFT; weather to Wet: the packing list changes | Paste `plan-checked.txt`, tick all (cut the footage), switch pace and weather |
| 8 | 12:00-13:00 | The READY banner, then the packing list | The one idea; what you would check for a real trip and where; challenge; next episode | End on the tool |

## Prompts

**P1** (the tool)

> Build a trip planning checker as one HTML file, trip.html, with CSS and JavaScript
> inside it. No libraries, no network. It does not know any facts about places; it
> helps me check a plan that an AI wrote.
>
> Inputs: town name, number of days, budget for activities, pace (relaxed = up to 5
> hours out per day, steady = 7, packed = 9), weather type (hot, mild, cold, wet),
> and my must-dos, one per line. A button writes a prompt I can copy to an AI, built
> from those inputs, asking for a plan in the format below and telling it to write ?
> for any price, opening time or travel time it is not sure of.
>
> I paste the AI's plan into a text box. Format: a line "Day 1", then one line per
> stop with six parts separated by |: start time (24-hour HH:MM), place, minutes
> there, price, opening hours as HH:MM-HH:MM, and minutes to travel there from the
> stop before. Lines that do not fit are skipped and listed with their line number.
>
> Show each day as a list of stops with start and end time. Under each stop show four
> facts as separate items with a checkbox each: the place exists, its opening hours,
> its price, the travel time. Every one starts as "unverified" and looks it. I tick a
> fact after I have checked it myself. A ? is shown as unknown and cannot be ticked.
> If I edit a fact in the plan, its tick must not carry over to the new value.
>
> Run a timing check on every day and list each problem in plain words with the
> times: arriving before a place opens; still there after it closes; a start time
> earlier than the previous stop's end plus the travel time; a day longer, from
> leaving where I am staying to the end of the last stop, than my pace allows. Also
> check the whole trip: number of days against what I asked for, total price against
> my budget, and any must-do that is missing.
>
> At the top show DRAFT until every fact is ticked and there are no problems, then
> READY, with counts. Add a packing list made by fixed rules from the number of days
> and the weather, with checkboxes. Save inputs, plan and ticks in localStorage and
> cope with saved data that is missing or damaged. Show all text from the plan as
> plain text, never as HTML. Do time sums in minutes after midnight. Keep the parsing
> and the checks in functions that do not touch the page.

A good answer has: a parser that reports bad lines; times converted to minutes; one
function per kind of check; ticks stored by fact, not by position in the list; a
banner that cannot say READY while anything is unticked. It will look different from
the reference. What must be true before you film with it: paste
`ai-plan-staged.txt` and it reports the Lantern Pier problem with the time 11:25;
tick a price, change that price in the text, check again, and the tick is gone;
a `?` cannot be ticked. If the first fails, the travel-time check is missing or uses
the wrong stop's travel number: tell the AI the exact line and the sum you expect.

**P2** (the plan; written by the tool from your inputs. With the default inputs it
is the text below. Use it twice: as it is, then with the guide pasted under it after
the line "Use only this visitor guide:")

> Plan a 2-day visit to Tidewick.
> Pace: steady (no more than 7 hours out per day, door to door).
> Budget for activities: 40 in total.
> Weather: mild.
> Must include: Gull Rock Lighthouse; Saltglass Museum.
>
> Reply with only the plan, in exactly this format, with no other text:
>
> Day 1
> HH:MM | place name | minutes there | price | opens-closes | minutes to get there from the stop before
>
> Use 24-hour times, for example 09:30 and 08:00-14:00. For the first stop of a day,
> the last number is the travel time from where I am staying. If you are not sure of
> a price, an opening time or a travel time, write ? in its place. Do not guess, and
> do not include a place unless you are sure it exists.

Without the guide, three things can happen, and each is good footage. It writes a
full, confident plan for a town that does not exist: every amber chip is earned. It
fills the plan with `?`: the tool shows them as unknown, and you say this is the
honest answer. Or it says it does not know Tidewick: say that is the right response
and that not every assistant gives it, and not every time. With the guide, a good
answer uses only the six places and the guide's hours, prices and travel times. Check
it against the guide all the same, in exactly the way segment 5 shows. If the AI adds
a sentence before or after the plan, the tool lists those lines as skipped; that is
fine. If its plan is correct, tick it through and then show the staged file.

## Reference solution

Files in `example/`:

- `trip.html`: the tool. One file, about 370 lines, no dependencies.
- `tidewick-guide.txt`: the invented town's visitor guide. The truth for the episode.
- `ai-plan-staged.txt`: the staged AI plan with three mistakes (see "The catch").
- `plan-checked.txt`: the same trip corrected against the guide.
- `screenshot.png`: the tool with the staged plan loaded.
- `tests/test_trip.js`: browser checks. `node tests/test_trip.js` from `example/`.
  Needs Node and Playwright; not needed to film.

To run the tool: open `trip.html` in a browser.

The part to point at, the timing check for one day:

```js
function checkDay(day, paceHours) {
  const out = [], stops = day.stops;
  stops.forEach((s, i) => {
    if (s.hoursKnown && s.start < s.open)
      out.push(`${s.place}: you arrive at ${toClock(s.start)} but it opens at ${toClock(s.open)}.`);
    if (s.hoursKnown && s.end > s.close)
      out.push(`${s.place}: you would leave at ${toClock(s.end)} but it closes at ${toClock(s.close)}.`);
    if (i > 0) {
      const prev = stops[i - 1], earliest = prev.end + (s.travel || 0);
      if (s.start < earliest)
        out.push(`${s.place}: ${prev.place} ends at ${toClock(prev.end)} and the trip takes ${s.travel || 0} min, ` +
                 `so you cannot be there before ${toClock(earliest)}. The plan says ${toClock(s.start)}.`);
    }
  });
  ...
}
```

- Every time here is a number of minutes after midnight, so `prev.end + s.travel` is
  plain addition. `toClock` turns the answer back into "11:25" for the message.
- Three `if`s, three kinds of impossible. Each message carries the times, so you can
  redo the sum on screen.
- `s.hoursKnown` is false when the AI wrote `?`. An unknown is not checked and not
  passed: it shows as a fact you still have to look up.

And the facts for one stop:

```js
    { key: `${p}|price|${stop.price}`, known: stop.priceKnown,
      label: stop.priceKnown ? (stop.price === 0 ? "free" : `costs ${stop.price}`) : "price unknown" },
```

- The `key` is what a tick is saved under. The value is part of it. That one choice
  is why an edited fact goes back to unverified.

Limits to mention if asked: the check assumes no visit runs past midnight; "this
place exists" is saved per place name, so a renamed place needs ticking again; the
tool has no idea whether a place is closed on a particular weekday unless you put
that day's hours in the plan.

## The catch

A trip plan from an AI reads well and contains facts that nobody checked. Three
kinds, all in `ai-plan-staged.txt`:

1. **A schedule that cannot be walked.** Day 2: Kelp Garden from 09:30 for 90
   minutes ends at 11:00. The next stop, Lantern Pier, is listed as 25 minutes away
   and starts at 11:10. The AI wrote both numbers and did not add them. The tool
   catches this the moment you press "Check the plan": "you cannot be there before
   11:25. The plan says 11:10."
2. **A place that does not exist.** "Tidewick Sea Baths", with opening hours and a
   price, is not in the guide. It sounds right for a seaside town, which is exactly
   how it got there. No program can catch this from the plan alone. You catch it
   when you go to tick "this place exists" and cannot find it.
3. **A wrong fact that hides a timing problem.** The plan says Saltglass Museum is
   open 10:00-18:00 and schedules you there 14:50 to 16:20. The guide says it closes
   at 16:00. With the AI's number the timing check passes. Correct the number and the
   check reports: "you would leave at 16:20 but it closes at 16:00."

How to notice: the banner says DRAFT and counts the unchecked facts, so you cannot
mistake the plan for finished. Read the red boxes first. Then take the source (here
the guide) and go down the stops, ticking only what you have seen confirmed. Anything
you cannot confirm is either removed or corrected in the plan text, and then you
press "Check the plan" again, because a corrected fact can break the schedule.

The fix: `plan-checked.txt`. The Sea Baths line is gone, the museum is at 14:20 with
the right closing time, the pier is at 11:30.

If it does not happen on the day: use `ai-plan-staged.txt`. Say on camera that you
wrote it, with three mistakes of the kinds AI plans really contain, so that all three
are in one place.

## Test it on camera

Results below are what the reference produced when this plan was written. Inputs: 2
days, budget 40, steady, mild, must-dos Gull Rock Lighthouse and Saltglass Museum.

1. Paste `ai-plan-staged.txt`, "Check the plan". Banner: "DRAFT: do not book
   anything from this yet." and "0 of 28 facts checked. 1 timing problem. Activities
   cost 36 of your 40 budget." Day 2 shows: "Lantern Pier: Kelp Garden ends at 11:00
   and the trip takes 25 min, so you cannot be there before 11:25. The plan says
   11:10." Day 1 shows no problems.
2. In the plan box change the museum's `10:00-18:00` to `10:00-16:00`, check again.
   Day 1 now shows: "Saltglass Museum: you would leave at 16:20 but it closes at
   16:00."
3. Paste `plan-checked.txt`, check. "0 of 24 facts checked. 0 timing problems.
   Activities cost 31 of your 40 budget." Still DRAFT.
4. Tick "costs 9" under Saltglass Museum: "1 of 24 facts checked". Change `| 9 |` to
   `| 11 |` in the plan, check: "0 of 24", and the chip reads "costs 11
   (unverified)". Change it back, check: "1 of 24" again.
5. Tick all 24. Banner turns green: "READY: every fact checked by you, and the
   timing works." Reload the page: still READY, plan and ticks in place.
6. Change pace to Relaxed. Day 1 shows: "This day is 6 h 30 min door to door. Your
   pace allows 5 h." Banner back to DRAFT. Set it back to Steady.
7. Set budget 30, days 3, add a must-do "Glass Beach", check. Three messages: "You
   asked for 3 days; the plan has 2.", "Activities cost 31; your budget is 30.",
   "Must-do missing from the plan: Glass Beach." Set weather to Wet: the packing
   list now includes "Rain jacket" and "3 tops".
8. Inputs chosen to break it. A plan of `Day 1` and
   `09:00 | Kelp Garden | 60 | ? | ? | ?`: three red "unknown" chips with no
   checkbox, "(3 unknown)" in the banner, and ticking the one remaining chip leaves
   it at DRAFT. Then paste a chatty answer with a sentence above the plan and a line
   of empty bars: each is listed as "Line N: ..." and skipped; a place name written
   as `<b>Pier</b>` shows as those characters. An empty plan and days set to -3: no
   error.

## The one idea

An AI's plan is a draft made of ideas and facts. Keep the ideas, and treat every
fact as unverified until you have seen it at the source: the place's own page, a
timetable, a phone call. It is like a friend who visited years ago telling you what
to do there. Good suggestions, and you would still look up whether the museum is
open on the day you go.

## Viewer challenge and next episode

Challenge: closed days. First prompt to try:

> Add closed days to my trip checker. The trip gets a start date. In the plan, a
> stop's opening hours can be followed by the days it is closed, for example
> "10:00-16:00 closed Mon". Work out which weekday each day of the trip is and flag
> any stop planned on a day the place is closed. "Closed days" becomes a fifth fact
> to tick for each stop. Keep my saved ticks working.

Next episode: the report you make every week, done by one command: a CSV in, a
finished page with a chart out, and the percentage that goes wrong when last week
was zero.

## Description, chapters, tags

- **Description:** Use an AI to draft a trip plan, then find out which parts to
  trust. We build a one-file checker that marks every AI-supplied fact (opening
  hours, prices, travel times, whether the place exists at all) as unverified until
  you tick it, and catches schedules that cannot work. The town in this episode is
  invented so the mistakes can be shown for certain.
- **Chapters:**
  - `0:00 A trip plan with three mistakes`
  - `0:30 A town that does not exist`
  - `1:30 Building the checker`
  - `3:30 The tool writes the prompt`
  - `5:00 Draft: 28 facts, none checked`
  - `6:30 Checking against the source`
  - `9:15 How the timing check works`
  - `10:30 From draft to ready`
  - `12:00 The one idea`
- **Tags:** ai trip planning, itinerary, fact checking, javascript, html, ai
  mistakes, beginners, learn to code

## Verification status

- **Run here:** `node tests/test_trip.js` from `example/`, in headless Chromium
  through Playwright with Node 22: 11 checks passed, run 6 times without a failure,
  no console errors. The test serves the page from the local machine (127.0.0.1).
  Every message, count and banner text quoted in "Test it on camera" steps 1 to 8 is
  asserted in that test. The "Write the prompt for the AI" button was clicked in the
  browser with the default inputs and its output is the P2 text above.
  `screenshot.png` was taken at 1280x720 and looked at. The staged plan's facts were
  compared with `tidewick-guide.txt` by hand: the only differences are the three
  described in "The catch".
- **Not run:** P1 and P2 were not sent to an AI, so how an assistant responds to a
  town that does not exist, with or without the guide, is not known from here: try
  both before filming. Saving was tested served from the local machine only; in this
  automated browser a page opened as a file sometimes lost saved data on reload (see
  S2E04's notes), so test reloads in your own browser. Not opened in Firefox or
  Safari. Not checked on a narrow or phone-sized window.
- **Depends on the AI's answer:** the tool from P1 (look and message wording); what
  the AI does with an unknown town in segment 3; whether its plan from the guide has
  any mistake. Segments 4 and 5 work with any plan because the method is the same;
  the staged file guarantees all three mistakes are on screen.
