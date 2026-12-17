# S4E10: Publish and playtest

## At a glance

- **Promise:** You can take a Roblox game from "works on my machine" to "other people
  are playing it": filter anything players type, run a pre-publish checklist, publish
  privately, and turn a playtest into your next prompts.
- **You build:** A lobby message board any player can write one line on, filtered on
  the server; plus a ticked pre-publish checklist and a sheet of playtest notes.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** Roblox Studio and a Roblox account. The game from S4E09 is the
  natural place to add this, but a blank Baseplate works. S4E05 (client and server)
  explains the idea the filter rule depends on.
- **Working titles:**
  - Before you publish your Roblox game: the checklist
  - The one rule for player-typed text in Roblox (AI gets it wrong)
  - Publish, playtest, repeat: finishing a Roblox game with AI
- **Thumbnail idea:** A board in the lobby reading "Player1: ######## game" next to a
  paper checklist with most boxes ticked. Words: "READY TO PUBLISH?"

## Why this is worth an episode

Building is half the job; the other half is finding out what happens when someone who
is not you uses the thing. The skills here carry to any project: treat everything a
user types as untrusted, fail closed when a safety check cannot run, check a list in a
running test instead of from memory, and write down what people did before deciding
what to change.

## New to you?

- **Why player text is special.** Text one player types and another player sees is the
  one feature where a mistake hurts other people, not just your game. Roblox requires
  such text to go through its own text filter. A game that shows unfiltered text can
  be moderated. This applies to signs, pet names, team names, custom chat: anything
  typed by one player and visible to another.
- **The pattern.** The client sends the raw text over a RemoteEvent. The server:
  1. checks it is a string and a sensible length,
  2. calls `TextService:FilterStringAsync(text, player.UserId)`, which returns a
     filter result object,
  3. calls `:GetNonChatStringForBroadcastAsync()` on that object to get the version
     that is safe to show **everyone**,
  4. shows that, and only that.
- **Why `pcall`.** Both calls go over the network to Roblox and can fail. `pcall` runs
  a function and returns `false` plus the error instead of stopping the script.
  Without it, a filter hiccup is a red error. With it, you decide what happens.
- **Fail closed.** When the filter cannot be reached, show nothing new and tell the
  sender. The tempting bug is "if filtering failed, just show the original". That
  turns every outage into an unfiltered board. A lock that opens when the power goes
  out is failing open; you want the opposite.
- **Why not on the client.** The filter API is for the server, and anything a
  LocalScript checks can be skipped: a modified client can fire the RemoteEvent
  directly with any value. A home-made word list on the client is two mistakes at
  once: wrong place, and a word list misses nearly everything.
- **Studio versus the live game.** It is widely reported that the filter does not
  change text during Studio tests and that in a live game blocked text is replaced
  with `#` characters. This was **not** confirmed from official documentation while
  writing. Check it yourself before saying it on camera (see "Verification status"),
  or say "I have seen" rather than "Roblox does".
- **`utf8.len` versus `#`.** `#text` counts bytes. An accented letter is 2 bytes, many
  emoji 4. `utf8.len(text)` counts characters, and returns `nil` if the bytes are not
  valid text. The script limits bytes first (cheap, blocks huge input), then
  characters.
- **Saving versus publishing.** Saving keeps your place file. Publishing uploads it to
  Roblox as an "experience" that servers can run. Publishing again makes a new
  version; servers already running may keep the old one until they restart. The
  settings that matter, by purpose: who may join (keep it private or limited to named
  testers for now), how many players one server holds, whether Studio may use data
  stores, and Roblox's questions about your content, which usually must be answered
  before a game can be public. Where these live in the menus changes; look for them by
  what they do.
- **Local server test.** Studio can start one server and several fake players on your
  own machine, each in its own window with its own Output. It is the only way to see
  bugs that need two players. Each window has a command bar; a line typed in a client
  window runs as that client, which lets you act as a "modified client".
- **Playtest.** Watching someone else play without helping. One rule matters most:
  write down what happened ("stood still for 8 seconds"), not your fix ("needs a
  tutorial"). Facts turn into good prompts; guesses turn into features nobody needed.
- **Try off camera first:** the whole "Test it on camera" list, a private publish, and
  one 10-minute playtest with a friend so you have real notes to show.

## Before you film

- [ ] Roblox Studio installed from the official Roblox site and signed in.
- [ ] The S4E09 place (or a Baseplate) with everything in `example/SETUP.md` built (ten
      instances) and `BoardServer.server.luau` and `BoardClient.client.luau` pasted in.
- [ ] Do the pre-filming checklist under "Verification status". Correct the plan where
      Studio behaves differently.
- [ ] Read Roblox's current text filtering guidance on the official creator
      documentation site. Rules for custom text features change.
- [ ] `catch/BoardServer_staged_unfiltered.server.luau` and
      `catch/BoardClient_staged_client_filter.client.luau` open in a text editor.
- [ ] `PRE_PUBLISH_CHECKLIST.md` open or printed. `PLAYTEST_NOTES.md` printed, plus a
      filled-in sheet from your real off-camera playtest.
- [ ] The game published privately once, off camera, so the publish step on camera is
      an update and cannot fail on a name choice. Blur or crop account details.
- [ ] Explorer, Properties, Output visible. Editor font around 18. Local server with 2
      players one click away; windows arranged.
- [ ] Decide your stand-in word: `rudeword`. Never type real offensive words on camera.
- [ ] Optional, off camera, from `example/`: `python tests/run_tests.py` (needs the
      `luau` command-line tool; `bash tools/install_luau.sh` in this repository).

## Cold open (first 30 seconds)

On screen: two client windows side by side in the lobby. Player1 types "good game" and
presses Send; the board in the world shows "Player1: good game" in both windows. Cut
to the checklist with boxes ticked, then to a notes sheet with handwriting on it.

Say: "This game works. That is not the same as ready. Between here and other people
playing it there are three things: one rule about text, one checklist, and one very
quiet half hour watching a friend play."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Two clients, the board, the checklist | Works is not ready. Three things to do | Play the cold open footage |
| 2 | 0:30-2:15 | AI chat, then Explorer | Text others can see is the risky feature. Client sends, server filters, server shows. Say the rule before prompting | Send P1. Show the ten instances from `SETUP.md` (speed up) |
| 3 | 2:15-4:30 | `BoardServer` in the editor, then a solo test | Three steps: tidy, filter inside `pcall`, show. What happens when the filter fails: nothing is shown | Paste both scripts. Test steps 1-5 |
| 4 | 4:30-6:30 | Staged scripts, client command bar | The catch: a word list on the client and a server that shows raw text. It looks safe when you type normally. Search the server for `TextService` | Swap in the staged pair. Test steps 6-8. Swap back |
| 5 | 6:30-8:30 | `PRE_PUBLISH_CHECKLIST.md`, Studio | Tick in a running test, not from memory. Do three live: anchored, RemoteEvent handlers, part count after rounds. Let the AI audit the scripts, then verify its answers | Send P2. Do test step 9 |
| 6 | 8:30-10:00 | Publish, experience settings (account details hidden) | Save versus publish. Settings by purpose: who can join, server size, services, content questions. Private first | Publish the update. Show each setting by what it does |
| 7 | 10:00-11:45 | Notes sheet, footage of the playtest | Say one sentence, then be quiet. Facts, not fixes. What to watch: first 30 seconds, waiting, losing | Show your real notes. Read two aloud |
| 8 | 11:45-13:00 | AI chat | One note, one prompt: what happened, what should happen, what to keep, how you will test | Send P3 with your notes, then P4 for the top one |
| 9 | 13:00-13:45 | The game, then the series list | The one idea. What the ten episodes added up to. Next series | Show the challenge prompt |

## Prompts

**P1: the board, with the rule stated**

> In my Roblox game I want a message board in the lobby. A player types one short line
> into a TextBox, presses Send, and everyone sees it on a SurfaceGui TextLabel as
> "DisplayName: message".
>
> Text typed by a player and shown to other players must be filtered by Roblox on the
> server. Write two scripts in current Luau:
>
> 1. A LocalScript called BoardClient inside StarterGui > BoardGui. It reads
>    MessageBox (TextBox), sends the text through a RemoteEvent in ReplicatedStorage
>    called BoardEvent when SendButton is pressed, and shows whatever message the
>    server sends back in FeedbackLabel. It does no filtering and never writes to the
>    board.
> 2. A server Script called BoardServer in ServerScriptService. It must: check the
>    value is a string; collapse whitespace and trim; allow 1 to 40 characters,
>    counted with utf8.len; allow one post per player every 5 seconds; filter with
>    TextService:FilterStringAsync and GetNonChatStringForBroadcastAsync inside one
>    pcall; and set the label Workspace > MessageBoard > SurfaceGui > BoardText.
>
> If filtering fails for any reason, the board must keep its old text and the sender
> must be told nothing was posted. Never fall back to the unfiltered text. After the
> code, tell me what a modified client could send to this RemoteEvent and how each
> case is handled.

A good answer must have, whatever its style: `FilterStringAsync` and
`GetNonChatStringForBroadcastAsync` in the **server** script, inside `pcall`; a type
check before anything else; a length limit on the server; a per-player cooldown table;
and a failure branch that returns without touching the label. Read the failure branch
aloud. If it says anything like `label.Text = text` or `result = text` there, that is
the catch happening for real: film it. If it uses a different broadcast method (one
that filters per receiving player), ask why and check the official text filtering
page; for text everyone sees on one shared label, the broadcast version is the one the
catalogue lessons confirmed from the documentation. If the answer is missing a check,
use the reference script and say so.

**P2: audit against the checklist**

> Here are all the scripts in my game, each with its location, and my pre-publish
> checklist. Do not fix anything yet. For sections 2 and 3 of the checklist, go item
> by item and answer pass, fail or cannot tell, with the script name and line for each
> answer. List every OnServerEvent handler you find and, for each, what it checks
> before acting. List every place that uses a player's character without first
> checking it exists.

A good answer is a table with line references and at least one "cannot tell". It
should find one handler (`BoardEvent`) with a type check, a length check and a
cooldown, and no unchecked character use in `RoundManager`. Treat every "pass" as a
claim: open the line it names and look. If it reports a problem that is not there, say
so on camera; that is as useful as a real find.

**P3: notes into a ranked list**

> These are my notes from watching two people play my game for ten minutes. Each line
> is what happened, not what I think the fix is.
>
> (paste your notes table)
>
> Group notes that have the same cause. Rank the groups: things that stop play first,
> then things more than one player hit. For each group say whether it is a bug, a
> confusing moment, something unfair, or a design question. Do not propose code. For
> the top three, tell me what else you would need to know to fix it.

A good answer keeps your facts intact, merges duplicates, and asks questions back. If
it jumps to solutions or invents notes you did not write, say "use only my notes" and
resend.

**P4: one note, one prompt**

> Context: RoundManager (pasted below) runs my round loop and writes a sentence into
> ReplicatedStorage.RoundStatus. StatusClient shows it in a label.
> What happened: a player who joined mid-round stood in the lobby for 25 seconds and
> asked if the game was broken. The label said "22s left, 2 standing". 1 of 2 testers.
> What should happen instead: a player who is not in the current round can see that a
> round is in progress and that they will be in the next one.
> Keep: the server decides who is in the round. The label text for players in the
> round stays the same.
> How I will test it: 2-player local server; I reset Player2's character during the
> countdown so they miss the round, and read Player2's label during the round.
> Give me the smallest change that does this. Show only the lines that change.

Replace the middle with your own top note. A good answer changes a few lines (for
example the server marks contestants with an attribute and the client reads it), does
not let the client decide who is playing, and can be checked with the test you
described. If it rewrites the whole script, ask again for only the changed lines.

## Reference solution

Files in `example/`:

- `BoardServer.server.luau`: tidy, cooldown, filter, show. ServerScriptService > BoardServer.
- `BoardClient.client.luau`: send and show the reply. StarterGui > BoardGui > BoardClient.
- `SETUP.md`: the ten instances to create.
- `PRE_PUBLISH_CHECKLIST.md`: eight sections, each line with how to check it.
- `PLAYTEST_NOTES.md`: note sheet, what to watch, the note-to-prompt recipe, a made-up
  worked example.
- `catch/BoardServer_staged_unfiltered.server.luau` and
  `catch/BoardClient_staged_client_filter.client.luau`: the staged pair.
- `tests/`: logic tests on a fake Roblox. From `example/`: `python tests/run_tests.py`.

To run it for real: build `SETUP.md`, paste the two scripts, press Test.

The lines to point at, in `BoardServer`:

```lua
local function filterForEveryone(text, author)
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, author.UserId)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	if ok and typeof(result) == "string" then
		return result
	end
	warn("BoardServer: text filter failed, nothing was posted: " .. tostring(result))
	return nil
end
```

- Both network calls are inside one `pcall`. `ok` is `false` if either fails.
- The function returns filtered text or `nil`. There is no third outcome, so the
  caller cannot get raw text by accident.

And in the handler:

```lua
local filtered = filterForEveryone(tidied, player) -- this line can take a moment
if not filtered then
	-- Fail closed: the board keeps what it had. Never fall back to the raw text.
	boardEvent:FireClient(player, "Could not check that message. Nothing was posted. Try again in a few seconds.")
	return
end
if player.Parent ~= Players then
	return -- they left while the filter was working
end

label.Text = player.DisplayName .. ": " .. filtered
```

- The only assignment to `label.Text` in the whole script uses `filtered`. Search the
  file for `label.Text` to show there is exactly one.
- `tidy` runs first and rejects anything that is not a 1 to 40 character string, so
  the filter is never called with junk and a client cannot make the server do work
  for nothing.
- The cooldown is recorded before the filter call, so spamming Send cannot flood the
  filter either. A failed filter still uses up the 5 seconds; that is why the message
  says "in a few seconds".
- `DisplayName` is added after filtering because it comes from Roblox, not from the
  message.

## The catch

**The AI filters on the client, or shows unfiltered text.** Asked for "a sign players
can write on" with no rule stated, a common answer is a list of banned words checked
in the LocalScript, and a server that does `label.Text = text`. A close cousin does
call the filter but, when it fails, falls back to the original text.

- **How it looks:** it looks fine. Type the blocked word in the box and the client
  refuses it. Nothing on screen tells you the server is wide open.
- **How to notice by reading:** search the **server** script for `TextService`. No
  hit means no filtering. Then find every line that assigns the label's text and read
  backwards: where did that value come from? If any path leads from the RemoteEvent's
  argument to the label without passing through the filter, that is the bug. Check
  the `pcall` failure branch the same way.
- **How to notice by testing:** skip the client. In a client window's command bar run
  `game.ReplicatedStorage.BoardEvent:FireServer("a rudeword here")`. With the staged
  pair the board shows it untouched. Then send something that is not text:
  `game.ReplicatedStorage.BoardEvent:FireServer({})`. The staged server throws a red
  error; the reference replies "Messages are 1 to 40 characters."
- **Fix:** move every check to the server, use Roblox's filter inside `pcall`, fail
  closed. Prompt: "The server shows the RemoteEvent's text without filtering. Remove
  the client word list. On the server, filter with TextService inside pcall, and if
  filtering fails post nothing and tell the sender."

**If it does not happen on the day:** P1 states the rule, so the answer will probably
be right. Say: "this pair is staged; it is what you tend to get when the prompt does
not state the rule." Untick Enabled on `BoardServer` and `BoardClient`, add a Script
and a LocalScript in the same places, paste the two staged files, and run test steps
6-8. Delete them afterwards and re-enable the good ones. Check section 1 of the
checklist ("nothing left over from building") on camera to show they are gone.

## Test it on camera

The reply texts and board texts below are what the reference scripts produced in the
logic tests, where the filter is a fake that replaces `rudeword` with `########`. What
Roblox's real filter does to any text is not known from here.

Reference scripts, solo test:

1. Type `Good game everyone`, press Send. Expected: board shows your display name,
   then `: Good game everyone`. Feedback: "Posted."
2. Type anything and press Send again at once. Expected: board unchanged. Feedback:
   "Wait a few seconds between messages."
3. Wait 5 seconds. Paste a line of 41 or more characters, Send. Expected: board
   unchanged. Feedback: "Messages are 1 to 40 characters."
4. **Inputs chosen to break it.** In the client command bar, one at a time, waiting 5
   seconds between them:
   `game.ReplicatedStorage.BoardEvent:FireServer({})`,
   `game.ReplicatedStorage.BoardEvent:FireServer(12345)`,
   `game.ReplicatedStorage.BoardEvent:FireServer(string.rep("a", 100000))`.
   Expected each time: board unchanged, feedback "Messages are 1 to 40 characters.",
   no red line in Output.
5. Fake an outage. Stop the test. In `BoardServer`, add
   `error("test: pretend the filter is down")` as the first line inside the `pcall`
   function. Test, type `hello`, Send. Expected: board unchanged. Feedback: "Could
   not check that message. Nothing was posted. Try again in a few seconds." Server
   Output: one yellow warning that starts "BoardServer: text filter failed, nothing
   was posted" and contains your test message. No red error. **Remove the line.**

Staged pair (say it is staged):

6. Type `a rudeword here`, Send. Expected: feedback "That message is not allowed.",
   board unchanged. It looks safe.
7. Type `a rude word here` (one extra space), Send. Expected: it is on the board. Then
   in the client command bar:
   `game.ReplicatedStorage.BoardEvent:FireServer("a rudeword here")`. Expected: board
   shows `a rudeword here` after your name. The client check was never asked.
8. Open the staged server script and search for `TextService`. Expected: the only hit
   is in the comment at the top. Swap the reference scripts back.

Reference scripts, two players:

9. Local server with 2 players. Player1 posts `nice round`. Expected: the board shows
   `Player1: nice round` in both client windows; only Player1's feedback line changes.
   Player2 posts straight away. Expected: accepted, because cooldowns are per player.
   Server Output has no red lines.

Published private game (off camera first, then a short clip):

10. Join the published game. Post `Good game everyone`. Expected: it appears on the
    board. Note whether any text you type is altered by the live filter and how;
    do not try real offensive words to find out.

## The one idea

Anything a player types is a letter from a stranger: it gets opened at the front desk,
by the server, by someone you trust, before it goes on the notice board, and if the
front desk is closed the letter waits. Everything else in this episode is the same
habit pointed at yourself: do not trust that it works because you built it. Tick the
list in a running test, then watch someone else play and write down what actually
happened.

## Viewer challenge and next episode

Challenge: run a ten-minute playtest with one other person, fill in the notes sheet,
and turn your top note into a prompt. First prompt:

> These are my notes from watching someone play my game. Each line is what happened,
> not a fix. Group notes with the same cause, rank them with anything that stops play
> first, and for the top one tell me what else you need to know. Do not propose code
> yet.

Next episode: that is the end of the Roblox series. Series 5 moves to Minecraft Java
Edition, where there are no scripts at all: S5E01 starts with commands and target
selectors, the "pick exactly who" skill that every datapack is built on.

## Description, chapters, tags

- **Description:** The last step of a Roblox game is the part most tutorials skip:
  getting it ready for other people. This episode covers the one rule for text that
  players type (filter it on the server, and show nothing if the filter fails), a
  pre-publish checklist you tick in a running test, what the publish settings are
  for, and how to run a playtest and turn your notes into prompts for an AI.
- **Chapters:**
  - 0:00 Works is not ready
  - 0:30 The rule for player-typed text
  - 2:15 Filter on the server, fail closed
  - 4:30 The catch: a filter on the client
  - 6:30 The pre-publish checklist
  - 8:30 Publishing and settings
  - 10:00 Running a playtest
  - 11:45 Notes into prompts
  - 13:00 The one idea and what comes next
- **Tags:** roblox studio, roblox scripting, luau, text filtering, publish roblox game,
  playtesting, game development, coding with ai

## Verification status

- **Run here:** `tools/bin/luau-compile --null <file>` (from the repository root) on
  all four example scripts and every file under `tests/`: all compile. No `wait(`,
  `spawn(` or `delay(` anywhere.
- **Run here:** `python tests/run_tests.py` from `example/`: 6 reading checks and 7
  scenarios, all pass. The scenarios run the real script files on the Luau
  command-line tool against `tests/roblox_mock.luau`, a small fake of the Roblox
  objects used, with a fake clock and a **fake text filter** that replaces the word
  `rudeword` with `########` and can be told to fail. What that showed:
  - Reference server: a normal message is posted with the display name; whitespace is
    collapsed and trimmed; 40 accented characters (80 bytes) are accepted; a number, a
    table, nil, true, an empty string, only spaces, 41 characters, 100000 characters
    and invalid bytes are all rejected with "Messages are 1 to 40 characters." and
    never reach the filter; a second post inside 5 seconds is refused and another
    player's is not; when the filter throws, the board keeps its text, the sender
    gets the "Could not check" message, there is one warning and no error; the
    one-line `error(...)` edit from test step 5 gives the same result.
  - Reference client with reference server: an empty box sends nothing; the box is
    cleared and the feedback label shows the server's replies.
  - Staged pair: the client word list blocks `a rudeword here` typed normally, lets
    `a rude word here` through, and a direct `FireServer` puts the raw text on the
    board; no length limit; a table argument throws "attempt to concatenate string
    with table"; the filter is never called.
  - Reading checks: the reference server's code contains `FilterStringAsync`,
    `GetNonChatStringForBroadcastAsync` and `pcall(`; the staged server's code (with
    comments removed) contains no `TextService`.
- **Not run:** Roblox Studio and the live Roblox service cannot be run in the writing
  environment. Nothing was executed by the real engine and the real text filter was
  never called. Publishing, experience settings and the playtest were not done; the
  notes in `PLAYTEST_NOTES.md` are a made-up example and say so. Pre-filming
  checklist, in Studio:
  1. The ten instances from `SETUP.md` build as described, the board text is readable
     from the spawn, and the box, button and feedback line do not overlap the S4E09
     status label.
  2. Test steps 1-3 give the board and feedback texts listed.
  3. A line typed in the client command bar during a test really runs as that client
     and reaches `OnServerEvent`. If your Studio version does not allow it, do step 4
     and step 7 from a temporary LocalScript instead and say so.
  4. `FilterStringAsync` works in a Studio test of an unpublished and of a published
     place without throwing. If it throws in an unpublished place, you get the "Could
     not check" branch: publish privately first and note it in the plan.
  5. Step 5: the warning appears in yellow in the server Output with the text given,
     and there is no red error.
  6. Staged pair, steps 6-8, including the exact wording of the red error for
     `FireServer({})`.
  7. Step 9 with two players: both windows show the board change.
  8. Whether Studio tests leave text unfiltered and whether the live game replaces
     blocked text with `#`. Both are commonly reported and neither was confirmed from
     official documentation. Word the "New to you?" point on camera to match what you
     actually see.
  9. Read the official text filtering page before filming: confirm
     `GetNonChatStringForBroadcastAsync` is still the recommended call for text shown
     to everyone, and whether custom text features carry extra requirements or are
     limited for some players.
  10. Publishing: the current names and locations of the settings for who can join,
      maximum players per server, Studio access to data stores, and the content
      questions; whether content questions are required before going public; and how
      running servers pick up a newly published version. All of this is described
      from general knowledge, by purpose, and may have changed.
  11. Checklist items that mention the device emulator and searching all scripts:
      confirm both exist under those descriptions in your Studio version.
  12. A real mid-round join (left over from S4E09) in the private published game.
- **Depends on the AI's answer:** P1's code and reply wording (test-step texts are the
  reference script's); what P2's audit reports; everything in P3 and P4, which depend
  on your own playtest notes.
