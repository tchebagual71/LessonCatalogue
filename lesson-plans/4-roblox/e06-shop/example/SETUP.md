# Setup: S4E06 A shop players cannot cheat

Carry on in the place from S4E05. Names are case-sensitive: type them exactly.

## Already there (unchanged)

| Where (Explorer) | Class | Name | From |
|---|---|---|---|
| ServerScriptService | Script | `Leaderboard` | S4E04 |
| ServerScriptService | Script | `CoinService` | S4E04 |
| Workspace | Folder | `Coins` (with coin parts) | S4E04 |
| ReplicatedStorage | RemoteEvent | `BonusEvent` | S4E05 |
| StarterGui > BonusGui > BonusButton | LocalScript | `BonusClient` | S4E05 |
| ServerScriptService | Script | `BonusServer` | S4E05 |

These are how you earn coins to spend. Make sure `BonusClient` and `BonusServer` hold
the final versions from S4E05, not the staged ones.

## New instances

| Where (Explorer) | Class | Name | Properties to set |
|---|---|---|---|
| Workspace | Folder | `Shop` | none |
| Workspace > Shop | Part | `SpeedBoost` | Anchored: on. Size: 4, 4, 4. A color you like. |
| Workspace > Shop > SpeedBoost | ProximityPrompt | `BuyPrompt` | none: the script sets the text, hold time and line-of-sight setting |
| Workspace > Shop | Part | `Sparkles` | Anchored: on. Size: 4, 4, 4. A different color. |
| Workspace > Shop > Sparkles | ProximityPrompt | `BuyPrompt` | none |
| ReplicatedStorage | RemoteEvent | `ShopMessage` | none |
| StarterGui | ScreenGui | `ShopGui` | none |
| StarterGui > ShopGui | TextLabel | `MessageLabel` | Size: `{0.5, 0},{0, 50}`. Position: `{0.25, 0},{0.8, 0}` (centred, near the bottom). TextScaled: on. BackgroundTransparency: 0.3. Text: anything. |
| StarterGui > ShopGui | LocalScript | `ShopMessageClient` | paste `ShopMessageClient.client.luau` |
| ServerScriptService | Script | `ShopService` | paste `ShopService.server.luau` |

`ShopMessageClient` goes directly inside `ShopGui`, next to `MessageLabel`, not inside
the label.

## Layout

- The part's **Name** is the item id. It must match a key in the `ITEMS` table in
  `ShopService` exactly (`SpeedBoost`, `Sparkles`).
- Stands sit on the baseplate, at least 10 studs apart so only one prompt shows at a
  time, and a short walk from the spawn and the coins.
- Keep stands 4 studs wide or less, or raise `MAX_BUY_DISTANCE` in `ShopService`: the
  script measures to the centre of the stand.

## For the catch

`staged/ShopService_forgets_purchases.server.luau` is a deliberately incomplete
version (one item, no memory of purchases). To show it, paste it over the contents of
`ShopService`, test, then paste the real one back.

## The command bar lines

`command_bar_lines.luau` holds two one-line commands for Studio's Command Bar, pasted
during a test with Studio showing the **Client** view.

## Checking the logic without Studio

From this `example/` folder:

    python3 tests/run_tests.py

Logic only, against a stand-in for the Roblox API.
