# Fixture track (used only by tests/test_verify.py)

## fix-01: The Blinking Brick

### Hook
A brick that blinks.

### The code

**Script `BlinkScript` inside the part:**

```lua
local brick = script.Parent

while true do
    brick.Transparency = 0.5
    task.wait(1)
    brick.Transparency = 0
    task.wait(1)
end
```

### Ask Sprocket
Type this with your grown-up, on their account:

> I am using Roblox Studio. I have a Script inside a Part. Please make the part blink every second using task.wait. Explain each line in simple words.

### Sprocket Slip
Sprocket says: "Put the script in `StarterGui/BlinkScript`."

Sprocket writes:

```lua
while true do
    brick.Transparency = 0.5
    wait(1)
end
```

### Challenge
Something is not closed here.

```lua
while true do
    brick.Transparency = 0.5
```

## fix-02: The Next Lesson

### The code

```lua
print("other lesson")
```
