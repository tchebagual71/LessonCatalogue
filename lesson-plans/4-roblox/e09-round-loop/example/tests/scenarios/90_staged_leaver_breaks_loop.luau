-- SCRIPT: catch/RoundManager_staged_bugs.server.luau as RoundManager
-- Confirms BUG 1 of the staged version: a player leaving mid-round kills the loop.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local lobby = mock.new("SpawnLocation", "LobbySpawn", workspace)
lobby.Position = Vector3.new(0, 1, 0)
local center = mock.new("Part", "ArenaCenter", workspace)
center.Position = Vector3.new(0, 60, 150)
local status = mock.new("StringValue", "RoundStatus", ReplicatedStorage)
status.Value = ""
local function tileCount()
	local folder = workspace:FindFirstChild("Tiles")
	return folder and #folder:GetChildren() or 0
end
local function atArena(player)
	return player.Character:GetPivot().Position.Y > 60
end
local function atLobby(player)
	local p = player.Character:GetPivot().Position
	return p.Y < 20 and p.Y > 0 and p.Z == 0
end
local function tilesInWorkspace() -- every Part except ArenaCenter, wherever it is parented
	return mock.countParts(workspace) - 1
end
local function state()
	return status:GetAttribute("State")
end

task.spawn(RoundManager, mock.new("Script", "RoundManager"))
local ann, ben, cy = mock.addPlayer("Ann"), mock.addPlayer("Ben"), mock.addPlayer("Cy")
mock.advance(13)
check(string.find(status.Value, "Round:") ~= nil and #mock.errors == 0, "staged version runs a round while nobody leaves")
mock.removePlayer(ann)
mock.advance(2)
check(#mock.errors == 1, "one script error after Ann leaves: " .. tostring(mock.errors[1]))
local stuck = status.Value
mock.advance(120)
check(status.Value == stuck, "two minutes later the status is still stuck on '" .. stuck .. "'")
finish()
