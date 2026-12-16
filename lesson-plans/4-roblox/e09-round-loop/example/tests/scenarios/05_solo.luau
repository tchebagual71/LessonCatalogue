-- SCRIPT: RoundManager.server.luau as RoundManager
-- REPLACE: local MIN_PLAYERS = 2 => local MIN_PLAYERS = 1
-- Testing alone with MIN_PLAYERS set to 1.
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
local ann = mock.addPlayer("Ann")
mock.advance(11)
check(state() == "Playing" and status.Value == "30s left, 1 standing", "solo round starts")
mock.advance(5)
check(state() == "Playing", "solo round does not end just because 1 player is left")
mock.dropBelow(ann, 40)
mock.advance(0.25)
check(status.Value == "Nobody survived!" and atLobby(ann), "falling alone -> Nobody survived!, back in the lobby")
mock.advance(15)
check(state() == "Playing", "second solo round starts")
mock.advance(30)
check(status.Value == "Time! Still standing: Ann", "lasting the full 30 seconds -> Time! Still standing: Ann")
check(#mock.errors == 0, "no script errors")
finish()
