# Setup: S4E04 Coins and a leaderboard

Start from the **Baseplate** template (or carry on in the place from S4E03).
Names are case-sensitive: type them exactly.

## Instances to create

| Where (Explorer) | Class | Name | Properties to set |
|---|---|---|---|
| ServerScriptService | Script | `Leaderboard` | paste `Leaderboard.server.luau` |
| ServerScriptService | Script | `CoinService` | paste `CoinService.server.luau` |
| Workspace | Folder | `Coins` | none |
| Workspace > Coins | Part | `Coin` (make 4 or more) | Anchored: on. CanCollide: off. CanTouch: on (the default). Shape: Cylinder. Size: 0.4, 3, 3. Color: a yellow. Material: your choice. |
| Workspace > Coins | Part | `GoldCoin` (make 1) | Same as `Coin`, a different color, a bit larger (0.4, 4, 4). |

Both scripts are plain **Script** objects (server scripts). There are no LocalScripts
in this episode.

## Layout that the on-camera tests need

- Lift the coins so their centre is about 3 studs above the baseplate (waist height).
- Put the coins in a row, 6 to 8 studs apart, starting a short walk from the spawn.
  Two neighbouring coins must be reachable within 3 seconds of each other: the catch
  test depends on it.
- Put `GoldCoin` at the end of the row.
- Nothing else goes in the `Coins` folder. (A part with another name is skipped with a
  warning in Output; the plan uses that on purpose in one test.)

## Fastest way to make the row

Make one `Coin`, set every property, then duplicate it (select it, Ctrl+D or Cmd+D)
and drag the copy along. The copies keep the name `Coin`, which is what the script
wants: it tells coins apart by the part itself, not by name.

## For the catch

`staged/CoinService_shared_flag.server.luau` is a deliberately wrong version. To show
it, paste it over the contents of `CoinService`, test, then paste the real one back.

## Checking the logic without Studio

From this `example/` folder:

    python3 tests/run_tests.py

This runs the scripts against a small stand-in for the Roblox API with the plain Luau
interpreter (it looks for `tools/bin/luau` in this repository; pass another path as the
first argument if yours is elsewhere). It checks the logic only. It is not a
substitute for pressing Test in Studio.
