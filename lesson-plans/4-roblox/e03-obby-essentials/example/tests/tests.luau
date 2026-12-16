-- Checks for S4E03, run by run_tests.py against mock_roblox.luau (not Roblox Studio).
local green = Color3.fromRGB(0, 255, 0)
local lavaOrange = Color3.fromRGB(255, 80, 0)

local function world()
	Mock.reset()
	local w = {}
	w.start = Mock.make("SpawnLocation", "Start", workspace)
	w.lavaFolder = Mock.make("Folder", "Lava", workspace)
	w.lava1 = Mock.part("LavaFloor", w.lavaFolder, { Anchored = true })
	w.lava2 = Mock.part("LavaStrip", w.lavaFolder, { Anchored = true })
	w.zone = Mock.part("MeteorZone", workspace, {
		Anchored = true,
		Size = Vector3.new(12, 1, 30),
		Position = Vector3.new(0, 10, -60),
	})
	w.checkpointFolder = Mock.make("Folder", "Checkpoints", workspace)
	w.checkpoint1 = Mock.make("SpawnLocation", "Checkpoint1", w.checkpointFolder)
	w.checkpoint2 = Mock.make("SpawnLocation", "Checkpoint2", w.checkpointFolder)
	w.ball = Mock.part("LooseBall", workspace)
	w.serverScripts = game:GetService("ServerScriptService")
	return w
end

local function meteors()
	local found = {}
	for _, child in workspace:GetChildren() do
		if child.Name == "Meteor" then
			table.insert(found, child)
		end
	end
	return found
end

Mock.section("HazardScript: fair lava")
do
	local w = world()
	local _, character = Mock.addPlayer("Presenter")
	local humanoid = character.Humanoid
	Mock.runScript(SCRIPTS.HazardScript, "HazardScript", w.serverScripts)
	Mock.check("every part in the Lava folder is painted neon orange",
		w.lava1.Color == lavaOrange and w.lava2.Color == lavaOrange and w.lava2.Material == Enum.Material.Neon)

	Mock.stepOn(w.lava1, character)
	Mock.check("one step (4 body parts at once) burns once: 100 -> 75",
		humanoid.Health == 75 and Mock.count("Ouch! Presenter got burned") == 1)

	Mock.advance(0.5)
	Mock.stepOn(w.lava2, character)
	Mock.check("half a second later, on a different lava part: still 75", humanoid.Health == 75)

	Mock.advance(0.6)
	Mock.stepOn(w.lava1, character)
	Mock.check("after the 1 s cooldown: burns again, 75 -> 50", humanoid.Health == 50)

	-- Stay in the lava: a touch every 0.1 s for 3 more seconds.
	for _ = 1, 30 do
		Mock.advance(0.1)
		Mock.stepOn(w.lava1, character)
	end
	Mock.check("staying in: about one burn per second until dead (4 burns in all)",
		humanoid.Health == 0 and Mock.count("Ouch! Presenter got burned") == 4)

	Mock.advance(2)
	Mock.stepOn(w.lava1, character)
	Mock.check("a dead character is not burned again", Mock.count("Ouch! Presenter got burned") == 4)

	Mock.touch(w.ball, w.lava1)
	Mock.check("a loose ball in the lava: nothing happens, no error", #Mock.errors == 0)
end

Mock.section("HazardScript: each character has its own cooldown")
do
	local w = world()
	local _, alex = Mock.addPlayer("Alex")
	local _, sam = Mock.addPlayer("Sam")
	Mock.runScript(SCRIPTS.HazardScript, "HazardScript", w.serverScripts)
	Mock.stepOn(w.lava1, alex)
	Mock.stepOn(w.lava1, sam)
	Mock.check("two players stepping in at the same moment both lose 25",
		alex.Humanoid.Health == 75 and sam.Humanoid.Health == 75)
end

Mock.section("HazardScript: meteors")
do
	local w = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.HazardScript, "HazardScript", w.serverScripts)
	Mock.check("first meteor exists as soon as the script starts", #meteors() == 1)

	local first = meteors()[1]
	local offset = first.Position - w.zone.Position
	Mock.check("it is a 3-stud neon ball", first.Shape == Enum.PartType.Ball
		and first.Size == Vector3.new(3, 3, 3) and first.Material == Enum.Material.Neon)
	Mock.check("it starts 40 studs above the zone, inside the zone's edges",
		offset.Y == 40 and math.abs(offset.X) <= 6 and math.abs(offset.Z) <= 15)

	Mock.advance(3.1)
	Mock.check("one every 1.5 s: three by 3.1 s", #meteors() == 3)

	Mock.touch(meteors()[2], character.Head)
	Mock.check("a meteor that hits the player burns once: 100 -> 75", character.Humanoid.Health == 75)
	Mock.stepOn(w.lava1, character)
	Mock.check("lava straight after a meteor hit: same cooldown, still 75", character.Humanoid.Health == 75)

	Mock.touch(meteors()[1], w.lava1)
	Mock.touch(meteors()[1], meteors()[2])
	Mock.check("meteor on lava, meteor on meteor: nothing happens, no error", #Mock.errors == 0)

	-- Meteors must not pile up: lifetime 6 s, one every 1.5 s, so never more than 5.
	local most = 0
	local positions = {}
	for _ = 1, 600 do
		Mock.advance(0.1)
		most = math.max(most, #meteors())
		for _, meteor in meteors() do
			positions[tostring(meteor.Position)] = true
		end
	end
	local different = 0
	for _ in positions do
		different += 1
	end
	Mock.check("over 60 s the number of meteors never passes 5 (clean-up works)", most <= 5 and most >= 4)
	Mock.check("the first meteor was removed and its parent is nil", first.Parent == nil)
	Mock.check("meteors land in many different places (more than 10 seen)", different > 10)
	Mock.check("no errors in 60 s", #Mock.errors == 0)
end

Mock.section("CheckpointScript")
do
	local w = world()
	local early = Mock.addPlayer("EarlyBird") -- joined before the script started
	Mock.runScript(SCRIPTS.CheckpointScript, "CheckpointScript", w.serverScripts)
	local player, character = Mock.addPlayer("Presenter") -- joined after
	Mock.check("a player who joined before the script still gets Start", early.RespawnLocation == w.start)
	Mock.check("a player who joins later gets Start", player.RespawnLocation == w.start)

	Mock.touch(w.ball, w.checkpoint1)
	Mock.touch(character.Hat.Handle, w.checkpoint1)
	Mock.check("a ball or a hat on a checkpoint: nothing, no error",
		player.RespawnLocation == w.start and #Mock.errors == 0 and #Mock.output == 0)

	Mock.stepOn(w.checkpoint1, character)
	Mock.check("stepping on Checkpoint1 sets it as the respawn point and turns it green",
		player.RespawnLocation == w.checkpoint1 and w.checkpoint1.Color == green)
	Mock.check("the message prints once, not once per body part",
		Mock.count("Presenter reached Checkpoint1") == 1 and #Mock.output == 1)
	Mock.check("the other player's respawn point did not move", early.RespawnLocation == w.start)
	Mock.check("Checkpoint2 is untouched", w.checkpoint2.Color ~= green)

	Mock.stepOn(w.checkpoint2, character)
	Mock.check("Checkpoint2 takes over", player.RespawnLocation == w.checkpoint2
		and Mock.count("Presenter reached Checkpoint2") == 1)

	character.Humanoid.Health = 0
	Mock.stepOn(w.checkpoint1, character)
	Mock.check("a dead character cannot grab a checkpoint", player.RespawnLocation == w.checkpoint2)
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("The catch: a wait is not a debounce (catch_lava_wait_is_not_a_debounce)")
do
	local w = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.catch_lava_wait_is_not_a_debounce, "HazardScript", w.serverScripts)
	Mock.stepOn(w.lava1, character)
	Mock.check("one step (4 body parts at once) burns 4 times: 100 -> 0",
		character.Humanoid.Health == 0 and Mock.count("Ouch! Presenter got burned") == 4)
	Mock.check("it does this with no error at all", #Mock.errors == 0)
end

Mock.section("Second catch: Position instead of the SpawnLocation (catch_checkpoint_position)")
do
	local w = world()
	Mock.runScript(SCRIPTS.catch_checkpoint_position, "CheckpointScript", w.serverScripts)
	local player, character = Mock.addPlayer("Presenter")
	Mock.stepOn(w.checkpoint1, character)
	Mock.check("error on the RespawnLocation line", Mock.sawError("RespawnLocation"))
	Mock.check("one error per body part that touched", #Mock.errors == 4)
	Mock.check("respawn point still Start, checkpoint not green, no 'reached' message",
		player.RespawnLocation == w.start and w.checkpoint1.Color ~= green
		and Mock.count("Presenter reached Checkpoint1") == 0)
end

Mock.finish()
