-- SCRIPT: RoundManager.server.luau as RoundManager
-- Three rounds that end on the timer. The arena must be exactly 36 tiles every time.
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
mock.advance(11)
for round = 1, 3 do
	check(state() == "Playing" and tileCount() == 36 and tilesInWorkspace() == 36,
		"round " .. round .. " starts with exactly 36 tiles in Workspace")
	mock.advance(29.75)
	check(state() == "Playing" and tileCount() < 15, "round " .. round .. ": most tiles gone near the end (" .. tileCount() .. " left)")
	mock.advance(0.25)
	check(status.Value == "Time! Still standing: Ann, Ben", "round " .. round .. " ends on the timer: " .. status.Value)
	check(tilesInWorkspace() == 0, "round " .. round .. ": arena fully cleared")
	mock.advance(15)
end
check(#mock.errors == 0, "no script errors")
finish()
