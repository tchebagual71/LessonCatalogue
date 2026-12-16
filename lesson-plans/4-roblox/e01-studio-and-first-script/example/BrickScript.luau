-- BrickScript (finished version, with variables)
-- WHERE: Explorer > ServerScriptService > BrickScript
-- KIND:  Script (the plain one. Not a LocalScript, not a ModuleScript.)
-- NEEDS: a Part named MagicBrick in Workspace, with Anchored ticked. See SETUP.md.

-- Settings. Change a value here, press Play again, and every line that uses it changes.
local brick = workspace.MagicBrick
local startDelay = 5 -- seconds before anything happens
local pause = 2 -- seconds between steps
local size = 6 -- studs along each side
local seeThrough = 0.5 -- 0 is solid, 1 is invisible
local glowColor = Color3.fromRGB(255, 0, 0) -- red, green, blue: each 0 to 255

-- The work. These lines only use the names above.
task.wait(startDelay)
print("Starting the show for " .. brick.Name)

brick.Color = glowColor
brick.Material = Enum.Material.Neon
task.wait(pause)

brick.Size = Vector3.new(size, size, size)
print("Each side is now " .. size .. " studs")
print("Twice that would be " .. size * 2)
task.wait(pause)

brick.Transparency = seeThrough
task.wait(pause)

brick.Anchored = false
print("Let go!")
