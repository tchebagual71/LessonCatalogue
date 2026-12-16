-- Checks for the reference BonusClient + BonusServer, including the exact
-- command bar lines from command_bar_lines.luau (COMMANDS[3], [4], [5]).
local bonusEvent = mock.make("RemoteEvent", "BonusEvent", ReplicatedStorage)
local gui = mock.make("ScreenGui", "BonusGui", StarterGui)
local button = mock.make("TextButton", "BonusButton", gui)
local clientScript = mock.make("LocalScript", "BonusClient", button)

check("Leaderboard runs", mock.run("Leaderboard"))
check("BonusServer runs", mock.run("BonusServer"))
local me = mock.addPlayer("Me", true)
local other = mock.addPlayer("Other")
check("BonusClient runs", mock.run("BonusClient", clientScript))

local function coinsOf(player) return player.leaderstats.Coins.Value end

equal("button text set by the script", button.Text, "Claim bonus")

button.Activated:Fire()
equal("one click pays 5", coinsOf(me), 5)
equal("button shows Wait...", button.Text, "Wait...")
button.Activated:Fire()
equal("second click during the wait pays nothing", coinsOf(me), 5)

-- Another player is not blocked by my cooldown.
bonusEvent.OnServerEvent:Fire(other)
equal("other player can claim during my cooldown", coinsOf(other), 5)

mock.advance(2.9)
bonusEvent:FireServer() -- going round the button, as a client can
equal("request at 2.9 s is refused by the SERVER", coinsOf(me), 5)
mock.advance(0.1)
equal("button text is back after 3 s", button.Text, "Claim bonus")
button.Activated:Fire()
equal("click after 3 s pays again", coinsOf(me), 10)

-- The command bar lines, against the reference server.
mock.advance(3)
COMMANDS[3]() -- FireServer(1000000)
equal("asking for 1,000,000 pays 5", coinsOf(me), 15)

mock.advance(3)
COMMANDS[4]() -- 1,000 requests at once
equal("1,000 requests at once pay 5 in total", coinsOf(me), 20)

mock.advance(3)
COMMANDS[5]() -- FireServer("lots")
equal("a string instead of a number pays 5, no error", coinsOf(me), 25)

mock.advance(3)
bonusEvent:FireServer(-50)
equal("a negative number pays 5", coinsOf(me), 30)

equal("the other player's coins never moved again", coinsOf(other), 5)

-- A request from a player with no leaderstats does nothing and does not start a cooldown.
other.leaderstats.Parent = nil
mock.advance(3)
bonusEvent.OnServerEvent:Fire(other)
mock.removePlayer(other)
mock.removePlayer(me)
