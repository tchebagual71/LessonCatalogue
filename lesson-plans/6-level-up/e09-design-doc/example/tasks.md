# Harbor Light: task list

Each task is one prompt-and-test session: one request to the AI, one thing to try in
the browser, done or not done. Stop after any task and the game still runs.
Order: riskiest first, playable as early as possible.

## Saturday

### 1. A beam that turns
- Prompt goal: one HTML file, dark canvas, lighthouse at the bottom centre, a
  60-degree cone of light that turns with Left/Right or A/D and stops at the horizon
  on each side.
- Test: hold Left until it stops, hold Right until it stops. The beam never points
  below the horizon and never jumps.

### 2. Three boats from a list
- Prompt goal: boats come from an array of (time, start x, start y, speed) and sail
  in a straight line to the reef line near the bottom. A boat inside the cone is
  drawn bright; outside, dim.
- Test: put one boat straight up, one far left, one far right. Each turns bright only
  when the cone covers it. Then play for two minutes. This is the fun check from the
  design doc: decide now whether to go on.

### 3. Lit time and safe boats
- Prompt goal: each boat adds up the time it has spent in the beam. At 1 second it
  turns green, is safe, and steers to the harbor gap.
- Test: hold the beam on a boat and count "one": it turns green. Flick the beam
  across a boat quickly: it does not.

### 4. Wrecks and losing
- Prompt goal: an unlit boat that reaches the reef becomes a wreck. Show the wreck
  count. At 3 wrecks show a lose screen. R restarts everything.
- Test: do nothing. Three wrecks, lose screen. Press R: count is 0 and boats start
  again from the top of the list.

### 5. The night timer and winning
- Prompt goal: a 90-second timer shown as the sky getting lighter. At 0 with fewer
  than 3 wrecks, show a win screen.
- Test: set the night to 10 seconds, save every boat, see the win screen. Set it back
  to 90.

## Sunday

### 6. A full night of arrivals
- Prompt goal: write the arrival list for 90 seconds: slow and sparse for the first
  20 seconds, two at once by the middle, three from different sides near the end.
- Test: play the whole night twice. Note every moment that felt unfair or boring,
  with its time.

### 7. Tune three numbers
- Prompt goal: no new code. Move beam width, lit time needed and boat speed to named
  constants at the top if they are not already.
- Test: change one number at a time and replay. Stop when I win about one night in
  three.

### 8. One sound, one piece of polish (only if there is time)
- Prompt goal: a short tone when a boat turns safe, a low thud for a wreck, using the
  browser's built-in audio, no files.
- Test: both sounds play once per event, and the game still runs with the sound off.

## Parked (not this weekend)

Narrow-beam mode, weather, boat types, upgrades, better art, phone controls. See "Not in this
version" in the design doc. A parked idea goes here, not into the task list.
