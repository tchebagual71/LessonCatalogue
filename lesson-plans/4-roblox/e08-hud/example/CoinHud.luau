-- WHERE THIS GOES: StarterGui > CoinHud > CoinHudScript   (CoinHud is a ScreenGui)
-- KIND OF SCRIPT:  LocalScript (it runs on each player's own device)
--
-- Shows the player's coins in the TextLabel named CoinLabel.
-- It only READS the Coins value. The server owns that number; this script
-- never changes it.

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local gui = script.Parent
local label = gui:WaitForChild("CoinLabel")

-- The server makes these a moment after you join, so wait for them.
local leaderstats = player:WaitForChild("leaderstats")
local coins = leaderstats:WaitForChild("Coins")

-- A UIScale grows or shrinks the label without touching its Size or Position.
local pop = Instance.new("UIScale")
pop.Name = "Pop"
pop.Parent = label

local POP_SCALE = 1.25
local settle = TweenService:Create(
	pop,
	TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
	{ Scale = 1 }
)

local function show(amount)
	label.Text = "Coins: " .. amount
end

local function playPop()
	settle:Cancel() -- in case the last pop is still shrinking
	pop.Scale = POP_SCALE
	settle:Play()
end

local lastAmount = coins.Value
show(lastAmount) -- once now, for the number we joined with

-- After that, do nothing at all until the server changes the value.
coins:GetPropertyChangedSignal("Value"):Connect(function()
	local amount = coins.Value
	show(amount)
	if amount > lastAmount then
		playPop()
	end
	lastAmount = amount
end)
