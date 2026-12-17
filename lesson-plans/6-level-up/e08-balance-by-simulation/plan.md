# S6E08: Balance a game with 10,000 fake players

## At a glance

- **Promise:** You can answer "is this rule fair?" for any game rule that involves
  chance by simulating thousands of players in a few lines of Python, and you can tell
  when a confident probability formula from an AI is wrong.
- **You build:** A loot chest simulator: a 5% legendary drop with a pity rule (the 20th
  chest in a dry run is guaranteed), 10,000 fake players, text histograms, a seed, an
  exact calculation to check against, and a table that puts the AI's formulas next to
  the truth.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Python 3 (nothing else to install). S1E02 (never trust, always
  test) and S6E06 (seeds) are useful background.
- **Working titles:**
  - I simulated 10,000 players to check the AI's maths. It was wrong
  - 5% drop rate: how many chests do you really need?
  - Balance your game with fake players, not gut feeling
- **Thumbnail idea:** A text histogram with one huge bar at the bottom labelled 20, a
  treasure chest next to it, and a crossed-out "average = 20". Words: "THE AVERAGE
  LIES".

## Why this is worth an episode

Almost every game has a number someone guessed: a drop rate, a crit chance, damage per
hit. Guessing is fine; not checking is the problem, and people (and AI assistants) are
reliably bad at probability by intuition. Simulation is the tool that needs no maths:
write the rule as code, run it many times, count. A viewer who never makes a game still
leaves with a way to check any "what are the odds" claim, and with the habit of looking
at the whole spread of outcomes instead of one average.

## New to you?

**Monte Carlo simulation.** A grand name (after the casino) for a simple move: instead
of working out a probability with a formula, act the situation out many times with
random numbers and count how often each thing happened. If 3,760 of 10,000 fake players
needed the pity chest, the chance is about 37.6%. More players, closer answer.

**Pity rule.** A rule many loot systems use so that nobody is unlucky forever: after a
set number of misses in a row, the next try is guaranteed. Here: 5% per chest, and if
your last 19 chests had no legendary, the 20th has one for certain. Any legendary
resets the count. The count of misses so far is the **dry streak**.

**Average, median, distribution.** The *average* (mean) is the total divided by the
number of players. The *median* is the middle player: half did better, half did worse.
The *distribution* is the full picture: how many players got each result. Two rules
can have the same average and feel completely different to play, so you look at the
distribution first. A **histogram** is the picture of a distribution: one bar per
result, bar length showing how many players landed there. This episode draws them with
`#` characters in the terminal, so there is nothing to install.

**Seed.** Python's random numbers come from a formula that starts from a number called
the seed. `random.Random(2026)` gives the same "random" sequence every time, so your
on-screen numbers match the plan and a result can be reproduced. Change the seed and
you get a different crowd of fake players and slightly different numbers. How much the
numbers move between seeds tells you how much to trust them: that wobble is called
**noise**.

**How big is the noise?** For a percentage measured on N players, the usual wobble is
about 1 divided by the square root of N: about 10 points with 100 players, 1 point with
10,000, a tenth of a point with a million. So with 10,000 players, 37.6% and 37.9% are
the same answer, and 37.6% and 50% are not. To halve the noise you need four times the
players.

**Why the common formulas fail here.** Three textbook facts are true for independent
tries with a fixed chance p, and all three get misapplied:

- "Average tries until the first success is 1/p." True with no cap: 1/0.05 = 20. A
  pity rule cuts off every wait longer than 20, so the average must be lower.
- "Chance of at least one success in n tries is 1 - (1-p)^n." True. The common wrong
  version is n times p, which would give 100% at 20 chests and 150% at 30.
- "Successes in n tries follow the binomial distribution, average n times p." True
  only if every try has the same chance. With pity, the chance depends on the dry
  streak, so the tries are not independent.

**The exact answer, for the curious.** Without the pity chest, the chance that a wait
is exactly k chests is (0.95)^(k-1) times 0.05. With pity, everyone who missed 19 times
stops at 20, so the chance of needing the pity chest is 0.95^19 = 37.7%. The average
wait works out to (1 - 0.95^20) / 0.05 = 12.83. For "how many legendaries in 50
chests" there is no neat formula, so `exact.py` does it by bookkeeping: it tracks the
chance of being in each (dry streak, legendaries so far) state and moves the chances
along one chest at a time. That method is called dynamic programming; you do not have
to explain it on camera, only that it uses no random numbers and gives the true value.

**A simulation can be wrong too.** While writing this plan, the first version measured
"chests per legendary" by looking at legendaries inside each player's 50 chests. It
reported an average of 11.76; the true value is 12.83. The cause: a long wait that was
still running when the 50 chests ran out never got counted, so long waits were
under-represented. The fix was to make it a separate experiment where each player
opens chests until one drops. The lesson for the episode: simulation and exact
calculation check each other, and when they disagree, one of them has a bug.

Try off camera first: run `python loot.py` and read the two histograms until you can
explain every line; then guess the answers to the three questions in segment 1 before
looking, so your surprise on camera is honest.

## Before you film

- Python 3 from the official Python website, or the one already on your system. Check
  with `python --version` (on some systems the command is `python3`). Written with
  Python 3.13; nothing here needs a recent version.
- In `example/`, run `python loot.py` and `python -m unittest discover -s tests`. Both
  should finish in a few seconds.
- Terminal at least 80 characters wide and tall enough to show 20 histogram rows
  without scrolling. Large font.
- Editor open on `loot.py`. A new AI conversation.
- Write the three guesses for segment 1 on a card or a text file so they can stay on
  screen.

## Cold open (first 30 seconds)

Terminal. Run `python compare_claims.py`. A table appears with three columns: AI
formula, simulation, exact. You point at the first row: the formula says 20 chests on
average, 10,000 fake players say 12.83, and exact arithmetic says 12.83. Then the last
row: the formula says 7.7% of players get nothing; the real number is zero. You say:
the formula was confident and tidy and wrong on every row. Here is how to check any
game rule yourself with a short Python script.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | The rule in plain words, three questions | The rule: 5% per chest, pity at 20. Ask the viewer to guess, and commit to your own guesses: average chests per legendary? What share of players go all the way to the pity chest? Chance of one in your first 10 chests? | Show the rule and the questions. Say your guesses |
| 2 | 1:45-4:00 | AI chat, then `loot.py` | Simulation: write the rule as code, run it for many fake players, count. Read `open_chest`: it is the rule, in four lines. Two experiments: open until one drops; open exactly 50 | Send P1. Open `loot.py` at `open_chest` and `chests_until_legendary` |
| 3 | 4:00-6:30 | Terminal: the two histograms | Average 12.83, not 20. The histogram: a slope, then a wall at 20. 37.6% of players only get their legendary because of pity. The average of 12.83 describes almost nobody. Histogram B: nobody has fewer than 2 | Run `python loot.py`. Trace the bars with the cursor. Compare with your guesses |
| 4 | 6:30-8:30 | AI chat, then `compare_claims.py` output | The catch. Ask the AI for the formula instead of a simulation. It answers fast and confidently. Put its numbers next to the simulation. When two answers disagree, do not pick the one that sounds smarter: find out | Send P2. Run `python compare_claims.py`. Send P3 with the two numbers |
| 5 | 8:30-10:00 | `exact.py`, tests in the terminal | A third opinion with no randomness: exact arithmetic. Simulation and exact agree; the formula is the odd one out. The tests pin this down. Mention the simulation bug from writing the plan | Send P4. Run `python exact.py`, then `python -m unittest discover -s tests` |
| 6 | 10:00-11:15 | Terminal: seeds and player counts | Same seed, same numbers. New seed, slightly different. With 100 players the numbers jump around; with 10,000 they settle. Noise shrinks with the square root of the players | Run `python loot.py --seed 7`, then `--players 100 --seed 1` and `--players 100 --seed 2`, showing only the top lines |
| 7 | 11:15-12:45 | Terminal: the sweep table | Now do the designer's job. Suppose pity should be a rare safety net. Change one number, run again. The table shows the cost of each choice: pity at 20 hands out over 40% more legendaries than no pity (3.59 against 2.48) | Run `python loot.py --pity 30`, then `python loot.py --sweep`, then `python loot.py --pity 46` |
| 8 | 12:45-13:30 | The sweep table | The one idea. Viewer challenge. Next episode | Say the closing lines |

## Prompts

**P1:**

> Write a Python script, standard library only, that simulates a loot chest rule with
> many fake players. The rule: each chest has a 5% chance of a legendary. Pity: if your
> last 19 chests had no legendary, the 20th is guaranteed. Any legendary resets the
> count.
>
> Put the rule in one small function `open_chest(rng, dry_streak, drop_rate, pity_at)`
> that returns True or False. Then run two separate experiments for 10,000 players
> using one `random.Random(seed)`:
> A. each player opens chests until they get one legendary; record how many chests it
>    took and whether it was the pity chest;
> B. each player opens exactly 50 chests; record how many legendaries they got and
>    whether one came in the first 10 chests.
> Print the average and median for A and the share who needed pity, the average,
> fewest and most for B, and a text histogram for each (one row per value, bars made
> of # characters, with the percentage at the end of the row). Command-line options
> for players, chests, rate, pity (0 means no pity rule) and seed.

A good answer keeps the rule in one function you can read aloud, creates the random
generator once from the seed and passes it around (not the global `random` module),
and prints distributions, not only averages. Check the rule by reading: the guaranteed
chest must be the 20th, not the 21st (look for an off-by-one in the comparison). If
the answer measures experiment A inside the 50 chests of experiment B, it will report
an average wait that is too low (see "New to you?"); ask it to make A a separate
"open until one drops" loop. Your numbers will not match the reference unless the
random calls happen in the same order, and that is fine: they should be within noise
of the exact values in "Test it on camera".

**P2** (ask in a fresh conversation, so the AI has not seen the simulation):

> A game has loot chests with a 5% chance of a legendary item. There is a pity rule:
> the 20th chest in a row without a legendary is guaranteed to have one. Without
> writing code, give me formulas and numbers for: the average number of chests per
> legendary; how often the pity rule triggers; the chance of at least one legendary in
> my first 10 chests; and the average number of legendaries and the chance of none in
> 50 chests. Be brief.

This prompt is bait, and say so. Any answer is good footage. Write its numbers into
the table by hand (or edit `ai_claims_wrong.py`) and compare with the truth: 12.83,
37.7%, 40.1%, 3.59 and 0%. If every number is right, say so on camera, give the AI
credit, and use the staged file to show what a wrong answer looks like. The numbers
most often wrong are the average wait (20, from 1/p, ignoring the cap) and anything
about 50 chests (binomial, ignoring pity).

**P3:**

> Your formula gives an average of 20 chests per legendary. My simulation of 10,000
> players gives 12.83, and nobody in it ever waits more than 20. One of us is wrong.
> Do not just agree with me: work out the exact value step by step for the rule with
> the pity chest, and say which assumption in the first formula does not hold.

A good answer derives (1 - 0.95^20) / 0.05 = 12.83 and names the broken assumption:
1/p is for waits with no upper limit. Watch for the opposite failure too: an assistant
that instantly agrees with whatever number you give it. That is why the prompt asks
for a derivation. If you want to show this, tell it a wrong number (say 15.5) in a
separate conversation and see whether it "confirms" it.

**P4:**

> Add `exact.py`: compute the same quantities exactly, with no random numbers, using
> `fractions.Fraction`. For the wait: the chance of each wait length from 1 to 20. For
> the 50 chests: track the chance of each (dry streak, legendaries so far) state and
> advance one chest at a time. Then write tests with `unittest` that check: the rule
> itself (19 misses then a guaranteed chest), that the exact chances add up to 1, that
> a simulation of 200,000 players is within a small tolerance of each exact value, and
> that the same seed gives the same result.

A good answer uses fractions (so "adds up to 1" is exactly true), and the tests
compare with a tolerance, never with exact equality against a simulated number. If a
test fails by a hair, do not widen the tolerance until it passes without thinking:
check the noise size first (1 over the square root of the players).

**P5:**

> Add a `--sweep` option that runs the simulation for pity at none, 10, 20, 30, 40 and
> 50 and prints one table row for each: average chests per legendary, share of players
> who needed pity, average legendaries in 50 chests, and share of players with none.

A good answer reuses the same simulate function with the same seed for every row.

## Reference solution

Files in `example/`:

- `loot.py`: the rule, both experiments, the histograms, `--sweep`.
- `exact.py`: the exact values, by fractions. Prints five numbers.
- `ai_claims_wrong.py`: STAGED. Five confident formulas that are wrong for this rule,
  each with a note saying why.
- `compare_claims.py`: the table of AI formula against simulation against exact.
- `tests/test_loot.py`: 23 tests.

Commands, from inside `example/`:

```
python loot.py
python loot.py --pity 30
python loot.py --sweep
python exact.py
python compare_claims.py
python -m unittest discover -s tests
```

The rule, which is the part to read aloud:

```python
def open_chest(rng, dry_streak, drop_rate=DROP_RATE, pity_at=PITY_AT):
    if pity_at and dry_streak + 1 >= pity_at:
        return True                      # pity: guaranteed
    return rng.random() < drop_rate      # normal roll
```

`dry_streak` is chests since the last legendary. After 19 misses, `dry_streak + 1` is
20, so the 20th chest is the guaranteed one. `rng.random()` gives a number from 0 up
to 1; it is below 0.05 five times in a hundred. `pity_at` of 0 turns the rule off.

One fake player:

```python
def chests_until_legendary(rng, drop_rate=DROP_RATE, pity_at=PITY_AT):
    dry_streak = 0
    while True:
        was_pity = bool(pity_at) and dry_streak + 1 >= pity_at
        if open_chest(rng, dry_streak, drop_rate, pity_at):
            return dry_streak + 1, was_pity
        dry_streak += 1
```

Point at: the simulation never contains a probability formula. It only plays the rule
and counts. That is why it cannot make the mistakes the formulas make, and also why it
is only as right as `open_chest` is. In `simulate`, point at
`rng = random.Random(seed)`: one generator, created once, used for everything.

## The catch

Asked for the maths of a rule with a pity counter, an AI assistant will often reach
for the textbook formula that almost fits and state the result with full confidence:
"the expected number of chests is 1/p = 20; the pity rule only affects the unlucky
tail". Each sentence sounds right. The formula is for a rule with no cap.

How it looks: a short, tidy derivation, real formula names (geometric distribution,
binomial distribution), a clean number. Nothing about the answer signals doubt.

How to notice:

- By testing: run the simulation. 20 against 12.83 is far outside the noise of 10,000
  players (the average moved by 0.01 between seeds 2026 and 7).
- By a sanity check you can do in your head: with pity, no wait is ever longer than
  20. An average cannot be 20 unless every single player waits the full 20.
- For "10 chests times 5% is 50%": try 30 chests. 150% is not a probability.
- For "7.7% of players get nothing in 50 chests": with a guarantee every 20 chests,
  everybody has at least 2.

The fix: do not argue with the formula, measure. Then ask for an exact derivation for
the real rule (P3), and keep a test that ties simulation and exact value together
(P4), so the next change to the rule gets checked too.

If it does not happen on the day: `ai_claims_wrong.py` holds five staged claims of
this kind and `python compare_claims.py` shows them against the truth. Say on camera
that they are staged examples of formulas that get misapplied. The table as run here:

```
question                             | AI formula | simulation |    exact
-------------------------------------+------------+------------+---------
average chests per legendary         |      20.00 |      12.83 |    12.83
share that needed the pity chest     |       0.0% |      37.6% |    37.7%
at least one in first 10 chests      |      50.0% |      41.4% |    40.1%
average legendaries in 50 chests     |       2.50 |       3.59 |     3.59
no legendary at all in 50 chests     |       7.7% |       0.0% |     0.0%
```

Row three is worth a sentence: the simulation says 41.4% and the exact value is 40.1%.
That gap is noise (with seed 7 the simulation says 38.6%), and it is small next to the
formula's 50%.

## Test it on camera

From inside `example/`. These are the results seen while writing this plan; with the
same files and seed yours should be identical.

1. `python loot.py`. Expected first lines: `10,000 fake players, 50 chests each, 5.0%
   drop rate, pity at chest 20, seed 2026`, then under A `average: 12.83    median:
   14    needed the pity chest: 37.6%`, a histogram whose rows 1 to 19 fall from 5.0%
   to about 2% and whose row 20 is the longest bar at 37.6%. Under B `average: 3.59
   fewest: 2    most: 10    players with none: 0.0%`, tallest bar at 3 (35.8%). Last
   line: 41.4% of players have one in their first 10 chests.
2. Run `python loot.py` a second time. Expected: every digit the same.
3. `python loot.py --seed 7`. Expected: `average: 12.84    median: 14    needed the
   pity chest: 37.9%`. Close, not identical.
4. `python loot.py --players 100 --seed 1` then `--seed 2`. Expected: 12.10 with 35.0%
   pity, then 12.61 with 38.0%. With only 100 players the answer moves around.
5. `python exact.py`. Expected: 12.8303, 37.7354%, 40.1263%, 3.5890 and 0.0000%.
6. `python compare_claims.py`. Expected: the table under "The catch".
7. `python -m unittest discover -s tests`. Expected: `Ran 23 tests` and `OK`, in about
   2 seconds.
8. `python loot.py --pity 30`. Expected: A `average: 15.70    median: 14    needed the
   pity chest: 22.4%`; B `average: 2.93    fewest: 1    most: 11`.
9. `python loot.py --sweep`. Expected:

   ```
   pity at | avg chests per legendary | needed pity | avg in 50 chests | players with none
      none |                    19.91 |        0.0% |             2.48 |              7.8%
        10 |                     8.03 |       63.0% |             5.89 |              0.0%
        20 |                    12.83 |       37.6% |             3.59 |              0.0%
        30 |                    15.70 |       22.4% |             2.93 |              0.0%
        40 |                    17.38 |       13.3% |             2.68 |              0.0%
        50 |                    18.36 |        8.1% |             2.56 |              0.0%
   ```

   The "none" row is where the textbook formulas are right: about 20 chests on
   average, 2.5 legendaries, 7.7% of players with nothing.
10. `python loot.py --pity 46`. Expected: `average: 18.03    median: 14    needed the
    pity chest: 9.8%`. The exact share at 46 is 9.94%, the first setting under 10%.
11. Inputs chosen to break it: `python loot.py --rate 0 --pity 0`. Expected: a refusal,
    `with a 0% drop rate and no pity rule, nobody ever gets a legendary` (without that
    check the "open until one drops" loop would never end). `python loot.py --players
    0`. Expected: a usage error. `python loot.py --pity 1`. Expected: every wait is 1
    and 100.0% needed the pity chest.

## The one idea

When chance is involved, do not reason about what should happen: make it happen ten
thousand times and count. A formula is a claim about the rule; a simulation is the rule
itself, played out. It is the difference between calculating how long a commute ought
to take and timing it every day for a year: the second one includes everything you
forgot. And look at the whole spread, not the average: here the average player waits
12.83 chests, and almost no actual player does.

## Viewer challenge and next episode

Change the rule and see if your gut is any better the second time. A "soft pity":
instead of a guarantee at 20, the drop chance rises by 5 points for every chest after
the 10th miss. Guess the average wait first. First prompt:

> Add a `--soft` option to `loot.py`: no hard guarantee; instead, after 10 misses in a
> row the drop chance rises by 5 percentage points with each further miss (10% on the
> 11th chest of a dry streak, 15% on the 12th, and so on) until a legendary drops.
> Keep `open_chest` as the only place the rule lives, print the same report, and add a
> test that no wait is longer than the point where the chance reaches 100%.

Or simulate a rule from your own game: two character classes trading hits, and the win
rate of each.

Next episode, the series finale: tools are no use without a plan. One page that turns
"I have an idea for a game" into a list of things you can build this weekend.

## Description, chapters, tags

- **Description:** A loot chest with a 5% drop rate and a pity rule, tested on 10,000
  simulated players in plain Python. See why the average hides what players really
  experience, how a seed makes results repeatable, and how a simulation plus an exact
  calculation exposes a confident but wrong probability formula.
- **Chapters:**
  - 0:00 The formula was wrong on every row
  - 0:30 The rule, and your guess
  - 1:45 Writing the rule as code
  - 4:00 Reading the histogram
  - 6:30 The catch: a confident wrong formula
  - 8:30 Exact answers and tests
  - 10:00 Seeds and noise
  - 11:15 Change a number, run again
  - 12:45 The one idea and your challenge
- **Tags:** game balance, monte carlo simulation, python, probability, loot drop rates,
  game design, coding with AI, pity system

## Verification status

- **Run here:** Python 3.13 on Linux, standard library only.
  - `python loot.py` (twice, identical output), `--seed 7`, `--players 100` with seeds
    1 and 2, `--pity 30`, `--pity 46`, `--pity 0`, `--pity 1`, `--rate 1`,
    `--rate 0.03 --seed 7`, `--sweep`, and the refused inputs `--rate 0 --pity 0` and
    `--players 0`. Numbers in "Test it on camera" are copied from these runs.
  - `python exact.py` and `python compare_claims.py` (seeds 2026 and 7).
  - `python -m unittest discover -s tests`: 23 tests, OK, about 2.3 s. The same file
    under `python -m pytest tests -q`: 23 passed.
  - The tests check the simulation (200,000 players, seed 99) against the exact values
    for the average wait, pity share, first-10 share, average count and every bar of
    the wait histogram; they check `exact.py` against closed forms worked a second
    way; and they check that each staged AI claim really is wrong.
  - The earlier, biased version of the simulation described in "New to you?" was run
    (average 11.76 against the exact 12.83) and then replaced; it is not in `example/`.
- **Not run:**
  - Prompts P1 to P5 were not sent to an AI. The claims in `ai_claims_wrong.py` are
    staged: they are standard formulas misapplied, written by hand, not captured from
    an AI's answer.
  - The viewer challenge (`--soft`) was not built.
  - Windows and macOS terminals; the `#` histograms are plain text and need a
    fixed-width font.
- **Depends on the AI's answer:** the numbers from P1 will differ from the reference
  unless the code draws random numbers in the same order (they should still be within
  noise of the exact values); whether P2 produces wrong formulas at all, and which;
  whether P3 produces a correct derivation.
