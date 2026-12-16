# S0E00: Episode title

Copy this file to `<series>/eNN-slug/plan.md`. Keep every `##` heading, in this order.
Write to the presenter ("you show", "you say"). Plain sentences. No filler.

## At a glance

- **Promise:** one sentence: what the viewer can do after watching.
- **You build:** the working thing, in one line.
- **Runtime target:** e.g. 10-12 minutes.
- **Viewer needs:** software and prior episodes, or "nothing".
- **Working titles:** three options, under 70 characters each.
- **Thumbnail idea:** what is in the picture and the 2-4 words on it.

## Why this is worth an episode

Two or three sentences for the presenter: the real skill underneath, and why a viewer
who does not care about this exact project still gains something.

## New to you?

Short background the presenter may not have: terms, how the tool or technique works,
what to try off camera first. Skip nothing you would have to look up yourself. If there
is nothing new, write "Nothing new here."

## Before you film

Checklist: installs (name the official source in words), files to have ready, state to
reset, windows to arrange, font size, what to close. Include how to get `example/`
running in one or two commands.

## Cold open (first 30 seconds)

What is on screen (the finished thing working) and the point to make. No intro
sequence, no "hey guys".

## Segments

A table, one row per segment, 5 to 9 rows:

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:00 | what the viewer sees | 2-4 bullets of what to get across | exact action: prompt P1, run command, click |

## Prompts

Every prompt the presenter types to the AI, numbered P1, P2..., in full, in block
quotes, ready to copy. After each: what a good answer contains, and what to do if the
answer is different from the reference.

## Reference solution

Files in `example/` and what each does. The exact commands to run it. Paste the key
part of the code here (not all of it if it is long) with a short walkthrough of the
lines the presenter should point at.

## The catch

The mistake AI tends to make on this task. How it looks when it happens, how to notice
it by reading or testing, and the fix. Then "If it does not happen on the day:" the
staged version (a file in `example/` or a change to make) and a reminder to say it is
staged.

## Test it on camera

Numbered steps with the expected result of each. These are the proof that it works.
Include at least one input chosen to break it.

## The one idea

The concept in plain words, with one analogy. Two to four sentences the presenter can
say near the end.

## Viewer challenge and next episode

One extension the viewer can try with the AI (give the first prompt). One line teasing
the next episode in the series.

## Description, chapters, tags

- **Description:** 2-3 sentences, no web addresses.
- **Chapters:** `0:00 Title` lines matching the segments (at least 3, each 10 s or more).
- **Tags:** 5-8.

## Verification status

- **Run here:** what was executed while writing this plan, the command, and the result.
- **Not run:** what could not be run (for example Roblox Studio, Minecraft, a paid API)
  and exactly what to confirm before filming.
- **Depends on the AI's answer:** which steps will vary on the day.
