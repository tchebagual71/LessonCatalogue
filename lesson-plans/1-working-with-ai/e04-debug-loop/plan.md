# S1E04: The debug loop: error message to fix

## At a glance

- **Promise:** when code breaks, you can get from the error to a fix you have checked,
  instead of pasting "it doesn't work" and hoping.
- **You build:** a broken Python word counter, repaired one bug at a time, with a small
  test file that keeps every bug from coming back.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** Python 3 and a text editor. pytest for the last step (S1E02 used it;
  `python -m pip install pytest` if you skipped that one).
- **Working titles:**
  - Stop Saying "It Doesn't Work": The Debug Loop
  - How I Debug With AI (3 Bugs, 5 Steps)
  - Error Message to Fix: A Loop That Always Works
- **Thumbnail idea:** a red traceback on the left, the clean word-count output on the
  right, an arrow looping between them. Words: "READ THE LAST LINE".

## Why this is worth an episode

Most of the time spent coding with AI is spent on code that almost works. The skill
underneath is a loop: reproduce, read the error, shrink the input, ask with the exact
error and code, verify. It works for any language and any tool, and it is the same loop
with or without an AI. The word counter is only the patient on the table.

## New to you?

- **Traceback.** What Python prints when it crashes. It lists the chain of calls that
  led to the crash, oldest first. Read it from the bottom: the last line is the error
  type and message (`KeyError: 'The'`), and the lines just above it are the exact file,
  line number and line of code where it happened. Recent Python versions also draw
  `~~~^^^` marks under the part of the line that failed.
- **The three kinds of bug in this episode.**
  1. A crash: the program stops and prints a traceback. The easiest kind, because it
     tells you where.
  2. A wrong answer with no error: the program finishes and prints something false.
     Nothing tells you. You only find it by knowing what the answer should be.
  3. An edge case: fine on normal input, broken on an unusual one (here, an empty file).
- **`KeyError`.** You asked a dictionary for a key it does not have. `counts[word] += 1`
  means "read the old count, add one, store it", and the first time a word is seen
  there is no old count to read.
- **`IndexError: list index out of range`.** You asked a list for a position it does not
  have. `ranked[0]` on an empty list.
- **Smallest failing input.** The shortest input that still shows the bug. A 118-word
  file that prints odd numbers is hard to reason about. A file containing `The the the.`
  that prints three different words is impossible to misread. It also makes a short,
  exact thing to paste to the AI.
- **Bare `except`.** `try: ... except: pass` means "if anything at all goes wrong, do
  nothing and carry on". The error message disappears; the problem does not. Catching
  one named error you expect (`except FileNotFoundError:`) and saying what happened is
  fine. Catching everything silently is the thing to refuse.
- **Exit code.** A number a program hands back when it ends: 0 means fine, anything else
  means it failed. You rarely look at it yourself, but tests and other programs do.
- **Regular expression.** The fixed version finds words with a pattern:
  `[a-z0-9]+(?:'[a-z0-9]+)*`. In words: one or more letters or digits, then optionally
  an apostrophe followed by more letters or digits, as many times as needed. So `don't`
  is one word and the full stop after `late.` is left out. You do not have to write it
  yourself; you do have to test what it does (S1E03 is about getting code explained).
- **Try off camera first:** run the three small files in `example/inputs/` against
  `wordcount_broken.py` so you have seen each failure before you film it.

## Before you film

- Python 3.10 or newer from the official Python site. `python --version` to check. On
  macOS and Linux the command may be `python3`.
- `python -m pip install pytest` (only needed for segment 7).
- Make a fresh working folder and copy in from `example/`: `wordcount_broken.py` renamed
  to `wordcount.py`, `sample.txt`, and the `tests/` folder. Do not copy the finished
  `wordcount.py`; keep it in a second window as your fallback.
- Do not copy `inputs/`. You make those three tiny files on camera.
- Check the starting state: `python wordcount.py sample.txt` must crash with
  `KeyError: 'The'`.
- Fallback check: in `example/`, `python wordcount.py sample.txt 5` prints the word
  list and `python -m pytest tests -q` says `7 passed`.
- Start a new AI chat with no earlier conversation in it.
- Terminal and editor side by side, font large enough that a traceback is readable on a
  phone. Turn on line numbers in the editor; you will point at line 14.
- Close anything that shows notifications.

## Cold open (first 30 seconds)

On screen: the terminal. Run the finished tool on `sample.txt`:
`python wordcount.py sample.txt 5`. The list appears: 17 "the", 6 "and", 4 "ferry".
Then cut straight to the same command on the broken file and a wall of red traceback.

Say: this is where it started. Three bugs, three different kinds. The way from that
screen to this one is a loop of five steps, and it is the same loop every time.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | The broken file in the editor, 34 lines | What the program is meant to do: read a file, count words, print the most common. You did not write it carefully and you are not going to read every line first. The loop: reproduce, read, shrink, ask, verify. Put the five words on screen. | Scroll the file once. Show the five steps as a caption or a sticky note. |
| 2 | 1:30-3:30 | Terminal: the traceback | Reproduce: one command that fails every time. Read from the bottom: `KeyError: 'The'`. Then the line above: line 14, `counts[word] += 1`. `'The'` is the first word of the file, so it fails on the very first word. Guess before asking: nothing is in the dictionary yet. | Run `python wordcount.py sample.txt`. Highlight the last line, then line 14. |
| 3 | 3:30-5:30 | Tiny file, then the AI chat | Shrink: if the first word breaks it, one word is enough. Now ask, with four things in the message: what you ran, the full error, the code, what you expected. Ask for the smallest change, not a new file. Verify: the tiny input, then the real one. | Make `one_word.txt` containing `hi`. Run it: `KeyError: 'hi'`. Send P1. Apply the one-line change. Rerun both. |
| 4 | 5:30-7:30 | Output of the sample run, top 5 | No error does not mean correct. Look at the list: "the" 14 times and "The" 3 times as separate words. Nothing will ever tell you about this kind of bug; you have to know what right looks like. Shrink it: `The the the.` should be one word counted three times. | Run `python wordcount.py sample.txt 5`. Point at `the` and `The`. Make `the.txt`, run it, show "3 words, 3 different". Send P2. Apply. Rerun `the.txt` and `one_word.txt`. |
| 5 | 7:30-9:00 | Empty file, new traceback | Go looking for trouble: none, one, many. You have done one and many. An empty file is "none". New error type, same reading method: bottom line `IndexError`, line above `ranked[0]`. Decide what should happen before asking: a plain message, no crash. | `empty.txt` with nothing in it. Run it. Read the traceback aloud, bottom first. Send P3. |
| 6 | 9:00-10:45 | The AI's answer to P3; or the staged file | The catch. Two warning signs: the answer is a whole new file for a two-line problem, and there is a `try` with a bare `except`. Do not argue from reading alone; run the old failing inputs. | If the AI's answer is clean, apply it, then open `catch_rewrite_hides_error.py` and say it is staged. Run the three commands from "The catch". Send P4 if the AI really did it. |
| 7 | 10:45-12:30 | `tests/test_wordcount.py`, then pytest output | Each smallest failing input is now a test, so "verify" is one command for every bug you have ever fixed. One test fails: a file name that does not exist still gives a traceback. One more lap of the loop, and this time a `try/except` is the right tool, because it names one error and says what happened. | `python -m pytest tests -q` (1 failed, 6 passed). Run `python wordcount.py nope.txt`, read the last line. Send P5, apply, rerun the tests (7 passed). Optional: `python -m pytest tests -q --script catch_rewrite_hides_error.py` (5 failed, 2 passed). |
| 8 | 12:30-13:00 | The five steps again, final output behind them | The one idea. Viewer challenge. Next episode. | Run `python wordcount.py sample.txt 5` one last time. |

## Prompts

**P1** (after the crash; paste your real traceback and the real file, not these
placeholders)

> I ran `python wordcount.py one_word.txt`. The file contains only the word: hi
>
> I expected it to print that "hi" appears 1 time. Instead it crashed with this:
>
> ```
> [paste the complete traceback here, every line]
> ```
>
> Here is the whole file:
>
> ```python
> [paste wordcount.py here]
> ```
>
> Explain in two or three sentences why this happens. Then give me the smallest change
> that fixes it: only the lines that change, with their line numbers. Do not rewrite or
> tidy anything else.

A good answer: says that `counts[word] += 1` reads a count that does not exist yet the
first time a word appears, and changes that one line. The reference uses
`counts[word] = counts.get(word, 0) + 1`. Also fine: `if word not in counts:
counts[word] = 0` before the `+= 1`, or `collections.Counter`, or `defaultdict(int)`.
Any of them is correct if `one_word.txt` prints a count of 1 and `sample.txt` no longer
crashes. If the answer is a whole new file, do not take it: say "only the changed
lines, please" and note it for segment 6.

**P2** (wrong answer, no error)

> No crash now, but the counts are wrong. I ran `python wordcount.py the.txt`. The file
> contains exactly: The the the.
>
> I expected: 3 words, 1 different, and "the" counted 3 times.
> I got:
>
> ```
> 3 words, 3 different
> Most common: The (33% of all words)
>    1  The
>    1  the
>    1  the.
> ```
>
> Capital letters and punctuation should not make a different word. An apostrophe
> inside a word should stay, so "don't" is one word. Here is the current `count_words`
> function:
>
> ```python
> [paste the function here]
> ```
>
> Change only this function, plus any import it needs. Tell me one input I should try
> that might still go wrong.

A good answer: lowercases the text and separates words from punctuation, inside
`count_words` only. The reference uses a regular expression,
`re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", text.lower())`. A common alternative is
`word.strip(string.punctuation).lower()` on each split word. That passes `the.txt`, but
check a line of only punctuation such as `... --- !!!`: stripping leaves empty strings,
which then get counted as a word unless they are skipped. That is exactly the kind of
input the last sentence of the prompt asks the AI to name. Whatever it suggests, try it.

**P3** (edge case)

> One more. An empty file crashes it. I ran `python wordcount.py empty.txt` (the file
> has nothing in it) and got:
>
> ```
> [paste the complete output and traceback here]
> ```
>
> For a file with no words I want it to print `No words found in ` followed by the file
> name, and end normally. Here is `main`:
>
> ```python
> [paste main here]
> ```
>
> Smallest change, changed lines only. Do not wrap things in try/except to make the
> error go away; handle the empty case directly.

A good answer: adds a check right after counting, before `ranked[0]` is used:
`if not counts:` print the message and `return`. Two or three new lines. If the answer
checks `if not text:` instead, test a file of only punctuation or spaces: the text is
not empty but there are still no words, and it will crash again. Ask for the check to be
on the counts.

**P4** (only if the AI rewrote everything or added a bare `except`)

> That answer replaced the whole file and wrapped the code in `try/except: pass`. With
> it, `python wordcount.py the.txt` prints "3 words, 3 different" again, which we had
> already fixed, and a file name that does not exist prints nothing at all. Go back to
> the version I pasted. Change only what is needed for the empty file. If you think a
> try/except is needed, catch one named error and print what went wrong.

A good answer: returns to the small check from P3 and nothing else.

**P5** (the missing file, found by the tests in segment 7)

> Last one. `python wordcount.py nope.txt`, where nope.txt does not exist, ends with:
>
> ```
> [paste the last lines of the traceback here]
> ```
>
> I want it to print `Cannot find the file: ` followed by the name and exit with code 1,
> with no traceback. Catch only that one error. Changed lines only. Here is `main`:
>
> ```python
> [paste main here]
> ```

A good answer: wraps only the `open` and `read` lines in `try`, with
`except FileNotFoundError:`, the message, and `sys.exit(1)`. Not acceptable:
`except:` or `except Exception:` around the whole of `main`. If the message goes to
the error stream instead of normal output (`file=sys.stderr`), that is a reasonable
choice, but the test here looks at normal output and will fail; either change the code
to a plain `print` or change the test, and say which you did and why.

## Reference solution

Files in `example/`:

- `wordcount_broken.py`: the starting point, three bugs.
- `wordcount.py`: the finished version.
- `sample.txt`: 118 words of original text to count.
- `inputs/one_word.txt`, `inputs/the.txt`, `inputs/empty.txt`: the three smallest
  failing inputs (you recreate these on camera).
- `tests/test_wordcount.py` and `tests/conftest.py`: seven tests that run the script
  the way you do, as a command, and check what it prints.
- `catch_rewrite_hides_error.py`: the staged bad fix for segment 6.

Run it, from inside `example/`:

```
python wordcount.py sample.txt 5
python -m pytest tests -q
```

The parts that changed, in `wordcount.py`:

```python
WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")


def count_words(text):
    counts = {}
    for word in WORD.findall(text.lower()):          # bug 2: lowercase, words only
        counts[word] = counts.get(word, 0) + 1       # bug 1: 0 if not seen yet
    return counts
```

```python
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:                        # one named error, with a message
        print(f"Cannot find the file: {path}")
        sys.exit(1)
    counts = count_words(text)
    if not counts:                                   # bug 3: nothing to rank
        print(f"No words found in {path}")
        return
```

Point at:

- `counts.get(word, 0)`: "give me the count, or 0 if this word is new". One line fixed
  the crash.
- `text.lower()` and `WORD.findall`: the wrong-answer fix lives entirely inside
  `count_words`. Nothing in `main` moved.
- `if not counts:` sits before `ranked[0]`. The check is on the result of counting, not
  on the raw text, so a file of only punctuation is covered too.
- `except FileNotFoundError:` compared with the bare `except:` in the staged file. One
  names the problem and reports it; the other swallows everything.

Known rough edge, left in on purpose: a one-word file prints "1 words". Mention it or
leave it for the comments.

## The catch

Asked to fix one bug, the AI sends back a whole new program, or makes the error
disappear by wrapping the code in `try: ... except: pass`. Often both together. The
rewrite is written from the AI's idea of the program, not from your current file, so
fixes you made earlier can quietly vanish. The bare `except` turns a crash you can read
into silence you cannot.

How it looks: the answer is the full file when you asked about two lines; function
names you did not choose (`get_word_frequencies`, `display_results`); the words `try:`
and `except:` with nothing after `except`, followed by `pass`.

How to notice, by testing (these are the results from running the staged file):

1. `python catch_rewrite_hides_error.py empty.txt` prints `0 words, 0 different` and
   stops. No crash, so it looks fixed, but there is no "No words found" message.
2. `python catch_rewrite_hides_error.py the.txt` prints `3 words, 3 different`. Bug 2 is
   back.
3. `python catch_rewrite_hides_error.py nope.txt` (a file that does not exist) prints
   nothing at all and ends as if all was well.
4. `python -m pytest tests -q --script catch_rewrite_hides_error.py` reports
   `5 failed, 2 passed`.

The fix: refuse the rewrite. Go back to your last working file, send P4, and accept
only a change you can see in full. The wording that prevents it most of the time is
already in P1 to P3: "smallest change, changed lines only".

**If it does not happen on the day:** apply the AI's good answer, then open
`example/catch_rewrite_hides_error.py`, say plainly that this one is staged and shows an
answer you have been given before, and run steps 1 to 4 above against it.

## Test it on camera

All from the working folder, against the finished `wordcount.py`. Results below are from
the reference solution.

1. `python wordcount.py one_word.txt` prints `1 words, 1 different`, then
   `Most common: hi (100% of all words)`, then `   1  hi`.
2. `python wordcount.py the.txt` prints `3 words, 1 different`,
   `Most common: the (100% of all words)`, `   3  the`.
3. `python wordcount.py empty.txt` prints `No words found in empty.txt`. No traceback.
4. `python wordcount.py sample.txt 5` prints:

   ```
   118 words, 68 different
   Most common: the (14% of all words)
     17  the
      6  and
      4  at
      4  ferry
      3  i
   ```

   Compare with segment 4, where the same file gave "the" 14 and "The" 3 separately,
   and 79 different words. 14 + 3 = 17.
5. Chosen to break it: `python wordcount.py nope.txt` (no such file) prints
   `Cannot find the file: nope.txt` and no traceback.
6. Chosen to break it: make `dots.txt` containing `... --- !!!` and run it. Prints
   `No words found in dots.txt`.
7. `python -m pytest tests -q` prints `7 passed`.

Step 5 only passes after P5. With P1 to P3 applied and nothing else, `nope.txt` ends in
a `FileNotFoundError` traceback and the tests say `1 failed, 6 passed`; that is the
planned start of segment 7. If your AI's version differs on step 6, that is one more
bug found by the loop. Film it.

## The one idea

Debugging is a loop, not a guess: reproduce it, read the error from the bottom, shrink
the input until the bug has nowhere to hide, ask with the exact error and the exact
code, and then prove the fix on the same input. It is like going to a doctor. "I feel
bad" gets you nowhere; "sharp pain here, when I do this, since Tuesday" gets you a
diagnosis. The AI is the doctor, and you are the one who has to bring the symptoms and
check that the treatment worked.

## Viewer challenge and next episode

Challenge: make the counter skip filler words such as "the", "and" and "a", using the
loop on whatever breaks. First prompt:

> Here is my working word counter: [paste wordcount.py]. Add an optional third argument,
> the name of a text file with one word per line, and leave those words out of the
> count. Smallest change. Then tell me two inputs that might break it.

Next episode: the AI keeps answering as if it has never seen your project, because it
has not. S1E05 fixes that with one short file.

## Description, chapters, tags

- **Description:** A broken Python word counter with three different bugs: a crash, a
  wrong answer with no error, and an edge case. I fix each one with the same five-step
  loop (reproduce, read the error, shrink the input, ask with the exact error and code,
  verify) and show what to do when the AI "fixes" a bug by rewriting everything and
  hiding the error.
- **Chapters:**
  - `0:00 Working, then broken`
  - `0:30 The five-step loop`
  - `1:30 Bug 1: read the traceback from the bottom`
  - `3:30 Shrink it, ask, verify`
  - `5:30 Bug 2: wrong answer, no error`
  - `7:30 Bug 3: the empty file`
  - `9:00 The catch: rewrites and hidden errors`
  - `10:45 Every bug becomes a test (and finds a fourth)`
  - `12:30 The one idea`
- **Tags:** debugging, python for beginners, coding with AI, traceback, error messages,
  learn to code, AI coding tips, pytest

## Verification status

- **Run here** (Python 3.13, pytest, Linux):
  - `python wordcount_broken.py sample.txt`: crashes with `KeyError: 'The'` at line 14.
    `inputs/one_word.txt` gives `KeyError: 'hi'`.
  - The broken file with only the P1 one-line fix applied: `sample.txt 5` gives 118
    words, 79 different, "the" 14, "and" 6, "at" 4, "I" 3, "The" 3; `inputs/the.txt`
    gives "3 words, 3 different"; `inputs/empty.txt` prints "0 words, 0 different" and
    then crashes with `IndexError: list index out of range` at `ranked[0]`.
  - `wordcount.py`: every step in "Test it on camera" was run and the results written
    there are the results seen (step 6 through the test suite's punctuation-only test
    and directly).
  - `python -m pytest tests -q`: 7 passed.
  - `python -m pytest tests -q --script wordcount_broken.py`: 7 failed.
  - `wordcount.py` with the `FileNotFoundError` handling taken out (the state after P3,
    before P5): `1 failed, 6 passed`, and `nope.txt` ends in a `FileNotFoundError`
    traceback.
  - `python -m pytest tests -q --script catch_rewrite_hides_error.py`: 5 failed,
    2 passed. Steps 1 to 3 of "The catch" were run by hand with the results written
    there.
- **Not run:** nothing on Windows or macOS. Traceback wording and the `~~~^^^` marks
  differ between Python versions (the marks need 3.11 or newer); file paths in the
  traceback will be yours. No prompt was sent to an AI while writing this plan.
- **Depends on the AI's answer:** which of the correct fixes it picks for each bug;
  whether it rewrites the file or adds a bare `except` (hence the staged file); what
  "input that might still go wrong" it names in P2; exact message wording if you do not
  specify it as P3 does (the tests look for `No words found` and
  `Cannot find the file`).
