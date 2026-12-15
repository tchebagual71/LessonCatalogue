# Track 04: AI Sidekick Skills

Track key: `ai-basics`. Lessons: ai-01 to ai-10.

Meet Sprocket. Sprocket is a friendly robot sidekick. Sprocket stands in for any AI assistant. Sprocket is fast and helpful. Sprocket is also wrong sometimes. In every lesson Sprocket makes one slip, and you catch it.

This track is not about one AI tool. The skills work with any AI assistant. Each lesson has a tiny Roblox Studio build, so you can test what the AI says with your own eyes.

The big idea of the whole track: **the AI gives ideas. You test them. You decide.**

**Who it is for:** beginners of any age, from about 8 up. Kids, teens and adults who want an AI assistant to help them code without doing their thinking for them. Younger learners use AI with a parent or guardian.

**The AI rule for this track:** AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account.

### A note to parents, guardians and teachers

- AI tools have age limits. A learner who is under the limit does not get their own account. They use the tool on your account, with you sitting next to them.
- Please read what gets typed before it is sent. Lesson ai-07 covers what must never be typed (full name, address, school, passwords, photos).
- You do not need to know how to code. With a younger learner, your job is to ask "how do we check that?" The Output window in Roblox Studio does the checking.
- Every lesson works without an AI tool too. The "Ask Sprocket" prompt can be read aloud and talked about instead.
- AI answers change from day to day. The answer you get will not match the video word for word. That is normal, and it is part of the lesson.

### Studio basics used in every lesson

- **Explorer window**: the list of everything in your game.
- **Properties window**: the settings of the thing you clicked.
- **Output window**: where `print` messages and red errors show up. If you cannot see it, look in the View tab or the Window menu and turn on Output.
- **Play**: the button that starts a test of your game. **Stop** ends the test.
- A new Script starts with one line, `print("Hello world!")`. Delete that line before you type the lesson code.

---

## ai-01: What Is an AI Sidekick?

### Hook

Sprocket can write a script in three seconds. Sprocket has also never seen your game. Not once. So how does it know what to write?

### You will learn

An AI assistant guesses likely words. It can sound very sure and still be wrong, so you always test.

### You will build

A block that turns blue and says hello in the Output window.

### Before you start

- Open Roblox Studio and make a new Baseplate place.
- In the Explorer, hover over **Workspace**, click the **+**, and choose **Part**.
- Rename the part to `MyBlock` (right-click it, choose Rename). Spell it exactly like that, with a big M and a big B.
- In Properties, tick **Anchored**.
- Hover over **ServerScriptService**, click the **+**, choose **Script**. Rename the script to `Hello`.
- Open the Output window.

### The code

```lua
local block = workspace.MyBlock

print("Hello from my game!")
block.Color = Color3.fromRGB(0, 170, 255)
print("MyBlock is now blue.")
```

### The skill

- An AI assistant learned from a huge pile of text. When you ask it something, it predicts which words are likely to come next. That is how it writes.
- This works well a lot of the time. Common code, like `print`, is usually right.
- It does not look things up in your game. A chat assistant only knows what you type or paste into the chat.
- It writes in the same sure voice when it is right and when it is wrong. A sure voice is not proof.
- It is not a person. It is a tool that is very good with words.
- So the rule is: **AI says it, you test it.** The Output window is the judge.
- Weak thinking: "Sprocket said it, so it is true." Strong thinking: "Sprocket said it. Let's press Play and see."

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> I am learning Roblox Studio. I have a Part in Workspace named MyBlock. Write a short Script for ServerScriptService that prints a hello message and turns MyBlock blue. Keep it under 6 lines.

Notice that you told Sprocket the name of the part. Now try it again without the name and see what it guesses.

### Sprocket Slip

You ask: "Write a script that turns my block blue." You do not say the name. Sprocket answers, very sure:

```lua
local block = workspace.Part
block.Color = Color3.fromRGB(0, 170, 255)
```

How to notice it: press Play. The block stays grey. The Output window shows a red error saying that `Part` is not a valid member of Workspace. Sprocket guessed the name `Part`, because new parts are often called that. Your part is called `MyBlock`. Sprocket never saw it.

The correct version:

```lua
local block = workspace.MyBlock
block.Color = Color3.fromRGB(0, 170, 255)
```

### Test it

1. Type the code from "The code" into the `Hello` script.
2. Press Play.
3. Look at the Output window. You should see `Hello from my game!` and then `MyBlock is now blue.`
4. Look at the block. It should be blue.
5. Press Stop.

### Common mistake

Spelling the name a different way, like `myblock` or `My Block`. Names must match exactly, capital letters too. Fix the name in the Explorer or in the script so both are the same.

### Safety and kindness note

Sprocket is not being sneaky when it is wrong, so there is no need to be mad at it; just test and fix.

### Challenge

Play "two truths and a glitch" with a friend or someone at home. Write three lines of code about `MyBlock`. Two are real and one is made up. Can they find the glitch by pressing Play? Hint: the Output window will tell on the fake one.

### Quick quiz

Q: Sprocket sounds very sure. Does that mean the answer is right?
A: No. It sounds sure either way. You find out by testing.

---

## ai-02: The Prompt Recipe: What, Where, How

### Hook

You ask a chef for "food" and you get a bowl of cold beans. You ask for "a cheese pizza, on a plate, hot" and you get pizza. Prompts work the same way.

### You will learn

A good prompt says WHAT you want, WHERE it goes, and HOW you will test it.

### You will build

A pad that turns green when a player steps on it.

### Before you start

- You have done ai-01.
- Add a **Part** to Workspace. Rename it `ColorPad`.
- In Properties, set **Size** to `6, 1, 6` and tick **Anchored**.
- Move the pad close to the spawn point so you can walk to it.
- Hover over `ColorPad`, click the **+**, choose **Script**. The script sits inside the pad.

### The code

```lua
local pad = script.Parent

pad.Touched:Connect(function(hit)
	local humanoid = hit.Parent:FindFirstChild("Humanoid")
	if humanoid then
		pad.Color = Color3.fromRGB(0, 255, 0)
		print("A player touched the pad!")
	end
end)
```

### The skill

- A prompt is what you type to the AI. The AI can only use what is in the prompt. It cannot see what is in your head.
- **WHAT**: say the exact thing that should happen. "Turn green when a player touches it."
- **WHERE**: say where the script goes and what things are called. "A Script inside a Part named ColorPad."
- **HOW**: say how you will check it. "I will press Play and walk onto the pad. It should turn green and print a message."
- Weak prompt: "make my part cool"
- Strong prompt: the one in "Ask Sprocket" below. It has all three parts.
- If the answer is not what you wanted, look at your prompt first. Which of the three parts was missing?
- Bonus: say what level you are. "I am a beginner. Keep it short."

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> WHAT: I want a part to turn green when a player touches it, and print a message.
> WHERE: The code is a Script inside a Part named ColorPad in Workspace, in Roblox Studio.
> HOW: I will press Play, walk onto the pad, and look for the green colour and the message in Output.
> I am a beginner. Keep it under 12 lines.

### Sprocket Slip

You type the weak prompt: "make my part cool". Sprocket answers:

```lua
local part = script.Parent

while true do
	part.CFrame = part.CFrame * CFrame.Angles(0, math.rad(5), 0)
	task.wait(0.03)
end
```

This code runs. It makes the part spin. But you wanted a pad that turns green. Sprocket did not know that, so it picked a "cool" thing by itself.

How to notice it: read the answer before you paste it. Do you see the word `Touched`? Do you see a colour? No. So it is not your idea.

The correct version is the code in "The code" above. You get it by asking with the strong prompt.

### Test it

1. Put the code from "The code" in the script inside `ColorPad`.
2. Press Play.
3. Walk onto the pad.
4. The pad turns green. The Output window shows `A player touched the pad!`
5. The message may show up many times. That is normal. `Touched` fires again and again while your feet move. Lesson ai-06 shows one way to calm it down.

### Common mistake

Putting the script in ServerScriptService instead of inside the pad. Then `script.Parent` is not the pad and you get a red error about `Touched`. Drag the script onto `ColorPad` in the Explorer.

### Safety and kindness note

If the answer is wrong, fix the prompt instead of blaming yourself or Sprocket.

### Challenge

Write a three-part prompt for a pad that turns **red** when touched and prints a different message. Hint: only the WHAT and the HOW need to change.

### Quick quiz

Q: What are the three parts of the prompt recipe?
A: WHAT you want, WHERE it goes, and HOW you will test it.

---

## ai-03: Explain It Like I Am Ten

### Hook

Sprocket gives you a few lines of code. They work. But do you know why? Today you make Sprocket explain, and then you explain it back.

### You will learn

How to ask for a line-by-line explanation, and how to check you understood by saying it in your own words.

### You will build

A ghost block that fades out, vanishes, and comes back.

### Before you start

- You have done ai-02.
- Add a **Part** to Workspace. Rename it `GhostBlock`. Tick **Anchored**.
- Put it near the spawn point where you can see it.
- Add a **Script** inside `GhostBlock`.

### The code

```lua
local block = script.Parent

task.wait(5)
print("Watch the block!")
block.Transparency = 0.5
task.wait(2)
block.Transparency = 1
task.wait(2)
block.Transparency = 0
print("The ghost block is back!")
```

### The skill

- Code you cannot explain is code you cannot fix. So ask for an explanation every time.
- Ask for it line by line. One line of code, one short sentence.
- Say the level you want: "Explain it like I am ten." This works at any age, because it asks for plain words.
- Weak prompt: "what does this do"
- Strong prompt: "Explain this script line by line, one short sentence per line, like I am ten. Here is the script:" and then paste the script.
- Next, **explain it back**. Cover the answer. Tell someone what each line does in your own words. Nobody around? Say it out loud to yourself.
- If you get stuck on a line, ask about just that line: "What does line 5 mean?"
- An explanation can be wrong too. So test the explanation, the same way you test code.

### Ask Sprocket

Paste the script and type this (with a parent or guardian if you are under the AI tool's age limit):

> Explain this Roblox script line by line. One short sentence for each line. Explain it like I am ten. Then ask me one question to check I understood.

### Sprocket Slip

Sprocket explains:

> "`block.Transparency = 1` makes the block fully solid, so you can see it clearly. `block.Transparency = 0` makes it invisible."

That is backwards. And Sprocket says it in a very sure voice.

How to notice it: press Play and watch. When the script reaches `Transparency = 1`, the block vanishes. When it reaches `Transparency = 0`, the block comes back.

The correct version: `Transparency = 0` means solid, you can see all of it. `Transparency = 1` means invisible. `0.5` is in the middle, half see-through.

### Test it

1. Put the code in the script inside `GhostBlock`.
2. Press Play and look at the block.
3. After about 5 seconds, Output shows `Watch the block!` and the block goes half see-through.
4. Two seconds later it vanishes.
5. Two seconds later it is back, and Output shows `The ghost block is back!`

### Common mistake

Writing `task.wait(2000)` because some other tools count in milliseconds. In Roblox, `task.wait` counts in **seconds**. `task.wait(2)` is two seconds.

### Safety and kindness note

Saying "I do not get it yet" is a smart thing to say, to a person or to an AI.

### Challenge

While the block is invisible, try to walk through the spot where it was. What happens? Ask Sprocket to explain why, then test the answer. Hint: look for a property called `CanCollide` in the Properties window.

### Quick quiz

Q: What number makes a part invisible: Transparency 0 or Transparency 1?
A: Transparency 1.

---

## ai-04: Spot the Made-Up Answer

### Hook

Sprocket says there is a magic switch called `Glow`. It sounds real. It sounds great. It does not exist.

### You will learn

How to check that a property or function is real before you trust it.

### You will build

A lantern block that glows using a real property.

### Before you start

- You have done ai-03.
- Add a **Part** to Workspace. Rename it `Lantern`. Tick **Anchored**.
- Add a **Script** inside `Lantern`.
- Make sure you can see the Properties window and the Output window.

### The code

```lua
local lantern = script.Parent

lantern.Material = Enum.Material.Neon
lantern.Color = Color3.fromRGB(255, 200, 0)
print("The lantern is glowing!")
```

### The skill

- AI assistants sometimes invent things. They write a property or a function that sounds right but is not real. They do it in the same sure voice as always.
- This happens because the AI predicts likely words. `Glow` is a very likely word for a glowing part. Likely is not the same as real.
- **Check 1, the Properties window.** Click the part. Read the list. Is there a `Glow` box? No. Is there a `Material` box? Yes.
- **Check 2, autocomplete.** In the script, type `lantern.` and stop after the dot. Studio shows a list of real names. If the name is not in the list, be careful.
- **Check 3, the Output window.** Press Play. A made-up property gives a red error that says the name is not a valid member.
- **Check 4, the official documentation.** Look the name up in the official Roblox creator docs. If the docs do not have it, it is not real.
- Weak thinking: "It looks like real code, so it is real." Strong thinking: "New word. Let me check it."
- You can also ask Sprocket: "Are you sure that property exists? How can I check?" That helps sometimes. It is not proof. The four checks are the proof.

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> I have a Part named Lantern in Roblox Studio with a Script inside it. I want the part to look like it glows. Which real Part property should I change? Tell me where I can see that property in Studio so I can check it exists.

### Sprocket Slip

Sprocket writes:

```lua
local lantern = script.Parent
lantern.Glow = true
```

And adds: "This turns on the built-in glow effect."

How to notice it: click `Lantern` and read the Properties window. There is no `Glow`. Press Play and the Output window shows a red error saying `Glow` is not a valid member of the part. A Part has no property called `Glow`.

The correct version uses a real property, `Material`, set to the real material `Neon`:

```lua
local lantern = script.Parent
lantern.Material = Enum.Material.Neon
```

### Test it

1. Put the code from "The code" in the script inside `Lantern`.
2. Press Play.
3. The lantern turns bright yellow-orange and looks lit up.
4. Output shows `The lantern is glowing!`
5. Press Stop. Now try the slip version on purpose and read the red error.

### Common mistake

Writing `Enum.Material.neon` with a small n. Names in Roblox care about capital letters. It is `Neon`.

### Safety and kindness note

When you look things up, use the official docs, not random websites.

### Challenge

Make the lantern light up the floor around it. Hint: there is a real object called `PointLight`. You can make one with `Instance.new("PointLight")` and then set its `Parent`. Check in Studio that `PointLight` is real before you use it.

### Quick quiz

Q: Name two ways to check that a property is real.
A: Any two of: the Properties window, autocomplete, the Output window, the official docs.

---

## ai-05: Debugging Together

### Hook

"It does not work!" is the least helpful thing you can tell a helper. A doctor needs to know where it hurts. So does Sprocket.

### You will learn

How to report a bug: copy the exact red error, say what you expected, and say what happened.

### You will build

A speed pad that makes your character run faster.

### Before you start

- You have done ai-04.
- Add a **Part** to Workspace. Rename it `SpeedPad`. Set **Size** to `6, 1, 6`. Tick **Anchored**.
- Move it close to the spawn point.
- Add a **Script** inside `SpeedPad`.
- Open the Output window.

### The code

```lua
local pad = script.Parent

pad.Touched:Connect(function(hit)
	local humanoid = hit.Parent:FindFirstChild("Humanoid")
	if humanoid then
		humanoid.WalkSpeed = 32
		print("Speed boost!")
	end
end)
```

### The skill

- A red line in Output is not a telling-off. It is a clue. It tells you what went wrong and on which line.
- Click the red error in Output. Studio jumps to the line with the problem.
- Copy the error **exactly**. Do not retell it in your own words. Small words in it matter.
- A good bug report has four things: the code, the exact error, what you expected, what happened.
- Weak report: "it doesn't work, fix it"
- Strong report: "Here is my script. I expected to run faster when I step on the pad. Nothing changed. Output shows this red error: (paste the error). It points to line 5."
- No red error at all? Say that too. "There is no error, but nothing happens" is a useful clue.
- After the fix, test again. A fix is only a fix when you have seen it work.

### Ask Sprocket

Paste your script and type this (with a parent or guardian if you are under the AI tool's age limit):

> This is a Script inside a Part named SpeedPad in Roblox Studio.
> I expected: when my character steps on the pad, I run faster.
> What happened: my speed did not change.
> The Output window shows this red error: (paste the exact error here)
> Tell me which line is wrong and why, in simple words.

### Sprocket Slip

The first script Sprocket gave you was this:

```lua
local pad = script.Parent

pad.Touched:Connect(function(hit)
	local humanoid = hit:FindFirstChild("Humanoid")
	humanoid.WalkSpeed = 32
end)
```

How to notice it: press Play and step on the pad. You do not speed up. Output shows a red error about trying to index nil with `WalkSpeed`, and it points to line 5.

What went wrong: `hit` is the thing that touched the pad, like a foot. The Humanoid is not inside the foot. It is inside the whole character, which is `hit.Parent`. So `hit:FindFirstChild("Humanoid")` finds nothing. Nothing is called `nil`. You cannot set `WalkSpeed` on nothing.

The correct version looks in `hit.Parent`, and checks that it found something before using it. That is the code in "The code" above.

### Test it

1. Put the slip version in the script first. Press Play. Step on the pad. Read the red error. Click it. Press Stop.
2. Now put in the code from "The code".
3. Press Play. Walk around first to feel the normal speed.
4. Step on the pad. Output shows `Speed boost!`
5. Walk again. You are about twice as fast. The normal speed is 16 and the pad sets it to 32.

### Common mistake

Typing `Walkspeed` or `walkSpeed`. The real name is `WalkSpeed`, with a big W and a big S. The wrong spelling gives a red "not a valid member" error.

### Safety and kindness note

Everybody's code has bugs, so be as kind to yourself about them as you would be to a friend.

### Challenge

Make a second pad named `SlowPad` that sets the speed back to normal. Hint: you already know the normal number from "Test it".

### Quick quiz

Q: What four things go in a good bug report?
A: The code, the exact error, what you expected, and what happened.

---

## ai-06: Small Steps Beat Giant Asks

### Hook

"Sprocket, build me a whole castle game with dragons and a shop." Sprocket writes 200 lines. Something is broken. Where? Nobody knows.

### You will learn

Ask for one small piece, test it, then ask for the next piece.

### You will build

A door that opens when you touch it and closes again two seconds later.

### Before you start

- You have done ai-05.
- Add a **Part** to Workspace. Rename it `Door`. Set **Size** to `6, 8, 1`. Tick **Anchored**.
- Stand it up near the spawn point like a wall you can walk into.
- Add a **Script** inside `Door`.

### The code

```lua
local door = script.Parent
local isOpen = false

door.Touched:Connect(function(hit)
	local humanoid = hit.Parent:FindFirstChild("Humanoid")
	if humanoid and not isOpen then
		isOpen = true
		door.Transparency = 0.7
		door.CanCollide = false
		print("Door open")
		task.wait(2)
		door.Transparency = 0
		door.CanCollide = true
		print("Door closed")
		isOpen = false
	end
end)
```

### The skill

- A giant ask gives a giant answer. A giant answer has more places for a mistake to hide.
- A small ask gives a small answer. If it breaks, you know where to look: the piece you just added.
- Build this door in four small steps. Test after each one.
  1. Print `Door open` when a player touches the door.
  2. Make the door see-through and let the player walk through it.
  3. Wait two seconds, then close the door again.
  4. Add `isOpen` so the door does not start opening again while it is already open.
- Weak prompt: "Make a full door system with keys, sounds, and animations."
- Strong prompt: "Step 1 only: print 'Door open' when a player touches the Part named Door. I will test it before we go on."
- Tell Sprocket when a step worked: "Step 1 works. Now step 2." Paste your script as it is now, so Sprocket adds to your code and does not start over.
- If a step breaks, do not go on. Fix that step first.

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> I am building a door in Roblox Studio in small steps. The Script is inside a Part named Door.
> Step 1 only: when a player touches the door, print "Door open".
> Do not add anything else yet. I will test this and then ask for step 2.

### Sprocket Slip

At step 3 you ask for a two second wait. Sprocket writes:

```lua
		wait(2)
```

This is a sneaky slip, because it still runs. There is no red error. But `wait` is the old way. Roblox replaced it with `task.wait`, and the old one is marked as outdated in the official docs. AI assistants learned from lots of old code, so the old way often slips out.

How to notice it: you know the rule from this series. Waiting is always `task.wait`. Read each new line before you keep it.

The correct version:

```lua
		task.wait(2)
```

### Test it

1. Put the code from "The code" in the script inside `Door`.
2. Press Play. Walk into the door.
3. The door goes see-through. Output shows `Door open`. You can walk through it.
4. Two seconds later the door is solid again. Output shows `Door closed`.
5. Touch it again. It opens again.

### Common mistake

Asking for step 2 without pasting your current script. Then Sprocket may write a brand new script that does not match yours. Always paste what you have now.

### Safety and kindness note

Going slowly is not being slow; it is how careful builders work.

### Challenge

Add a step 5 by yourself: make the door turn green while it is open and back to its first colour when it closes. Hint: save the first colour in a variable at the top, before anything changes it.

### Quick quiz

Q: Why are small steps better than one giant ask?
A: If something breaks, you know it is in the small piece you just added.

---

## ai-07: Keep It Private

### Hook

Sprocket is friendly. Sprocket is still not the place for your secrets. Today you learn what goes in the chat and what stays out.

### You will learn

What is safe to share with an AI assistant, and what you never type.

### You will build

A welcome message for your game that uses a made-up creator nickname.

### Before you start

- You have done ai-06.
- Make up a creator nickname. It must not have your real name, your age, or your town in it. The lesson uses `CaptainPixel`. Pick your own.
- Add a **Script** to **ServerScriptService**. Rename it `Welcome`.

### The code

```lua
local nickname = "CaptainPixel"
local gameName = "Sky Jumpers"

print("Welcome to " .. gameName .. "!")
print("Made by " .. nickname)
```

### The skill

- What you type into an AI assistant is sent to the company that runs it. It may be saved. Different tools have different rules. They are in the tool's settings and privacy pages. A parent or guardian can help you read them.
- So the safe plan is simple: do not type private things in the first place.
- **Never type:** your full name, your address, your school, your phone number, your birthday, passwords, or photos of you or your family.
- **Ask first:** account names, anything about other people, anything you are not sure about. Ask a parent, guardian or another adult you trust. If there is nobody to ask, leave it out.
- **Fine to share:** your code, the red error message, what you expected, the names of things in your game, your made-up nickname.
- Check before you paste. Read your code. Is there a real name in a comment or in a message? Swap it for the nickname first.
- Weak prompt: one that tells Sprocket your real first and last name and your school so it can put them on a sign.
- Strong prompt: "Make a welcome message for my game. Use the creator nickname CaptainPixel."
- If any chat, AI or not, asks for private things, stop and tell a parent, guardian or another adult you trust.

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> Write a 4 line Roblox Script for ServerScriptService. It should print "Welcome to Sky Jumpers!" and then "Made by CaptainPixel". Put the game name and the nickname in variables at the top.

### Sprocket Slip

You ask Sprocket: "Is it safe to tell you my real name and my school?" Sprocket answers:

> "Yes! I forget everything the moment you close this chat, so nothing you tell me is ever saved."

That sounds comforting. But Sprocket cannot promise that. An AI assistant often does not know how the service around it stores chats. Many tools do save chats. Some can remember things for later. The real rules are in the tool's settings and privacy pages, not in the chat.

How to notice it: this is a claim you cannot test by pressing Play. When you cannot test a claim, and it is about your safety, you do not trust it. You check the tool's settings and privacy pages, or ask a parent or guardian to check them with you.

The correct version: "What you type may be saved. Your grown-up can check the settings. Either way, we do not type private things."

### Test it

1. Put the code in the `Welcome` script. Use your own made-up nickname and game name.
2. Press Play.
3. Output shows `Welcome to Sky Jumpers!` and then `Made by CaptainPixel` (with your own words in place of those).
4. Now do the privacy check: read every line of your script out loud. Is there anything real about you in it? There should be nothing.

### Common mistake

Forgetting a space inside the quotes, so you get `Welcome toSky Jumpers!`. The `..` glues text together exactly as it is. Put the space inside the quotes: `"Welcome to "`.

### Safety and kindness note

Other people's private things are private too, so never type a friend's name, photo, or secrets either.

### Challenge

Play "share or stop" with a friend or someone at home. They read out ten things (a red error, your street, your script, your password, your nickname, and so on). You shout "share" or "stop" for each. Hint: if you have to think hard about it, the answer is "ask first".

### Quick quiz

Q: Is it fine to paste your code and your error message into an AI assistant?
A: Yes, as long as there is nothing private in them, like a real name or a password.

---

## ai-08: You Are the Boss

### Hook

Sprocket has an idea. Then another. Then nine more. Whose game is this again? Yours.

### You will learn

The AI gives ideas and you decide. You can say "no, simpler."

### You will build

A coin that disappears when a player collects it.

### Before you start

- You have done ai-07.
- Add a **Part** to Workspace. Rename it `Coin`. Tick **Anchored**.
- In Properties, set **Shape** to `Cylinder` if you like, and pick a yellow **Color**. The shape is just for looks.
- Put it near the spawn point.
- Add a **Script** inside `Coin`.

### The code

```lua
local coin = script.Parent

coin.Touched:Connect(function(hit)
	local humanoid = hit.Parent:FindFirstChild("Humanoid")
	if humanoid then
		print("Coin collected!")
		coin:Destroy()
	end
end)
```

### The skill

- It is your game. You make the design choices: what it is about, how it feels, how hard it is.
- An AI assistant often adds extra things you did not ask for. It is trying to be helpful. Extra is not always better.
- Read every line of an answer. For each line ask: "Did I ask for this?"
- You are allowed to say no. Useful sentences: "No, simpler." "Remove that part." "Only do what I asked." "Give me two choices and I will pick."
- Weak reply: pasting everything in because Sprocket wrote it.
- Strong reply: "I only want the coin to print a message and disappear. Take out the speed change."
- Ask for choices, not orders. "Give me three ideas for what the coin could do. Short list. I will choose one."
- If you do not understand a line, it does not go in your game yet. Ask about it first (lesson ai-03).

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> I am making a calm coin collecting game in Roblox Studio. The Script is inside a Part named Coin.
> When a player touches the coin, print "Coin collected!" and remove the coin.
> Only do those two things. Do not add anything extra.

### Sprocket Slip

You ask for a coin that prints a message and disappears. Sprocket writes this, and says "I also made it more exciting!":

```lua
local coin = script.Parent

coin.Touched:Connect(function(hit)
	local humanoid = hit.Parent:FindFirstChild("Humanoid")
	if humanoid then
		print("Coin collected!")
		humanoid.WalkSpeed = 50
		coin:Destroy()
	end
end)
```

How to notice it: read line by line and ask "did I ask for this?" Line 7 changes your speed. You did not ask for that. If you press Play and grab the coin, your character zooms around about three times faster than normal. That does not fit a calm game.

The code is not broken. It is just not your choice. You are the boss, so you say: "No, simpler. Remove the speed change."

The correct version is the code in "The code" above, with no `WalkSpeed` line.

### Test it

1. Put the code from "The code" in the script inside `Coin`.
2. Press Play. Walk into the coin.
3. Output shows `Coin collected!` and the coin is gone.
4. Walk around. Your speed is the same as before.
5. Press Stop. The coin is back, because Stop puts your place back the way it was before the test.

### Common mistake

Writing `coin.Destroy()` with a dot. It needs a colon: `coin:Destroy()`. With a dot you get a red error.

### Safety and kindness note

Being the boss of your game also means listening to friends' ideas kindly, even when you say no.

### Challenge

Ask Sprocket for three ideas for what could happen when the coin is collected. Pick one, or pick none. Then tell someone why you chose that. Hint: the best pick is the one that fits your game, not the fanciest one.

### Quick quiz

Q: Sprocket adds something you did not ask for. What can you do?
A: Say "no, remove that" and keep only what you asked for.

---

## ai-09: Honest Work

### Hook

Sprocket says, "I tested this and it works perfectly." Really, Sprocket? In whose Studio?

### You will learn

When AI help is fine, when it is cheating, and how to say what you got help with.

### You will build

A credits list for your game that honestly says who did what.

### Before you start

- You have done ai-08.
- Add a **Script** to **ServerScriptService**. Rename it `Credits`.
- Think about your game so far. Which parts did you do alone? Which parts did you get help with?

### The code

```lua
local credits = {
	"Game idea: me",
	"Level building: me",
	"Coin script: me, with help from an AI assistant",
	"Testing: me and my grown-up",
}

print("--- CREDITS ---")
for i = 1, #credits do
	print(i .. ". " .. credits[i])
end
```

### The skill

- Getting help is normal. Builders use books, videos, friends, teachers, and AI. Being honest means saying so.
- **Usually fine:** asking for an explanation, getting unstuck on a bug, asking for ideas, checking your own work.
- **Cheating:** handing in AI work as if you did it alone, when the job was to do it yourself. Also using AI when the teacher, club, or contest said not to.
- Not sure? Ask the person who set the task. "Am I allowed to use an AI assistant for this?" Asking first is always okay.
- Say what you got help with. One line is enough: "I wrote the door script. An AI assistant helped me fix one bug."
- Weak credit: "I made everything myself" (when that is not true).
- Strong credit: "Idea and building: me. Coin script: me, with help from an AI assistant."
- Honesty goes both ways. If Sprocket says "I tested it", that is not proof. Only your own test in your own Studio counts.
- A good check for yourself: "Could I explain this to someone?" If yes, it is yours to be proud of.

### Ask Sprocket

Type this (with a parent or guardian if you are under the AI tool's age limit):

> I made a small Roblox game. I did the idea and the building myself. An AI assistant helped me fix a bug in my coin script. Help me write one honest sentence that says what I did and what I got help with.

### Sprocket Slip

You ask Sprocket for the loop that prints the credits. Sprocket writes this and adds, "I tested this and it works perfectly":

```lua
print("--- CREDITS ---")
for i = 0, #credits do
	print(i .. ". " .. credits[i])
end
```

Two slips in one. First, Sprocket did not run this in your Studio. A chat assistant writing code has not pressed your Play button. "I tested it" is just likely-sounding words.

Second, the loop starts at 0. In many coding languages, lists start at 0. In Luau, lists start at **1**. There is nothing at spot 0, so `credits[0]` is `nil`.

How to notice it: press Play. Output shows `--- CREDITS ---` and then a red error about joining text with nil. No credits are printed.

The correct version starts the loop at 1:

```lua
for i = 1, #credits do
	print(i .. ". " .. credits[i])
end
```

### Test it

1. Put the code from "The code" in the `Credits` script. Change the lines so they are true for you.
2. Press Play.
3. Output shows `--- CREDITS ---` and then four numbered lines, from `1.` to `4.`
4. Read them out loud. Is every line true? If not, fix it.

### Common mistake

Forgetting a comma between two lines of the list. Studio draws a red squiggle and the script will not run. Each line of text in the list ends with a comma.

### Safety and kindness note

Giving credit to helpers, human or not, makes people trust your work more, not less.

### Challenge

Add a fifth line to your credits for something a friend or family member helped with, like testing or a name idea. Do you need to change the loop? Hint: look at what `#credits` means.

### Quick quiz

Q: Sprocket says "I tested this code." Is that enough?
A: No. You test it yourself in your own Studio.

---

## ai-10: Train Your Own Brain

### Hook

If Sprocket lifts the weights for you, who gets the muscles? Today you lift first.

### You will learn

Try by yourself for five minutes first, then ask, then rewrite the answer from memory.

### You will build

A launch pad that counts down from 5 and then lights up.

### Before you start

- You have done ai-09.
- Add a **Part** to Workspace. Rename it `LaunchPad`. Set **Size** to `6, 1, 6`. Tick **Anchored**.
- Add a **Script** inside `LaunchPad`.
- Get a timer, and a piece of paper and a pencil.

### The code

```lua
local pad = script.Parent

task.wait(5)
for i = 5, 1, -1 do
	print(i)
	task.wait(1)
end
pad.Color = Color3.fromRGB(255, 80, 0)
print("Blast off!")
```

### The skill

- Your brain grows when it has to work a little. If the AI does all the work, your brain misses the practice.
- **Step 1, try first.** Set a timer for five minutes. Write what you can, even if it is wrong. Even just plain words: "count 5, 4, 3, 2, 1, then change colour."
- **Step 2, then ask.** Show Sprocket your try. Ask for a hint before you ask for the answer.
- **Step 3, rewrite from memory.** Read the answer. Close it. Type the script again without looking. Peek only when you are truly stuck.
- Weak prompt: "Write a countdown script for me."
- Strong prompt: "Here is my try at a countdown. It does not count down yet. Give me one hint, not the full answer."
- Trying first also makes you a better slip-catcher. If you have thought about the problem, wrong answers look wrong.
- You are not racing anyone. Five minutes of trying beats five seconds of pasting.

### Ask Sprocket

Do your five-minute try first. Then paste your try and type this (with a parent or guardian if you are under the AI tool's age limit):

> I am learning loops in Roblox Luau. I want to print 5, 4, 3, 2, 1 with one second between each number. Here is my try. Give me one hint to fix it. Do not give me the full answer yet.

### Sprocket Slip

You ask for the countdown loop. Sprocket writes:

```lua
for i = 5, 1 do
	print(i)
	task.wait(1)
end
print("Blast off!")
```

And says: "This counts down from 5 to 1."

It does not. A `for` loop counts **up** by 1 unless you tell it something else. Starting at 5 and counting up, it is already past 1. So the loop never runs, not even once.

How to notice it: press Play. Output shows `Blast off!` and no numbers. There is no red error. If you tried first on paper, you already knew that counting backwards needs something special.

The correct version adds a third number, `-1`, which means "go down by one each time":

```lua
for i = 5, 1, -1 do
	print(i)
	task.wait(1)
end
print("Blast off!")
```

### Test it

1. Put the code from "The code" in the script inside `LaunchPad`.
2. Press Play and watch the Output window.
3. After about 5 seconds, the numbers `5`, `4`, `3`, `2`, `1` show up, one each second.
4. Then the pad turns orange and Output shows `Blast off!`
5. Press Stop. Now close the lesson and type the script again from memory. Test it again.

### Common mistake

Writing `for i = 1, 5, -1 do`. That starts at 1 and tries to go down to 5, so it never runs. To count down, the big number goes first.

### Safety and kindness note

Mistakes during your five-minute try are how you learn, so nobody should laugh at them, including you.

### Challenge

Make the pad flash: change its colour on every number of the countdown, not just at the end. Try for five minutes before you ask Sprocket. Hint: the colour line can go inside the loop.

### Quick quiz

Q: What are the three steps of "train your own brain"?
A: Try first, then ask, then rewrite it from memory.

---

## Verification notes

Honest status: none of these scripts were run in Roblox Studio while writing this track. No Studio and no Luau interpreter were available. Every script was read line by line by hand. Nothing was looked up online during writing; the API facts come from working knowledge of current Luau. Please run each lesson once before filming. Things to test first:

1. **Red error wording.** The lessons describe errors and do not quote them in full. Expected on screen: ai-01 `Part is not a valid member of Workspace "Workspace"`; ai-04 `Glow is not a valid member of Part "Workspace.Lantern"`; ai-05 `attempt to index nil with 'WalkSpeed'`; ai-09 `attempt to concatenate string with nil`. Confirm the exact text on camera before quoting any of it in a script or caption.
2. **ai-01 slip.** It relies on there being no object named `Part` in Workspace. The standard Baseplate template has none, but a leftover unrenamed part would make the slip code run with no error.
3. **ai-04 checks.** `Glow` is not a Part property, and `Material = Enum.Material.Neon` is. Autocomplete after typing `lantern.` should list real members because Studio knows the type of `script.Parent`, but confirm that on the current Studio version. The Properties window check is the reliable one.
4. **ai-06 `wait` slip.** `wait(2)` still runs, so there is no error to show. The lesson says the docs mark it as outdated in favour of `task.wait`. Whether Studio's script editor underlines `wait` with a warning has not been checked, so the lesson does not claim it does. Worth a look, since an on-screen warning would be a nice visual.
5. **ai-06 door.** Confirm `Touched` still fires while `CanCollide` is false (it should, since `CanTouch` stays on) and see what happens if the player is standing in the doorway when it closes. Expect the character to be pushed out.
6. **ai-08 coin.** `Coin collected!` may print more than once if several body parts touch in the same moment. Destroying twice is harmless. Check how it looks in Output.
7. **ai-05 line number.** The slip script puts the failing line on line 5 only if it is typed exactly as shown, blank line included.
8. **Touched spam (ai-02, ai-05).** The print repeats while the player stands on the pad. Output may group the repeats with a counter. The lessons say this is normal.
9. **ai-03 and ai-10 timing.** Both scripts start with `task.wait(5)` so the character has time to load. On a slow machine the first change might still be missed; raise the number if so.
10. **Studio menus.** The Studio layout has changed over time. The lessons say Output is "in the View tab or the Window menu". Match the wording to the version on screen. Same for the `+` button in Explorer, the Rename action, and the default `print("Hello world!")` line in a new Script.
11. **ai-08 Shape.** Setting Shape to Cylinder is optional and only cosmetic. A cylinder lies on its side by default; rotate it or skip it.
12. **Claims about AI.** These are meant to be true of AI assistants in general: predicts likely text, can sound sure and be wrong, a chat assistant only knows what is put in the chat, typed text goes to the provider and may be saved depending on the tool. Some tools can be connected to files or to Studio itself. If the tool used on camera can see the project, the ai-01 line "it has not seen your game" needs a spoken caveat.
13. **ai-07 slip.** The "I forget everything" claim is a realistic thing for an assistant to say, and it is not something an assistant can promise. The lesson does not say what any particular tool stores. Keep it that way on camera.
14. **Live AI answers will differ.** The Sprocket Slips are scripted. A real assistant may not make the same mistake on the day. Film the slips as written, not as live prompts.
