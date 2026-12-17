# S1E06: What never to paste, and keeping keys safe

## At a glance

- **Promise:** you know what must never go into an AI chat or a shared file, where
  keys belong instead, and you have a tool that checks a folder before you share it.
- **You build:** a script that takes its key from an environment variable (and shows,
  without sending anything, the request it would make), a `.gitignore`, and a secret
  scanner that finds key-shaped strings in a file or folder.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** Python 3 and a text editor. No account, no key, no network: the
  "service" in this episode is pretend and nothing is sent anywhere.
- **Working titles:**
  - Never Paste This Into an AI Chat
  - Keep Your API Keys Out of Your Code (and Your Chats)
  - I Built a Scanner That Finds Leaked Keys
- **Thumbnail idea:** a chat box with a half-pasted line `API_KEY = "sk-...` and a hand
  stopping it. Words: "DON'T PASTE THAT".

## Why this is worth an episode

The other five episodes say "give the AI the exact code and the exact error". This one
is the limit on that advice. The skill underneath is separating secrets from code, so
the code can be shared, pasted and published freely because nothing sensitive is in
it. That habit matters the first time anyone uses a paid API, and one leaked key can
cost real money.

## New to you?

- **API key (or token).** A long random string that a service gives you so it knows
  requests come from your account. Anyone who has the string can act as you and spend
  on your bill. Treat it exactly like a password.
- **What happens to what you paste.** Text you put into a chat is sent to the company
  running the service. Whether it is stored, for how long, who can review it and
  whether it is used to improve their systems depends on the service and on your
  settings, and can change. Read the privacy settings of the tool you use. The safe
  working rule: assume anything you paste has left your control.
- **The never-paste list.**
  1. Passwords, API keys, tokens, private key files, the contents of `.env` files.
  2. Other people's personal data: names with addresses, phone numbers, emails, class
     lists, customer records, health or money details. It is not yours to hand over.
  3. Your own identity and payment details: card numbers, ID numbers, bank logins.
  4. Code or documents that belong to an employer or client, unless they have said that
     tool is allowed.
  5. Logs and error output you have not read. Programs print keys into logs more often
     than you would think (the sample `error_log.txt` shows how).
- **What to paste instead.** The same thing with the secret replaced by an obvious
  placeholder (`"Bearer <KEY>"`), or a made-up example with the same shape: three fake
  customers instead of the real spreadsheet. The AI needs the structure, not the
  values.
- **Environment variable.** A named value that lives in your terminal session, outside
  any file in your project. Programs can read it. Set one like this, then run your
  program in the same terminal window:
  - macOS or Linux: `export DEMO_API_KEY="the key"`
  - Windows PowerShell: `$env:DEMO_API_KEY = "the key"`
  - Windows cmd: `set DEMO_API_KEY=the key`

  Set this way it lasts until you close that window. In Python,
  `os.environ.get("DEMO_API_KEY")` reads it and gives `None` if it is not set.
  One honest caveat: a command you type is kept in your terminal's history, so on a
  shared computer the key is still written down somewhere.
- **`.env` file.** A text file named exactly `.env`, with lines like
  `DEMO_API_KEY=the key`, that tools load into the environment for you so you do not
  retype it. It is a file full of secrets, so it must never be shared or committed.
  Python does not load it by itself; a small third-party package is the usual way, and
  this episode does not need one. `.env.example` is its harmless twin: the same names
  with empty values, safe to share, so others know what to set. Files starting with a
  dot are hidden by default in most file browsers.
- **`.gitignore`.** A file that tells Git (the version tool from S6E01) which files to
  leave out of the project's history. One name or pattern per line. Listing `.env`
  there is what stops it being uploaded with your code. It only protects files Git has
  not already recorded.
- **Why deleting is not enough.** If a key was ever committed, it stays in the history
  after you delete the line. If it was pasted into a chat, deleting the chat does not
  pull it back. The only real fix is to **revoke** the key (also called rotating it):
  go to the service's key settings, delete that key, make a new one.
- **How the scanner works.** It reads each text file line by line and tries a few
  patterns (regular expressions): a name containing `key`, `secret`, `token` or
  `password` followed by a quoted value of 8 or more characters; strings that start
  like common key formats (a short prefix such as `sk-`, then a long random tail); and
  the header line of a private key file. It prints the file, line number and a masked
  value (first four and last two characters). It knows shapes, not meanings, so it has
  both misses and false alarms. Real projects use maintained scanners that know
  hundreds of formats; building a small one is how you learn what they do.
- **Exit code.** The number a program returns when it ends. The scanner returns 1 when
  it finds something and 0 when it does not, so other tools can act on the result.
- **Try off camera first:** run the scanner on a real project folder of your own. If it
  finds something real, deal with it before filming, and do not film that run.

## Before you film

- Python 3.10 or newer from the official Python site. `python -m pip install pytest`
  if you want to show the tests.
- **Use only fake keys on camera.** The plan uses `demo-FAKE-key-for-filming-1234`.
  Before recording, check that no real key is set in the terminal you will film in, and
  that no real `.env`, password manager or account page is in any window.
- Fallback check, in `example/`: `python scan_secrets.py leaky_project` prints four
  findings; `python -m pytest tests -q` says `19 passed`.
- Working folder: a new empty folder with a copy of `example/leaky_project/` in it.
  You create `show_request.py`, `.gitignore`, `.env.example` and `scan_secrets.py` on
  camera.
- Make hidden files visible in your editor's file list so `.gitignore` and `.env` show.
- Open a fresh terminal so `DEMO_API_KEY` is not set. Check: on macOS or Linux
  `echo $DEMO_API_KEY` prints an empty line; in PowerShell `echo $env:DEMO_API_KEY`
  prints nothing.
- New AI chat. Editor left, terminal right, large font.

## Cold open (first 30 seconds)

On screen: the terminal. Run `python scan_secrets.py leaky_project`. Four lines appear,
each a file, a line number and a masked value, then
`4 possible secret(s). Do not paste, share or commit until each one is dealt with.`

Say: this folder looks like any small project. It has four secrets in it, in three
files, and one of them is in an error log that I was about to paste into a chat. Today:
what never to paste, where keys go instead, and this scanner.

(All four are fake and the files say so. Say that too.)

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-2:30 | `leaky_project/` files, one at a time | The never-paste list, each with the file that shows it: a key in `config.py`, a password next to it, a token in a to-do note, a key printed inside `error_log.txt`. Add the ones a scanner cannot see: other people's data, your own ID and card details, an employer's code. Rule: assume a paste has left your control. | Open the three files. Point at `config.py` line 4, `notes.txt` line 5, `error_log.txt` line 7. |
| 2 | 2:30-3:30 | The log line, edited | What to paste instead. Same line with `<KEY>` where the secret was: the AI can still help with the 401 error. For data, three made-up rows with the same columns. Structure, not values. | Copy line 7 into a scratch file, replace the key with `<KEY>`, show that the question still makes sense. |
| 3 | 3:30-5:30 | AI chat, then `show_request.py` running | Keys live in the environment, not in the file. Ask for a script that reads the key from there, fails clearly when it is missing, and for today only shows the request instead of sending it. Run it with no key, set a fake one, run again. The key is masked even in its own output. | Send P1. Save. Run `python show_request.py "Is it going to rain?"` (fails with instructions). Set the fake key. Run again. |
| 4 | 5:30-6:45 | `.gitignore` and `.env.example` | If you keep keys in a `.env` file so you do not retype them, two more files go with it: `.gitignore` lists `.env` so it never gets uploaded, and `.env.example` shows the names without the values. | Create both files (contents in "Reference solution"). |
| 5 | 6:45-8:15 | The AI's answer to P1; or the staged file | The catch. `API_KEY = "your-key-here"` with a comment saying to replace it, often followed by "commit your changes". The placeholder is not the danger. The danger is that the next thing typed on that line is a real key, in a file that gets shared. | If P1's answer did it, show that. Otherwise open `catch_hardcoded_key.py` and say it is staged. Send P3 if it really happened. |
| 6 | 8:15-10:30 | AI chat, then the scanner running | Build the checker. Read-only, prints masked values, exit code 1 on a finding. Run it on the sample folder: four findings. Run it on the staged file: caught. Fix `config.py` to read from the environment and scan again: two left, both in text files that need a human to clean up. | Send P2. Save `scan_secrets.py`. Run the commands in "Test it on camera" steps 3 to 6. |
| 7 | 10:30-11:45 | Two one-line files | Be honest about limits. One secret it misses because nothing about the line looks like a key. One false alarm on a harmless name. A clean scan is not proof; a finding is a reason to look, not a verdict. Also scan a single file before pasting it into a chat. | Steps 7 to 9 of "Test it on camera". |
| 8 | 11:45-12:45 | Plain text card: "Leaked? Revoke it." | If a key was pasted, committed or shown on a stream: deleting does nothing. Revoke it at the service and make a new one, straight away. The one idea. Challenge. What the next series is. | Close on the scanner's clean result. |

## Prompts

**P1**

> Write a small Python script, `show_request.py`, standard library only. It takes one
> command-line argument, a question. It reads an API key from the environment variable
> `DEMO_API_KEY`. If the variable is missing or empty, it prints how to set it on
> macOS/Linux and in Windows PowerShell and exits with code 1. Otherwise it builds the
> request it would send (an `Authorization: Bearer` header with the key, and the
> question as the body) and prints it with the key masked, showing only the first four
> and last two characters. It must not send anything or import any networking module:
> this is a dry run against a pretend service. The key must never appear in the source
> code, not even as a placeholder or a default value.

A good answer: `os.environ.get("DEMO_API_KEY")` (or `os.getenv`), a check for the
missing key with a clear message, a mask function, and no `import` beyond `os` and
`sys`. Check three things by reading: no quoted key-like string anywhere in the file,
no default such as `os.environ.get("DEMO_API_KEY", "sk-...")`, and no networking
import. If it adds a `.env` loader that needs a package to be installed, ask for the
standard-library-only version again; this episode sets the variable in the terminal.

**P2**

> Write `scan_secrets.py`, Python standard library only. It takes one argument, a file
> or a folder, and looks for things that should not be shared:
>
> 1. a name containing key, secret, token or password, followed by `=` or `:` and a
>    quoted value of 8 or more characters with no spaces;
> 2. strings shaped like common API keys: a short prefix such as `sk-`, then at least
>    16 letters, digits, dashes or underscores;
> 3. the header line of a private key block.
>
> Skip `.git`, `__pycache__`, `node_modules` and virtual environment folders, files
> over 1 MB, and files that are not text. Do not read the contents of a file named
> `.env`; instead report it if the folder has a `.env` and no `.gitignore` line that
> covers it. For each finding print `path:line: rule: masked value`, where the masked
> value is the first four and last two characters and the length. Never print a secret
> in full. Exit with code 1 if anything was found and 0 if not. It must only read
> files: no writing, deleting, or network access. After the code, tell me two kinds of
> secret this will miss and one kind of harmless line it will flag by mistake.

A good answer: a list of regular expressions, a folder walk, a mask function, exit
codes. Before running it on anything, read it for `open(` with a write mode, `os.remove`
and any networking import; there should be none. Its patterns will differ from the
reference, so counts on your own folders may differ. On the sample `leaky_project` it
must find the four planted fakes (two in `config.py`, one in `notes.txt`, one in
`error_log.txt`) and nothing in `app.py`. If it finds fewer, tell it which line it
missed and why you expected a match. If it reports the same key twice under two rules,
that is acceptable; the reference removes the duplicate.

**P3** (only if an answer hard-codes a key or a placeholder for one)

> This puts the key in the source file: `API_KEY = "sk-your-api-key-here"`. I do not
> want a key or a placeholder for one anywhere in the code, because the next edit turns
> it into a real key in a file I share. Read it from the environment variable
> `DEMO_API_KEY` and stop with a clear message if it is not set. And do not suggest
> committing a file that contains a key.

A good answer: the assignment is gone, replaced by a read from the environment with a
check. If the reply keeps a "fallback" default key, refuse it the same way.

## Reference solution

Files in `example/`:

- `show_request.py`: reads `DEMO_API_KEY` from the environment, builds the request,
  prints it masked. Sends nothing; imports only `os` and `sys`.
- `scan_secrets.py`: the scanner. Imports only `os`, `re`, `sys`. Read-only.
- `.gitignore`: ignores `.env`, key files and clutter.
- `.env.example`: the names of the settings with empty values.
- `leaky_project/`: four sample files with four planted secrets, all fake and labelled
  fake, plus `app.py`, which is clean.
- `catch_hardcoded_key.py`: the staged answer for segment 5 (fake value).
- `tests/test_scan_secrets.py`: 19 tests for both scripts, including one that checks
  neither script imports anything that could reach a network.

Run it, from inside `example/`:

```
python scan_secrets.py leaky_project
python show_request.py "Is it going to rain?"
python -m pytest tests -q
```

`.gitignore` (type this on camera):

```
# Files that must never be committed.
.env
*.pem
*.key

# Clutter that does not belong in a repository.
__pycache__/
.pytest_cache/
```

`.env.example`: three comment lines and `DEMO_API_KEY=` with nothing after it.

The key part of `show_request.py`:

```python
def get_key(environ=None):
    """Return the key from the environment, or stop with a helpful message."""
    environ = os.environ if environ is None else environ
    key = environ.get(KEY_NAME, "").strip()
    if not key:
        sys.exit(f"{KEY_NAME} is not set.\n" ...)
    return key


def mask(secret):
    """Show enough to recognise a secret, never enough to use it."""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-2:]} ({len(secret)} characters)"
```

The key part of `scan_secrets.py`:

```python
RULES = [
    ("secret assigned in code", re.compile(
        r"""(?ix) [\w-]* (?:api[_-]?key|secret|token|passw(?:or)?d) [\w-]* ["']?
            \s* [:=] \s* ["']([^"'\s]{8,})["']""")),
    ("key-shaped string", re.compile(r"\b((?:sk|pk|rk)-[A-Za-z0-9_-]{16,})")),
    ...
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
```

Point at:

- `environ.get(KEY_NAME, "")`: the only place the key enters the program. Search the
  file for a quote followed by anything key-like: there is none.
- `sys.exit("...")` with a message: prints the message and ends with exit code 1. A
  missing key is a normal situation, so it gets instructions, not a traceback.
- `mask`: even the tool that handles the key does not print it. Short values are hidden
  completely, because four plus two characters of an eight-character password is most
  of it.
- The first scanner rule, read left to right: a name with `key`, `secret`, `token` or
  `password` in it; then `=` or `:`; then a quoted run of 8 or more characters with no
  spaces. `(?ix)` means ignore capitals and allow the pattern to be spread over lines.
  You do not need to be able to write this. You need to know what it will and will not
  match, which is what segment 7 tests.
- In `scan`, the line that skips a file named `.env`: keys are supposed to be there.
  The scanner checks the thing that matters instead, that `.gitignore` covers it.

## The catch

Asked for a script that calls an API, the AI writes the key into the code:
`API_KEY = "sk-your-api-key-here"  # Replace with your actual API key`. The same answer
often ends with steps like "save the file and commit your changes". Follow both and
your real key is in the project history and in every copy of the file you share or
paste.

How it looks: a capitalised name with KEY, TOKEN or SECRET in it, an equals sign, and a
quoted string, near the top of the file. Sometimes it hides as a default:
`os.environ.get("API_KEY", "sk-your-key-here")`.

How to notice:

1. By reading: search the answer for `KEY =`, `TOKEN =`, `SECRET =` and for a second
   argument to `os.environ.get` or `os.getenv`.
2. By testing: `python scan_secrets.py catch_hardcoded_key.py` prints
   `catch_hardcoded_key.py:11: secret assigned in code: sk-y...00 (30 characters)` and
   exits with code 1. The scanner flags the placeholder on purpose: that line is where
   the real key lands next.

The fix: P3. No key and no placeholder in the code; read the environment; fail clearly
when it is missing. If a real key was ever in a file that was committed, shared or
pasted, revoke it and make a new one. Removing the line is not enough.

**If it does not happen on the day:** P1 forbids it explicitly, so a good assistant
usually will not. Say that this is the prompt doing its job, then open
`example/catch_hardcoded_key.py`, say it is staged and that the value in it is fake,
and run step 2.

## Test it on camera

From the working folder. Results below are from the reference solution. Use only the
fake key.

1. With `DEMO_API_KEY` not set: `python show_request.py "Is it going to rain?"` prints

   ```
   DEMO_API_KEY is not set.
   Set it in this terminal, then run the command again.
     macOS / Linux:       export DEMO_API_KEY="your key here"
     Windows PowerShell:  $env:DEMO_API_KEY = "your key here"
   ```

2. Set the fake key (`export DEMO_API_KEY="demo-FAKE-key-for-filming-1234"`, or the
   PowerShell form), run the same command again:

   ```
   To:            the pretend Demo Service (no such service; nothing leaves this computer)
   Authorization: Bearer demo...34 (30 characters)
   Question:      Is it going to rain?
   Sent:          no (dry run)
   ```

3. `python scan_secrets.py leaky_project` prints

   ```
   leaky_project/config.py:4: secret assigned in code: sk-F...ef (39 characters)
   leaky_project/config.py:7: secret assigned in code: FAKE...al (21 characters)
   leaky_project/error_log.txt:7: key-shaped string: sk-F...89 (37 characters)
   leaky_project/notes.txt:5: key-shaped string: rk-F...00 (27 characters)

   4 possible secret(s). Do not paste, share or commit until each one is dealt with.
   ```

   On Windows the paths use backslashes.
4. `python scan_secrets.py show_request.py` prints
   `No key-shaped strings found. (That is not proof there are no secrets.)`
5. `python scan_secrets.py catch_hardcoded_key.py` (copy the staged file in first)
   prints one finding at line 11.
6. Fix `leaky_project/config.py`: add `import os` at the top, change line 4 to
   `API_KEY = os.environ["DEMO_API_KEY"]` and the password line to
   `"password": os.environ["DB_PASSWORD"],`. Scan the folder again: two findings
   remain, `error_log.txt` and `notes.txt`. Those are not code; a person has to remove
   them.
7. The `.env` check: in a new empty folder, make a `.env` containing
   `DEMO_API_KEY=demo-FAKE-key-for-filming-1234` and scan the folder. It prints
   `.env exists but .gitignore does not list it`. Copy your `.gitignore` in and scan
   again: clean.
8. Chosen to break it (a miss): make `miss.py` containing
   `connect("app", "FAKE-hunter2-not-real")` and scan it. Result:
   `No key-shaped strings found.` It is a password, and nothing on the line says so.
9. Chosen to break it (a false alarm): make `falsepos.py` containing
   `token_name = "session_id_cookie"` and scan it. Result: one finding,
   `secret assigned in code: sess...ie (17 characters)`. Harmless, flagged anyway.
10. `python -m pytest tests -q` prints `19 passed` (reference files).

## The one idea

A key is the key to your house, and your code is the floor plan. You can hand the floor
plan to anyone who is helping you build: an AI, a friend, the whole internet. The key
stays in your pocket, which for a program means the environment, and the plan only says
"the key goes here". Before the plan leaves your hands, check that the key is not taped
to it.

## Viewer challenge and next episode

Challenge: make the scanner check text before you paste it, so it works as a last look
before any chat message. First prompt:

> Here is my `scan_secrets.py`: [paste it]. Add a second way to use it: when the
> argument is a single dash, read text from standard input instead of a file, and
> report findings with line numbers the same way. Standard library only. Then tell me
> how to pipe my clipboard into it on my operating system.

That closes the series on working with AI: ask clearly, test everything, make it
explain, debug in a loop, give it context, and keep secrets out. Next series: putting
those habits to work on everyday things, starting with a week of dinners and one
grocery list built from a recipes file.

## Description, chapters, tags

- **Description:** What should never go into an AI chat: passwords, API keys, other
  people's data, and logs you have not read. I move a key out of the code and into an
  environment variable, add a .gitignore, and build a small scanner in Python that
  finds key-shaped strings in a folder before you share it. Every key shown is fake and
  nothing in this video makes a network call.
- **Chapters:**
  - `0:00 Four secrets in one small folder`
  - `0:30 What never to paste`
  - `2:30 What to paste instead`
  - `3:30 Keys belong in the environment`
  - `5:30 .gitignore and .env`
  - `6:45 The catch: a key written into the code`
  - `8:15 Building the secret scanner`
  - `10:30 What the scanner misses`
  - `11:45 If you already leaked a key`
- **Tags:** API keys, coding with AI, environment variables, gitignore, python for
  beginners, security basics, secret scanner, learn to code

## Verification status

- **Run here** (Python 3.13, pytest, Linux):
  - `python -m pytest tests -q` in `example/`: 19 passed. The tests include a check
    that `show_request.py` and `scan_secrets.py` import only `os`, `re` and `sys`, so
    neither can make a network call.
  - Every step in "Test it on camera" was run and the outputs written there are the
    outputs seen. Steps 6 to 9 were run in a scratch copy outside the repository (no
    `.env` file was created inside the repository).
  - `python scan_secrets.py .` in `example/`: five findings, the four in
    `leaky_project/` and the one in `catch_hardcoded_key.py`. The tests folder,
    `.env.example` and `.gitignore` scan clean.
- **Not run:** nothing on Windows or macOS; the PowerShell and cmd commands for setting
  a variable are written from knowledge, not executed here. Git was not run, so the
  `.gitignore` was not checked against a real repository. No prompt was sent to an AI
  while writing this plan. The scanner was not compared against any maintained secret
  scanner.
- **Depends on the AI's answer:** the scanner's patterns, and so its exact findings on
  anything other than the sample folder; the wording of all messages; whether the
  hard-coded placeholder appears (P1 forbids it, so expect to use the staged file); the
  misses and false alarms it lists at the end of P2.
