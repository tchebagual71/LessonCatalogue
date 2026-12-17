# Harbor Light: one-page design doc

## Pitch

You are a lighthouse keeper on a moonless night, and every boat you fail to light up
hits the reef.

## Core loop

Swing the beam onto each incoming boat and hold it there for a second so the boat sees
the reef and turns for the harbor, while more boats keep arriving from other
directions.

## Player verbs

- Turn the beam left (Left arrow or A)
- Turn the beam right (Right arrow or D)

## Win and lose

- Win: dawn arrives after 90 seconds with fewer than 3 wrecks.
- Lose: the third boat hits the reef.

## Smallest playable version

- A dark sea, a lighthouse at the bottom centre, a beam drawn as a cone that turns.
- Boats enter from the top and sides and sail in a straight line toward the reef.
- A boat inside the beam counts up "lit time"; at 1 second it turns green and is safe.
- An unlit boat that reaches the reef is a wreck; the wreck count shows on screen.
- A 90-second night timer, a win screen, a lose screen, and R to restart.
- Boat arrivals come from a list of (time, start position, speed), not from chance.

## Not in this version

- A narrow-beam mode with longer reach: a third verb, wait until two verbs are fun.
- Storms, fog and waves: weather is content, and there is no game to put it in yet.
- Different boat types: one boat with one speed range first.
- Upgrades, score multipliers, a shop: nothing to spend on until the loop is proven.
- Sound and art beyond simple shapes: last task, only if Sunday has time left.
- Phone controls: keyboard only this weekend.

## Risks

- Aiming one beam at slow boats may be a chore, not a game. Test: build only the beam
  and three boats from a list, no scoring, and play for two minutes. If I do not want
  a second go, change the idea before building anything else.
- "Is the boat inside the beam" is angle maths, which goes wrong at the edges. Test:
  place boats straight up, far left and far right, and check each lights up only when
  the cone covers it.
- The night may be too easy or impossible. Test: the arrival list is data, so tune it
  by editing numbers, and time one full night.

## Build first

The beam and three boats with no rules at all, to find out in one sitting whether
moving the light onto a boat feels good.

## Done means

A friend can open one HTML file, survive or lose a 90-second night without me
explaining anything, and ask to try again.
