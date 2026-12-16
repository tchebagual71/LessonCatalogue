-- WallScript
-- WHERE: Explorer > ServerScriptService > WallScript
-- KIND:  Script (the plain one. Not a LocalScript.)
-- NEEDS: three anchored parts in Workspace: GhostWall, GhostButton, SolidButton.
--        See SETUP.md.

local wall = workspace.GhostWall
local ghostButton = workspace.GhostButton
local solidButton = workspace.SolidButton

-- A function that gives an answer back: the Humanoid of whoever touched, or nil.
local function findHumanoid(hit)
	local character = hit.Parent
	return character and character:FindFirstChildOfClass("Humanoid")
end

local function goGhost()
	wall.Transparency = 0.7
	wall.CanCollide = false -- players and parts pass through
	print("Wall is a ghost")
end

local function goSolid()
	wall.Transparency = 0
	wall.CanCollide = true -- players and parts bump into it
	print("Wall is solid")
end

local function onGhostButtonTouched(hit)
	if findHumanoid(hit) then
		goGhost()
	end
end

local function onSolidButtonTouched(hit)
	if findHumanoid(hit) then
		goSolid()
	end
end

-- One script can listen to as many parts as you like.
ghostButton.Touched:Connect(onGhostButtonTouched)
solidButton.Touched:Connect(onSolidButtonTouched)
