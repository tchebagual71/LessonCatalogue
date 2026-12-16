-- STAGED VERSION WITH TWO REAL BUGS. For the "catch" segment only. Do not ship this.
-- WHERE THIS GOES (only while filming the catch): ServerScriptService > RoundManager
-- KIND OF SCRIPT:  Script. Disable or remove the good RoundManager first, so only one runs.
--
-- This is the kind of answer you get from a one-line prompt. It works when you test alone
-- and nobody leaves. Search for "BUG 1" and "BUG 2".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MIN_PLAYERS = 2
local INTERMISSION_TIME = 10
local ROUND_TIME = 30
local GRID = 6
local TILE_SIZE = 8

local status = ReplicatedStorage:WaitForChild("RoundStatus")
local lobbySpawn = workspace:WaitForChild("LobbySpawn")
local arenaCenter = workspace:WaitForChild("ArenaCenter")

local tiles = {}

local function buildArena()
	-- BUG 2: this forgets the old tiles instead of destroying them. Tiles that did not
	-- drop last round are still in Workspace, and a new set is built on top of them.
	tiles = {}
	local middle = (GRID + 1) / 2
	for row = 1, GRID do
		for column = 1, GRID do
			local tile = Instance.new("Part")
			tile.Name = "Tile"
			tile.Anchored = true
			tile.Size = Vector3.new(TILE_SIZE, 1, TILE_SIZE)
			tile.Position = arenaCenter.Position
				+ Vector3.new((column - middle) * TILE_SIZE, 0, (row - middle) * TILE_SIZE)
			tile.Parent = workspace
			table.insert(tiles, tile)
		end
	end
end

while true do
	while #Players:GetPlayers() < MIN_PLAYERS do
		status.Value = "Waiting for players"
		task.wait(1)
	end

	for secondsLeft = INTERMISSION_TIME, 1, -1 do
		status.Value = "Next round in " .. secondsLeft
		task.wait(1)
	end

	buildArena()
	local contestants = Players:GetPlayers()
	for _, player in contestants do
		player.Character:PivotTo(arenaCenter.CFrame + Vector3.new(0, 5, 0))
	end

	local timeLeft = ROUND_TIME
	while timeLeft > 0 and #contestants > 1 do
		for index = #contestants, 1, -1 do
			local player = contestants[index]
			-- BUG 1: assumes every contestant is still in the game with a character.
			-- When one leaves, player.Character is nil, this line throws an error,
			-- and the whole loop stops for everyone until the server restarts.
			local root = player.Character.HumanoidRootPart
			if root.Position.Y < arenaCenter.Position.Y - 12 then
				table.remove(contestants, index)
				player.Character:PivotTo(lobbySpawn.CFrame + Vector3.new(0, 5, 0))
			end
		end
		if #tiles > 0 then
			table.remove(tiles, math.random(1, #tiles)):Destroy()
		end
		status.Value = "Round: " .. timeLeft .. "s left"
		task.wait(1)
		timeLeft -= 1
	end

	if #contestants == 1 then
		status.Value = contestants[1].DisplayName .. " wins the round!"
	else
		status.Value = "Time!"
	end
	for _, player in contestants do
		player.Character:PivotTo(lobbySpawn.CFrame + Vector3.new(0, 5, 0))
	end
	task.wait(5)
end
