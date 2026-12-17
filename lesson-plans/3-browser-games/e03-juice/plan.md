# S3E03: Sound and juice

## At a glance

- **Promise:** you can make a working game feel good with sound, sparks, shake and a
  pause key, without a single asset file, and you know why a browser stays silent
  until the first click.
- **You build:** Star Catcher with sound made in code, a burst of sparks on every
  catch, a screen shake on every miss, pause and mute.
- **Runtime target:** 12-14 minutes.
- **Viewer needs:** a web browser and any text editor. The game from S3E02, or start
  from that episode's `example/star-catcher.html`. Speakers or headphones.
- **Working titles:**
  - Game juice: sound, sparks and screen shake in one file
  - Same game, same rules. Why does this one feel better?
  - Why your browser game has no sound (and the two-line fix)
- **Thumbnail idea:** the basket mid-catch with a burst of sparks, the whole frame
  slightly tilted, a crossed-out speaker icon in the corner. Words: "NO SOUND?".

## Why this is worth an episode

The skill is feel: feedback that tells the player what just happened without changing
a single rule. It is also the first time the browser itself pushes back. Sound is
blocked until the person interacts with the page, and code that ignores that works on
one machine and is silent on another. Learning to ask "what is the browser's state
right now?" and to print it is a debugging habit that reaches well beyond games.

## New to you?

- **Juice.** Game makers' word for effects that respond to what the player does:
  sounds, sparks, shake, flashes. None of it changes the rules or the score. A good
  check: play with the effects off and on and confirm the score is the same.
- **Web Audio API.** The browser's built-in sound system. You build a small chain of
  "nodes" and sound flows through it: a source, something that shapes it, the
  speakers. No files needed.
- **AudioContext.** The object that owns the chain and the audio clock. You make one
  for the whole game. `audioCtx.state` is `'running'` or `'suspended'`.
  `audioCtx.currentTime` is its clock in seconds; it only advances while running.
- **Oscillator.** A source node that makes a steady tone at a frequency in hertz. 440
  is the A above middle C; double the number and you go up an octave. Its `type` is
  the wave shape: `sine` is pure, `triangle` soft, `square` and `sawtooth` buzzy.
  An oscillator can be started once. Every note needs a new one, and they are cheap.
- **Gain node.** A volume knob in the chain. Ramping it up over 10 milliseconds and
  down by the end of the note is called an envelope. Without one, each note starts
  and stops with an audible click.
- **Autoplay policy.** Browsers do not let a page make sound until the person has
  clicked, tapped or pressed a key on it. That interaction is called a user gesture.
  An AudioContext created before one starts out suspended. The rule that works
  everywhere: create the context, or call `resume()` on it, inside a key or pointer
  event handler.
- **What Chromium actually does (measured for this plan).** A context created at page
  load is suspended and silent, and the console shows the warning "The AudioContext
  was not allowed to start". Chromium then quietly resumes it the first time a sound
  is started after any gesture. So on Chrome-family desktop browsers the bug half
  hides: anything played before the first gesture is lost or arrives late, everything
  after works. Other browsers are stricter; Safari, including on iPhones, is
  documented as needing `resume()` called from the gesture itself. That part was not
  run here.
- **Particles.** Many tiny short-lived objects, each with a position, a velocity and a
  remaining life. Each frame: move it, pull it down with gravity, shorten its life,
  delete it at zero. Same list-handling as the stars.
- **Screen shake.** While a shake timer is above zero, the whole picture is drawn
  shifted by a few random pixels, with the size fading to nothing. Text is drawn
  after the shift is undone so it stays readable. `ctx.save()` and `ctx.restore()`
  bracket the shift.
- **Reduced motion.** People who get motion sick can set "reduce motion" on their
  device. A page can read that with a media query, and this game turns the shake off
  when it is set. To try it: your system's accessibility settings, or the rendering
  panel in the browser's developer tools.
- **Pause is a mode.** In S3E02 the game had three modes. Pause is a fourth,
  `'paused'`, in which update does nothing. That is the entire feature; the loop keeps
  drawing so the picture stays on screen.
- **Test hook.** `window.__game`, there for testing only. New this time:
  `__game.audio` (the context, a count of notes played, the mute flag),
  `__game.effects`, `__game.togglePause()`.
- **Try off camera first:** in the console of the finished game, before touching the
  page, type `__game.audio.ctx` (it is `null`). Press a key and type
  `__game.audio.ctx.state` (it is `'running'`). Then do the same in
  `example/catch-silent-audio.html` and compare.

## Before you film

- Record the browser's sound. Check your screen recorder captures system audio, do a
  ten-second test and play it back. An episode about sound with no sound is a reshoot.
- Check the reference runs: double-click `example/star-catcher.html`, press Space,
  listen for three rising notes.
- Start the on-camera build from your S3E02 file (or a copy of the S3E02 reference).
- Open the console docked at the bottom and clear it; the warning in segment 5 has to
  be readable. Font at least 18 pt.
- Reload the page before each sound test and do not click it until the plan says to.
  A click on the page is a gesture and changes the result. Clicking in the console is
  not a click on the page.
- If your system has "reduce motion" on, turn it off for filming or the shake will not
  show.
- Have `example/catch-silent-audio.html` open in a second tab for the catch.
- Optional, for you only: the robot tests need Node and the Playwright package with
  its Chromium browser. From this episode's folder:
  `node --test example/tests/star-catcher.test.js`.

## Cold open (first 30 seconds)

Ten seconds of the S3E02 game in silence: catch, catch, miss. Then the same ten
seconds of the finished game: rising notes on each catch, sparks, a thud and a shake
on the miss. Point: "Same rules, same score, same file size give or take. No sound
files, no images. This is what people mean by juice, and the first thing we will hit
is a browser that refuses to make a sound."

## Segments

| # | Time | On screen | Talking points | Do |
|---|---|---|---|---|
| 1 | 0:30-1:30 | The flat game, then a list: catch, miss, start, game over, pause | Juice is feedback, not rules; list the moments worth marking; one effect per moment | Type the list of moments as a comment |
| 2 | 1:30-4:00 | AI chat, then the code for one note; first sounds | Oscillator makes pitch, gain shapes volume, a new oscillator per note; pitch climbing with the streak | Send P1, reload, press Space, catch four in a row, miss one |
| 3 | 4:00-7:00 | Console with the warning; the audio state printed; the line that creates the context | The catch. Reload, touch nothing: is there a warning? Print the state. Where is the context created, and is that inside a key or click handler? | Steps 1-2 of "Test it on camera" on your file. If the console is clean and `ctx` is null before a key, switch to the staged file and say so. Send P2 |
| 4 | 7:00-9:00 | Chat, then sparks on a catch; the particle update | A particle is a star with a short life; gravity is speed changing over time; delete at zero or the list grows | Send P3, reload, catch several, press I and watch the particle count return to 0 |
| 5 | 9:00-10:45 | Chat, then a miss with shake; the draw function | Shift the world, not the text; fade it out; respect reduce-motion | Send P4, reload, miss on purpose twice |
| 6 | 10:45-12:15 | Chat, then pausing mid-fall; mute | Pause is one more mode where update does nothing; switching tabs pauses too | Send P5, reload. Steps 5-7 of "Test it on camera" |
| 7 | 12:15-13:00 | The finished game with sound | The one idea; challenge; next episode | Say "The one idea", give the challenge prompt |

## Prompts

**P1**

> This is my Star Catcher game (file pasted below). Add sound effects made with the
> Web Audio API, with no audio files. Write one helper, tone(frequency, duration,
> options), that plays a short note using a new oscillator and a gain node with a
> quick fade in and fade out so there are no clicks. Use it for: three rising notes
> when a round starts; a note on each catch that goes one semitone higher for each
> catch in a row, up to 12; a low falling buzz on a miss; three falling notes on game
> over. Add an M key that mutes. Keep all sounds going through one master gain node.
>
> (paste your file)

A good answer: a `tone` helper; a new oscillator per call; `setValueAtTime` and a ramp
on the gain; a streak counter that resets on a miss and on restart (so it belongs in
`newState()` from S3E02). Do not tell it when to create the AudioContext. See what it
does. If one oscillator is created once and `start()` is called on it for every note,
the second note throws "cannot call start more than once" in the console: ask for a
new oscillator per note.

**P2** (the fix; only if the context is created at page load)

> The AudioContext is created when the page loads, before any user gesture, so the
> browser starts it suspended and warns in the console. Change it so the context is
> created lazily inside a function unlockAudio(), which also calls resume() if the
> state is 'suspended'. Call unlockAudio() at the top of the keydown and pointerdown
> handlers and nowhere else. tone() should do nothing if there is no context yet.
> Wrap the audio code in try/catch so a sound problem can never stop the game. Play
> nothing before the first key or click.

A good answer: `audio.ctx` starts as `null`; creation and `resume()` only inside
`unlockAudio()`; that call sits in the event handlers, not in the game loop and not in
`startRound`. Reload and check the console is empty before you touch the page.

**P3**

> Add particles. When a star is caught, spawn 14 small sparks at the rim of the
> basket that fly up and outwards at random speeds, fall with gravity, fade, and are
> removed after about half a second. Store them in the round state so a restart
> clears them. Update them with dt. Show the particle count in the I readout.

A good answer: a `particles` list inside `newState()`; removal when life runs out;
movement multiplied by `dt`. Check the count returns to 0 a second after the last
catch. If it only ever grows, nothing is being removed.

**P4**

> Add screen shake. On a miss, shake the picture for 0.3 seconds: draw the world
> offset by a random amount of up to 10 pixels that fades to zero, and flash the
> ground red for the same time. The score and other text must not shake. If the
> device has prefers-reduced-motion set, skip the shake but keep the flash.

A good answer: a shake timer in the round state that counts down with `dt`;
`ctx.save()`, `ctx.translate(...)`, draw the world, `ctx.restore()`, then the text. If
the text shakes too, the HUD is drawn before `restore()`. If a strip of bare page
shows at the edges during a shake, ask it to draw the ground a little wider than the
canvas.

**P5**

> Add pause as a fourth mode, 'paused'. P or Escape toggles it while playing. While
> paused nothing updates, including particles and shake, and the screen shows "Paused"
> with how to carry on. Space or a tap resumes. Add a small pause button at the top
> centre for touch screens. Pause automatically when the tab is hidden. P must do
> nothing on the title and game over screens.

A good answer: pause is a value of the existing mode variable, not a separate
boolean; `update` has no branch for it. If it adds `isPaused` next to `mode`, ask for
one mode variable, the same reasoning as S3E02.

## Reference solution

Files in `example/`:

- `star-catcher.html`: the finished episode. Double-click to run.
- `catch-silent-audio.html`: the staged catch. The context is created at load and a
  welcome jingle is asked for at load.
- `tests/star-catcher.test.js`: robot tests for both files.
- `screenshot.png`: a catch with sparks, mid-shake.

Controls: as S3E02, plus P or Escape (or the button at the top centre) to pause, M to
mute, I for the readout, which now also shows the particle count and the audio state.

The sound code, the part to point at:

```js
const audio = { ctx: null, master: null, muted: false, played: 0 };

function unlockAudio() {            // only ever called from a key or pointer handler
  try {
    if (!audio.ctx) {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) return;
      audio.ctx = new AudioContextClass();
      audio.master = audio.ctx.createGain();
      audio.master.gain.value = 0.25;
      audio.master.connect(audio.ctx.destination);
    }
    if (audio.ctx.state === 'suspended') audio.ctx.resume();
  } catch (err) {
    console.warn('Sound is off:', err);
  }
}

function tone(freq, duration, options = {}) {
  if (!audio.ctx || audio.muted) return;
  const { type = 'sine', delay = 0, slideTo = null, volume = 1 } = options;
  const t = audio.ctx.currentTime + delay;
  const osc = audio.ctx.createOscillator();
  const gain = audio.ctx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t);
  if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, t + duration);
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(volume, t + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
  osc.connect(gain);
  gain.connect(audio.master);
  osc.start(t);
  osc.stop(t + duration + 0.02);
  audio.played += 1;
}

window.addEventListener('keydown', (e) => {
  unlockAudio();   // a key press is a user gesture, so sound is allowed from here on
  // ... the rest of the key handling
});
```

(The file's `tone` also wraps its body in `try`/`catch`.)

Walkthrough:

- `audio.ctx` starts as `null`. Nothing about sound exists until a key or a click.
- `unlockAudio` is the first line of the keydown and pointerdown handlers. That is the
  whole fix for the catch.
- The chain is oscillator, then the note's own gain, then the master gain, then the
  speakers. One master gain means one place to set the overall volume.
- The three `gain.gain` lines are the envelope. The value 0.0001 stands in for zero
  because an exponential ramp cannot start at or reach exactly 0.
- `sfx.catchStar(combo)` plays `523 * Math.pow(2, steps / 12)`: 523 Hz is a C, and each
  twelfth of a doubling is one semitone up.

The feel code:

```js
function update(dt) {
  if (state.mode === 'playing') { updatePlaying(dt); updateEffects(dt); }
  else if (state.mode === 'gameover') { state.overTimer += dt; updateEffects(dt); }
  // 'title' and 'paused' update nothing. That is all a pause is.
}

function draw() {
  ctx.save();
  if (state.shake > 0 && !effects.reducedMotion) {
    const strength = SHAKE_SIZE * (state.shake / SHAKE_TIME);
    ctx.translate((Math.random() * 2 - 1) * strength, (Math.random() * 2 - 1) * strength);
  }
  drawBackground(); /* stars, basket, particles */
  ctx.restore();
  /* score, lives, overlays: drawn after restore, so they do not shake */
}
```

`combo`, `particles` and `shake` are three new lines in `newState()`. Because of
S3E02, restart clears them without any new restart code.

## The catch

**The mistake:** the AudioContext is created when the page loads. The AI writes
`const audioCtx = new AudioContext();` near the top of the script, next to the other
setup, which is where setup normally goes. The browser creates it suspended because
nobody has interacted with the page yet. What happens next depends on the browser,
which is what makes it a trap: it can work on the machine it was written on.

**How it looked here, in Chromium, with the staged file:**

- On load: no jingle. The console shows "The AudioContext was not allowed to start. It
  must be resumed (or created) after a user gesture on the page", once for each of the
  three notes. The code's own count says 3 notes played; the loudest sample measured
  at the output was 0.
- `__game.audio.ctx.state` is `'suspended'` and `currentTime` is 0. Pressing I (a key
  that plays nothing) leaves it suspended.
- Pressing Space starts a round. Chromium resumes the context when the first new note
  starts, and the three notes queued at load play at the same moment as the real
  start jingle: the measured peak was 0.49 against 0.24 in the fixed file. So the
  welcome sound is silent, then arrives late and on top of something else.

In a stricter browser the context stays suspended and the whole game is silent. That
is the documented behaviour of Safari; it was not run for this plan.

**How to notice:** reload, do not touch the page, and look at the console. A yellow
warning mentioning AudioContext and "user gesture" is the tell. Then type the context's
state in the console: `'suspended'` before a gesture means it was created too early. In
the fixed file the console is empty and `__game.audio.ctx` is `null` until the first
key. By reading: find `new AudioContext` and ask whether that line can run before a
key or pointer handler has fired.

**The fix:** P2. Create and resume inside `unlockAudio()`, called from the handlers.

**If it does not happen on the day:** open `example/catch-silent-audio.html`, say it
is staged to show a mistake that is common but did not happen this time, and run the
same checks. Its I readout says "audio suspended" on the title screen.

## Test it on camera

All of these were run against `example/star-catcher.html` in Chromium; the results are
what was seen. Sound was checked by measuring the signal at the game's output, not by
ear: listen for yourself in step 3.

1. Reload and touch nothing. Open the console. Expected: no warnings, no errors. Type
   `__game.audio.ctx`. Expected: `null`.
2. Press I on the page. Expected: the readout's last line changes from "audio not
   created yet" to "audio running". No sound yet, because nothing has asked for one.
3. Press Space. Expected: three rising notes, and the round starts.
4. Catch several stars in a row, then miss one. Expected: each catch a step higher
   with a burst of sparks at the rim; the miss gives a low buzz, a shake of about a
   third of a second and a red flash on the ground; the next catch is back at the low
   note. The "particles" line reads 14 right after a single catch and 0 a second
   later.
5. Press P while stars are in the air and wait. Expected: "Paused"; after 2 seconds
   the stars have not moved. Press P again: they carry on from the same place. Escape
   pauses too, and Space resumes.
6. Click the round button at the top centre. Expected: paused. Click anywhere:
   playing. (Also checked with an emulated tap.)
7. Press M, catch one, miss one. Expected: silence, "Sound off (M)" under the lives,
   the score still goes up. Press M again.
8. Try to break it: press P on the title screen and on the game over screen.
   Expected: nothing happens on either.
9. Try to break it: lose, restart, and press I. Expected: particles 0, no shake, fall
   150 px/s. The first catch plays the low note again.
10. Open `example/catch-silent-audio.html` and touch nothing. Expected: no jingle, the
    AudioContext warning in the console, and with I pressed, "audio suspended".

## The one idea

Feel is feedback: every time something happens, the game should say so to your eyes
and ears, and none of that should touch the rules. And the browser is a host with
house rules, like a venue that keeps the speakers off until someone in the audience
asks for music. Wait for the first key or click, then set up the sound.

## Viewer challenge and next episode

Challenge: a score pop. First prompt:

> In my Star Catcher game, when a star is caught, show a small "+1" that floats up
> from the basket and fades out over half a second. Store these in the round state,
> update them with dt, and do not update them while paused. Tell me what you added to
> newState().

Then pause mid-pop and check it freezes, and restart and check none are left.

Next episode: a new game. "Lantern Maze" is a level written as a grid of numbers, and
a player that should stop at walls and, at first, does not.

## Description, chapters, tags

- **Description:** Make a finished game feel good. Sound effects generated in code
  with the Web Audio API, sparks on every catch, screen shake on every miss, pause and
  mute, all in one file with no assets. Plus why browsers block sound until the first
  click, how to see it happening, and the fix.
- **Chapters:**
  - 0:00 Same game, with and without juice
  - 0:30 What juice is
  - 1:30 Sound from code: oscillator and gain
  - 4:00 The catch: sound before the first click
  - 7:00 Sparks
  - 9:00 Screen shake
  - 10:45 Pause and mute
  - 12:15 The one idea and your challenge
- **Tags:** game juice, web audio api, game feel, screen shake, particles, javascript
  game tutorial, make a game with AI, autoplay policy

## Verification status

- **Run here:** `node --test example/tests/star-catcher.test.js` from this folder, in
  headless Chromium through Playwright: 15 tests, 15 pass. They cover: no context and
  a clean console before any input; the first key makes a running context and the
  start jingle is measurably audible at the output (an analyser node on the master
  gain); a click unlocks sound too; the staged file is suspended, silent, clock at 0
  and warned about at load; a catch gives 14 sparks and one note and the sparks are
  gone within a second; a miss shakes for 0.3 s, plays a note and resets the streak;
  the shake changes the picture, and with reduce-motion emulated the sky does not
  move; P, Escape, Space and the on-screen button pause and resume, and nothing moves
  while paused; P is ignored on title and game over; a hidden tab pauses (the event
  was dispatched by the test, not by really switching tabs); M mutes without changing
  the score; restart is fully fresh including effects; with Web Audio removed from the
  browser the game still plays with no errors; ten seconds of real-time play with the
  real loop gives no errors or warnings. Separately, the "Test it on camera" steps
  were run once by script with real key and mouse input in both headless and headed
  Chromium (the audio state and warning results were the same in both).
  Two of those steps were not scripted: P on the title and game-over screens is
  covered by the unit test only, and the "Sound off (M)" label was checked by
  reading the code.
  `screenshot.png` is 1280 by 720.
- **Not run:** nobody listened. Sound was verified as a non-zero signal at the output,
  so whether the notes are pleasant, too loud or too quiet is for you to judge; the
  volume is `audio.master.gain.value` and each sound's notes are in the `sfx` object.
  Safari, Firefox, and any phone: the claim that stricter browsers stay silent comes
  from their documentation, not from a run here. Really switching tabs. Your screen
  recorder capturing the sound.
- **Depends on the AI's answer:** all five prompts. Whether P1 creates the context at
  load decides whether segment 3 uses your file or the staged one. Browser behaviour
  around autoplay changes between versions, so redo steps 1, 2 and 10 on the browser
  you film with and describe what you actually see.
