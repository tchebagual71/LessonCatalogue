# Setup for S4E09: Tile Drop (round loop)

Start from a new place made with the **Baseplate** template. Names must match exactly,
including capital letters. The scripts find these objects by name.

The `.luau` files in this folder are plain text. For each one: create the script object
listed below in Studio, open it, delete the default line, and paste the whole file in.
(The `.server` / `.client` part of a file name only says which kind of script it is.)

## Instances to create

| # | Where (Explorer) | Class | Name | Properties to set |
|---|---|---|---|---|
| 1 | Workspace | SpawnLocation | `LobbySpawn` | The Baseplate template already has one called `SpawnLocation`: rename it. Anchored: on. Leave it on the baseplate. It must be the only SpawnLocation in the place. |
| 2 | Workspace | Part | `ArenaCenter` | Anchored: on. CanCollide: off. Transparency: 1. Size: 1, 1, 1. Position: 0, 60, 150. |
| 3 | ReplicatedStorage | StringValue | `RoundStatus` | Value: leave empty. |
| 4 | StarterGui | ScreenGui | `RoundGui` | Defaults. |
| 5 | StarterGui > RoundGui | TextLabel | `StatusLabel` | AnchorPoint: 0.5, 0. Position: {0.5, 0},{0, 10}. Size: {0, 420},{0, 44}. TextScaled: on. TextColor3: white. Text: `...` |
| 6 | StarterGui > RoundGui | LocalScript | `StatusClient` | Paste `StatusClient.client.luau`. |
| 7 | ServerScriptService | Script | `RoundManager` | Paste `RoundManager.server.luau`. |

You do **not** build the tiles. `RoundManager` creates a folder called `Tiles` in
Workspace at the start of each round and destroys it at the end.

## Why these positions

- `ArenaCenter` marks the middle of the tile floor. The floor is 6 x 6 tiles of 8 studs,
  so it covers 48 x 48 studs around that point, 60 studs up.
- A player counts as fallen 12 studs below the tiles (`FALL_DISTANCE`). The arena must
  be higher above the ground than that, or players would land before they are "out".
  60 studs up leaves plenty of room.
- Keep the arena away from the lobby (here 150 studs along Z) so nobody can walk or
  jump onto it between rounds.

## Settings you will change while filming

At the top of `RoundManager`:

- `MIN_PLAYERS = 2`: set to `1` to test alone, back to `2` before a two-player test.
- `INTERMISSION_TIME = 10`: lower it to 5 while filming if the wait feels long.

## Files in this folder

| File | Goes in | Kind |
|---|---|---|
| `RoundManager.server.luau` | ServerScriptService > RoundManager | Script |
| `StatusClient.client.luau` | StarterGui > RoundGui > StatusClient | LocalScript |
| `catch/RoundManager_staged_bugs.server.luau` | Replaces RoundManager only for the catch segment | Script |
| `catch/WaitLoop_staged_freeze.server.luau` | Show on screen. Running it hangs Studio. | Script |
| `tests/` | Not for Studio. Logic tests that run on the Luau command-line tool. | |
