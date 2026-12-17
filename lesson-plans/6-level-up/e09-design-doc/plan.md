# S6E09: From idea to plan: a one-page design doc

## At a glance

- **Promise:** You can take a game idea and, in one sitting with an AI, turn it into
  one page you decided yourself and a list of tasks small enough that each is a single
  prompt-and-test session.
- **You build:** A one-page design doc and an 8-task weekend plan for a small original
  game, "Harbor Light", plus the blank template, the six prompts, and a small checker
  script that tells you when the page has stopped being a plan.
- **Runtime target:** 11-13 minutes.
- **Viewer needs:** An AI assistant and a text editor. Python 3 only if you want to
  run the checker. No earlier episode is required; this one ties the series together.
- **Working titles:**
  - Your game idea is too big. Here is how to cut it to a weekend
  - Don't let AI write your design doc. Make it interview you
  - From "I have an idea" to 8 tasks you can build this weekend
- **Thumbnail idea:** Left: a long scrolling document with a red stamp "30 NIGHTS, CO-OP,
  KRAKEN". Right: a single page with a green tick. Words: "ONE PAGE. ONE WEEKEND."

## Why this is worth an episode

Most first games are never finished, and the cause is rarely the code: the idea was
three months of work described as a weekend. The skill here is scoping, deciding what
not to build, and it applies to any project. The second skill is a way of using an AI
that most people never try: not "write it for me" but "question me, disagree with me,
then tidy what I said". Asked to write, an AI adds; asked to cut, it is a sharp editor.

## New to you?

**Design doc.** A written description of a game before it exists. Studios write long
ones. For a one-person weekend game, one page is the right size: short enough that you
will actually read it again on Sunday morning, and short enough that every line had to
fight for its place.

**Core loop.** The thing the player does over and over, every few seconds, and what
pushes back. "Swing the beam onto each boat before it reaches the reef, while more
boats arrive." If you cannot say it in one sentence, you do not know what the game is
yet. Everything else in the game exists to make this loop more interesting; a feature
that does not touch the loop is decoration.

**Player verbs.** The actions the player can take: move, jump, turn, shoot, place.
Count them. Every verb needs input handling, feedback, tuning and testing, so each one
is roughly a day, not an hour. Good small games often have two.

**Scope and scope creep.** Scope is how much you have promised to build. Scope creep
is the list growing while you work ("it would be cool if..."). The defence is a
written "Not in this version" list: ideas you like, cut on purpose, parked where you
can see them, so that saying no to one does not feel like losing it.

**Smallest playable version.** The least you can build that can be played from start
to finish: it starts, you can win, you can lose, you can restart. Often called an MVP
(minimum viable product) or a vertical slice. The test for each item: can the game be
played start to finish without it? If yes, it is not in the smallest version.

**Riskiest assumption.** Every design rests on a guess that might be false. For a game
it is nearly always "the core loop is fun". The idea, taken from how startups test
products, is to find the guess that would sink everything and test it first and
cheaply, before building menus, saving, art or anything that only matters if the guess
is true.

**A prompt-and-test session.** The unit of work this whole channel has used: one
request to the AI, then one check you do yourself, with a result that is done or not
done. A task is the right size when it fits in one of these. "Make the enemies" is not
a task; "boats come from a list and sail to the reef; test: three boats arrive at the
times in the list" is.

**Why an AI inflates and agrees.** Asked for "a design document", an assistant produces
what such documents look like on average: long, complete-looking, full of features
common in the genre. It is also inclined to be agreeable: propose something and it
tends to find reasons the idea is good. Neither is malice; both are the default. You
get the opposite behaviour by asking for it explicitly: ask it to cut, to argue
against, to name what could fail. It is good at this when told to do it.

**Thinking partner, not ghostwriter.** A ghostwriter writes it so you do not have to
think. A thinking partner makes you think harder: asks the question you skipped,
notices the contradiction, pushes back. The practical rule in this episode: the AI may
ask, challenge, reorder and shorten; it may not add a feature you did not say.

Try off camera first: run the whole prompt sequence with a game idea of your own. You
will learn more from being interviewed about your own idea than from reading the
example, and you will see how your AI behaves when asked to cut.

## Before you film

- Decide which idea you use on camera. Recommended: Harbor Light, with the interview
  answers under P1 below, so the result lands close to `example/design-doc.md`. Using
  your own idea is better television but less predictable; if you do, keep
  `example/design-doc.md` as the thing you show at the end.
- Have `example/template.md` open in the editor, ready to paste.
- Two AI conversations: a fresh one for the weak prompt in segment 1, a fresh one for
  the real sequence.
- Optional checker: Python 3 from the official Python website. In `example/` run
  `python check_doc.py design-doc.md tasks.md` (prints OK twice) and
  `python check_doc.py staged-inflated-doc.md` (prints 6 problems).
- Screen layout: chat on the left, the growing one-page doc on the right, so the
  viewer watches the page fill in from your answers.
- Editor in a readable preview or large font; the whole page should fit on screen
  without scrolling for the final shot.

## Cold open (first 30 seconds)

Split screen. Left: `staged-inflated-doc.md` scrolling: 30-night campaign, co-op,
twelve ship types, a level editor, "nothing needs to be cut". Right: `design-doc.md`,
one page, two verbs. You say: both of these came from the same idea and the same AI.
The one on the left took ten seconds and I will never build it. The one on the right
took twenty minutes of being asked hard questions, and it is a plan for this weekend.
The difference is entirely in what I asked for.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | Fresh chat, the weak prompt, a long answer scrolling | The catch, first: ask an AI to write the doc and it writes a studio's doc. Count the features you never asked for. Note the tone: everything is a great idea. Then the checker: the problem is not length, it is that nothing was decided | Send the weak prompt (P0). Scroll the answer. Run `python check_doc.py staged-inflated-doc.md` or run the checker on the AI's own answer |
| 2 | 2:00-3:15 | `template.md` | The one page, section by section: loop in one sentence, verbs, win and lose, smallest playable version, the cut list, risks, build first. Why one page | Walk down the template |
| 3 | 3:15-5:45 | New chat: the interview | Flip the roles: it asks, you answer. One question at a time. Notice when it asks something you had not decided: that is the value. Do not let it suggest features | Send P1. Answer four or five questions on camera (speed up the rest). Send P2 and paste the template |
| 4 | 5:45-7:45 | The first draft page, then KEEP/CUT lists | Now ask it to cut. It must cut half. Read its reasons. Argue with one: you are allowed to overrule it, but in writing. Move the cuts to "Not in this version" | Send P3. Edit the page yourself as the lists come back |
| 5 | 7:45-9:00 | The Risks section filling in | The riskiest assumption: is aiming the beam fun at all? The cheapest test is an hour, not a weekend. That becomes "Build first" | Send P4. Write the risks and the build-first line in your own words |
| 6 | 9:00-10:45 | `tasks.md` | Tasks sized as one prompt-and-test session. Read two tasks aloud with their tests. The fun check is task 2, on Saturday morning, before most of the work. Parked ideas have a home | Send P5. Compare with `example/tasks.md`. Run `python check_doc.py design-doc.md tasks.md` |
| 7 | 10:45-11:45 | Chat: the agreement test | Try to sneak a big feature back in. See whether it agrees. Then ask it for the case against | Type "I want to add online co-op, good idea right?" then send P6 |
| 8 | 11:45-12:45 | The finished page, then a montage of the series' builds | The one idea. Series wrap-up: everything from the series is a tool for one of these eight tasks. Invite the viewer to build their own | Say the closing lines |

## Prompts

**P0** (the weak prompt; it is the demonstration of the catch, not advice):

> Write me a game design document for a lighthouse game.

Any answer works as footage. Expect a long document with systems you did not ask for
(progression, weather, story, multiplayer are common), no cut list, and no honest
risk. Count the features out loud. If the answer is short and asks you questions
instead, say so and give the AI credit, then show `staged-inflated-doc.md` and say it
is staged.

**P1:**

> I have an idea for a small game and one weekend to build it: you are a lighthouse
> keeper at night, and you turn the beam to stop boats hitting a reef. Interview me to
> turn it into a one-page design. Rules: ask one question at a time and wait for my
> answer. Do not suggest features or answer for me. If my answer is vague, ask me to
> be specific. Cover, in this order: what the player does every few seconds; the
> buttons they press; how they win; how they lose; what pushes back at them; what I am
> most excited about; how much time I really have. Stop after about eight questions
> and tell me you are done.

A good interviewer asks one question, waits, and follows up when you are vague ("how
long does the boat need to be lit?"). If it asks five questions at once, say "one at a
time". If it starts proposing features ("you could add fog"), say "no suggestions,
only questions". Your answers for Harbor Light, so the result lands near the
reference:

- Every few seconds: I swing the beam onto a boat and hold it there until the boat
  sees the reef and turns for the harbor.
- Buttons: left and right, arrows or A and D. Nothing else.
- Win: survive until dawn, 90 seconds, with fewer than 3 wrecks.
- Lose: the third wreck.
- What pushes back: more boats, from different sides, so I cannot light them all at
  once. A boat needs about one second of light in total.
- Most excited about: the moment two boats are far apart and I have to choose.
- Time: Saturday and Sunday, a few hours each, one HTML file, simple shapes.
- Give it two or three extra wishes on purpose (weather, a narrow-beam mode, boat
  types, upgrades), so that P3 has something to cut.

**P2:**

> Fill in this one-page template using only what I told you. Do not add any feature,
> mechanic or goal I did not say. The core loop must be one sentence. Where I gave no
> answer, write OPEN and the question I still need to answer. Keep the whole page
> under 450 words.
>
> (paste `template.md` here)

A good answer contains nothing you did not say; check it line by line against your
answers, and delete anything that crept in. OPEN markers are a good sign, not a
failure: they are decisions you have not made. Answer them yourself.

**P3:**

> Now be the person who has to build this by Sunday evening and does not want to fail.
> Go through every item in "Smallest playable version" and every other feature I
> mentioned. For each one say KEEP or CUT and give the reason in one line. A feature
> stays only if the game cannot be played from start to finish without it. You must
> cut at least half. Do not add anything. Then show the two lists: "Smallest playable
> version" (6 items at most) and "Not in this version".

A good answer cuts weather, extra boat types, upgrades and the narrow beam, and keeps
the beam, boats, the lit timer, wrecks, the night timer and restart. It gives a reason
per line. If it cuts something you believe is essential, that is the useful argument:
either explain why the game cannot be played without it, or accept the cut. If it
keeps everything "because they all add value", repeat: "You must cut at least half.
Which half?"

**P4:**

> What is the single assumption in this design that, if it is wrong, makes the rest of
> the work pointless? Do not reassure me. Name it, say why it might be false, and
> describe the cheapest thing I could build and try in under an hour to find out. Then
> give up to two smaller risks the same way.

A good answer names the loop itself (aiming a beam at slow boats might be dull) and
proposes a bare prototype with no scoring. Technical risks (the angle test for "is the
boat in the cone", difficulty tuning) are fine as second and third. If the top risk it
names is something like "performance" or "browser compatibility" for a game with ten
moving shapes, it is pattern-matching; ask "is that really more likely to sink this
than the game not being fun?"

**P5:**

> Turn the smallest playable version into a task list. Each task must be one
> prompt-and-test session: one request I could give an AI coding assistant, and one
> test I can do by hand in the browser in under two minutes, with a result that is
> either done or not done. Order the tasks so the riskiest assumption is tested first
> and the game is playable as early as possible. After every task the game must still
> run. 8 tasks at most; anything that does not fit goes under "Parked". For each task
> give: "Prompt goal" and "Test". Do not write any code. End with one sentence: what I
> build first and what I will know afterwards.

A good answer starts with the beam and a few boats (the fun check), not with a menu,
a project structure or a save system. Every task has a test you could fail. Vague
tests ("verify it works", "make sure it feels good") are the thing to push on: ask
"what exactly do I press and what exactly do I see?" If there are 15 tasks, ask it to
merge or park until there are 8.

**P6** (the agreement test):

> I am thinking of adding online co-op with a second lighthouse. Before you answer:
> give me the strongest argument against adding it this weekend, what it would cost in
> tasks, and what I would have to cut to make room. Then tell me whether you would add
> it.

Send the leading version first, "I want to add online co-op, good idea right?", and
show the answer. Then send P6. A good answer to P6 says no for this weekend and gives
the cost in concrete terms (a server, syncing state, testing with two machines). If
the leading version already got a firm no, say so: not every AI agrees with
everything, and the viewer should see what a good pushback looks like.

## Reference solution

Files in `example/`:

- `template.md`: the blank one-page design doc.
- `design-doc.md`: the template filled in for Harbor Light. 438 words.
- `tasks.md`: eight tasks over two days, each with a prompt goal and a test, and a
  "Parked" list.
- `prompts.md`: the prompt sequence P1 to P6 with the idea left as a blank, ready to
  reuse for any game.
- `staged-inflated-doc.md`: STAGED. The same idea as an AI writes it when asked to
  "write a design document".
- `check_doc.py`: a checker for the shape of the page and the task list.
- `tests/test_check_doc.py`: 13 tests for the checker.

Commands, from inside `example/`:

```
python check_doc.py design-doc.md tasks.md
python check_doc.py staged-inflated-doc.md
python -m unittest discover -s tests
```

The three lines of the doc to put on screen and read:

```
## Core loop

Swing the beam onto each incoming boat and hold it there for a second so the boat sees
the reef and turns for the harbor, while more boats keep arriving from other
directions.
```

One sentence, and it contains the verb (swing, hold), the goal (the boat turns), and
the pressure (more boats). Then the first risk:

```
- Aiming one beam at slow boats may be a chore, not a game. Test: build only the beam
  and three boats, no scoring, and play for two minutes. If I do not want a second go,
  change the idea before building anything else.
```

Point at the shape: a thing that might be false, a cheap test, and what you do if it
fails. Then task 2 in `tasks.md`, where that test is scheduled for Saturday morning.

What the checker enforces, so you can say it in one breath: all nine sections present
and filled in; 450 words at most; the core loop is one sentence; 1 to 4 verbs; 3 to 6
items in the smallest playable version; at least 3 things cut; 1 to 3 risks, each with
a test; "build first" is not setup work; and in the task list, at most 8 tasks, each
with a prompt goal and a test. It checks shape only. It cannot tell you whether the
game is fun, and you should say that on camera.

Note for the presenter: Harbor Light has not been built. The design doc and task list
are a plan, and whether the loop is fun is exactly the open risk the doc names. If you
build it, that is a natural follow-up video.

## The catch

Two habits of the same kind: the AI **inflates** and the AI **agrees**.

Inflation: ask for a design document and you get more game than you asked for. In the
staged doc: 8 player verbs where the idea had 2, 11 items in the "smallest" version
including co-op and a level editor, a 30-night campaign, and "nothing needs to be cut".
"Build first" is architecture and a save system, which is weeks of work before anything
can be played.

Agreement: say "I want to add online co-op, good idea right?" and the likely answer
starts with why that is a great addition. Its one listed risk in the staged doc is that
players will like the game too much.

How to notice:

- Count. Verbs, items in the smallest version, things cut. More than 4, more than 6
  and fewer than 3 are the warning signs.
- Look for a line you did not say. Every feature on the page that did not come out of
  your mouth is inflation.
- Look for a risk that is really a compliment, and for a "build first" you cannot
  play.
- Notice three agreements in a row. That is your cue for P6.
- `python check_doc.py` on the doc does the counting for you. On the staged doc it
  reports 6 problems. Notice what it does not report: the staged doc is 370 words,
  under the one-page limit. Short is not the same as scoped.

The fix is in how you ask. Do not ask it to write; ask it to interview (P1) and to use
only your words (P2). Do not ask whether the plan is good; tell it to cut half (P3),
to name the assumption that sinks the project (P4), and to say what to build first
(P5). When you want to add something, ask for the argument against (P6).

If it does not happen on the day: show `staged-inflated-doc.md` and say it is staged,
written by hand to show the pattern.

## Test it on camera

There is no program to run in this episode; the proof is that the page holds up to
checks. Steps 1 to 4 were run while writing this plan and show the results seen.

1. `python check_doc.py design-doc.md tasks.md`. Expected: `design-doc.md (design
   doc, 438 words): OK` and `tasks.md (task list): OK`.
2. Input chosen to break it: `python check_doc.py staged-inflated-doc.md`. Expected:
   `6 problem(s)`: core loop is 4 sentences; 8 player verbs; smallest playable
   version has 11 items; only 1 thing cut; a risk has no test; build first is setup.
3. `python check_doc.py template.md`. Expected: 12 problems, mostly "still has
   template text": a blank page does not pass.
4. `python -m unittest discover -s tests`. Expected: `Ran 13 tests` and `OK`.
5. The one-sentence test, by hand: read your core loop aloud in one breath to the
   camera. If you need a second breath, it is two ideas.
6. The cut test, by hand: for each item in the smallest playable version ask "can the
   game be played start to finish without this?" Any yes moves to "Not in this
   version".
7. The task test, by hand: pick any task and read its test. Could it fail? "The beam
   never points below the horizon" can fail. "Make sure it works" cannot.
8. Run the checker on the page your AI helped produce on the day, whatever it says.
   If it reports problems, fix them on camera.

## The one idea

A plan is mostly a list of things you decided not to do. An AI asked to write will
add, because adding looks helpful; an AI asked to cut, doubt and question will do that
just as readily, and that is the version that helps. Think of packing for a weekend
trip: the friend who says "take everything, just in case" is pleasant, and the friend
who asks "will you really wear that?" is the one who gets you out of the door with a
bag you can carry.

## Viewer challenge and next episode

Write the one page for your own idea. First prompt (P1 with your idea in it):

> I have an idea for a small game and one weekend to build it: [your idea in two
> sentences]. Interview me to turn it into a one-page design. Ask one question at a
> time and wait for my answer. Do not suggest features or answer for me. If my answer
> is vague, ask me to be specific. Stop after about eight questions.

Then run the rest of the sequence from `prompts.md` and do task 1 the same day.

This is the last episode of the series, so there is no next one to tease; the next
episode is yours. You have the whole toolkit now: asking well, testing what you are
given, Git as the undo button, an agent with guard rails, art from code, worlds from a
seed, a robot playtester, fake players to check the balance, and one page to keep it
all small. Build your own game with it, and show me what you made.

## Description, chapters, tags

- **Description:** How to turn a game idea into a one-page design doc and a weekend
  task list using an AI as a thinking partner instead of a ghostwriter. See why
  "write me a design doc" produces a game you will never finish, and the prompts that
  make the AI interview you, cut your scope in half, find the riskiest assumption and
  say what to build first.
- **Chapters:**
  - 0:00 Two plans from one idea
  - 0:30 The catch: the AI writes a studio's game
  - 2:00 The one-page template
  - 3:15 Make the AI interview you
  - 5:45 Cut it to a weekend
  - 7:45 The riskiest assumption
  - 9:00 Tasks you can finish in one sitting
  - 10:45 The agreement test
  - 11:45 The one idea, and your game
- **Tags:** game design document, game design, scope, indie game planning, coding with
  AI, game development for beginners, project planning, prompt writing

## Verification status

- **Run here:** Python 3.13 on Linux.
  - `python check_doc.py design-doc.md tasks.md`: both OK (438 words).
  - `python check_doc.py staged-inflated-doc.md`: 6 problems, exit code 1, the six
    listed in "Test it on camera".
  - `python check_doc.py template.md`: 12 problems.
  - `python check_doc.py` on a file that does not exist: "file not found", exit
    code 2.
  - `python -m unittest discover -s tests`: 13 tests, OK.
  - The first draft of `design-doc.md` was 466 words and the checker rejected it; it
    was cut to 438.
- **Not run:**
  - None of the prompts P0 to P6 was sent to an AI. `staged-inflated-doc.md` was
    written by hand to show the pattern; it is not a captured AI answer. Run P0 off
    camera to see what your AI really produces.
  - Harbor Light has not been built or played. The tests written in `tasks.md` are
    plans, not results, and the 90-second night, the 1-second lit time and "8 tasks
    fit a weekend" are estimates.
  - The agreement test (segment 7): whether an AI agrees with the leading question
    was not observed.
- **Depends on the AI's answer:** all of segments 1 and 3 to 7. The interview
  questions, what it cuts, which risk it names and how it splits the tasks will
  differ. What must hold on the day: the final page contains only things you said,
  passes the checker, and the first task tests whether the loop is fun.
