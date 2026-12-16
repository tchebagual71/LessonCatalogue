-- SCRIPT: RoundManager.server.luau as RoundManager
-- Players leave in the middle of a round, then during the countdown.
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
mock.advance(11)
check(state() == "Playing" and string.find(status.Value, "3 standing") ~= nil, "round running with 3 standing")
mock.removePlayer(ann)
mock.advance(0.5)
check(state() == "Playing" and string.find(status.Value, "2 standing") ~= nil, "Ann leaves -> round continues with 2 standing")
mock.removePlayer(ben)
mock.advance(0.5)
check(status.Value == "Cy wins the round!", "Ben leaves -> Cy wins the round!")
mock.advance(5)
check(state() == "Waiting" and status.Value == "Waiting for players (1/2)", "loop is still alive: Cy alone -> Waiting (1/2)")
local fay = mock.addPlayer("Fay")
mock.advance(1)
check(state() == "Intermission", "Fay joins -> countdown starts")
mock.removePlayer(cy)
mock.removePlayer(fay)
mock.advance(10)
check(state() == "Waiting" and status.Value == "Waiting for players (0/2)", "everyone left during the countdown -> back to Waiting, no round")
check(tileCount() == 0, "no arena was built for an empty server")
local dee, eli = mock.addPlayer("Dee"), mock.addPlayer("Eli")
mock.advance(12)
check(state() == "Playing" and atArena(dee) and atArena(eli), "two new players get a normal round")
check(#mock.errors == 0, "no script errors")
finish()
