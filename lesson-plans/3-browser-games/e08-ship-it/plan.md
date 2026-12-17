# S3E08: Put your game online for friends

## At a glance

- **Promise:** you can put a browser game at a real web address for free, know why
  things that work on your computer break online, check for that before you publish,
  and update the game afterwards.
- **You build:** a ready-to-publish Moss Hopper folder (`index.html`, a stylesheet, a
  script, an icon, a short README), touch buttons so it works on a phone, and a small
  Python script that finds the two path mistakes that cause most "it works on my
  machine" failures. Then you publish it with GitHub Pages.
- **Runtime target:** 13-15 minutes.
- **Viewer needs:** the game from S3E07 (or that episode's `example/`), a browser, a
  text editor, a free GitHub account, and Python 3 for the check script (used earlier
  in S1E02; the episode works without it, you just check by eye). A phone to test on.
- **Working titles:**
  - Put your game online for free (and why it breaks)
  - It worked on my computer: publishing a browser game
  - From a file on your desktop to a link your friends can open
- **Thumbnail idea:** a laptop showing the game and a phone showing a blank page with
  "404". Words: "WORKS HERE. NOT THERE."

## Why this is worth an episode

A game nobody else can open is a private experiment. Publishing is short, but it is
where two invisible assumptions break: where the browser starts looking for a file,
and whether capital letters matter. The real skill is checking the thing you are about
to ship in conditions like the place it is going, not the place you built it. That is
the same habit as the dry run in S2E03 and it applies to anything you hand to someone
else.

## New to you?

- **Hosting.** A web address works because some computer that is always on (a server)
  sends files to whoever asks. Hosting means renting or borrowing space on one. Your
  game is a static site: just files, sent as they are, nothing running on the server.
  Static hosting is the simplest and cheapest kind, and several services do it free.
- **GitHub, repository.** GitHub is a site for storing projects. One project is a
  repository ("repo"): a folder of files plus the history of every change. S6E01 goes
  into that history (Git). Today you only use the website: make a repository, upload
  files.
- **GitHub Pages.** A feature that takes the files in a repository and serves them as
  a website. You turn it on in the repository's settings by choosing which branch (the
  main line of the project, usually called main) and which folder to publish. At the
  time of writing, a free account can do this for a public repository; check the Pages
  documentation on the GitHub docs site, because plans change.
- **The address you get.** For an ordinary repository the address is your user name,
  then "github.io", then a slash and the repository name. So the game does not live at
  the top of the site. It lives one folder down, in a folder named after the
  repository. Remember that: it is the cause of the first catch.
- **index.html.** When an address ends in a folder, the server sends the file called
  `index.html` from that folder. That exact name, lower case. No `index.html` at the
  top of what you published means a "not found" page.
- **Relative and absolute paths.** `js/game.js` is relative: "from the folder this page
  is in, go into js". `/js/game.js`, with a leading slash, is absolute: "from the very
  top of the site". On your computer or on a local preview server the top of the site
  is usually your project folder, so both work. On a Pages project site the top is one
  level above your game, so the slash version looks in the wrong place. `../` means "up
  one folder".
- **Letter case.** Windows and macOS normally treat `Icon.svg` and `icon.svg` as the
  same file. The servers behind most web hosts, Pages included, do not. A wrong capital
  works at home and is "not found" online. The simple defence: every file and folder
  name in lower case, no spaces.
- **404.** The status code a server sends for "no such file". The browser's developer
  tools (F12) have a Network tab that lists every file the page asked for and the code
  each got. Red rows with 404 are your broken paths. This is the first place to look
  when a published page is blank.
- **Local server.** A small program that serves a folder on your own computer, so the
  browser talks to it like a website. Python has one built in: `python -m http.server`
  run in a folder serves that folder at the address `localhost:8000`. Run it one folder
  *above* your game and the game sits at `localhost:8000/moss-hopper-site/`, one folder
  down, the same shape as Pages. That makes the slash mistake show up before you
  publish. It will not show the letter-case mistake on Windows or macOS; the check
  script does that.
- **Touch.** A phone has no arrow keys. A keyboard-only game loads and then cannot be
  played. Buttons on screen listen for pointer events (`pointerdown`, `pointerup`),
  which cover both fingers and mice. The CSS rule `@media (pointer: coarse)` means
  "the main pointer is a finger", so the buttons only show on touch screens.
- **Caching.** Browsers keep copies of files to load faster. After an update you may
  see the old version. Reload while holding Shift, or open the page in a private
  window. On a phone, close the tab and open the address again.
- **Things to know before a first upload.** A public repository is readable by
  everyone, code and history included: nothing secret goes in (S1E06). GitHub's account
  settings have an option to keep your email address private; look at it before you
  upload. Files and folders whose names start with an underscore are skipped by Pages'
  default processing unless the repository contains an empty file named `.nojekyll`;
  the reference folder has no such names, so it does not need one.

## Before you film

- Do the whole publish once off camera with a throwaway repository, so you know where
  each setting is today. The site's menus change; this plan describes them by purpose.
  Delete the throwaway repository afterwards, or keep it private.
- Be signed in to GitHub in the browser you film with. Check no notifications, email
  addresses or other repositories you do not want shown are on screen; consider a
  separate browser profile.
- Python 3 installed (official Python site). Check with `python --version`; on some
  systems the command is `python3` or `py`.
- From `example/`: `python check_site.py moss-hopper-site` prints "No problems found".
  `python check_site.py catch-broken-paths` prints two problems.
- Start the on-camera build from S3E07's `moss-hopper.html` in a new folder.
- Phone charged, on the same screen-recording setup or held up to the camera. Decide
  how you show it.
- Editor left, browser right, terminal at the bottom, fonts at least 18 pt.
- Optional, for you only: `python -m pytest tests -q` and `node tests/site.test.js`
  from `example/` (the second needs Node and the Playwright package with Chromium).

## Cold open (first 30 seconds)

Your phone, playing Moss Hopper with the on-screen buttons, at a real web address. Then
the same address in the desktop browser. Say: "This was a file on my desktop. Now it
is a link, and it is free. Getting it there takes five minutes. Getting it there
*working* is the interesting part, because the first time I published, the page was
blank." Cut to `example/screenshot-catch.png` or the staged site: title, no game.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Phone, then the blank page | It is a link now; the first try was blank | Cold open |
| 2 | 0:30-1:45 | A sketch: your folder, a server, an address | Hosting is a computer that sends your files; static means files only; the game ends up one folder down | Draw or show the three boxes |
| 3 | 1:45-4:00 | Chat, then the new folder in the editor | One file becomes a small site with an icon; this is the moment paths start to matter; every path relative, every name lower case | Send P1, save the files, double-click `index.html` |
| 4 | 4:00-6:45 | Terminal, the staged folder, the Network tab | The two mistakes; check before you ship; a check that reads names exactly, because your computer forgives capitals | Send P2. Run the script on your folder, then on `catch-broken-paths`. Serve from the parent folder and show the 404s |
| 5 | 6:45-9:45 | GitHub in the browser | Repository, upload the contents not the folder, turn Pages on, wait a minute, open the address | The publish steps in "Reference solution" |
| 6 | 9:45-11:45 | Phone, then chat, then GitHub again | It loads and you cannot play: no keyboard; add touch buttons; updating is uploading the changed files again | Open on phone. Send P3. Check, upload, reload the phone |
| 7 | 11:45-13:15 | Terminal, browser, phone | The proof list | "Test it on camera" steps |
| 8 | 13:15-14:00 | The live game | The one idea; challenge; what comes next | Say "The one idea" |

## Prompts

**P1** (paste your `moss-hopper.html` with it)

> I want to publish this game as a static website on a host that serves it from a
> sub-folder of the address, not from the top. Split it into a small folder:
> index.html (the page and the levels JSON block), css/style.css, js/game.js, and
> img/icon.svg (draw a simple icon of the green player on a platform as SVG). Use the
> icon as the page icon and show it next to the title above the game. Rules: every path
> must be relative with no leading slash; every file and folder name lower case with no
> spaces; no modules, no build step, no external files, so it still works when I
> double-click index.html. Do not change how the game plays. Also write a short
> README.md saying what the game is, the controls, and what each file is. Give me each
> file in full.

A good answer: four files plus the README, and `index.html` refers to the others as
`css/style.css`, `js/game.js`, `img/icon.svg`. Things to look for: a leading slash on
any of them; `type="module"` on the script tag (modules do not load from a
double-clicked file); the levels moved out into a separate `.json` file (that needs a
server to load; ask for them to stay in the page). If the game still works on
double-click and the check script in P2 passes, the answer is good, whatever it looks
like.

**P2**

> Write a Python script check_site.py, standard library only, that I run as
> "python check_site.py <folder>" before publishing a static site. It reads every .html
> and .css file in the folder, collects every src, href and CSS url(...) path, and
> reports: paths that start with a slash; paths with backslashes, a drive letter or
> file:; files that do not exist; files that exist but whose capital letters differ
> from the path (compare against the real names from a directory listing, because my
> computer ignores case and the web host does not); and a missing index.html at the
> top. Skip links to other sites, #anchors, data: and mailto:. Print the file and line
> of each problem and how to fix it. Exit code 0 if clean, 1 if there are problems.
> Say clearly what it cannot detect.

A good answer compares names from a directory listing rather than just asking "does
this file exist" (on Windows and macOS that question says yes to the wrong capitals).
Test whatever you get against `example/catch-broken-paths`: it must report both
problems. If it reports only the slash, the case check is the weak kind; tell the AI
exactly that. What it cannot detect: paths that JavaScript builds while running.

**P3**

> The game is online and on a phone I cannot play it: there is no keyboard. Add three
> on-screen buttons under the game: left and right together on the left side, Jump on
> the right. Holding a button is the same as holding the key; letting go, or sliding
> off, releases it. Use pointer events. Show the buttons only on touch screens using
> the CSS media query (pointer: coarse), and hide the keyboard instructions there. Make
> the game area scale to fit the screen width, and the height when the phone is on its
> side, without changing the 800 by 450 canvas the game draws on. Holding a button must
> not select text, scroll or zoom the page. Keep every path relative. Show me the
> changed parts of each file.

A good answer touches all three files a little: buttons in the HTML, sizes and the
media query in the CSS, a few listeners in the JavaScript that set the same `input`
values the keyboard sets. If the player keeps running after you lift your finger, the
release events are missing (`pointerup`, `pointercancel`, `pointerleave`).

## Reference solution

`example/` contains:

- `moss-hopper-site/`: the folder you publish. `index.html`, `css/style.css`,
  `js/game.js`, `img/icon.svg`, `README.md`. Double-click `index.html` to play.
- `check_site.py`: the check. Kept outside the site folder because it is a tool for
  you, not part of the game.
- `catch-broken-paths/`: the staged site with two wrong paths. Do not publish it.
- `tests/test_check_site.py` (`python -m pytest tests -q`) and `tests/site.test.js`
  (`node tests/site.test.js`), both run from `example/`.
- `screenshot.png` (the site on a desktop), `screenshot-phone.png` (phone-sized touch
  screen), `screenshot-catch.png` (the staged site: a title and nothing else).

The lines in `index.html` that the episode is about:

```html
<link rel="icon" href="img/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/style.css">
...
<header><img src="img/icon.svg" alt="" width="28" height="28"> Moss Hopper</header>
...
<script src="js/game.js"></script>
```

Point at: no path starts with a slash, every name is lower case.

The heart of `check_site.py`, the exact-name lookup (error handling left out here):

```python
def real_name(folder, name):
    names = os.listdir(folder)
    if name in names:
        return True, name
    for other in names:
        if other.lower() == name.lower():
            return False, other
    return False, None
```

Point at: it does not ask the computer "does this file exist", because Windows and
macOS answer yes to the wrong capitals. It reads the list of real names and compares
letter for letter, so it behaves like the web host on any computer.

The touch buttons in `js/game.js` set the same values the keyboard sets:

```js
for (const button of document.querySelectorAll('#touch button')) {
  const key = button.dataset.key;
  const set = (down) => (e) => {
    e.preventDefault();
    state.input[key] = down && state.mode === 'play';
    button.classList.toggle('down', down);
  };
  button.addEventListener('pointerdown', set(true));
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) button.addEventListener(type, set(false));
}
```

The test hook `window.__game` is unchanged from S3E07 and is still published with the
game. It is harmless: it lets a visitor cheat at their own copy, nothing more.

**Publishing steps.** None of these were run while writing this plan. Menus are
described by what they are for, because their labels change.

1. On GitHub, create a new repository. Give it a short lower-case name with no spaces,
   for example `moss-hopper`: the name becomes part of the address. Make it public.
   You do not need any of the optional starter files.
2. On the new repository's page, find the option for adding files by uploading. Drag
   in the *contents* of `moss-hopper-site` (the file `index.html`, `README.md` and the
   three folders), not the folder itself, so that `index.html` ends up at the top level
   of the repository. Confirm the upload with a short message ("first version"). That
   confirmation is called a commit.
3. Check the file list: `index.html` at the top, folders `css`, `js`, `img` beside it.
   If you see a single folder `moss-hopper-site` instead, the game is one level too
   deep; the fix is to upload the contents again at the top.
4. Open the repository's settings and find the Pages section. For the source, choose
   to publish from a branch, pick the main branch and the top-level (root) folder, and
   save.
5. Wait about a minute and reload that settings page. It shows the site's address
   when it is live. The repository also has a tab listing automated runs where you can
   watch the publish job finish.
6. Open the address. Open it on your phone.
7. To update: change the file on your computer, run the check, then upload the changed
   file to the same place (it replaces the old one) and confirm. The site republishes
   by itself in about a minute. If you still see the old version, that is the cache:
   reload holding Shift.

## The catch

When an AI splits a page into files, or adds an image, it often writes paths the way
web frameworks do, from the top of the site: `/js/game.js`. And somewhere a file name
and the path to it differ by a capital letter. Neither fails where you built it:

- A leading slash works on a local preview server started in your project folder, and
  on a site that sits at the top of its address. It fails on a Pages project site,
  which sits one folder down. (Opened by double-click it fails immediately, which is
  the lucky case: you notice.)
- A wrong capital works everywhere on Windows and macOS. It fails on the web host.

How it looks: `example/catch-broken-paths/`. Its `index.html` has
`<script src="/js/game.js">` and `<img src="img/Icon.svg">` while the file is
`icon.svg`. Served one folder down, the page shows the title, a broken image and an
empty dark page: no menu, no game, no error message on the page itself
(`screenshot-catch.png`).

How to notice before publishing:

1. `python check_site.py catch-broken-paths` prints:

   ```
   Checked 2 file(s) and 4 path(s) in catch-broken-paths
   PROBLEM: index.html, line 15: img/Icon.svg
       capital letters do not match: the real name is img/icon.svg (this works on Windows and macOS but fails on the web)
   PROBLEM: index.html, line 70: /js/game.js
       starts with a slash, so it is looked up from the top of the web address, not from your folder; remove the leading slash and make it relative to this file

   2 problem(s). Fix them before you publish.
   ```

2. Serve it the way Pages will. In a terminal in `example/` (the folder *above* the
   site): `python -m http.server`. Open `localhost:8000/catch-broken-paths/` with the
   developer tools' Network tab showing. `game.js` is requested from the top of the
   site and gets 404. On Linux the icon gets 404 too; on Windows and macOS the local
   server finds it, which is exactly why you need the script for that one. Then open
   `localhost:8000/moss-hopper-site/`: everything loads. Stop the server with Ctrl+C.

How to notice after publishing: a blank or half-working page. Open the Network tab,
reload, look for 404 rows and read the path each one asked for.

The fix: remove the leading slash, make the capitals match (rename the file to lower
case rather than adding capitals to the path), run the check again until it is clean.

If it does not happen on the day (your P1 answer passes the check): say "my AI wrote
clean paths today; here is a copy with the two mistakes I see most" and run both steps
on `example/catch-broken-paths`. You can also make the mistake live: add a slash in
front of `js/game.js` in your own `index.html`, run the check, show the message, undo.

## Test it on camera

Steps 1 to 5 were run for this plan; the expected results are what was seen. Steps 6
to 8 need the real site and a real phone and were not run.

1. Double-click `moss-hopper-site/index.html`. The level select appears with the icon
   and title above it. Play level 1 to the flag.
2. `python check_site.py moss-hopper-site` prints "Checked 2 file(s) and 4 path(s) in
   moss-hopper-site" and "No problems found. Every path is relative and every file
   exists."
3. The inputs chosen to break it: `python check_site.py catch-broken-paths` prints the
   two problems quoted in "The catch" and ends "2 problem(s). Fix them before you
   publish."
4. With `python -m http.server` running in `example/`: `localhost:8000/moss-hopper-site/`
   shows three level buttons and no 404 in the Network tab;
   `localhost:8000/catch-broken-paths/` shows no buttons and a 404 for `/js/game.js`.
5. In the developer tools, switch on the device toolbar (the phone-and-tablet icon)
   and pick a phone size, then reload. The game fits the width, three touch buttons
   appear under it and the keyboard hint is gone. Hold the right button: the player
   runs and stops when you let go. (This was checked with an automated phone-sized
   touch browser at 390 by 844 and 844 by 390, not by hand in the device toolbar.)
6. Open the published address on the desktop. Network tab: no 404 rows.
7. Open it on a real phone. Tap a level, run, jump, reach the flag. Turn the phone on
   its side: the game gets bigger and the buttons stay on screen.
8. Update test: change level 1's name in `index.html`, run the check, upload the file,
   wait a minute, reload holding Shift. The new name shows.

## The one idea

Test the thing where it is going, not where you made it. A game that runs from your
folder has only been tested on a computer that forgives your mistakes. It is like
checking that a key works in the lock of the door it was cut for, not just that it
looks like the original: the copy can look identical and still not turn.

## Viewer challenge and next episode

Add a second page and keep the check clean. First prompt:

> Add a "How to play" page at about/index.html with the controls and a link back to the
> game, and a link to it from under the game on the main page. It must share
> css/style.css. Every path relative, no leading slashes. Remember the about page is
> one folder down, so its paths to the stylesheet and the icon are different from the
> main page's.

Run `check_site.py` before you look at the page. Did the AI get `../` right?

That is the end of the browser games series: three games, and one of them is online.
Next series moves to Roblox: S4E01 is a tour of Roblox Studio and your first script,
a part in the world changed from code.

## Description, chapters, tags

- **Description:** Take a browser game from a file on your computer to a free web
  address with GitHub Pages. Covers what hosting is, splitting a game into a small
  site, the two path mistakes that make a published page blank (a leading slash and a
  wrong capital letter), a script that finds both before you publish, touch buttons for
  phones, and how to update the game afterwards.
- **Chapters:**
  - 0:00 It is a link now
  - 0:30 What hosting is
  - 1:45 From one file to a small site
  - 4:00 Why it breaks online, and a check for it
  - 6:45 Publishing with GitHub Pages
  - 9:45 The phone test and touch buttons
  - 11:45 Testing it
  - 13:15 The one idea and your challenge
- **Tags:** github pages, publish a game, static site, javascript game, coding with AI,
  relative paths, 404 error, mobile controls

## Verification status

- **Run here:**
  - `python -m pytest tests -q` from `example/`: 11 passed. Covers `check_site.py` on
    the real site (exit 0) and the staged site (exit 1, both problems named), and on
    small made-up sites: leading slash; wrong capitals in a file name and in a folder
    name; missing file with its line number; CSS `url()` resolved from the CSS file's
    folder; backslash, drive letter and `file:` paths; `Index.html` instead of
    `index.html` and no index at all; anchors, mail links, data URLs, query strings,
    encoded spaces and outside links accepted; `..` climbing out of the folder; usage
    errors (exit 2).
  - `node tests/site.test.js` from `example/`, headless Chromium through Playwright: 8
    passed. The good site opened as a file runs with nothing missing; served one folder
    down by an exact-case local server it runs with no 404, the icon image loads, real
    keys move the player, and a scripted player finishes level 1; on touch screens of
    390 by 844 and 844 by 390 the canvas fits (390 by 219, and 544 by 306), the touch
    buttons are visible and on screen, tapping a level starts it, holding right moves
    the player and releasing stops it, Jump jumps; on a desktop the buttons are hidden.
    The staged site one folder down gets 404 for `/js/game.js` and for
    `img/Icon.svg` and has no game; served from its own folder the slash path works;
    opened as a file it has no game.
  - `python -m http.server` in `example/` with a scripted browser:
    `/moss-hopper-site/` gave a working game with three level buttons and no failed
    requests; `/catch-broken-paths/` gave no game and the two 404s.
  - The exact `check_site.py` output quoted in this plan was copied from a real run.
- **Not run:** every GitHub step (creating a repository, uploading, turning Pages on,
  the address, the wait, updating). They are written from how the service works at the
  time of writing and from its documentation's terms; do the off-camera rehearsal and
  correct this plan where a step differs. No real phone was used: touch was tested with
  Chromium's phone emulation only, so check a real phone for button size, accidental
  zoom, and sound-free loading. The device toolbar in step 5 was not operated by hand.
  Everything ran on Linux: `check_site.py`'s capital-letter check is written to work on
  Windows and macOS (it compares against directory listings) but was not run there, and
  the statement that their local servers find a wrongly capitalised file is from how
  those file systems normally behave, not from a test here. P1 to P3 were not sent to
  any AI. The viewer challenge (second page) was not built, though `check_site.py` is
  tested on an `about/` folder with a `../` link.
- **Depends on the AI's answer:** how P1 splits the file (names and line numbers will
  differ from the reference, so the "line 15" and "line 70" in the quoted output belong
  to the staged folder only); whether your AI's paths are wrong by themselves; how P3
  lays out the buttons. Also depends on GitHub: menu names, how long a publish takes,
  and what a free account includes.
