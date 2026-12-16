-- WHERE THIS GOES: ServerScriptService > ShopService
-- KIND OF SCRIPT:  Script (a normal server Script, not a LocalScript)
--
-- Runs every stand in the Workspace > Shop folder. A stand is a Part whose
-- Name is a key in ITEMS below, with a ProximityPrompt named BuyPrompt inside.
-- The price list, the balance check, the charge and the record of who owns
-- what all live here, on the server.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local shopFolder = workspace:WaitForChild("Shop")
local shopMessage = ReplicatedStorage:WaitForChild("ShopMessage")

-- Our own check that the buyer is standing at the stand (in studs, measured to
-- the centre of the stand). Keep it comfortably larger than the prompt's range.
local MAX_BUY_DISTANCE = 20

-- The price list. `apply` is a function stored in the table: it is what
-- "owning this item" does to a character.
local ITEMS = {
	SpeedBoost = {
		displayName = "Speed Boost",
		price = 10,
		apply = function(character)
			local humanoid = character:WaitForChild("Humanoid", 5)
			if humanoid then
				humanoid.WalkSpeed = 28 -- the normal walking speed is 16
			end
		end,
	},
	Sparkles = {
		displayName = "Sparkles",
		price = 25,
		apply = function(character)
			local root = character:WaitForChild("HumanoidRootPart", 5)
			if root and not root:FindFirstChildOfClass("Sparkles") then
				local sparkles = Instance.new("Sparkles")
				sparkles.Parent = root
			end
		end,
	},
}

-- owned[player] = { SpeedBoost = true, ... }. The server's memory of purchases.
-- It lasts until the player leaves; saving it for next time is the next episode.
local owned = {}

local function tell(player, text)
	shopMessage:FireClient(player, text)
end

local function tryToBuy(player, itemId, stand)
	local item = ITEMS[itemId]
	local mine = owned[player]
	if not item or not mine then
		return
	end

	-- Everything below is read by the server from its own copy of the game.
	local leaderstats = player:FindFirstChild("leaderstats")
	local coins = leaderstats and leaderstats:FindFirstChild("Coins")
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not coins or not humanoid or not root or humanoid.Health <= 0 then
		return
	end

	if (root.Position - stand.Position).Magnitude > MAX_BUY_DISTANCE then
		return -- not at the stand; an honest player never gets here
	end

	if mine[itemId] then
		tell(player, "You already own " .. item.displayName .. ".")
		return
	end

	if coins.Value < item.price then
		local missing = item.price - coins.Value
		tell(player, item.displayName .. " costs " .. item.price
			.. " coins. You need " .. missing .. " more.")
		return
	end

	-- Check, charge and record with nothing that waits in between, so two
	-- requests arriving together cannot both pass the check.
	coins.Value -= item.price
	mine[itemId] = true

	item.apply(character)
	tell(player, "Bought " .. item.displayName .. " for " .. item.price .. " coins.")
end

local function setUpStand(stand)
	local item = ITEMS[stand.Name]
	if not stand:IsA("BasePart") or not item then
		warn("Shop folder: " .. stand.Name .. " is not a part named after an item")
		return
	end
	local prompt = stand:FindFirstChild("BuyPrompt")
	if not prompt or not prompt:IsA("ProximityPrompt") then
		warn("Shop stand " .. stand.Name .. " has no ProximityPrompt named BuyPrompt")
		return
	end

	-- The sign is written from the same table that does the charging, so the
	-- price a player reads can never disagree with the price they pay.
	prompt.ActionText = "Buy"
	prompt.ObjectText = item.displayName .. " (" .. item.price .. " coins)"
	prompt.HoldDuration = 0.5
	prompt.RequiresLineOfSight = false

	-- Triggered runs here on the server, and Roblox says which player did it.
	prompt.Triggered:Connect(function(player)
		tryToBuy(player, stand.Name, stand)
	end)
end

-- Put a player's purchases back on every new character (after a respawn).
local function onCharacterAdded(player, character)
	local mine = owned[player]
	if not mine then
		return
	end
	for itemId in mine do
		ITEMS[itemId].apply(character)
	end
end

local function onPlayerAdded(player)
	owned[player] = {}
	player.CharacterAdded:Connect(function(character)
		onCharacterAdded(player, character)
	end)
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end

Players.PlayerRemoving:Connect(function(player)
	owned[player] = nil
end)

for _, stand in shopFolder:GetChildren() do
	setUpStand(stand)
end
