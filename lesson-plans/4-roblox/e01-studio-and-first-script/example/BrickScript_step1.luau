-- BrickScript, step 1 (the first working version, before variables)
-- WHERE: Explorer > ServerScriptService > BrickScript
-- KIND:  Script (the plain one. Not a LocalScript, not a ModuleScript.)
-- NEEDS: a Part named MagicBrick in Workspace, with Anchored ticked. See SETUP.md.
-- NOTE:  BrickScript.luau is the finished version of this same script. Use one or the
--        other in Studio, never both at once.

task.wait(5) -- 5 seconds to walk over and watch

workspace.MagicBrick.Color = Color3.fromRGB(255, 0, 0) -- red
workspace.MagicBrick.Material = Enum.Material.Neon -- glow
task.wait(2)

workspace.MagicBrick.Transparency = 0.5 -- half see-through
task.wait(2)

workspace.MagicBrick.Anchored = false -- let go: it falls
