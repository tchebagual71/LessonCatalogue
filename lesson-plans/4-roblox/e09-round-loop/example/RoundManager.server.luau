-- WHERE THIS GOES: ServerScriptService > RoundManager
-- KIND OF SCRIPT:  Script (a normal server Script, NOT a LocalScript)
-- NEEDS (see SETUP.md): Workspace > LobbySpawn, Workspace > ArenaCenter,
--                       ReplicatedStorage > RoundStatus (a StringValue)
--
-- "Tile Drop": one server script runs the whole game as a loop of four states.
--   Waiting      -> not enough players yet
--   Intermission -> countdown in the lobby
--   Playing      -> everyone is on the tiles, tiles drop, last one standing wins
--   Ended        -> show the result, clear the arena, short pause, back to the top

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Settings. Change these, not the code below.
local MIN_PLAYERS = 2 -- set to 1 to try the game alone
local INTERMISSION_TIME = 10 -- seconds in the lobby
local ROUND_TIME = 30 -- longest a round can last, in seconds
local END_TIME = 5 -- seconds the result stays on screen
local GRACE_TIME = 3 -- seconds before the first tile starts to go
local DROP_EVERY = 1 -- seconds between tiles
local TICK = 0.25 -- how often the round checks who is still standing
local GRID = 6 -- tiles per side (6 x 6 = 36 tiles)
local TILE_SIZE = 8 -- studs
local FALL_DISTANCE = 12 -- this far below the tiles counts as fallen

local TILE_COLOR_A = Color3.fromRGB(70, 130, 220)
local TILE_COLOR_B = Color3.fromRGB(90, 160, 240)
local WARNING_COLOR = Color3.fromRGB(230, 60, 60)

local status = ReplicatedStorage:WaitForChild("RoundStatus")
local lobbySpawn = workspace:WaitForChild("LobbySpawn")
local arenaCenter = workspace:WaitForChild("ArenaCenter")

-- The only way this script talks to players' screens.
local function setStatus(state, text)
	status:SetAttribute("State", state)
	status.Value = text
end

-- ---------- arena ----------

local function clearArena()
	local old = workspace:FindFirstChild("Tiles")
	if old then
		old:Destroy() -- destroys every tile inside it too
	end
end

-- Builds a fresh grid of tiles and returns them as a list.
local function buildArena()
	clearArena() -- never build on top of an old arena
	local folder = Instance.new("Folder")
	folder.Name = "Tiles"
	local tiles = {}
	local middle = (GRID + 1) / 2
	for row = 1, GRID do
		for column = 1, GRID do
			local tile = Instance.new("Part")
			tile.Name = "Tile"
			tile.Anchored = true
			tile.Size = Vector3.new(TILE_SIZE, 1, TILE_SIZE)
			tile.Position = arenaCenter.Position
				+ Vector3.new((column - middle) * TILE_SIZE, 0, (row - middle) * TILE_SIZE)
			tile.Color = if (row + column) % 2 == 0 then TILE_COLOR_A else TILE_COLOR_B
			tile.Parent = folder
			table.insert(tiles, tile)
		end
	end
	folder.Parent = workspace
	return tiles
end

-- ---------- players ----------

local function hasLivingCharacter(player)
	if player.Parent ~= Players then
		return false -- they left the game
	end
	local character = player.Character
	if not character or not character.Parent then
		return false -- no character right now (respawning, or gone)
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.Health > 0
end

local function isStanding(player)
	if not hasLivingCharacter(player) then
		return false
	end
	return player.Character:GetPivot().Position.Y > arenaCenter.Position.Y - FALL_DISTANCE
end

local function moveCharacter(player, cframe)
	if not hasLivingCharacter(player) then
		return
	end
	local character = player.Character
	local root = character:FindFirstChild("HumanoidRootPart")
	if root then
		root.AssemblyLinearVelocity = Vector3.zero -- stop any fall before moving
	end
	character:PivotTo(cframe)
end

local function sendToLobby(player)
	moveCharacter(player, lobbySpawn.CFrame + Vector3.new(0, 5, 0))
end

local function sendToArena(player)
	local reach = (GRID - 2) * TILE_SIZE / 2 -- stay off the outer ring of tiles
	local offset = Vector3.new(math.random(-reach, reach), 5, math.random(-reach, reach))
	moveCharacter(player, arenaCenter.CFrame + offset)
end

local function playersReadyToPlay()
	local list = {}
	for _, player in Players:GetPlayers() do
		if hasLivingCharacter(player) then
			table.insert(list, player)
		end
	end
	return list
end

-- ---------- the four states ----------

local function waitForPlayers()
	while #Players:GetPlayers() < MIN_PLAYERS do
		setStatus("Waiting", "Waiting for players (" .. #Players:GetPlayers() .. "/" .. MIN_PLAYERS .. ")")
		task.wait(1) -- without this wait the server would freeze here
	end
end

local function intermission()
	for secondsLeft = INTERMISSION_TIME, 1, -1 do
		setStatus("Intermission", "Next round in " .. secondsLeft)
		task.wait(1)
	end
end

-- Runs one round and returns the text to show when it is over.
local function playRound(contestants)
	local tiles = buildArena()
	local alive = {} -- alive[player] = true while they are still in
	for _, player in contestants do
		alive[player] = true
		sendToArena(player)
	end
	-- With 2 or more players the round stops at 1 left. Alone, it stops at 0.
	local stopAt = if #contestants > 1 then 1 else 0
	local warnedTile = nil
	local sinceDrop = DROP_EVERY - GRACE_TIME
	local timeLeft = ROUND_TIME

	while timeLeft > 0 do
		-- 1. Who is out? Fell, died, or left the game. All three are handled the same way.
		local standing = {}
		for player in alive do
			if isStanding(player) then
				table.insert(standing, player)
			else
				alive[player] = nil
				sendToLobby(player) -- does nothing if they left or died
			end
		end
		if #standing <= stopAt then
			break
		end

		-- 2. Drop the tile that was warned, then warn a new one.
		sinceDrop += TICK
		if sinceDrop >= DROP_EVERY then
			sinceDrop = 0
			if warnedTile then
				warnedTile:Destroy()
			end
			warnedTile = nil
			if #tiles > 0 then
				warnedTile = table.remove(tiles, math.random(1, #tiles))
				warnedTile.Color = WARNING_COLOR
			end
		end

		setStatus("Playing", math.ceil(timeLeft) .. "s left, " .. #standing .. " standing")
		task.wait(TICK)
		timeLeft -= TICK
	end

	-- Work out the result from who is standing right now.
	local names = {}
	for player in alive do
		if isStanding(player) then
			table.insert(names, player.DisplayName)
		end
	end
	table.sort(names)
	if #names == 0 then
		return "Nobody survived!"
	elseif #names == 1 and #contestants > 1 then
		return names[1] .. " wins the round!"
	else
		return "Time! Still standing: " .. table.concat(names, ", ")
	end
end

local function endRound(resultText)
	setStatus("Ended", resultText)
	for _, player in Players:GetPlayers() do
		if isStanding(player) then
			sendToLobby(player)
		end
	end
	clearArena()
	task.wait(END_TIME)
end

-- ---------- the game loop ----------

clearArena()
while true do
	waitForPlayers()
	intermission()
	local contestants = playersReadyToPlay()
	if #contestants >= MIN_PLAYERS then
		endRound(playRound(contestants))
	end
	-- If players left during the countdown we simply go round again.
	-- Every path through this loop passes at least one task.wait.
end
