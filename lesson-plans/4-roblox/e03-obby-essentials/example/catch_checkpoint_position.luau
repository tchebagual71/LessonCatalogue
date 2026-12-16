-- A SECOND CATCH, staged. This file is wrong on purpose. Do not keep it in your game.
-- WHERE: Explorer > ServerScriptService > CheckpointScript (paste over the working code)
-- KIND:  Script
-- WHAT IS WRONG: one line. RespawnLocation is given the checkpoint's Position (three
--   numbers) instead of the SpawnLocation object. The word "location" invites it.
-- HOW IT LOOKS: touch a checkpoint. It does not turn green, nothing prints, and Output
--   shows a red error on that line every time a body part touches. Fall in the lava
--   and you are back at Start.
-- THE FIX: player.RespawnLocation = checkpoint

local Players = game:GetService("Players")

local start = workspace.Start
local checkpointFolder = workspace.Checkpoints

local function onPlayerAdded(player)
	player.RespawnLocation = start
end

for _, checkpoint in checkpointFolder:GetChildren() do
	checkpoint.Touched:Connect(function(hit)
		local character = hit.Parent
		local player = character and Players:GetPlayerFromCharacter(character)
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")

		if player and humanoid and humanoid.Health > 0 and player.RespawnLocation ~= checkpoint then
			player.RespawnLocation = checkpoint.Position -- wrong: a Vector3, not a SpawnLocation
			checkpoint.Color = Color3.fromRGB(0, 255, 0)
			print(player.Name .. " reached " .. checkpoint.Name)
		end
	end)
end

Players.PlayerAdded:Connect(onPlayerAdded)

for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end
