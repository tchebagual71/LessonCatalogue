# Pre-publish checklist

Tick every line in a running test, not from memory. "How to check" is the proof.
Menu and button names in Studio change; each item says what you are looking for, so
find the current name for it.

## 1. The world

| Check | How to check |
|---|---|
| [ ] Everything that should stay put is anchored | Run a test and watch the map for 10 seconds from above. Anything that slides, falls or tips was not anchored. In Explorer, select all the map parts and look at Anchored in Properties: a tick, not a dash or empty box. |
| [ ] Exactly one place where players spawn, and it is safe | Count the SpawnLocations (search the Explorer for "Spawn"). Test: you appear on it, on solid ground, not inside a part, not in the arena. Reset your character three times: same place each time. |
| [ ] Nothing left over from building | No test parts, no disabled copies of scripts you no longer need, no staged "bug" scripts from filming. Search the Explorer for "staged" and "test". |
| [ ] Free models: none, or read first | Anything inserted from the toolbox can contain scripts. Expand it fully and read every script, or delete it. |

## 2. The server decides

| Check | How to check |
|---|---|
| [ ] Every RemoteEvent handler checks what it receives | List every `OnServerEvent` in the game (search all scripts). For each: type check, range or length check, cooldown. From a client, fire it with a wrong type and with a huge value: no red error on the server, nothing changes. |
| [ ] The client never says how much, how many or who | No handler takes a price, an amount, a score or a player from the client. The server looks those up itself. |
| [ ] No loop without a wait | Search all scripts for `while` and `repeat`. For each, find the `task.wait` on every path. |
| [ ] Nobody's absence breaks a script | Search all server scripts for `.Character.` and `.Character:`. Each one must sit behind a check that the character exists. Test: kick a player mid-round from the server command bar. No red error. |
| [ ] No `wait(`, `spawn(` or `delay(` | Search all scripts. Use the `task` library versions. |

## 3. Text typed by players

| Check | How to check |
|---|---|
| [ ] Every piece of player-typed text that others can see is filtered on the server | List every TextBox in the game. Follow each one's text: where is it shown, and to whom? If anyone other than the author can see it, the server script on that path must call the text filter. Search server scripts for `FilterStringAsync`. |
| [ ] The filter calls sit inside `pcall` | Read the lines around each filter call. |
| [ ] When filtering fails, nothing is shown | Put a temporary `error("test")` as the first line inside the `pcall` function. Post a message. The board must not change. Remove the line. |
| [ ] No filtering on the client, no home-made word lists | Search LocalScripts for "filter" and for tables of words. |
| [ ] You have read Roblox's current text filtering guidance | It is on the official creator documentation site under text filtering. Rules for custom text features change, and some features may be restricted for some players. |

## 4. Saving (if the game saves anything)

| Check | How to check |
|---|---|
| [ ] Every data store call is inside `pcall` | Search for `GetAsync`, `SetAsync`, `UpdateAsync`. |
| [ ] A failed load never overwrites good data | Read the load code: when loading fails, the player is marked "do not save", or is asked to rejoin. Test by forcing the load to fail once. |
| [ ] Data saves when a player leaves and when the server closes | Test in a private published server: earn something, leave, rejoin. It is still there. |
| [ ] You are testing against test data | Studio tests with data store access turned on write to the real stores of that experience. Use a separate test experience until you trust the code. |

## 5. Performance basics

| Check | How to check |
|---|---|
| [ ] Created things get destroyed | Play five rounds. The number of parts in Workspace between rounds is the same after round 5 as after round 1. |
| [ ] Connections are made once | No `:Connect(` inside a loop or inside a function that runs every round, unless it is disconnected again. |
| [ ] Loops wait a sensible time | A check that runs 4 times a second is fine. A loop with `task.wait()` and no number runs every frame: only for things that must. |
| [ ] It still runs on a weak device | In a test, try the device emulator with a phone. The status label and the message box are visible and usable. |

## 6. Multiplayer test in Studio

| Check | How to check |
|---|---|
| [ ] Tested with a local server and 2 or more players | Use the testing mode that starts one server and several clients. One full round. Each player sees the right status. One player posts on the board: the other sees it. |
| [ ] Server Output is clean | Click the server window and read its Output after the test: no red lines. Then each client window. |
| [ ] Leaving and dying were tested, not assumed | Kick one player mid-round. Reset one character mid-round. The loop carries on. |

## 7. Publish and settings (by purpose)

| Check | How to check |
|---|---|
| [ ] The place is published as its own experience | You can find it in your creations list on the Roblox site. |
| [ ] Only people you choose can join for now | The experience's access setting is private or limited to you and named testers. Check by asking someone outside the list to try: they cannot join. |
| [ ] Server size fits the game | The maximum players per server setting matches what the arena and the round rules can handle. |
| [ ] Services the game needs are switched on | Saving needs data store access; check the security settings of the experience if you test saving from Studio. |
| [ ] Name, description and icon say what it is | A stranger can tell what they will do in the first minute. No promises the game does not keep. |
| [ ] Any questions Roblox asks about the content are answered honestly | Going public usually requires describing the content. Do this before you plan a public date. |

## 8. After publishing

| Check | How to check |
|---|---|
| [ ] The published version is the one you tested | Join it yourself first. Play one full round and post one board message. |
| [ ] The real filter has been seen working | In the published game (not Studio), the board shows your message. See the plan's notes on what is and is not confirmed about Studio versus live filtering. |
| [ ] You know how to roll out a fix | Publishing again creates a new version. Find out, before you need it, how running servers move to it. |
