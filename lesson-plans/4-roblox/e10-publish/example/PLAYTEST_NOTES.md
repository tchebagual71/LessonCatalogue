# Playtest notes

One sheet per session. Print it or keep it in a text editor on a second screen.

## Before

- Date, version (the time you last published), who is playing, device:
- Three questions I want answered (write them now, not after):
  1.
  2.
  3.

## Rules for me during the test

1. Say one sentence: "Play it like you found it yourself. I will not help. Say what
   you are thinking out loud."
2. Then be quiet. Do not explain. Do not apologise. If they are stuck, wait 20 seconds
   and write down that they were stuck. That is the most useful note you will get.
3. Write what happened, not what to do about it. "Stood still for 8 seconds at the
   start" is a note. "Needs a tutorial" is a guess.
4. Record the screen if you can, so times in the notes can be checked.

## Watch for

- The first 30 seconds: do they know what to do? What do they look at? What do they
  try that does nothing?
- Waiting: where do they have nothing to do, and for how long?
- The moment they lose: do they know why? Do they think it was fair?
- The moment they win: do they notice?
- Anything they try twice.
- Anything they say out loud. Write the words down.
- Two players at once: does one of them get a worse deal (spawn point, timing, label)?
- Output on the server: any red line, with the time.

## Notes

Kind: B = bug, C = confusing, U = unfair, D = dull, F = fun (write these down too: you
will want to keep them). Severity: 3 = stops play, 2 = spoils it, 1 = rough edge.

| Time | Who | What happened (facts only) | What I expected | Kind | Sev |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

## Three questions to ask afterwards

1. "What was the game about?" (If the answer is not your answer, that is a note.)
2. "What was the most annoying moment?"
3. "What would you do in it next?"

## Turning a note into a prompt

One note, one prompt. Start with severity 3, then whatever several players hit.

```
Context: <which script, what it does today, in one or two sentences. Paste the script.>
What happened: <the note, as facts, with the time and how many players it happened to>
What should happen instead: <one sentence, in the player's terms>
Keep: <what must not change>
How I will test it: <the exact steps you will do in a 2-player test>
Give me the smallest change that does this. Show only the lines that change.
```

Rules:

- Describe the problem, not your guess at the fix. Let the answer propose the fix, then
  judge it.
- "How I will test it" is not optional. If you cannot write it, the note is not clear
  enough yet.
- After the change, run that test, then re-run one full round to check nothing else
  moved.
- Notes marked D (dull) or F (fun) are design questions. Ask for three options and
  their trade-offs before asking for code.

## Worked example (made up for this plan: your own notes will be different)

| Time | Who | What happened (facts only) | What I expected | Kind | Sev |
|---|---|---|---|---|---|
| 0:20 | P2 | Joined mid-round. Stood in the lobby 25 s. Said "is it broken?" | Knows a round is on and they are in the next one | C | 2 |
| 1:05 | P1 | Teleported onto the floor, the tile under them was the first to turn red, fell at second 4 | First tile never under a player | U | 2 |
| 1:40 | P1, P2 | Both stood still on the last tiles until the timer ran out. Result said both names | A round always has one winner | D | 2 |
| 2:10 | P2 | Typed a message, pressed Enter, nothing happened. Then found the Send button | Enter sends | C | 1 |
| 2:30 | P1 | Laughed when the tile vanished under P2 | (keep this) | F | - |

The first note as a prompt:

```
Context: RoundManager (pasted below) runs my round loop and writes a sentence into
ReplicatedStorage.RoundStatus. StatusClient shows it in a label.
What happened: a player who joined mid-round stood in the lobby for 25 seconds and
asked if the game was broken. The label said "22s left, 2 standing", which told them
nothing about themselves. 1 of 2 testers.
What should happen instead: a player who is not in the current round can see that a
round is in progress and that they will be in the next one.
Keep: the server decides who is in the round. The label text for players who are in
the round stays the same.
How I will test it: 2-player local server; I will reset Player2's character during the
countdown so they miss the round, and read Player2's label during the round.
Give me the smallest change that does this. Show only the lines that change.
```
