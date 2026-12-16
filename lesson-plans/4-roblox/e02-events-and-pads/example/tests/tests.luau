-- Checks for S4E02, run by run_tests.py against mock_roblox.luau (not Roblox Studio).
local yellow = Color3.fromRGB(255, 255, 0)

local function world()
	Mock.reset()
	local parts = {
		pad = Mock.part("SpeedPad", workspace, { Anchored = true }),
		ball = Mock.part("TestBall", workspace, { Shape = Enum.PartType.Ball }),
		wall = Mock.part("GhostWall", workspace, { Anchored = true }),
		ghostButton = Mock.part("GhostButton", workspace, { Anchored = true }),
		solidButton = Mock.part("SolidButton", workspace, { Anchored = true }),
	}
	return parts, game:GetService("ServerScriptService")
end

Mock.section("TouchLogger")
do
	local parts = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.TouchLogger, "TouchLogger", parts.pad)
	Mock.check("nothing prints until something touches", #Mock.output == 0)
	Mock.touch(parts.ball, parts.pad)
	Mock.check("the ball's parent is Workspace", Mock.output[1] == "TestBall touched the pad. Its parent is Workspace")
	Mock.stepOn(parts.pad, character)
	Mock.check("one step prints several lines, one per body part", #Mock.output == 5
		and Mock.output[2] == "LeftFoot touched the pad. Its parent is Presenter")
	Mock.touch(character.Hat.Handle, parts.pad)
	Mock.check("a hat's parent is the Accessory, not the character",
		Mock.output[6] == "Handle touched the pad. Its parent is Hat")
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("PadScript")
do
	local parts = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.PadScript, "PadScript", parts.pad)
	Mock.touch(parts.ball, parts.pad)
	Mock.check("ball lands: no error, no Zoom, pad not yellow",
		#Mock.errors == 0 and #Mock.output == 0 and parts.pad.Color ~= yellow)
	Mock.touch(character.Hat.Handle, parts.pad)
	Mock.check("hat touches: ignored, no error", #Mock.errors == 0 and #Mock.output == 0)
	Mock.check("speed is still 16", character.Humanoid.WalkSpeed == 16)
	Mock.stepOn(parts.pad, character)
	Mock.check("player steps on: speed 32, pad yellow", character.Humanoid.WalkSpeed == 32 and parts.pad.Color == yellow)
	Mock.check("first line names the player and the body part",
		Mock.output[1] == "Zoom! Presenter touched the pad with LeftFoot")
	Mock.check("it ran once per body part (4 here), and that did no harm",
		#Mock.output == 4 and character.Humanoid.WalkSpeed == 32)
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("WallScript")
do
	local parts, serverScripts = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.WallScript, "WallScript", serverScripts)
	Mock.check("wall starts solid, nothing printed", parts.wall.CanCollide == true and #Mock.output == 0)
	Mock.touch(parts.ball, parts.ghostButton)
	Mock.check("a ball on the button does nothing", parts.wall.CanCollide == true and #Mock.output == 0)
	Mock.stepOn(parts.ghostButton, character)
	Mock.check("ghost button: see-through and not solid",
		parts.wall.CanCollide == false and parts.wall.Transparency == 0.7)
	Mock.check("printed once per body part", Mock.count("Wall is a ghost") == 4)
	Mock.stepOn(parts.wall, character)
	Mock.check("touching the wall itself changes nothing", parts.wall.CanCollide == false)
	Mock.stepOn(parts.solidButton, character)
	Mock.check("solid button: back to solid", parts.wall.CanCollide == true and parts.wall.Transparency == 0)
	Mock.check("printed 'Wall is solid'", Mock.count("Wall is solid") == 4)
	Mock.check("no errors", #Mock.errors == 0)
end

Mock.section("The catch: no Humanoid check (catch_no_humanoid_check)")
do
	local parts = world()
	local _, character = Mock.addPlayer("Presenter")
	Mock.runScript(SCRIPTS.catch_no_humanoid_check, "PadScript", parts.pad)
	Mock.stepOn(parts.pad, character)
	Mock.check("a foot works: speed 32 and no error", character.Humanoid.WalkSpeed == 32 and #Mock.errors == 0)
	Mock.touch(parts.ball, parts.pad)
	Mock.check("the ball breaks it: Humanoid is not a valid member of Workspace",
		Mock.sawError('Humanoid is not a valid member of Workspace "Workspace"'))
	Mock.touch(character.Hat.Handle, parts.pad)
	Mock.check("a hat breaks it too: Humanoid is not a valid member of Accessory",
		Mock.sawError('Humanoid is not a valid member of Accessory "Hat"'))
	Mock.check("two errors in total", #Mock.errors == 2)
end

Mock.finish()
