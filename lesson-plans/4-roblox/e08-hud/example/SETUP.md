# S4E08 example: setup in Roblox Studio

Each `.luau` file here is the text of one script. Its first comment says where the
script goes in the Explorer and what kind of script to insert. Create the script in
Studio, delete the default line, and paste the file in.

## Instances to create

### The game part (skip if your place already has Coins from S4E04 or S4E07)

| Where (Explorer) | Insert | Name | Properties to set |
|---|---|---|---|
| ServerScriptService | Script | `Leaderstats` | paste `Leaderstats.luau` |
| Workspace | Part | `CoinPad` | Anchored = true; Size = 6, 1, 6; near the spawn, on the ground; any bright Color |
| Workspace > CoinPad | Script | `CoinPadScript` | paste `CoinPad.luau` |

If you kept `CoinData` and the pad from S4E07, use those and add neither script above.
All the HUD needs is `leaderstats` > `Coins` (an IntValue) on each player, made by the
server.

### The HUD

| Where (Explorer) | Insert | Name | Properties to set |
|---|---|---|---|
| StarterGui | ScreenGui | `CoinHud` | ResetOnSpawn = false |
| StarterGui > CoinHud | TextLabel | `CoinLabel` | see the next table |
| StarterGui > CoinHud > CoinLabel | UICorner | `UICorner` | CornerRadius = 0.3, 0 |
| StarterGui > CoinHud > CoinLabel | UISizeConstraint | `UISizeConstraint` | MinSize = 120, 30; MaxSize = 320, 64 |
| StarterGui > CoinHud > CoinLabel | UITextSizeConstraint | `UITextSizeConstraint` | MinTextSize = 12; MaxTextSize = 40 |
| StarterGui > CoinHud | LocalScript | `CoinHudScript` | paste `CoinHud.luau` |

`CoinLabel` properties:

| Property | Value | Why |
|---|---|---|
| AnchorPoint | 0.5, 0 | Position now means the label's top middle, not its top left corner |
| Position | {0.5, 0}, {0.03, 0} | Halfway across, 3% down. Scale only, no pixels |
| Size | {0.22, 0}, {0.08, 0} | 22% of the screen wide, 8% tall. Scale only |
| Text | `Coins: ...` | Placeholder until the script has the real number |
| TextScaled | true | Text grows and shrinks with the label |
| TextColor3 | 255, 255, 255 | |
| BackgroundColor3 | 25, 25, 35 | |
| BackgroundTransparency | 0.2 | |
| BorderSizePixel | 0 | |
| Font / FontFace | any bold font | |

The script adds one more object itself when it runs: a UIScale named `Pop` inside
`CoinLabel`, used for the bounce. Do not create it by hand.

## Files

| File | Use |
|---|---|
| `CoinHud.luau` | Finished HUD LocalScript: reads Coins, listens for changes, pops when it goes up |
| `Leaderstats.luau` | Minimal server leaderboard so this example stands alone |
| `CoinPad.luau` | Minimal server coin pad so there is something to earn |
| `staged/CoinHudServer_ai_version.luau` | The catch: a server Script that writes to StarterGui. The label never follows the coins |
| `staged/CoinHud_polling_ai_version.luau` | The second common answer: a loop that rewrites the label every frame |
| `tests/` | Logic tests that run outside Studio against a mock of Roblox |

## What you should see when it works

1. Press **Test**. A dark rounded label at the top middle says `Coins: 0`.
2. Step on the pad. The label says `Coins: 1` and bounces once. The leaderboard on the
   right shows the same number.
3. Switch the viewport to a phone in the device emulator. The label is still at the top
   middle, still readable, and does not cover the leaderboard.

## Logic tests (outside Studio)

From the repository root:

    python lesson-plans/4-roblox/e08-hud/example/tests/run_mock_tests.py

This runs the real script files against `tests/mock_roblox.luau`, a small imitation of
Players, value objects, signals, TweenService and `task`. It checks that the label text
follows the value, that the bounce plays only when the number goes up, and that the two
staged versions really behave as the plan says. It cannot check how anything looks, and
it is not a substitute for the Studio checks in `plan.md`.
