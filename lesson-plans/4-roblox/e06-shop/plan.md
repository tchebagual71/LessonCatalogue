# S4E06: A shop players cannot cheat

## At a glance

- **Promise:** You can build a shop where the server holds the prices, checks the
  player can pay, remembers what was bought, and tells the player what happened.
- **You build:** Two shop stands with "hold E to buy" prompts: a Speed Boost for 10
  coins and Sparkles for 25. Purchases survive a respawn, cannot be bought twice,
  and cannot be paid for with coins that exist only on the player's screen.
- **Runtime target:** 12-13 minutes.
- **Viewer needs:** Roblox Studio. S4E04 (coins) and S4E05 (client and server,
  RemoteEvents).
- **Working titles:**
  - Build a Roblox shop the server controls (and the bug AI leaves in)
  - I paid, I respawned, it was gone: fixing a Roblox shop
  - A Roblox shop that cannot be cheated, in one script
- **Thumbnail idea:** A character at a shop stand with the prompt "Buy Speed Boost
  (10 coins)", player list showing `Coins 999999`, and the on-screen message "You
  need 10 more." Words: "NICE TRY".

## Why this is worth an episode

A purchase is the smallest complete transaction: look up a price, check a balance,
take the money, hand over the goods, keep a record, report back. Every step has a
right place to live, and getting one wrong either lets players cheat or takes their
money for nothing. The second kind is the one AI-written shops tend to have, and it
is the one that upsets honest players. The same six steps are behind any checkout.

## New to you?

- **ProximityPrompt.** An object you put inside a part. When a player's character is
  near, Roblox draws a small "hold E" bubble on their screen (a tap target on
  phones). When they complete it, the prompt's `Triggered` event fires **on the
  server** and passes the player who did it. You write no LocalScript and no
  RemoteEvent for the buying itself. Properties used here: `ActionText` (the verb,
  "Buy"), `ObjectText` (the line under it), `HoldDuration` (seconds to hold),
  `RequiresLineOfSight` (when on, the bubble hides if something is between the
  camera and the part; turned off here so the stand never hides its own prompt), and
  `MaxActivationDistance` (how close you must be; believed to default to 10 studs).
- **Why that is safer than a button.** With a screen button you would send the item
  name through a RemoteEvent and the server would have to check it. With a prompt,
  the server already knows which stand was used and which player used it. The client
  sends no data of its own.
- **A table of tables.** `ITEMS` has one entry per item; each entry is itself a
  small table with `displayName`, `price` and `apply`. `ITEMS["SpeedBoost"].price`
  is 10. The stand part is named `SpeedBoost`, so `ITEMS[stand.Name]` finds its
  entry.
- **A function stored in a table.** `apply = function(character) ... end` stores
  code as a value. `item.apply(character)` runs it. This is how each item can do
  something different without a chain of `if itemId == ...`.
- **Humanoid.WalkSpeed.** The Humanoid inside a character controls walking. Normal
  speed is 16 studs per second; the boost sets 28.
- **Characters are replaced on respawn.** When a player resets or dies, Roblox
  throws the old character model away and builds a new one with default settings.
  Anything you changed on the old one is gone. `player.CharacterAdded` fires for
  each new character, which is where owned items are put back.
- **FireClient.** The other direction of a RemoteEvent: the server calls
  `event:FireClient(player, text)` and LocalScripts on that one player's device
  receive it through `event.OnClientEvent`. Messages from the server can be trusted
  by the client. The reverse is last episode.
- **No waiting between check and charge.** Events in Roblox scripts run one at a
  time until they hit something that waits (`task.wait`, `WaitForChild`, a save).
  If the balance check and the subtraction have no wait between them, two purchases
  arriving together cannot both pass the check.
- **An honest limit to say out loud.** The shop protects coins and the record of who
  owns what. It does not make movement speed tamper-proof: a player's own device
  moves their character, so someone who changes what their device does can move fast
  without buying anything. Checking movement on the server is a separate, harder
  topic. Do not claim the shop prevents it.
- **ScreenGui and respawn.** Things in StarterGui are copied to each player when
  their character spawns, and by default copied again on every respawn
  (`ResetOnSpawn`). So `ShopMessageClient` restarts after a respawn. That is fine
  here.
- Try off camera first: the full test list, including resetting your character
  (Roblox menu, Esc, then the reset or respawn option).

## Before you film

- Roblox Studio installed from the official Roblox Creator site, signed in.
- Open the finished place from S4E05. Check `BonusServer` and `BonusClient` hold the
  final versions, not staged ones.
- Build the new instances from `example/SETUP.md`, with `ShopService` and
  `ShopMessageClient` created but empty.
- Make earning quick for the camera: at least four `Coin` parts and one `GoldCoin`
  near the stands. One pass plus two bonus claims is more than 10 coins.
- Open in a text editor, ready to paste: `example/ShopService.server.luau`,
  `example/ShopMessageClient.client.luau`,
  `example/staged/ShopService_forgets_purchases.server.luau`,
  `example/command_bar_lines.luau`.
- Output open and cleared; Command Bar visible; script font 16 or more.
- AI assistant open in a separate window, new conversation.
- Optional logic check without Studio, from `example/`:
  `python3 tests/run_tests.py` (expect `ALL TESTS PASSED`).

## Cold open (first 30 seconds)

On screen: you walk to a stand, hold E, and a message reads "Bought Speed Boost for
10 coins." You run off visibly faster. You reset your character, respawn, and are
still fast. Then, in the Command Bar, you set your coins to 999999, walk to the
second stand, hold E: "Sparkles costs 25 coins. You need 25 more."

Say: two things a shop has to get right. It must not be fooled, and it must not lose
what you paid for. The second one is where AI-written shops usually fail.

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:45 | A plain text note or slide: six steps of a purchase | Price, balance, charge, grant, record, report. For each: which computer does it? All server, except the player saying "I want this one" and reading the message. Last episode's rule, applied six times | Show the list. Mark each line S or C |
| 2 | 1:45-3:15 | Explorer and 3D view | A stand is a part with a ProximityPrompt inside. The part's name is the item id. The prompt fires on the server and says who used it, so the client sends nothing | Show `Shop`, one stand, its `BuyPrompt`, then `ShopMessage` and `ShopGui` |
| 3 | 3:15-5:15 | AI window, then `ShopService` in the editor | Describe the data first: one table, one entry per item. Read the answer: the table, the checks in order, each one a reason to stop. The sign text is built from the same table that charges you | Send P1. Paste into `ShopService`. Walk through the table and the purchase function |
| 4 | 5:15-6:15 | AI window, `ShopMessageClient` | The server reports, the client displays. This LocalScript decides nothing. One detail: a newer message must not be hidden by an older timer | Send P2. Paste into `ShopMessageClient` |
| 5 | 6:15-7:45 | Test: stands, messages, player list | Test the refusals before the success. Zero coins. Nearly enough. Then buy, and check the exact number left | Test steps 1 to 4 |
| 6 | 7:45-10:00 | Test, then the editor | The test nobody runs: die. If the boost is gone you were charged for a few seconds of speed. Buy again: charged again. The server changed a character and remembered nothing. Fix: a record per player, checked before charging, re-applied on every new character | Reset your character: test step 5. If the boost stays, paste the staged script and say so, then repeat. Send P3. Paste the fix. Run steps 5 and 6 again |
| 7 | 10:00-11:45 | Test in Client view, Command Bar | Now be the cheater from last episode. Fake coins on your own screen: the server reads its own number. Fire the message event at the server: nobody is listening. Then the honest limit: speed itself is a different problem | Test steps 7 to 9. Say the "honest limit" lines from "New to you?" |
| 8 | 11:45-12:45 | The `ITEMS` table | The one idea. Adding an item is one table entry and one part. Challenge. Next: leave the game and come back, and everything is gone | Say "The one idea". Show the challenge prompt |

## Prompts

**P1**

> I am making a Roblox game in Roblox Studio with current Luau. Players have a
> leaderstats folder with an IntValue called Coins. In Workspace there is a Folder
> called Shop. Each child is an anchored Part named after an item (SpeedBoost,
> Sparkles) with a ProximityPrompt called BuyPrompt inside it. In ReplicatedStorage
> there is a RemoteEvent called ShopMessage.
> Write ONE server Script, ShopService, for ServerScriptService:
> - an ITEMS table at the top, keyed by the stand's name. Each entry has displayName,
>   price, and an apply(character) function. SpeedBoost costs 10 and sets the
>   Humanoid's WalkSpeed to 28. Sparkles costs 25 and adds a Sparkles object to the
>   HumanoidRootPart.
> - loop over the Shop folder; for each stand set the prompt's ActionText to "Buy"
>   and its ObjectText to the display name and price from the table, HoldDuration
>   0.5, RequiresLineOfSight false; warn and skip a stand that has no matching item
>   or no prompt.
> - when a prompt is triggered, the server checks the player has enough Coins, takes
>   the price, and applies the item. If they cannot afford it, nothing is taken.
> - after every attempt, send that player one short sentence with
>   ShopMessage:FireClient saying what happened; when they cannot afford it, say how
>   many more coins they need.
> Use task.wait if you must wait, never wait. No LocalScripts. Do not trust anything
> from the client.

A good answer must have, whatever the layout:
- prices only in the server script;
- `prompt.Triggered:Connect(function(player) ...)` in the server Script;
- the balance compared with the price before anything is subtracted, and no wait
  between the comparison and the subtraction;
- a message for the refused case that includes the shortfall.

Leave out of your own check, for now, whether it remembers purchases: the prompt
does not ask for it, and that is the catch. If the answer includes an "owned" table
and `CharacterAdded` anyway, it is ahead of you; say so, and use the staged file in
segment 6.
If it differs: a `RemoteEvent` for buying, with a LocalScript on the prompt, is
unnecessary; repeat that `Triggered` should be handled on the server. `JumpPower` or
other extras: ask for exactly the two items.

**P2**

> Now the client side. In StarterGui there is a ScreenGui called ShopGui containing
> a TextLabel called MessageLabel. Write a LocalScript that goes directly inside
> ShopGui. It hides the label at the start. When ShopMessage fires on the client
> with a string, it shows the string in the label and hides the label 3 seconds
> later. If a second message arrives before the first has been hidden, the label
> must stay visible until 3 seconds after the second one. Ignore anything that is
> not a string.

A good answer: `ShopMessage.OnClientEvent:Connect(function(text) ...)`, a counter or
token so an older timer does not hide a newer message, `task.wait(3)`. If it uses
`task.delay` or cancels a thread with `task.cancel`, that is fine. If it has no
guard for overlapping messages, ask: "what happens if two messages arrive one second
apart?"

**P3** (the fix)

> I tested the shop and found two problems. After I buy the Speed Boost and reset my
> character, the boost is gone although I paid. And I can buy the same item again
> and be charged again. Fix ShopService so that:
> - the server keeps a table of what each player owns, keyed by the player, created
>   when they join (including players already in the game when the script starts)
>   and removed when they leave;
> - buying an item you own takes no coins and sends "You already own ..." instead;
> - owned items are applied again to every new character, using CharacterAdded;
> - the ownership is recorded at the same moment the coins are taken, with nothing
>   that waits in between.
> Show the whole script.

A good answer: `owned[player] = {}` in a `PlayerAdded` handler plus a loop over
`Players:GetPlayers()`; the owned check before the balance check;
`owned[player][itemId] = true` on the line next to the subtraction;
`player.CharacterAdded:Connect` calling each owned item's `apply`; cleanup in
`PlayerRemoving`. If `apply` uses `character.Humanoid` directly, ask it to use
`WaitForChild` with a timeout, because a brand new character may not have all its
parts yet. Compare with `example/ShopService.server.luau`.

## Reference solution

Files in `example/`:

- `ShopService.server.luau`: Script in ServerScriptService. The whole shop.
- `ShopMessageClient.client.luau`: LocalScript inside `ShopGui`. Shows messages.
- `staged/ShopService_forgets_purchases.server.luau`: the catch, for staging.
- `command_bar_lines.luau`: two lines for the Command Bar in Client view.
- `Leaderboard`, `CoinService`, `BonusServer`, `BonusClient`: unchanged from S4E04
  and S4E05.
- `SETUP.md`, `tests/` (`python3 tests/run_tests.py`).

To run it for real: build the place from `SETUP.md`, paste the scripts, press Test.

The price list:

```lua
local ITEMS = {
	SpeedBoost = {
		displayName = "Speed Boost",
		price = 10,
		apply = function(character)
			local humanoid = character:WaitForChild("Humanoid", 5)
			if humanoid then
				humanoid.WalkSpeed = 28 -- the normal walking speed is 16
			end
		end,
	},
	-- Sparkles = { ... } follows the same shape
}

-- owned[player] = { SpeedBoost = true, ... }
local owned = {}
```

The purchase, after the server has found the player's coins and character itself:

```lua
	if mine[itemId] then
		tell(player, "You already own " .. item.displayName .. ".")
		return
	end

	if coins.Value < item.price then
		local missing = item.price - coins.Value
		tell(player, item.displayName .. " costs " .. item.price
			.. " coins. You need " .. missing .. " more.")
		return
	end

	coins.Value -= item.price
	mine[itemId] = true

	item.apply(character)
	tell(player, "Bought " .. item.displayName .. " for " .. item.price .. " coins.")
```

Putting purchases back after a respawn:

```lua
local function onCharacterAdded(player, character)
	local mine = owned[player]
	if not mine then
		return
	end
	for itemId in mine do
		ITEMS[itemId].apply(character)
	end
end
```

Lines to point at:

- `ITEMS`: the only place a price is written. `setUpStand` builds each sign from it
  (`prompt.ObjectText = item.displayName .. " (" .. item.price .. " coins)"`), so
  the sign and the charge cannot disagree.
- `mine` is `owned[player]`: this player's own record.
- Order of the checks: owned first (so an owner is never told they are short of
  coins), then balance.
- `coins.Value -= item.price` and `mine[itemId] = true` are next to each other with
  nothing that waits before them. `apply` comes after, because `WaitForChild` can
  wait.
- `for itemId in mine do`: loops over the keys of the record. Every item the player
  owns is applied to the new character.
- Above this excerpt, the function also checks the character is alive and within
  `MAX_BUY_DISTANCE` of the stand. Roblox already limits how far away a prompt can
  be used on the player's screen; the server measuring it again costs three lines.
- In `ShopMessageClient`, `messageCount` and `thisMessage`: each message takes a
  number, waits, and hides the label only if no later message has taken a higher
  number.

## The catch

**The mistake:** the shop changes the player's current character and keeps no
record of the purchase.

Asked to "sell a speed boost for 10 coins", an assistant writes: check coins,
subtract, `humanoid.WalkSpeed = 28`. The price is on the server and the balance is
checked, so by last episode's test it passes. Nothing says the player owns anything.

**How it looks:** buying works. Then the player falls off the map, respawns at
normal speed, and has 10 fewer coins. If they buy again they are charged again, and
they can also be charged again while still boosted.

**How to notice by reading:** look for where the purchase is stored. If the only
effect of buying is a property set on a character or humanoid, and there is no
table keyed by player (or other record) and no `CharacterAdded`, it is the catch.

**How to notice by testing:** test steps 5 and 6. Buy, reset your character, look at
your speed, then try to buy again and watch the coins.

**The fix:** P3. A per-player record on the server, checked before charging, and
re-applied on `CharacterAdded`.

**If it does not happen on the day:** paste
`example/staged/ShopService_forgets_purchases.server.luau` into `ShopService` and say
it is a staged version (it sells only the Speed Boost). Run steps 5 and 6 against
it, then send P3 and paste the fixed script.

Also worth a sentence if it appears: a version that handles the prompt in a
LocalScript and changes `Coins` there. The number changes on your screen only; in
Server view the coins were never spent.

## Test it on camera

Studio could not be run while writing this plan. The coin numbers and message texts
below are what the script logic produced in the stand-in test (see "Verification
status"); confirm each in Studio before filming. Start a fresh test with 0 coins.

1. Walk to the Speed Boost stand. Expect a prompt reading "Buy" with
   "Speed Boost (10 coins)" under it.
2. Hold E with 0 coins. Expect the message
   `Speed Boost costs 10 coins. You need 10 more.` for 3 seconds, `Coins` still 0,
   normal speed.
3. Collect coins until you have 9 (four coins and one gold coin, or use the bonus
   button). Hold E. Expect `Speed Boost costs 10 coins. You need 1 more.` and `Coins`
   still 9.
4. Earn more until you have 12. Hold E. Expect `Bought Speed Boost for 10 coins.`,
   `Coins` exactly 2, and clearly faster walking.
5. The catch test: reset your character from the Roblox menu. After respawning,
   expect to still be fast. (Staged script: back to normal speed.)
6. Earn 10 or more coins and hold E at the same stand. Expect
   `You already own Speed Boost.` and no coins taken. (Staged script: charged 10
   again.)
7. Input chosen to break it, fake money: with fewer than 25 real coins, switch to
   Client view and paste command line 1. Your player list reads 999999. Hold E at
   the Sparkles stand. Expect `Sparkles costs 25 coins. You need ... more.` with the
   shortfall worked out from your real coins, and no sparkles. In Server view, your
   `Coins` value is the real number.
8. Input chosen to break it, a message the server never asked for: paste command
   line 2. Expect nothing: no coins change, no item, no message.
9. Earn 25 real coins, hold E at Sparkles. Expect `Bought Sparkles for 25 coins.`
   and sparkles on your character. Reset your character: expect both the speed and
   the sparkles on the new character.

## The one idea

A purchase is only real if the server wrote it down. Changing the character is like
handing over a product with no receipt and no entry in the till: the moment the
product is lost, nobody can prove it was bought. So the server keeps the price list
and the record of who owns what, and treats the character as something it can
rebuild from that record at any time.

## Viewer challenge and next episode

Challenge: add a third item with one table entry and one new stand, no other code
changes. First prompt:

> In my ShopService script, add a third entry to the ITEMS table called GlowStick
> that costs 15 coins and adds a PointLight to the character's HumanoidRootPart.
> Follow the shape of the existing entries exactly and change nothing else. Then
> tell me what I need to create in the Explorer for it to appear in the game.

Next episode: stop the test and start it again, and your coins are back to zero. The
server's memory lasts only as long as the server. Next you save progress with a
DataStore, and deal with what happens when saving fails.

## Description, chapters, tags

- **Description:** Build a shop in Roblox Studio where the server holds the price
  list, checks the balance, records the purchase and tells the player what happened.
  Uses ProximityPrompts, a table of items, and a message from server to client. Also
  covers a bug AI-written shops often have: you pay, respawn, and the item is gone.
- **Chapters:**
  - `0:00 Bought, respawned, still owned`
  - `0:30 Six steps of a purchase`
  - `1:45 Stands and prompts`
  - `3:15 The price list and the checks`
  - `5:15 Telling the player what happened`
  - `6:15 Testing the refusals first`
  - `7:45 The respawn bug`
  - `10:00 Trying to cheat the shop`
  - `11:45 The one idea`
- **Tags:** roblox studio, luau, roblox shop, proximityprompt, roblox scripting,
  game security, coding with AI, game development

## Verification status

- **Run here:**
  - `tools/bin/luau-compile --null` on every `.luau` file in `example/`, including
    `staged/` and `command_bar_lines.luau`: all compile.
  - `python3 tests/run_tests.py` from `example/`: `ALL TESTS PASSED`, 56 checks in 3
    files. The runner executes the real script files with the plain Luau interpreter
    against `tests/roblox_mock.luau`, a hand-written stand-in for the Roblox objects
    and events used, with a fake clock.
  - Seen there with the reference scripts: sign text `Speed Boost (10 coins)` and
    `Sparkles (25 coins)` set from the table; 0 coins and 9 coins refused with the
    exact messages in steps 2 and 3; 12 coins leaves 2 and sets WalkSpeed 28; a
    second attempt gives `You already own Speed Boost.` and takes nothing; after a
    new character the speed is 28 again and the item is still owned; Sparkles
    charges 25, appears once, and both items return on a new character; purchases
    and messages are per player; a buyer 500 studs away and a dead buyer are ignored
    with no charge; two triggers in the same instant charge once; a newer message is
    not hidden by an older timer and the label hides 3 seconds after the last one; a
    stand with no item and a stand with no prompt each give a warning and are
    skipped; coins earned through the S4E04 and S4E05 scripts can be spent.
  - Seen there with the staged script: 0 coins refused; first purchase charges 10
    and sets 28; after a new character WalkSpeed is 16; buying again charges 10
    again, twice. So steps 5 and 6 do catch it.
- **Not run:** Roblox Studio is not available where this plan was written. Nothing
  here has been played in Studio. The stand-in has no real ProximityPrompt, no
  character loading, no rendering and no client/server split, so steps 1, 7 and 8,
  and everything about what the prompt looks like, are unverified. Confirm before
  filming:
  1. The prompt appears when you are near a stand, shows "Buy" and the text from the
     table, uses the E key, and needs a half-second hold.
  2. `Triggered` reaches the server Script and the messages in steps 2 to 4 appear
     in `MessageLabel` for 3 seconds.
  3. Legitimate purchases are never silently ignored. If one is, the distance check
     is too tight for your stand: raise `MAX_BUY_DISTANCE` (20) in `ShopService`.
  4. WalkSpeed 28 is clearly visible on camera next to 16.
  5. Step 5, the important one: after a reset, the new character is fast. This
     relies on the Humanoid existing, or arriving within 5 seconds, when
     `CharacterAdded` fires, and on nothing resetting WalkSpeed afterwards. If the
     new character is at normal speed, add `task.wait()` as the first line of
     `onCharacterAdded` and test again, and note the change in this plan.
  6. Sparkles are visible, exactly one Sparkles object is on the HumanoidRootPart
     after a respawn, and the message label still works after a respawn.
  7. Step 7: with 999999 shown on your screen the server refuses, and the shortfall
     in the message matches your real coins.
  8. Step 8: command line 2 does nothing visible. If Output shows a warning about an
     event with no listener, mention it or drop the step.
  9. The staged script loses the boost on reset and charges again.
  10. The claim in "New to you?" that a client can change its own movement speed is
      general knowledge about Roblox, not something tested here. Say it as a limit
      of what the shop protects; do not demonstrate it.
  11. The default values quoted for ProximityPrompt (E key, 10 studs) and WalkSpeed
      (16) match the Properties window in your Studio version.
- **Depends on the AI's answer:** segments 3, 4 and 6. P1 may or may not produce the
  catch; the staged file covers the case where it does not. Message wording from an
  AI's script will differ from the reference texts quoted in the test steps; read
  out what your version says, or paste the reference script.
