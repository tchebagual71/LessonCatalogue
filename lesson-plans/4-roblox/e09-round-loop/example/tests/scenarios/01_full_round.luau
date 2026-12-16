-- SCRIPT: RoundManager.server.luau as RoundManager
-- Two players, one falls, the other wins, and the loop starts again.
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
check(status.Value == "Waiting for players (0/2)" and state() == "Waiting", "starts in Waiting (0/2)")
local ann = mock.addPlayer("Ann")
mock.advance(1)
check(status.Value == "Waiting for players (1/2)", "one player is not enough (1/2)")
local ben = mock.addPlayer("Ben")
mock.advance(1)
check(status.Value == "Next round in 10" and state() == "Intermission", "second player starts the countdown at 10")
check(tileCount() == 0 and atLobby(ann), "no tiles and nobody moved during the countdown")
mock.advance(9.5)
check(status.Value == "Next round in 1", "countdown reaches 1")
mock.advance(0.5)
check(state() == "Playing" and status.Value == "30s left, 2 standing", "round starts: 30s left, 2 standing")
check(tileCount() == 36, "36 tiles built")
check(atArena(ann) and atArena(ben), "both players moved above the arena")
mock.advance(2.5)
check(tileCount() == 36, "no tile gone during the 3 second grace time")
mock.advance(3)
check(tileCount() < 36 and tileCount() >= 33, "tiles are being removed (" .. tileCount() .. " left after 5.5s)")
mock.dropBelow(ann, 40)
mock.advance(0.25)
check(state() == "Ended" and status.Value == "Ben wins the round!", "Ann falls -> Ben wins the round!")
check(atLobby(ann) and atLobby(ben), "both players are back in the lobby")
check(tileCount() == 0 and tilesInWorkspace() == 0, "arena cleared: no tile parts left anywhere in Workspace")
mock.advance(5)
check(state() == "Intermission" and status.Value == "Next round in 10", "after 5 seconds the next countdown starts")
check(#mock.errors == 0, "no script errors")
finish()
