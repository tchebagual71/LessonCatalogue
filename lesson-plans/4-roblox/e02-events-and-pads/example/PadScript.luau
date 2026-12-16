-- PadScript
-- WHERE: Explorer > Workspace > SpeedPad > PadScript   (inside the part)
-- KIND:  Script (the plain one. Not a LocalScript.)
-- NEEDS: the part SpeedPad, Anchored, and the loose part TestBall above it. See SETUP.md.

local pad = script.Parent
local boostSpeed = 32 -- normal walking speed is 16

local function onTouch(hit)
	-- A foot's parent is the whole character. A loose ball's parent is Workspace.
	local character = hit.Parent

	-- Characters have a Humanoid inside them. Balls, hats and baseplates do not.
	-- "character and ..." means: only look if there is a character to look in.
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if humanoid then
		humanoid.WalkSpeed = boostSpeed
		pad.Color = Color3.fromRGB(255, 255, 0)
		print("Zoom! " .. character.Name .. " touched the pad with " .. hit.Name)
	end
end

pad.Touched:Connect(onTouch)
