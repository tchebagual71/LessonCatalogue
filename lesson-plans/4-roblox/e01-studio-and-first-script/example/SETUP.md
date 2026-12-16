# Setup for S4E01: what to build in Studio before the scripts

Start from the **Baseplate** template (a flat grey floor and one spawn pad).

## Parts

| Name | What it is | Where in Explorer | Properties to set |
|---|---|---|---|
| `MagicBrick` | Part (a plain block) | Workspace | **Anchored: ticked.** Position about `0, 10, -15` (floating, a short walk from the spawn). Size left at the default `4, 1, 2`. Any colour. |

The name must be exactly `MagicBrick`: capital M, capital B, no space.

## Scripts

Both are plain **Script** objects (not LocalScript, not ModuleScript) in
**ServerScriptService**. Hover over ServerScriptService in Explorer, click the **+**, pick
**Script**, then rename it. Delete the line Studio puts in a new script.

| Script name | Paste from | When |
|---|---|---|
| `HelloScript` | `HelloScript.luau` | Segment 2 |
| `BrickScript` | `BrickScript_step1.luau`, later replaced by `BrickScript.luau` | Segments 3 to 5 |

`BrickScript_step1.luau` and `BrickScript.luau` are two versions of the **same** script.
Only one of them is in the place at a time.

`catch_script_parent_guess.luau` is the staged mistake for "The catch". Paste it over
`BrickScript` to show the error, then put the working code back.

## Finished Explorer tree

```
Workspace
  Baseplate
  SpawnLocation
  MagicBrick            (Part, Anchored)
ServerScriptService
  HelloScript           (Script)
  BrickScript           (Script)
```

## Windows to have open

Explorer, Properties and Output. All three are opened from Studio's window or view menu
if they are not showing. Output is the one people forget, and it is where every `print`
and every error appears.
