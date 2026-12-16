# Setup: S4E05 Client, server, and why cheaters win

Carry on in the place from S4E04. Names are case-sensitive: type them exactly.

## Already there from S4E04 (unchanged)

| Where (Explorer) | Class | Name |
|---|---|---|
| ServerScriptService | Script | `Leaderboard` |
| ServerScriptService | Script | `CoinService` |
| Workspace | Folder | `Coins` (with the `Coin` and `GoldCoin` parts) |
| Workspace | Part | `Baseplate` (comes with the Baseplate template; command line 1 uses it) |

## New instances

| Where (Explorer) | Class | Name | Properties to set |
|---|---|---|---|
| ReplicatedStorage | RemoteEvent | `BonusEvent` | none |
| StarterGui | ScreenGui | `BonusGui` | none |
| StarterGui > BonusGui | TextButton | `BonusButton` | Size: `{0, 220},{0, 60}`. Position: `{0, 20},{0.5, 0}` (left edge, halfway down). TextSize: 24. Text: anything, the script sets it. |
| StarterGui > BonusGui > BonusButton | LocalScript | `BonusClient` | paste `BonusClient.client.luau` |
| ServerScriptService | Script | `BonusServer` | paste `BonusServer.server.luau` |

`BonusClient` is a **LocalScript**. `BonusServer` is a plain **Script**. If you make
the wrong kind, delete it and insert the right one: the kind cannot be changed by
renaming.

## Which file is in which script at each point of the episode

| Moment | `BonusClient` contains | `BonusServer` contains |
|---|---|---|
| "It works" (segment 3) and "Break it" (segment 4) | `staged/BonusClient_sends_amount.client.luau` | `staged/BonusServer_trusts_client.server.luau` |
| The half fix (segment 5) | same as above | `staged/BonusServer_half_fix.server.luau` |
| The real fix (segments 6 and 7) | `BonusClient.client.luau` | `BonusServer.server.luau` |

Use the staged files only if the AI's own answers do not show the problem on the day,
and say on camera that they are staged.

## The command bar lines

`command_bar_lines.luau` is not a script. It holds the five one-line commands the
episode pastes into Studio's **Command Bar** during a test, with Studio showing the
**Client** view. Open the Command Bar from the same menu as the Output window.

## Fallback if the Command Bar does not act as the client

`fallback/DishonestClientTest.client.luau`: a LocalScript for
StarterPlayer > StarterPlayerScripts. Keys G, H and J send the same things as command
lines 3, 4 and 2. Delete it from the place after filming.

## Checking the logic without Studio

From this `example/` folder:

    python3 tests/run_tests.py

Logic only, against a stand-in for the Roblox API. It cannot show the client/server
split itself; that part exists only in Studio.
