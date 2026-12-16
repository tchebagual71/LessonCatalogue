-- THE CATCH, staged. This file is wrong on purpose. Do not keep it in your game.
-- WHERE: Explorer > ServerScriptService > BrickScript (paste over the working code)
-- KIND:  Script
-- WHAT IS WRONG: the first line assumes the script sits INSIDE the brick.
--   script.Parent means "the thing this script is inside". In ServerScriptService that
--   is ServerScriptService itself, which has no Color. Five seconds in, the script stops
--   with a red error in Output and the brick never changes.
-- THE FIX: local brick = workspace.MagicBrick   (or move the script inside the brick)

local brick = script.Parent

task.wait(5)

brick.Color = Color3.fromRGB(255, 0, 0)
brick.Material = Enum.Material.Neon
task.wait(2)

brick.Transparency = 0.5
task.wait(2)

brick.Anchored = false
