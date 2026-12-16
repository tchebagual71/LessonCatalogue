-- SCRIPT: RoundManager.server.luau as RoundManager
-- SCRIPT: StatusClient.client.luau as StatusClient
-- A player joins while a round is running.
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
mock.advance(15)
check(state() == "Playing", "round running")
local dee = mock.addPlayer("Dee")
local gui = mock.new("ScreenGui", "RoundGui")
local label = mock.new("TextLabel", "StatusLabel", gui)
label.Text = "Label"
task.spawn(StatusClient, mock.new("LocalScript", "StatusClient", gui))
check(label.Text == status.Value and label.Text ~= "Label", "late joiner's label shows the current status at once: " .. tostring(label.Text))
check(label.BackgroundColor3 ~= nil and label.BackgroundColor3.G == 130, "label has the Playing colour")
mock.advance(1)
check(atLobby(dee), "late joiner stays in the lobby")
check(string.find(status.Value, "2 standing") ~= nil, "late joiner is not counted as standing")
check(label.Text == status.Value, "label follows the server value")
mock.kill(ann)
mock.advance(0.25)
check(status.Value == "Ben wins the round!" and label.Text == "Ben wins the round!", "Ann dies -> Ben wins, and the label says so")
mock.spawnCharacter(ann)
mock.advance(15)
check(state() == "Playing" and atArena(ann) and atArena(ben) and atArena(dee), "next round includes all three")
check(string.find(status.Value, "3 standing") ~= nil, "3 standing")
check(#mock.errors == 0, "no script errors")
finish()
