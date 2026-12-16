-- Confirms the staged unsafe pair behaves the way the plan says.
local bonusEvent = mock.make("RemoteEvent", "BonusEvent", ReplicatedStorage)
local gui = mock.make("ScreenGui", "BonusGui", StarterGui)
local button = mock.make("TextButton", "BonusButton", gui)
local clientScript = mock.make("LocalScript", "BonusClient", button)

mock.run("Leaderboard")
mock.run("staged/BonusServer_trusts_client")
local me = mock.addPlayer("Me", true)
mock.run("staged/BonusClient_sends_amount", clientScript)

local function coins() return me.leaderstats.Coins.Value end

button.Activated:Fire()
equal("staged: an honest click pays 5 (looks fine)", coins(), 5)
COMMANDS[3]()
equal("staged: asking for 1,000,000 pays 1,000,000", coins(), 1000005)
COMMANDS[4]()
equal("staged: 1,000 requests pay 5,000", coins(), 1005005)
bonusEvent:FireServer(-1005005)
equal("staged: a negative number takes coins away", coins(), 0)

COMMANDS[5]() -- "lots"
equal("staged: a string raises one error in the server script", #mock.errors, 1)
check("staged: the error is the arithmetic one",
	string.find(mock.errors[1] or "", "attempt to perform arithmetic (add) on number and string", 1, true) ~= nil,
	mock.errors[1])
print("  note  error text: " .. tostring(mock.errors[1]))
table.clear(mock.errors) -- that error was the expected result
