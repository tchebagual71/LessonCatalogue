-- WHERE THIS GOES: ServerScriptService > BoardServer
-- KIND OF SCRIPT:  Script (a normal server Script, NOT a LocalScript)
-- NEEDS (see SETUP.md): ReplicatedStorage > BoardEvent (a RemoteEvent),
--                       Workspace > MessageBoard > SurfaceGui > BoardText (a TextLabel)
--
-- A lobby board that any player can write one short line on.
-- Rule for all player-typed text that other players will see:
--   it goes to the SERVER, the server runs it through Roblox's text filter,
--   and if the filter cannot be reached, NOTHING is shown.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local MAX_CHARACTERS = 40 -- what a player may post
local MAX_BYTES = 200 -- anything bigger is thrown away before any work is done
local COOLDOWN = 5 -- seconds between posts, per player

local boardEvent = ReplicatedStorage:WaitForChild("BoardEvent")
local board = workspace:WaitForChild("MessageBoard")
local label = board:WaitForChild("SurfaceGui"):WaitForChild("BoardText")

local lastPost = {} -- lastPost[player] = time of their last accepted post

-- Step 1: is this even something we are willing to look at?
-- Returns the tidied text, or nil.
local function tidy(text)
	if typeof(text) ~= "string" then
		return nil -- a client can send anything: a number, a table, nothing
	end
	if #text > MAX_BYTES then
		return nil
	end
	text = string.gsub(text, "%s+", " ") -- line breaks and runs of spaces become one space
	text = string.match(text, "^%s*(.-)%s*$") -- trim both ends
	local characters = utf8.len(text) -- nil if the bytes are not valid text
	if not characters or characters < 1 or characters > MAX_CHARACTERS then
		return nil
	end
	return text
end

-- Step 2: Roblox's filter, for text that EVERYONE will see.
-- Returns the filtered text, or nil if the filter could not be used.
local function filterForEveryone(text, author)
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, author.UserId)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	if ok and typeof(result) == "string" then
		return result
	end
	warn("BoardServer: text filter failed, nothing was posted: " .. tostring(result))
	return nil
end

boardEvent.OnServerEvent:Connect(function(player, text)
	local tidied = tidy(text)
	if not tidied then
		boardEvent:FireClient(player, "Messages are 1 to " .. MAX_CHARACTERS .. " characters.")
		return
	end

	local now = os.clock()
	if lastPost[player] and now - lastPost[player] < COOLDOWN then
		boardEvent:FireClient(player, "Wait a few seconds between messages.")
		return
	end
	lastPost[player] = now

	local filtered = filterForEveryone(tidied, player) -- this line can take a moment
	if not filtered then
		-- Fail closed: the board keeps what it had. Never fall back to the raw text.
		boardEvent:FireClient(player, "Could not check that message. Nothing was posted. Try again in a few seconds.")
		return
	end
	if player.Parent ~= Players then
		return -- they left while the filter was working
	end

	-- DisplayName comes from Roblox, not from the message, so it is added after filtering.
	label.Text = player.DisplayName .. ": " .. filtered
	boardEvent:FireClient(player, "Posted.")
end)

Players.PlayerRemoving:Connect(function(player)
	lastPost[player] = nil
end)
