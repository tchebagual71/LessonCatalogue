-- TouchLogger (a 30-second experiment, deleted before the real build)
-- WHERE: Explorer > Workspace > SpeedPad > TouchLogger   (inside the part)
-- KIND:  Script (the plain one. Not a LocalScript.)
-- NEEDS: the part SpeedPad, Anchored. See SETUP.md.
-- WHAT IT SHOWS: what Roblox hands to a Touched function, and how often it fires.

local pad = script.Parent -- the part this script is inside

-- Roblox calls this every time something touches the pad.
-- "hit" is the one part that did the touching: a foot, a ball, a hat.
local function onTouch(hit)
	print(hit.Name .. " touched the pad. Its parent is " .. hit.Parent.Name)
end

-- Hand the function over. No brackets after onTouch: we are not calling it ourselves.
pad.Touched:Connect(onTouch)
