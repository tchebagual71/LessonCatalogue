-- SCRIPT: catch/RoundManager_staged_bugs.server.luau as RoundManager
-- Confirms BUG 2 of the staged version: old tiles pile up round after round.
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
local ann, ben = mock.addPlayer("Ann"), mock.addPlayer("Ben")
mock.advance(11.5)
local first = tilesInWorkspace()
check(first == 35 or first == 36, "round 1 starts with about 36 tiles (" .. first .. ")")
mock.advance(45)
local second = tilesInWorkspace()
check(second > 36, "round 2 starts with MORE than 36 tiles in Workspace (" .. second .. ")")
mock.advance(45)
local third = tilesInWorkspace()
check(third > second, "round 3 has even more (" .. third .. ")")
check(#mock.errors == 0, "and there is no error message to warn you")
finish()
