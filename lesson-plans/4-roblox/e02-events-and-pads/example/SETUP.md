# Setup for S4E02: what to build in Studio before the scripts

Start from the **Baseplate** template. Positions are suggestions that keep everything a
short walk from the spawn pad; sizes matter more than exact positions. "On the floor"
means the part rests on top of the baseplate.

## Parts (all directly in Workspace)

| Name | Shape and size | Suggested position | Properties to set |
|---|---|---|---|
| `SpeedPad` | Block, `12, 1, 12` | `0, 0.5, -20` (on the floor) | **Anchored: ticked.** Any colour except yellow. |
| `TestBall` | Ball, `2, 2, 2` | `0, 10, -20` (in the air, straight above SpeedPad) | **Anchored: NOT ticked.** It must fall onto the pad when the game starts. |
| `GhostWall` | Block, `16, 10, 1` | `20, 5, -20` (standing on the floor) | **Anchored: ticked.** CanCollide ticked (the default). |
| `GhostButton` | Block, `4, 1, 4` | `14, 0.5, -10` (on the floor, in front of the wall) | **Anchored: ticked.** Colour green, so you remember which is which. |
| `SolidButton` | Block, `4, 1, 4` | `26, 0.5, -10` (on the floor, a few steps from GhostButton) | **Anchored: ticked.** Colour red. |

Names must match exactly, capitals included, no spaces.

Keep `SolidButton` away from the wall itself. If the wall turns solid while a character
is standing inside it, the character is pushed out or gets stuck.

## Scripts

All are plain **Script** objects (not LocalScript, not ModuleScript).

| Script name | Where in Explorer | Paste from | When |
|---|---|---|---|
| `TouchLogger` | inside `SpeedPad` (hover over SpeedPad, click **+**, Script) | `TouchLogger.luau` | Segment 2. **Delete it** (or untick its Enabled property) before segment 3. |
| `PadScript` | inside `SpeedPad` | `PadScript.luau` | Segments 3 and 4 |
| `WallScript` | ServerScriptService | `WallScript.luau` | Segment 5 |

`catch_no_humanoid_check.luau` is the staged mistake for "The catch". Paste it over
`PadScript` to show the error, then put the working code back.

## Finished Explorer tree

```
Workspace
  Baseplate
  SpawnLocation
  SpeedPad              (Part, Anchored)
    PadScript           (Script)
  TestBall              (Part, Ball, not anchored)
  GhostWall             (Part, Anchored)
  GhostButton           (Part, Anchored)
  SolidButton           (Part, Anchored)
ServerScriptService
  WallScript            (Script)
```
