# The prompt sequence: an AI as a thinking partner, not a ghostwriter

Use these in order, in one conversation. Your answers are the design; the AI's job is
to ask, push back and tidy. Replace the text in [brackets].

## The prompt that causes the problem (do not use; shown in the episode)

> Write me a game design document for a lighthouse game.

You get `staged-inflated-doc.md`: features you never asked for, nothing cut, nothing
you decided.

## P1. Interview me

> I have an idea for a small game and one weekend to build it: [two sentences about
> the idea]. Interview me to turn it into a one-page design. Rules: ask one question at
> a time and wait for my answer. Do not suggest features or answer for me. If my answer
> is vague, ask me to be specific. Cover, in this order: what the player does every few
> seconds; the buttons they press; how they win; how they lose; what pushes back at
> them; what I am most excited about; how much time I really have. Stop after about
> eight questions and tell me you are done.

## P2. Write it down, my words only

> Fill in this one-page template using only what I told you. Do not add any feature,
> mechanic or goal I did not say. The core loop must be one sentence. Where I gave no
> answer, write OPEN and the question I still need to answer. Keep the whole page
> under 450 words.
>
> [paste template.md]

## P3. Challenge my scope

> Now be the person who has to build this by Sunday evening and does not want to fail.
> Go through every item in "Smallest playable version" and every other feature I
> mentioned. For each one say KEEP or CUT and give the reason in one line. A feature
> stays only if the game cannot be played from start to finish without it. You must
> cut at least half. Do not add anything. Then show the two lists: "Smallest playable
> version" (6 items at most) and "Not in this version".

## P4. Find the riskiest assumption

> What is the single assumption in this design that, if it is wrong, makes the rest of
> the work pointless? Do not reassure me. Name it, say why it might be false, and
> describe the cheapest thing I could build and try in under an hour to find out. Then
> give up to two smaller risks the same way.

## P5. Turn it into tasks, and say what to build first

> Turn the smallest playable version into a task list. Each task must be one
> prompt-and-test session: one request I could give an AI coding assistant, and one
> test I can do by hand in the browser in under two minutes, with a result that is
> either done or not done. Order the tasks so the riskiest assumption is tested first
> and the game is playable as early as possible. After every task the game must still
> run. 8 tasks at most; anything that does not fit goes under "Parked". For each task
> give: "Prompt goal" and "Test". Do not write any code. End with one sentence: what I
> build first and what I will know afterwards.

## P6. The agreement test (use any time the AI has agreed with you three times running)

> I am thinking of adding [a feature you suspect is too much, for example online
> co-op]. Before you answer: give me the strongest argument against adding it this
> weekend, what it would cost in tasks, and what I would have to cut to make room.
> Then tell me whether you would add it.
