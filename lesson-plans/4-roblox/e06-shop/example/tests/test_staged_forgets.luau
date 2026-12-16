-- Confirms the staged shop loses the purchase on respawn and charges twice.
local shop = mock.make("Folder", "Shop", workspace)
local stand = mock.make("Part", "SpeedBoost", shop, { Position = Vector3.new(30, 2, 0) })
local prompt = mock.make("ProximityPrompt", "BuyPrompt", stand)
mock.make("RemoteEvent", "ShopMessage", ReplicatedStorage)
mock.run("Leaderboard")
mock.run("staged/ShopService_forgets_purchases")
local me = mock.addPlayer("Me", true)
local coins = me.leaderstats.Coins

prompt.Triggered:Fire(me)
equal("staged: 0 coins is refused (the check is there)", coins.Value, 0)
coins.Value = 30
prompt.Triggered:Fire(me)
equal("staged: first purchase charges 10", coins.Value, 20)
equal("staged: boost applied", me.Character.Humanoid.WalkSpeed, 28)
mock.spawnCharacter(me)
equal("staged: after respawn the boost is GONE (the bug)", me.Character.Humanoid.WalkSpeed, 16)
prompt.Triggered:Fire(me)
equal("staged: buying again charges AGAIN (the bug)", coins.Value, 10)
prompt.Triggered:Fire(me)
equal("staged: and again, while already boosted", coins.Value, 0)
