-- THE CATCH, staged. This file is wrong on purpose. Do not keep it in your game.
-- WHERE: Explorer > ServerScriptService > HazardScript (paste over the working code)
-- KIND:  Script
-- WHAT IS WRONG: it tries to make the lava "once per second" with a wait and no switch.
--   Every touch starts its OWN run of the function. A wait at the end of one run does
--   not hold back the other runs. One step onto the lava is several touches at once
--   (both feet, both legs), so several burns land in the same instant.
-- HOW IT LOOKS: step on the lava. "Ouch!" prints several times at once and you lose
--   most or all of your health in one step.
-- THE FIX: a switch that every run can see, turned off before the wait
--   (the "cooling" list in HazardScript.luau).

local lavaFolder = workspace.Lava

local damage = 25

local function onHazardTouched(hit)
	local character = hit.Parent
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	if humanoid and humanoid.Health > 0 then
		humanoid.Health -= damage
		print("Ouch! " .. character.Name .. " got burned")
		task.wait(1) -- "so it can only run once a second". It cannot do that.
	end
end

for _, lava in lavaFolder:GetChildren() do
	lava.Color = Color3.fromRGB(255, 80, 0)
	lava.Material = Enum.Material.Neon
	lava.Touched:Connect(onHazardTouched)
end
