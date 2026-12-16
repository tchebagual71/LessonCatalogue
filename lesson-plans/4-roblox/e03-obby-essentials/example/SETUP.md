# Setup for S4E03: what to build in Studio before the scripts

Start from the **Baseplate** template. The course runs in a straight line away from the
spawn pad. Positions and gaps below are a suggested layout that has **not** been
play-tested: run it once and move anything you cannot reach. What the scripts depend on
is the **names**, the **folders** and the **kind of object**, not the positions.

Every part below has **Anchored ticked**.

## Objects

| Name | Kind | Parent in Explorer | Size | Suggested position | Notes |
|---|---|---|---|---|---|
| `Start` | SpawnLocation | Workspace | default (`12, 1, 12`) | where the template put it | This is the spawn pad that is already in the template. Rename it. Neutral ticked. |
| `Lava` | Folder | Workspace | | | Holds every deadly part. **Only parts go in here.** Never the Baseplate. |
| `LavaFloor` | Part | `Lava` folder | `40, 1, 110` | `0, 0.5, -70` | Lies on the baseplate under the whole course. Must not touch `Start`. The script paints it orange. |
| `LavaStrip` | Part | `Lava` folder | `8, 1, 2` | `0, 3.5, -100` | A bar across `Platform3` that you have to hop over. Add it on camera in segment 4. |
| `Platform1` | Part | Workspace | `8, 2, 8` | `0, 2, -14` | Plain platform. Needs no script. |
| `Platform2` | Part | Workspace | `8, 2, 8` | `0, 2, -27` | |
| `Checkpoints` | Folder | Workspace | | | Holds every checkpoint. **Only SpawnLocations go in here.** |
| `Checkpoint1` | SpawnLocation | `Checkpoints` folder | `8, 1, 8` | `0, 2.5, -40` | Hover over the folder, **+**, SpawnLocation. Neutral ticked. Not a plain Part. |
| `MeteorZone` | Part | Workspace | `10, 2, 30` | `0, 2, -61` | The long platform meteors fall on. **Do not rotate it**: the script uses its Size along X and Z. |
| `Checkpoint2` | SpawnLocation | `Checkpoints` folder | `8, 1, 8` | `0, 2.5, -86` | Duplicate `Checkpoint1` and rename. |
| `Platform3` | Part | Workspace | `8, 2, 8` | `0, 2, -100` | `LavaStrip` sits across the middle of it. |
| `Finish` | Part | Workspace | `10, 2, 10` | `0, 2, -115` | Plain platform. The viewer challenge puts a script on it. |

Names must match exactly, capitals included, no spaces. Platforms can have any names.

## Scripts

Both are plain **Script** objects (not LocalScript, not ModuleScript) in
**ServerScriptService**.

| Script name | Paste from | When |
|---|---|---|
| `HazardScript` | `HazardScript.luau` | Segments 2 to 5 (it grows: lava first, meteors added later) |
| `CheckpointScript` | `CheckpointScript.luau` | Segment 6 |

Staged mistakes, wrong on purpose:

- `catch_lava_wait_is_not_a_debounce.luau`: paste over `HazardScript` for "The catch".
- `catch_checkpoint_position.luau`: paste over `CheckpointScript` for the optional
  second catch.

Put the working code back afterwards.

## Finished Explorer tree

```
Workspace
  Baseplate
  Start                 (SpawnLocation)
  Lava                  (Folder)
    LavaFloor           (Part)
    LavaStrip           (Part)
  Checkpoints           (Folder)
    Checkpoint1         (SpawnLocation)
    Checkpoint2         (SpawnLocation)
  MeteorZone            (Part)
  Platform1, Platform2, Platform3, Finish   (Parts)
ServerScriptService
  HazardScript          (Script)
  CheckpointScript      (Script)
```
