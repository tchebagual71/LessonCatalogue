-- CheckpointScript
-- WHERE: Explorer > ServerScriptService > CheckpointScript
-- KIND:  Script (the plain one. Not a LocalScript.)
-- NEEDS: in Workspace, a SpawnLocation named Start, and a Folder named Checkpoints
--        holding SpawnLocations (not plain parts). See SETUP.md.

local Players = game:GetService("Players")

local start = workspace.Start
local checkpointFolder = workspace.Checkpoints

-- Everyone begins at Start, not at whichever spawn Roblox happens to pick.
local function onPlayerAdded(player)
	player.RespawnLocation = start
end

for _, checkpoint in checkpointFolder:GetChildren() do
	-- A function written inside the loop remembers which checkpoint it belongs to.
	checkpoint.Touched:Connect(function(hit)
		local character = hit.Parent
		local player = character and Players:GetPlayerFromCharacter(character)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")

		-- Must be a player, must be alive, and must not already have this checkpoint.
		if player and humanoid and humanoid.Health > 0 and player.RespawnLocation ~= checkpoint then
			player.RespawnLocation = checkpoint -- the SpawnLocation itself, not its Position
			checkpoint.Color = Color3.fromRGB(0, 255, 0)
			print(player.Name .. " reached " .. checkpoint.Name)
		end
	end)
end

Players.PlayerAdded:Connect(onPlayerAdded)

-- Catch anyone who joined before this script started (it happens in Studio tests).
for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end
