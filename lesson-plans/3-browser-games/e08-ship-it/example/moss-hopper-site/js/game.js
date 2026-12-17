// Moss Hopper. Levels live in index.html as JSON; this file is the game.
// ---- Feel. Change one number at a time, then play. ----
const GRAVITY     = 1800;  // pixels per second, added to falling speed every second
const MOVE_SPEED  = 220;   // pixels per second, left and right
const JUMP_SPEED  = 620;   // upward speed at the moment you jump
const JUMP_CUT    = 0.4;   // part of the upward speed you keep if you let go early
const COYOTE_TIME = 0.10;  // seconds after walking off an edge when a jump still counts
const JUMP_BUFFER = 0.12;  // seconds a jump press is remembered before you land
const MAX_FALL    = 900;   // fastest falling speed, pixels per second

// ---- Timing safety. Not feel: leave these alone. ----
const SUBSTEP   = 1 / 120; // physics moves in slices no longer than this
const MAX_FRAME = 0.05;    // a frame longer than this is treated as this long

const WIDTH = 800, HEIGHT = 450;
const PLAYER_W = 24, PLAYER_H = 30;
const GOAL_W = 16, GOAL_H = 44;   // the flag's touch box, standing on the goal point

// ---- Level checking ----
// How much of the theoretical best jump a level is allowed to ask for.
const SAFETY = 0.9;

// The highest a full jump rises: speed squared over twice gravity.
function maxJumpHeight() { return JUMP_SPEED * JUMP_SPEED / (2 * GRAVITY); }

// How far sideways a full jump travels before coming back down to a landing spot
// that is `rise` pixels higher than the take-off (negative rise = lower).
// Returns 0 if that height cannot be reached at all.
function jumpReach(rise) {
  const under = JUMP_SPEED * JUMP_SPEED - 2 * GRAVITY * rise;
  if (under < 0) return 0;
  const airTime = (JUMP_SPEED + Math.sqrt(under)) / GRAVITY;
  return MOVE_SPEED * airTime;
}

// Sideways empty space between two platforms (0 if one is above the other).
function gapBetween(a, b) {
  if (b.x > a.x + a.w) return b.x - (a.x + a.w);
  if (a.x > b.x + b.w) return a.x - (b.x + b.w);
  return 0;
}

// Rough test: can the player get from standing on a to standing on b in one jump?
// It ignores things in the way, so it can say yes to a jump something blocks.
function canJump(a, b) {
  const rise = a.y - b.y;
  if (rise > maxJumpHeight() * SAFETY) return false;
  return gapBetween(a, b) <= jumpReach(rise) * SAFETY;
}

function isNumber(v) { return typeof v === 'number' && Number.isFinite(v); }

// Index of the platform a point is standing on, or -1.
function platformUnder(point, platforms) {
  return platforms.findIndex((s) =>
    Math.abs(s.y - point.y) <= 1 && point.x >= s.x && point.x <= s.x + s.w);
}

// Returns { ok, problems: [text], path: [platform numbers from spawn to goal] }.
function validateLevel(level) {
  const problems = [];
  const fail = () => ({ ok: false, problems, path: [] });
  if (!level || typeof level !== 'object') { problems.push('The level is not an object.'); return fail(); }
  if (typeof level.name !== 'string' || !level.name.trim()) problems.push('Missing "name".');
  for (const key of ['spawn', 'goal']) {
    const pt = level[key];
    if (!pt || !isNumber(pt.x) || !isNumber(pt.y)) problems.push(`"${key}" needs a number x and a number y.`);
  }
  const plats = level.platforms;
  if (!Array.isArray(plats) || plats.length === 0) {
    problems.push('"platforms" must be a list with at least one platform.');
    return fail();
  }
  plats.forEach((s, i) => {
    if (!s || ![s.x, s.y, s.w, s.h].every(isNumber)) problems.push(`Platform ${i + 1} needs numbers x, y, w and h.`);
    else if (s.w <= 0 || s.h <= 0) problems.push(`Platform ${i + 1} has no size (w and h must be above 0).`);
    else if (s.x < 0 || s.y < 0 || s.x + s.w > WIDTH || s.y + s.h > HEIGHT)
      problems.push(`Platform ${i + 1} sticks out of the ${WIDTH} by ${HEIGHT} world.`);
  });
  if (problems.length) return fail();

  const start = platformUnder(level.spawn, plats);
  const end = platformUnder(level.goal, plats);
  if (start < 0) problems.push('The spawn point is not standing on top of a platform.');
  if (end < 0) problems.push('The goal is not standing on top of a platform.');
  if (problems.length) return fail();

  const body = { x: level.spawn.x - PLAYER_W / 2, y: level.spawn.y - PLAYER_H, w: PLAYER_W, h: PLAYER_H };
  if (plats.some((s) => overlaps(body, s))) {
    problems.push('The player would start inside a platform.');
    return fail();
  }

  // Walk outward from the spawn platform, one jump at a time.
  const cameFrom = new Map([[start, -1]]);
  const queue = [start];
  while (queue.length) {
    const a = queue.shift();
    plats.forEach((s, b) => {
      if (!cameFrom.has(b) && canJump(plats[a], s)) { cameFrom.set(b, a); queue.push(b); }
    });
  }
  if (!cameFrom.has(end)) {
    // Explain with the nearest platform the player could not get to.
    let best = null;
    for (const a of cameFrom.keys()) {
      plats.forEach((s, b) => {
        if (cameFrom.has(b)) return;
        const rise = plats[a].y - s.y, gap = gapBetween(plats[a], s);
        const far = Math.hypot(gap, rise);
        const tooHigh = rise > maxJumpHeight() * SAFETY;
        if (!best || far < best.far) best = { a, b, rise, gap, tooHigh, far };
      });
    }
    let why = '';
    if (best && best.tooHigh) {
      why = ` Closest miss: platform ${best.b + 1} is ${Math.round(best.rise)} px above platform ` +
            `${best.a + 1}; a safe jump rises ${Math.floor(maxJumpHeight() * SAFETY)} px.`;
    } else if (best) {
      why = ` Closest miss: the gap from platform ${best.a + 1} to platform ${best.b + 1} is ` +
            `${Math.round(best.gap)} px; a safe jump there covers ${Math.floor(jumpReach(best.rise) * SAFETY)} px.`;
    }
    problems.push('The goal cannot be reached from the spawn point.' + why);
    return fail();
  }
  const path = [];
  for (let at = end; at !== -1; at = cameFrom.get(at)) path.unshift(at);
  return { ok: true, problems, path };
}

// ---- Read the level data ----
let LEVELS = [];
let levelDataError = '';
try {
  LEVELS = JSON.parse(document.getElementById('levels').textContent);
  if (!Array.isArray(LEVELS)) { LEVELS = []; levelDataError = 'The level data must be a list: [ ... ].'; }
} catch (err) {
  levelDataError = 'The level data is not valid JSON: ' + err.message;
}
const REPORTS = LEVELS.map(validateLevel);

const state = {
  mode: 'menu',            // 'menu', 'play' or 'won'
  level: -1,
  player: { x: 0, y: 0, w: PLAYER_W, h: PLAYER_H, vx: 0, vy: 0,
            onGround: false, coyote: 0, buffer: 0, jumpWasDown: false,
            cutDone: false, facing: 1 },
  input: { left: false, right: false, jump: false },
  platforms: [],
  spawn: { x: 0, y: 0 },
  goal: { x: 0, y: 0 },
  falls: 0,
  time: 0,
};

function respawn() {
  const p = state.player;
  p.x = state.spawn.x - p.w / 2; p.y = state.spawn.y - p.h; p.vx = 0; p.vy = 0;
  p.onGround = false; p.coyote = 0; p.buffer = 0; p.cutDone = false;
}

// Start level number i (0 is the first). Refuses a level that failed its check.
function loadLevel(i) {
  if (!LEVELS[i] || !REPORTS[i].ok) return false;
  const level = LEVELS[i];
  state.level = i;
  state.platforms = level.platforms;
  state.spawn = level.spawn;
  state.goal = level.goal;
  state.falls = 0;
  state.mode = 'play';
  respawn();
  showMenu();
  return true;
}

function overlaps(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

// One small slice of time. h is in seconds.
function tick(h) {
  const p = state.player, input = state.input;

  // Coyote time: full while standing, counts down once you leave the ground.
  p.coyote = p.onGround ? COYOTE_TIME : Math.max(0, p.coyote - h);

  // Jump buffer: a fresh press is remembered for a moment.
  if (input.jump && !p.jumpWasDown) p.buffer = JUMP_BUFFER;
  else p.buffer = Math.max(0, p.buffer - h);
  p.jumpWasDown = input.jump;

  // Jump when a remembered press meets ground (or ground you just left).
  if (p.buffer > 0 && p.coyote > 0) {
    p.vy = -JUMP_SPEED;
    p.buffer = 0; p.coyote = 0; p.cutDone = false;
  }

  // Variable height: not holding jump while rising cuts the rise short, once.
  if (p.vy < 0 && !input.jump && !p.cutDone) {
    p.vy *= JUMP_CUT;
    p.cutDone = true;
  }

  p.vx = ((input.right ? 1 : 0) - (input.left ? 1 : 0)) * MOVE_SPEED;
  if (p.vx !== 0) p.facing = Math.sign(p.vx);
  p.vy = Math.min(p.vy + GRAVITY * h, MAX_FALL);

  // Move sideways, then fix sideways overlaps only.
  p.x += p.vx * h;
  for (const s of state.platforms) {
    if (!overlaps(p, s)) continue;
    if (p.vx > 0) p.x = s.x - p.w;
    else if (p.vx < 0) p.x = s.x + s.w;
  }
  p.x = Math.max(0, Math.min(WIDTH - p.w, p.x));

  // Move up or down, then fix up-and-down overlaps only.
  p.y += p.vy * h;
  p.onGround = false;
  for (const s of state.platforms) {
    if (!overlaps(p, s)) continue;
    if (p.vy > 0) { p.y = s.y - p.h; p.onGround = true; }
    else if (p.vy < 0) p.y = s.y + s.h;
    p.vy = 0;
  }

  if (p.y > HEIGHT + 100) { state.falls += 1; respawn(); }

  const flag = { x: state.goal.x - GOAL_W / 2, y: state.goal.y - GOAL_H, w: GOAL_W, h: GOAL_H };
  if (overlaps(p, flag)) { state.mode = 'won'; showMenu(); }
  state.time += h;
}

// Advance the game by dt seconds, in slices of at most SUBSTEP.
function step(dt) {
  while (dt > 1e-9 && state.mode === 'play') {
    const h = Math.min(dt, SUBSTEP);
    tick(h);
    dt -= h;
  }
}

// ---- Menu: level select and the "level complete" screen ----
const menu = document.getElementById('menu');

function addButton(text, onClick, disabled) {
  const b = document.createElement('button');
  b.textContent = text; b.disabled = !!disabled;
  b.addEventListener('click', onClick);
  menu.appendChild(b);
  return b;
}

function showMenu() {
  menu.replaceChildren();
  menu.hidden = state.mode === 'play';
  if (state.mode === 'play') return;
  const title = document.createElement('h1');
  menu.appendChild(title);

  if (state.mode === 'won') {
    title.textContent = 'Level complete';
    const note = document.createElement('p');
    note.textContent = `${LEVELS[state.level].name}, falls: ${state.falls}`;
    menu.appendChild(note);
    let next = state.level + 1;
    while (next < LEVELS.length && !REPORTS[next].ok) next++;
    if (next < LEVELS.length) addButton('Next level', () => loadLevel(next)).focus();
    addButton('Level select', () => { state.mode = 'menu'; showMenu(); });
    return;
  }

  title.textContent = 'Moss Hopper';
  if (levelDataError) {
    const list = document.createElement('ul');
    list.className = 'problems';
    list.appendChild(document.createElement('li')).textContent = levelDataError;
    menu.appendChild(list);
  }
  LEVELS.forEach((level, i) => {
    const report = REPORTS[i];
    const name = level && typeof level.name === 'string' ? level.name : 'unnamed';
    addButton(`${i + 1}. ${name}`, () => loadLevel(i), !report.ok);
    if (!report.ok) {
      const list = document.createElement('ul');
      list.className = 'problems';
      for (const text of report.problems) list.appendChild(document.createElement('li')).textContent = text;
      menu.appendChild(list);
    }
  });
}

// ---- Drawing ----
const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');

function draw() {
  ctx.fillStyle = '#173428';
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  ctx.fillStyle = 'rgba(190, 230, 170, 0.12)';
  for (let i = 0; i < 14; i++) {            // drifting spores, decoration only
    const x = (i * 131 + state.time * (8 + i % 5)) % WIDTH;
    const y = (i * 67 + Math.sin(state.time + i) * 12) % 380 + 20;
    ctx.beginPath(); ctx.arc(x, y, 2 + i % 3, 0, Math.PI * 2); ctx.fill();
  }
  if (state.level < 0) return;
  for (const s of state.platforms) {
    ctx.fillStyle = '#4a3a2a';
    ctx.fillRect(s.x, s.y, s.w, s.h);
    ctx.fillStyle = '#6fbf5a';
    ctx.fillRect(s.x, s.y, s.w, Math.min(5, s.h));
  }
  const g = state.goal;                      // the flag
  ctx.fillStyle = '#e8e2c8';
  ctx.fillRect(g.x - 1.5, g.y - GOAL_H, 3, GOAL_H);
  ctx.fillStyle = '#f2c14e';
  ctx.beginPath();
  ctx.moveTo(g.x + 1.5, g.y - GOAL_H);
  ctx.lineTo(g.x + 22 + Math.sin(state.time * 5) * 2, g.y - GOAL_H + 9);
  ctx.lineTo(g.x + 1.5, g.y - GOAL_H + 18);
  ctx.fill();

  const p = state.player;
  ctx.fillStyle = '#9be07a';
  ctx.beginPath(); ctx.roundRect(p.x, p.y, p.w, p.h, 8); ctx.fill();
  ctx.fillStyle = '#10201a';
  const eye = p.x + p.w / 2 + p.facing * 4;
  ctx.fillRect(eye - 5, p.y + 9, 3, 5);
  ctx.fillRect(eye + 3, p.y + 9, 3, 5);
  ctx.fillStyle = '#cfe8d4';
  ctx.font = '14px system-ui, sans-serif';
  ctx.fillText(`${state.level + 1}. ${LEVELS[state.level].name}   Falls: ${state.falls}`, 12, 22);
}

// ---- Keyboard ----
const KEYS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
               Space: 'jump', ArrowUp: 'jump', KeyW: 'jump' };
addEventListener('keydown', (e) => {
  if (e.code === 'Escape') { state.mode = 'menu'; showMenu(); }
  if (state.mode !== 'play') return;          // let Enter and Space press menu buttons
  if (e.code === 'KeyR') { state.falls = 0; respawn(); }
  if (KEYS[e.code]) { state.input[KEYS[e.code]] = true; e.preventDefault(); }
});
addEventListener('keyup', (e) => {
  if (KEYS[e.code]) state.input[KEYS[e.code]] = false;
});

// ---- Touch buttons (shown by the CSS on phones and tablets) ----
for (const button of document.querySelectorAll('#touch button')) {
  const key = button.dataset.key;
  const set = (down) => (e) => {
    e.preventDefault();
    state.input[key] = down && state.mode === 'play';
    button.classList.toggle('down', down);
  };
  button.addEventListener('pointerdown', set(true));
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) button.addEventListener(type, set(false));
  button.addEventListener('contextmenu', (e) => e.preventDefault());   // no long-press menu
}

// ---- Test hook: lets a script (or you, in the console) drive the game. ----
// Set __game.auto = false to stop the game moving by itself, then call step(dt).
window.__game = {
  state, step, respawn, loadLevel, validateLevel, auto: true,
  levels: LEVELS, reports: REPORTS,
  constants: { GRAVITY, MOVE_SPEED, JUMP_SPEED, JUMP_CUT, COYOTE_TIME, JUMP_BUFFER,
               MAX_FALL, SUBSTEP, MAX_FRAME, SAFETY },
  maxJumpHeight, jumpReach,
};

showMenu();
let last = performance.now();
function frame(now) {
  const dt = Math.min((now - last) / 1000, MAX_FRAME);
  last = now;
  if (window.__game.auto) step(dt);
  state.time += state.mode === 'play' ? 0 : dt;   // keep the spores drifting behind menus
  draw();
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
