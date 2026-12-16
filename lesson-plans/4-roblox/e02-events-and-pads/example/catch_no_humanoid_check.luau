-- THE CATCH, staged. This file is wrong on purpose. Do not keep it in your game.
-- WHERE: Explorer > Workspace > SpeedPad > PadScript (paste over the working code)
-- KIND:  Script
-- WHAT IS WRONG: it assumes everything that touches the pad is a player's character.
--   It works when your foot touches. It throws a red error in Output when anything else
--   touches: the TestBall (its parent is Workspace) or a hat (its parent is the
--   Accessory). The game keeps running, so you only find out by looking at Output.
-- THE FIX: look for the Humanoid first and only carry on if one was found
--   (see PadScript.luau).

local pad = script.Parent

local function onTouch(hit)
	hit.Parent.Humanoid.WalkSpeed = 32
	pad.Color = Color3.fromRGB(255, 255, 0)
	print("Zoom!")
end

pad.Touched:Connect(onTouch)
