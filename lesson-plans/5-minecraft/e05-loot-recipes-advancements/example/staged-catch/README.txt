Staged version of the catch for S5E05. Not part of the pack.

Both files are valid JSON written in formats from older game versions:

  starter_pack/data/starter/recipes/wand.json
      folder "recipes" (it is "recipe" since Java 1.21), key entries as {"item": ...}
      objects, and "item" instead of "id" in the result.
  starter_pack/data/starter/loot_table/treasure.json
      "functions" / "function" and a count range with no "type": the loot table names
      from before 26.3, as recorded in the Minecraft track's notes.

To show it on camera: move your good recipe/wand.json out of the pack, copy the staged
"recipes" folder in, and copy the staged treasure.json over the good one. /reload, try
to craft the wand, run /loot give @s loot starter:treasure. Then restore the good files
from ../datapacks and /reload. Say on camera that it is staged.

python ../tests/check_pack.py copies these files over the reference and confirms both
are reported.
