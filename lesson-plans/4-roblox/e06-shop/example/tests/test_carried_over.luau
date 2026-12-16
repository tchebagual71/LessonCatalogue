-- Everything from S4E04 and S4E05 still works next to the shop, and coins
-- earned the normal ways can be spent.
local folder = mock.make("Folder", "Coins", workspace)
local coin = mock.make("Part", "Coin", folder)
local gold = mock.make("Part", "GoldCoin", folder)
local bonusEvent = mock.make("RemoteEvent", "BonusEvent", ReplicatedStorage)
local shop = mock.make("Folder", "Shop", workspace)
local stand = mock.make("Part", "SpeedBoost", shop, { Position = Vector3.new(0, 2, 5) })
local prompt = mock.make("ProximityPrompt", "BuyPrompt", stand)
mock.make("RemoteEvent", "ShopMessage", ReplicatedStorage)
for _, name in { "Leaderboard", "CoinService", "BonusServer", "ShopService" } do
	check(name .. " runs", mock.run(name))
end
local me = mock.addPlayer("Me", true)
mock.touch(coin, me)
mock.touch(gold, me)
bonusEvent:FireServer(1000000)
equal("1 + 5 + bonus 5 = 11 coins", me.leaderstats.Coins.Value, 11)
prompt.Triggered:Fire(me)
equal("bought with earned coins: 1 left", me.leaderstats.Coins.Value, 1)
equal("boost applied", me.Character.Humanoid.WalkSpeed, 28)

-- The command bar lines are valid Luau and, sent to the server, change nothing.
local before = me.leaderstats.Coins.Value
COMMANDS[2]()
equal("firing ShopMessage at the server changes nothing", me.leaderstats.Coins.Value, before)
equal("and gives no second item", #me.Character.HumanoidRootPart:GetChildren(), 0)
COMMANDS[1]()
equal("command 1 is a valid line", me.leaderstats.Coins.Value, 999999)
