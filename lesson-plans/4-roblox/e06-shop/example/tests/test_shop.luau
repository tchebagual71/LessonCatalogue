-- Checks for the reference ShopService + ShopMessageClient.
local shop = mock.make("Folder", "Shop", workspace)
local speedStand = mock.make("Part", "SpeedBoost", shop, { Position = Vector3.new(30, 2, 0) })
local speedPrompt = mock.make("ProximityPrompt", "BuyPrompt", speedStand)
local sparkleStand = mock.make("Part", "Sparkles", shop, { Position = Vector3.new(30, 2, 12) })
local sparklePrompt = mock.make("ProximityPrompt", "BuyPrompt", sparkleStand)
mock.make("Part", "Decoration", shop) -- not an item: must warn and be skipped
local noPrompt = mock.make("Part", "SpeedBoost", shop) -- an item stand with no prompt: must warn
local shopMessage = mock.make("RemoteEvent", "ShopMessage", ReplicatedStorage)
local gui = mock.make("ScreenGui", "ShopGui", StarterGui)
local label = mock.make("TextLabel", "MessageLabel", gui)
local clientScript = mock.make("LocalScript", "ShopMessageClient", gui)

local early = mock.addPlayer("Early", true) -- joins before the scripts start
check("Leaderboard runs", mock.run("Leaderboard"))
check("ShopService runs", mock.run("ShopService"))
check("ShopMessageClient runs", mock.run("ShopMessageClient", clientScript))
local other = mock.addPlayer("Other")

equal("two bad stands gave two warnings", #mock.warnings, 2)
equal("sign text comes from the table", speedPrompt.ObjectText, "Speed Boost (10 coins)")
equal("second sign", sparklePrompt.ObjectText, "Sparkles (25 coins)")
equal("action text", speedPrompt.ActionText, "Buy")
equal("message label starts hidden", label.Visible, false)

local function coins(p) return p.leaderstats.Coins end
local function speed(p) return p.Character.Humanoid.WalkSpeed end
local function lastMessage() return mock.inbox[#mock.inbox].args[1] end
local function standAt(player, stand)
	player.Character.HumanoidRootPart.Position = stand.Position + Vector3.new(4, 1, 0)
end

-- 1. No coins.
standAt(early, speedStand)
speedPrompt.Triggered:Fire(early)
equal("0 coins: nothing charged", coins(early).Value, 0)
equal("0 coins: no boost", speed(early), 16)
equal("0 coins: message", lastMessage(), "Speed Boost costs 10 coins. You need 10 more.")
equal("label shows the message", label.Text, "Speed Boost costs 10 coins. You need 10 more.")
equal("label is visible", label.Visible, true)

-- 2. Nearly enough.
coins(early).Value = 9
speedPrompt.Triggered:Fire(early)
equal("9 coins: nothing charged", coins(early).Value, 9)
equal("9 coins: message", lastMessage(), "Speed Boost costs 10 coins. You need 1 more.")

-- 3. Exactly enough.
coins(early).Value = 12
speedPrompt.Triggered:Fire(early)
equal("12 coins: charged 10", coins(early).Value, 2)
equal("boost applied", speed(early), 28)
equal("bought message", lastMessage(), "Bought Speed Boost for 10 coins.")

-- 4. Buying again.
coins(early).Value = 50
speedPrompt.Triggered:Fire(early)
equal("already owned: not charged again", coins(early).Value, 50)
equal("already owned: message", lastMessage(), "You already own Speed Boost.")

-- 5. The catch: respawn keeps the purchase.
mock.spawnCharacter(early)
equal("after respawn the boost is back", speed(early), 28)
standAt(early, speedStand)
speedPrompt.Triggered:Fire(early)
equal("after respawn: still owned, still not charged", coins(early).Value, 50)

-- 6. Second item, and both survive a respawn.
standAt(early, sparkleStand)
sparklePrompt.Triggered:Fire(early)
equal("sparkles charged 25", coins(early).Value, 25)
check("sparkles added to the character", early.Character.HumanoidRootPart:FindFirstChildOfClass("Sparkles") ~= nil)
mock.spawnCharacter(early)
equal("respawn: speed kept", speed(early), 28)
check("respawn: sparkles kept", early.Character.HumanoidRootPart:FindFirstChildOfClass("Sparkles") ~= nil)
equal("respawn: exactly one Sparkles", #early.Character.HumanoidRootPart:GetChildren(), 1)

-- 7. Purchases belong to one player.
equal("other player has no boost", speed(other), 16)
coins(other).Value = 10
standAt(other, speedStand)
speedPrompt.Triggered:Fire(other)
equal("other player can buy their own", speed(other), 28)
equal("other player charged", coins(other).Value, 0)
equal("messages go to the buyer", mock.inbox[#mock.inbox].player, other)

-- 8. Too far away: silently ignored.
coins(other).Value = 100
other.Character.HumanoidRootPart.Position = Vector3.new(500, 3, 0)
local before = #mock.inbox
sparklePrompt.Triggered:Fire(other)
equal("far away: not charged", coins(other).Value, 100)
equal("far away: no message", #mock.inbox, before)

-- 9. Dead character: ignored.
standAt(other, sparkleStand)
other.Character.Humanoid.Health = 0
sparklePrompt.Triggered:Fire(other)
equal("dead: not charged", coins(other).Value, 100)

-- 10. Two triggers in the same instant charge once.
mock.spawnCharacter(other)
standAt(other, sparkleStand)
sparklePrompt.Triggered:Fire(other)
sparklePrompt.Triggered:Fire(other)
equal("double trigger: charged once", coins(other).Value, 75)

-- 11. Message label: a newer message is not hidden by the older timer.
shopMessage:FireClient(early, "first")
mock.advance(2)
shopMessage:FireClient(early, "second")
mock.advance(1.5)
equal("label still shows the second message", label.Visible, true)
equal("label text is the second message", label.Text, "second")
mock.advance(1.6)
equal("label hides 3 s after the last message", label.Visible, false)
shopMessage.OnClientEvent:Fire(12345)
equal("non-text message is ignored", label.Visible, false)

-- 12. Leaving and coming back in the same server: purchases are forgotten (no saving yet).
mock.removePlayer(other)
check("no errors after a player leaves", #mock.errors == 0)
