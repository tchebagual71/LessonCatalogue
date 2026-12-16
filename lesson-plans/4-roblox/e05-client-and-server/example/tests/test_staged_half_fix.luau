-- Confirms the "half fix" stops the big number and not the flood.
local bonusEvent = mock.make("RemoteEvent", "BonusEvent", ReplicatedStorage)
mock.run("Leaderboard")
mock.run("staged/BonusServer_half_fix")
local me = mock.addPlayer("Me", true)
local function coins() return me.leaderstats.Coins.Value end

COMMANDS[3]()
equal("half fix: 1,000,000 is refused", coins(), 0)
COMMANDS[5]()
equal("half fix: a string is refused", coins(), 0)
COMMANDS[4]()
equal("half fix: 1,000 requests still pay 5,000", coins(), 5000)
bonusEvent:FireServer(-5000)
equal("half fix: a negative number still takes coins away", coins(), 0)
