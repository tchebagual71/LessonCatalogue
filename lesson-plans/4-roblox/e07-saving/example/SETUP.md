# S4E07 example: setup in Roblox Studio

Each `.luau` file here is the text of one script. Its first comment says where the
script goes in the Explorer and what kind of script to insert. Create the script in
Studio, delete the default `print("Hello world!")` line, and paste the file in.

Use a **test place**, not a game people already play. With the setting in step 2 on,
Studio tests read and write that experience's real saved data.

## One-time place setup

1. **Publish the place**: File > Publish to Roblox. Data stores belong to a published
   experience; an unpublished file has nowhere to save.
2. **Allow Studio to use data stores**: File > Experience Settings > Security > turn on
   **Enable Studio Access to API Services** > Save. (Studio rearranges menus now and
   then. If it is not there, search the settings window for "API Services".)

## Instances to create

| Where (Explorer) | Insert | Name | Properties to set |
|---|---|---|---|
| Workspace | Part | `CoinPad` | Anchored = true; Size = 6, 1, 6; Position near the spawn, on the ground; any bright Color; CanCollide = true |
| Workspace > CoinPad | Script | `CoinPadScript` | paste `CoinPad.luau` |
| ServerScriptService | Script | `CoinData` | paste `CoinData.luau` |

There must be **no other script that creates `leaderstats`**. If you are coming from
S4E04, delete (or disable) that episode's leaderstats script: `CoinData` now makes the
folder, after the saved number has loaded.

## Files

| File | Use |
|---|---|
| `CoinData.luau` | Finished: loads on join, saves on leave and on shutdown, never saves after a failed load |
| `CoinPad.luau` | Finished: 1 coin per second per player, only once `CoinsLoaded` is true |
| `start/Leaderstats.luau` | Where the episode starts: a leaderboard with no saving (ServerScriptService > `Leaderstats`) |
| `start/CoinPad.luau` | Where the episode starts: the pad without the loading check |
| `staged/CoinData_ai_version.luau` | The version with the mistakes, for "The catch". Use it with `start/CoinPad.luau` |
| `tests/` | Logic tests that run outside Studio against a mock of Roblox (see below) |

To film from the starting point: put `start/Leaderstats.luau` and `start/CoinPad.luau`
in the place first. The episode replaces them with the finished pair.

## What you should see when it works

1. Press **Test**. Output: `Loaded 0 coins for <your name>`. The leaderboard shows Coins 0.
2. Walk on and off the pad five times, about a second apart. Coins goes to 5.
3. Press **Stop**. Output: `Saved 5 coins for <your name>`.
4. Press **Test** again. Output: `Loaded 5 coins for <your name>`. The leaderboard shows 5.

To start again from zero, change `STORE_NAME` in `CoinData.luau` (for example to
`"CoinsV2"`). That is a fresh, empty store. The old one still exists.

## Logic tests (outside Studio)

From the repository root:

    python lesson-plans/4-roblox/e07-saving/example/tests/run_mock_tests.py

This runs the real script files against `tests/mock_roblox.luau`, a small imitation of
Players, DataStoreService, BindToClose and `task`. It checks the logic (retries, no save
after a failed load, one save per player, separate keys) and confirms that the staged
version really loses data. It needs the `luau` command-line program (the repository has
one in `tools/bin`). It is not a substitute for the Studio checks in `plan.md`.
