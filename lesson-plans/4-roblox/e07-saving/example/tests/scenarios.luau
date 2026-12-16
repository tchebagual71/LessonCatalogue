-- Scenarios for S4E07. Run with run_mock_tests.py (see that file).
-- "session" = one pretend server. The saved data table is shared between sessions.

local GOOD = "CoinData.luau"
local GOOD_PAD = "CoinPad.luau"
local AI = "staged/CoinData_ai_version.luau"
local PLAIN_PAD = "start/CoinPad.luau"
local KEY = "Player_101"

local function session(saved, dataScript, padScript)
	local world = newWorld(saved)
	world.runScript(SCRIPTS[dataScript])
	local pad = world.newPad()
	world.runScript(SCRIPTS[padScript], pad)
	return world, pad
end

-- Step on the pad `times` times, 1.1 seconds apart.
local function earn(world, pad, player, times)
	for _ = 1, times do
		world.touch(pad, player)
		world.advance(1.1)
	end
end

print("--- reference solution ---")

do -- 1. new player earns, leaves, comes back
	local saved = {}
	local world, pad = session(saved, GOOD, GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	check("new player starts at 0 with CoinsLoaded = true", world.coinsOf(p) == 0 and p:GetAttribute("CoinsLoaded") == true)
	earn(world, pad, p, 5)
	check("five steps on the pad give 5 coins", world.coinsOf(p) == 5, world.coinsOf(p))
	world.removePlayer(p)
	world.advance(1)
	check("leaving saves 5", saved[KEY] == 5, saved[KEY])
	check("Output says Saved 5 coins for Ana", world.logHas("Saved 5 coins for Ana"))

	local world2 = session(saved, GOOD, GOOD_PAD)
	local p2 = world2.addPlayer("Ana", 101)
	world2.advance(1)
	check("next server starts at 5", world2.coinsOf(p2) == 5, world2.coinsOf(p2))
	check("no script errors", #world.errors == 0 and #world2.errors == 0, world.errors[1] or world2.errors[1])
end

do -- 2. pad spam: cooldown
	local world, pad = session({}, GOOD, GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	for _ = 1, 20 do
		world.touch(pad, p)
	end
	check("20 touches in the same instant give 1 coin", world.coinsOf(p) == 1, world.coinsOf(p))
end

do -- 3. load fails every time: nothing earned, nothing overwritten
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, GOOD, GOOD_PAD)
	world.store.failGets = 99
	local p = world.addPlayer("Ana", 101)
	world.advance(10)
	check("failed load tried 3 times", world.store.getCalls == 3, world.store.getCalls)
	check("failed load shows 0 and CoinsLoaded = false", world.coinsOf(p) == 0 and p:GetAttribute("CoinsLoaded") == false)
	earn(world, pad, p, 3)
	check("pad gives nothing after a failed load", world.coinsOf(p) == 0, world.coinsOf(p))
	world.removePlayer(p)
	world.advance(5)
	check("failed load: saved 5 is still 5 after leaving", saved[KEY] == 5, saved[KEY])
	check("failed load: SetAsync was never called", world.store.setCalls == 0, world.store.setCalls)
	check("Output says Not saving for Ana", world.logHas("Not saving for Ana"))
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 4. load fails twice, third try works
	local saved = { [KEY] = 5 }
	local world = session(saved, GOOD, GOOD_PAD)
	world.store.failGets = 2
	local p = world.addPlayer("Ana", 101)
	world.advance(10)
	check("retry: third load attempt gets 5", world.coinsOf(p) == 5 and p:GetAttribute("CoinsLoaded") == true, world.coinsOf(p))
end

do -- 5. stepping on the pad while the load is still in flight
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, GOOD, GOOD_PAD)
	world.store.latency = 3
	local p = world.addPlayer("Ana", 101)
	earn(world, pad, p, 2) -- 2.2 s: load has not come back yet
	check("no leaderboard and no coins before the load returns", world.coinsOf(p) == nil, world.coinsOf(p))
	world.advance(2)
	check("load returns 5, nothing lost or invented", world.coinsOf(p) == 5, world.coinsOf(p))
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 6. server shuts down with the player still in it
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, GOOD, GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	earn(world, pad, p, 2)
	world.shutdown()
	check("shutdown: 7 saved before the server dies", saved[KEY] == 7, saved[KEY])
	check("shutdown: saved exactly once", world.store.setCalls == 1, world.store.setCalls)
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 7. save fails once, second try works
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, GOOD, GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	earn(world, pad, p, 1)
	world.store.failSets = 1
	world.removePlayer(p)
	world.advance(5)
	check("save retry: 6 saved on the second attempt", saved[KEY] == 6 and world.store.setCalls == 2, saved[KEY])
end

do -- 8. saved value is not a number: leave it alone
	local saved = { [KEY] = "banana" }
	local world, pad = session(saved, GOOD, GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	earn(world, pad, p, 2)
	world.removePlayer(p)
	world.advance(2)
	check("unexpected saved data is not overwritten", saved[KEY] == "banana", saved[KEY])
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 9. player leaves while their load is in flight
	local saved = { [KEY] = 5 }
	local world = session(saved, GOOD, GOOD_PAD)
	world.store.latency = 3
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	world.removePlayer(p)
	world.advance(5)
	check("leaving mid-load: saved 5 untouched, no save call", saved[KEY] == 5 and world.store.setCalls == 0, saved[KEY])
	check("no script errors", #world.errors == 0, world.errors[1])
end

do -- 10. two players get separate keys
	local saved = {}
	local world, pad = session(saved, GOOD, GOOD_PAD)
	local a = world.addPlayer("Ana", 101)
	local b = world.addPlayer("Ben", 202)
	world.advance(1)
	earn(world, pad, a, 3)
	earn(world, pad, b, 1)
	world.shutdown()
	check("two players: 3 and 1 saved under their own keys", saved.Player_101 == 3 and saved.Player_202 == 1)
end

print("--- staged AI version (these checks confirm that it really goes wrong) ---")

do -- A. failed load overwrites the saved number
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, AI, PLAIN_PAD)
	world.store.failGets = 1
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	check("AI version: failed load shows 0", world.coinsOf(p) == 0, world.coinsOf(p))
	world.removePlayer(p)
	world.advance(1)
	check("AI version: saved 5 has been overwritten with 0", saved[KEY] == 0, saved[KEY])
end

do -- B. no BindToClose: the save does not finish at shutdown
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, AI, PLAIN_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	earn(world, pad, p, 2)
	check("AI version: has 7 coins in the server", world.coinsOf(p) == 7, world.coinsOf(p))
	world.shutdown()
	check("AI version: shutdown loses the 2 new coins (still 5 saved)", saved[KEY] == 5, saved[KEY])
end

do -- C. coins earned before the load returns are thrown away
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, AI, PLAIN_PAD)
	world.store.latency = 3
	local p = world.addPlayer("Ana", 101)
	earn(world, pad, p, 2)
	check("AI version: 2 coins earned while loading", world.coinsOf(p) == 2, world.coinsOf(p))
	world.advance(2)
	check("AI version: load arrives and the 2 coins are gone (5, not 7)", world.coinsOf(p) == 5, world.coinsOf(p))
end

print("--- the on-camera test: SIMULATE_LOAD_FAILURE switched to true ---")

do -- reference: switch on, join, try to earn, leave, then switch off and rejoin
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, GOOD .. " (switch on)", GOOD_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(5)
	check("switch on: leaderboard shows 0, CoinsLoaded = false", world.coinsOf(p) == 0 and p:GetAttribute("CoinsLoaded") == false)
	check("switch on: three load warnings in Output", world.logHas("Load attempt 3 failed for Ana"))
	earn(world, pad, p, 2)
	check("switch on: pad gives nothing", world.coinsOf(p) == 0, world.coinsOf(p))
	world.shutdown()
	check("switch on: Stop prints Not saving for Ana", world.logHas("Not saving for Ana"))
	check("switch on: saved 5 untouched", saved[KEY] == 5, saved[KEY])
	local world2 = session(saved, GOOD, GOOD_PAD)
	local p2 = world2.addPlayer("Ana", 101)
	world2.advance(1)
	check("switch off again: back to 5", world2.coinsOf(p2) == 5, world2.coinsOf(p2))
end

do -- staged AI version: same steps, player leaves normally
	local saved = { [KEY] = 5 }
	local world, pad = session(saved, AI .. " (switch on)", PLAIN_PAD)
	local p = world.addPlayer("Ana", 101)
	world.advance(1)
	check("AI version, switch on: shows 0", world.coinsOf(p) == 0, world.coinsOf(p))
	world.removePlayer(p)
	world.advance(1)
	check("AI version, switch on: prints Saved 0 coins for Ana", world.logHas("Saved 0 coins for Ana"))
	local world2 = session(saved, AI, PLAIN_PAD)
	local p2 = world2.addPlayer("Ana", 101)
	world2.advance(1)
	check("AI version, switch off again: the 5 coins are gone for good", world2.coinsOf(p2) == 0 and saved[KEY] == 0, world2.coinsOf(p2))
end

summary()
