"""Turn an episode JSON into everything the uploader needs.

  render(ep, cfg, out_dir) -> (video_path, seconds)
      video.mp4  captions.srt  thumbnail.jpg  chapters.json  meta.json  (+ short.mp4 if video.shorts)
  render_short(ep, cfg, out_dir) -> path or None     1080x1920 teaser under 60 s
  layout_problems(ep, cfg) -> list[str]              cheap pre-check, see layout.py

Frames are drawn with Pillow only when something on screen changes, then ffmpeg
holds each frame for its duration, so a 3-minute video is about 150 images.
Every time is a whole number of video frames, and each scene's narration is padded
to exactly its scene's length, so picture and voice cannot drift apart.
"""
import json
import math
import re
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

from . import tts as _tts
from .common import BUILD
from .layout import (LayoutError, RenderError, TITLE_SUB, caption_chunks, fit_caption, font, geometry,  # noqa: F401
                     layout_problems, plan_scene, scene_problems, words_fit, wrap)
from .tts import run, speak

BG, PANEL, INK, DIM = "#0f1226", "#1b2040", "#f4f6ff", "#9aa3c7"
CAP_BG, HILITE, TRACK_BG = "#090b18", "#2b3270", "#262b4d"
ACCENT = {"roblox": "#4cc9f0", "roblox-safety": "#ff9f1c", "minecraft": "#7bd657", "ai-basics": "#c77dff", "bug-hunt": "#ff5d73"}
TRACK_LABEL = {"roblox": "ROBLOX STUDIO", "roblox-safety": "ROBLOX SAFETY",
               "minecraft": "MINECRAFT JAVA", "ai-basics": "AI SIDEKICK", "bug-hunt": "BUG HUNTERS"}
SYNTAX = {"comment": "#7c86b0", "string": "#b9f18c", "number": "#ffc66d", "keyword": "#ff7ab6", "builtin": "#4cc9f0"}
LUAU_KW = set("and break continue do else elseif end false for function if in local nil not or repeat return then true until while".split())
LUAU_BUILTIN = set("game script workspace task print warn pcall Instance Vector3 CFrame Color3 BrickColor Enum math string table os tostring tonumber pairs ipairs".split())
TOKEN = re.compile(r"(?P<comment>--.*|//.*|#.*$)|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>[A-Za-z_]\w*)")

PAUSE = 0.8                     # quiet seconds after each scene's narration
SHORT_MAX = 58.0                # a Short must be under 60 s
CHAPTER_MIN, CHAPTER_COUNT = 10, 3   # YouTube: at least 3 chapters, each at least 10 s
VIDEO_DEFAULTS = {"width": 1920, "height": 1080, "fps": 30, "fade_seconds": 0.2, "end_card": True, "shorts": False,
                  "strict_layout": True, "preset": "ultrafast", "crf": 18}


def settings(cfg):
    """The video block of the config with defaults filled in."""
    return {**VIDEO_DEFAULTS, **((cfg or {}).get("video") or {})}


def _accent(ep):
    return ACCENT.get(ep.get("track"), "#4cc9f0")


def _label(ep):
    return TRACK_LABEL.get(ep.get("track"), str(ep.get("track", "")).upper())


def _mix(a, b, t):
    """Colour t of the way from hex colour a to b."""
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


# ---------- Sprocket, the robot sidekick (plain shapes) ----------

_sprocket_cache = {}


def sprocket(size, accent, wave=True):
    """RGBA picture of Sprocket, `size` wide and 1.3 x size high."""
    key = (size, accent, wave)
    if key in _sprocket_cache:
        return _sprocket_cache[key]
    k = 3 * size / 100                      # drawn 3x too big, then shrunk, for smooth edges
    img = Image.new("RGBA", (3 * size, int(3 * size * 1.3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    shell, metal, face = "#e4e9ff", "#8f99c4", "#161a36"

    def box(x0, y0, x1, y1, r, fill):
        d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], r * k, fill=fill)

    def dot(x, y, r, fill):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill)

    def limb(x0, y0, x1, y1):
        d.line([x0 * k, y0 * k, x1 * k, y1 * k], fill=metal, width=int(6 * k))
        dot(x1, y1, 5.5, shell)
    d.line([50 * k, 20 * k, 50 * k, 8 * k], fill=metal, width=int(3 * k))      # antenna
    dot(50, 7, 5, accent)
    limb(27, 88, 11, 104)                                                       # arms
    limb(73, 88, *((91, 68) if wave else (89, 104)))
    box(30, 116, 46, 128, 4, metal)                                             # feet
    box(54, 116, 70, 128, 4, metal)
    box(44, 70, 56, 80, 2, metal)                                               # neck
    box(7, 36, 15, 54, 3, accent)                                               # ears
    box(85, 36, 93, 54, 3, accent)
    box(13, 18, 87, 72, 14, shell)                                              # head
    box(21, 26, 79, 64, 10, face)
    for x in (37, 63):                                                          # eyes
        dot(x, 41, 7.5, accent)
        dot(x + 2.5, 38.5, 2.5, "#ffffff")
    d.arc([40 * k, 42 * k, 60 * k, 58 * k], 25, 155, fill=accent, width=int(3 * k))   # smile
    box(24, 78, 76, 120, 10, shell)                                             # body
    for i in range(8):                                                          # the sprocket on its chest
        a = math.pi * i / 4
        dot(50 + 11 * math.cos(a), 99 + 11 * math.sin(a), 3.2, accent)
    dot(50, 99, 10, accent)
    dot(50, 99, 4, shell)
    out = img.resize((size, int(size * 1.3)), Image.LANCZOS)
    _sprocket_cache[key] = out
    return out


# ---------- drawing ----------

def draw_base(ep, cfg, G, scene, plan, counter=None):
    """Everything that stays put for a whole scene: background, channel, track label, heading."""
    p = G.p
    img = Image.new("RGB", (G.W, G.H), BG)
    d = ImageDraw.Draw(img)
    accent = _accent(ep)
    d.rectangle([0, 0, G.bar, G.H], fill=accent)
    d.text((G.x0, G.head_y), str(cfg.get("channel_name", "")), font=font("bold", p(30)), fill=DIM)
    label, lf = _label(ep), font("bold", p(26))
    lw = lf.getlength(label)
    pill = G.x1 - lw - p(40)
    d.rounded_rectangle([pill, G.head_y - p(8), G.x1, G.head_y + p(42)], p(25), fill=accent)
    d.text((pill + p(20), G.head_y + p(1)), label, font=lf, fill=BG)
    if counter and not G.tall:
        d.text((pill - p(24), G.head_y + p(1)), counter, font=lf, fill=DIM, anchor="ra")
    if plan["kind"] in ("bullet", "code", "prompt"):
        y = plan["head_y"]
        if plan["tag"]:
            d.text((G.x0, y - p(44)), plan["tag"], font=font("bold", p(28)), fill=accent)
        hf = font("bold", p(plan["head_size"]))
        for line in plan["head_lines"]:
            d.text((G.x0, y), line, font=hf, fill=INK)
            y += p(plan["head_size"] * 1.23)
    return img


def draw_title(img, d, ep, plan, G):
    p, accent = G.p, _accent(ep)
    y, fnt = plan["y"], font("bold", p(plan["size"]))
    for line in plan["lines"]:
        d.text((plan["tx"], y), line, font=fnt, fill=INK)
        y += plan["lh"]
    d.rectangle([plan["tx"], y + p(18), plan["tx"] + p(180), y + p(28)], fill=accent)
    d.text((plan["tx"], y + p(54)), TITLE_SUB, font=font("regular", p(40)), fill=DIM)
    bot = sprocket(plan["mascot"], accent)
    if G.tall:
        img.paste(bot, ((G.W - bot.width) // 2, y + p(160)), bot)
    else:
        top = G.head_y + p(80)
        img.paste(bot, (G.x1 - bot.width - p(30), top + (G.body_bottom - top - bot.height) // 2), bot)


def draw_end(img, d, ep, scene, G):
    """End card: Sprocket waving, a big line and two small ones, centred."""
    p, accent = G.p, _accent(ep)
    width = G.x1 - G.x0 - p(40)
    rows = [(l, font("bold", p(84)), INK, p(104)) for l in wrap(scene["heading"], font("bold", p(84)), width)]
    for text, colour in zip(scene.get("lines", []), (INK, accent)):
        rows += [(l, font("regular", p(44)), colour, p(62)) for l in wrap(text, font("regular", p(44)), width)]
    bot = sprocket(p(300), accent)
    top = G.head_y + p(70)
    y = top + max(0, (G.body_bottom - top - bot.height - p(30) - sum(r[3] for r in rows)) // 2)
    img.paste(bot, ((G.W - bot.width) // 2, y), bot)
    y += bot.height + p(30)
    for text, fnt, colour, lh in rows:
        d.text((G.W / 2, y), text, font=fnt, fill=colour, anchor="ma")
        y += lh


def draw_bullets(d, ep, plan, shown, G):
    p, accent = G.p, _accent(ep)
    fnt, lh, r = font("regular", p(plan["size"])), plan["lh"], p(plan["size"] * 0.25)
    for i, (y, lines) in enumerate(plan["rows"][:shown]):
        if y + len(lines) * lh > G.body_bottom + lh // 4:
            break                                           # never draw under the caption bar
        if i == shown - 1 and len(plan["rows"]) > 1:        # the bullet being talked about
            d.rounded_rectangle([G.x0 - p(14), y - p(8), G.x1, y + len(lines) * lh + p(4)], p(16), fill=PANEL)
        cy = y + lh * 0.46
        d.ellipse([G.x0 + p(26) - r, cy - r, G.x0 + p(26) + r, cy + r], fill=accent)
        for line in lines:
            d.text((plan["tx"], y), line, font=fnt, fill=INK)
            y += lh


def _panel(d, ep, plan, G):
    p = G.p
    d.rounded_rectangle([G.x0, plan["top"], G.x1, min(plan["bottom"], G.body_bottom)], p(22), fill=PANEL)
    d.text((G.x0 + p(30), plan["top"] + p(16)), plan["where"], font=font("bold", p(plan["where_size"])), fill=_accent(ep))


def _mark(d, ep, plan, row, G, rows=1):
    """Highlight band behind `rows` rows of a code or prompt panel, starting at `row`."""
    y0, y1 = plan["body_top"] + row * plan["lh"] - G.p(2), plan["body_top"] + (row + rows) * plan["lh"] - G.p(2)
    d.rectangle([G.x0, y0, G.x1, y1], fill=HILITE)
    d.rectangle([G.x0, y0, G.x0 + G.p(8), y1], fill=_accent(ep))


def draw_prompt(d, ep, plan, shown, G):
    _panel(d, ep, plan, G)
    fnt = font("regular", G.p(plan["size"]))
    room = max(0, (G.body_bottom - G.p(22) - plan["body_top"]) // plan["lh"])
    lines = plan["lines"][:min(shown, room)]
    if lines and shown < len(plan["lines"]):
        _mark(d, ep, plan, len(lines) - 1, G)
    for i, line in enumerate(lines):
        d.text((G.x0 + plan["pad"], plan["body_top"] + i * plan["lh"]), line, font=fnt, fill=INK)


def code_tokens(line, lang):
    """[(colour kind, from, to)] for the parts of a code line that get a colour."""
    out = []
    if lang == "text":
        return out
    for m in TOKEN.finditer(line):
        kind, tok = m.lastgroup, m.group()
        if kind == "comment":
            if lang == "luau" and not tok.startswith("--"):
                continue
            if lang in ("json", "java") and tok.startswith("#"):
                continue
            if lang == "mcfunction" and (not tok.startswith("#") or line[:m.start()].strip()):
                continue
        if kind == "word":
            kind = "keyword" if tok in LUAU_KW else "builtin" if tok in LUAU_BUILTIN else None
            if lang != "luau" or not kind:
                continue
        out.append((kind, m.start(), m.end()))
        if kind == "comment":
            break
    return out


def draw_code(d, ep, scene, plan, shown, G):
    _panel(d, ep, plan, G)
    fnt, cw, lh, lang = font("mono", G.p(plan["size"])), plan["cw"], plan["lh"], scene.get("language")
    rows = [r for r in plan["rows"][:plan["max_rows"]] if r[0] < shown]
    x, xo = G.x0 + plan["pad"], G.x0 + plan["pad"] + cw * 4
    if rows and shown < len(plan["lines"]):                    # the line being typed
        first = next(i for i, r in enumerate(rows) if r[0] == rows[-1][0])
        _mark(d, ep, plan, first, G, len(rows) - first)
    tokens = {}
    for i, (n, a, b, ind, first) in enumerate(rows):
        y, line = plan["body_top"] + i * lh, plan["lines"][n]
        d.text((x, y), f"{n + 1:>2}" if first else " \u21aa", font=fnt, fill="#5a6394")
        d.text((xo + cw * ind, y), line[a:b], font=fnt, fill=INK)
        if n not in tokens:
            tokens[n] = code_tokens(line, lang)
        for kind, s, e in tokens[n]:
            s, e = max(s, a), min(e, b)
            if s < e:
                d.text((xo + cw * (ind + s - a), y), line[s:e], font=fnt, fill=SYNTAX[kind])


def draw_caption(d, text, G):
    d.rectangle([G.bar, G.cap_y0, G.W, G.cap_y1], fill=CAP_BG)
    if not text:
        return
    size, lines = fit_caption(text, G)
    size = size or 32
    lines, fnt, lh = lines[:G.cap_lines], font("regular", G.p(size or 32)), G.p(size * 1.3)
    y = (G.cap_y0 + G.cap_y1 + G.p(8)) / 2 - len(lines) * lh / 2
    for line in lines:
        d.text(((G.W + G.bar) / 2, y), line, font=fnt, fill=INK, anchor="ma")
        y += lh


def draw_progress(d, ep, G, spans, frame):
    """One segment per scene along the top of the caption bar, filled up to `frame`."""
    total = spans[-1][0] + spans[-1][1]
    x0, x1, gap = G.bar + G.p(10), G.W - G.p(10), G.p(6)
    for f0, nf in spans:
        a, b = x0 + (x1 - x0) * f0 / total, x0 + (x1 - x0) * (f0 + nf) / total - gap
        d.rectangle([a, G.cap_y0, b, G.cap_y0 + G.p(7)], fill=TRACK_BG)
        done = min(1.0, max(0.0, (frame - f0) / nf))
        if done > 0:
            d.rectangle([a, G.cap_y0, a + (b - a) * done, G.cap_y0 + G.p(7)], fill=_accent(ep))


def draw_scene(ep, scene, plan, base, G, shown):
    img = base.copy()
    d = ImageDraw.Draw(img)
    if plan["kind"] == "title":
        draw_title(img, d, ep, plan, G)
    elif plan["kind"] == "end":
        draw_end(img, d, ep, scene, G)
    elif plan["kind"] == "code":
        draw_code(d, ep, scene, plan, shown, G)
    elif plan["kind"] == "prompt":
        draw_prompt(d, ep, plan, shown, G)
        bot = sprocket(G.p(112), _accent(ep))
        img.paste(bot, (G.x1 - bot.width - G.p(16), plan["top"] - bot.height + G.p(34)), bot)
    else:
        draw_bullets(d, ep, plan, shown, G)
    return img, d


# ---------- thumbnail ----------

def thumbnail_text(ep):
    """(big line, small line) for the thumbnail: the hook before a colon, the rest after."""
    if ep.get("thumbnail_text"):
        return str(ep["thumbnail_text"]), ""
    text = (ep["scenes"][0].get("heading") if ep.get("scenes") else None) or ep.get("title", "")
    text = re.sub(r"\s*\([^)]*\)\s*$", "", text).strip()
    main, _, sub = text.partition(": ")
    return main.strip(), sub.strip()


def make_thumbnail(ep, cfg, path, size=(1280, 720)):
    """A 1280x720 JPEG under 2 MB: big title, track label, Sprocket, channel name."""
    W, H = size
    accent = _accent(ep)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.ellipse([W - 560, 40, W + 120, 720], fill=_mix(BG, accent, 0.22))       # glow behind Sprocket
    d.ellipse([W - 500, 100, W + 60, 660], fill=_mix(BG, accent, 0.4))
    bot = sprocket(360, accent)
    img.paste(bot, (W - 410, 150), bot)
    d.rectangle([0, 0, 26, H], fill=accent)
    d.rectangle([0, H - 14, W, H], fill=accent)
    label, lf = _label(ep), font("bold", 36)
    d.rounded_rectangle([70, 48, 70 + lf.getlength(label) + 56, 112], 32, fill=accent)
    d.text((98, 58), label, font=lf, fill=BG)
    main, sub = thumbnail_text(ep)
    width, top, bottom = W - 70 - 470, 150, H - 100
    for size_ in range(128, 59, -4):
        mf, sf = font("bold", size_), font("bold", max(40, size_ // 2))
        ml, sl = wrap(main, mf, width), (wrap(sub, sf, width) if sub else [])
        block = len(ml) * size_ * 1.12 + (20 + len(sl) * sf.size * 1.2 if sl else 0)
        if block <= bottom - top and len(ml) <= 4 and len(sl) <= 2 and words_fit(main, mf, width) and words_fit(sub, sf, width):
            break
    else:                                   # far too long: keep what fits and end with dots
        sl = sl[:1]
        ml = ml[:max(1, int((bottom - top - (20 + sf.size * 1.2 if sl else 0)) // (size_ * 1.12)))]
        ml[-1] = ml[-1][:-2].rstrip() + "…"
        block = len(ml) * size_ * 1.12 + (20 + len(sl) * sf.size * 1.2 if sl else 0)
    y = top + (bottom - top - block) / 2
    for line in ml:
        d.text((73, y + 4), line, font=mf, fill="#05060f")     # soft drop shadow
        d.text((70, y), line, font=mf, fill=INK)
        y += size_ * 1.12
    y += 20
    for line in sl:
        d.text((70, y), line, font=sf, fill=accent)
        y += sf.size * 1.2
    d.text((70, H - 72), str(cfg.get("channel_name", "")), font=font("bold", 34), fill=DIM)
    path = Path(path)
    for quality in (90, 80, 70, 55):
        img.save(path, "JPEG", quality=quality, optimize=True)
        if path.stat().st_size < 2_000_000:
            break
    return path


# ---------- timing, captions, chapters ----------

def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def _speak(text, wav, cfg):
    try:
        seconds = float(speak(text, wav, cfg))
    except SystemExit as e:
        raise RenderError(f"narration failed: {e}") from None
    if not math.isfinite(seconds) or seconds <= 0:
        raise RenderError(f"narration length came back as {seconds!r} for {text[:50]!r}")
    return seconds


def timeline(scenes, cfg, work, fps, tag="v"):
    """Speak every scene and lay the scenes end to end, in whole frames."""
    out, clock = [], 0
    for i, scene in enumerate(scenes):
        wav = Path(work) / f"{tag}{i:02}.wav"
        wav.unlink(missing_ok=True)
        spoken = _speak(scene["narration"], wav, cfg)
        nf = math.ceil((spoken + PAUSE) * fps - 1e-6)
        chunks = caption_chunks(scene["narration"])
        words, caps, t = max(1, sum(len(c.split()) for c in chunks)), [], 0.0
        for c in chunks:
            f = round(t * fps)
            caps.append((min(nf - 1, max(f, caps[-1][0] + 1 if caps else 0)), c))
            t += spoken * len(c.split()) / words
        out.append({"scene": scene, "f0": clock, "nf": nf, "spoken": spoken, "fps": fps, "caps": caps,
                    "start": clock / fps, "dur": nf / fps, "wav": wav if wav.is_file() else None})
        clock += nf
    return out


def total_seconds(tl):
    return (tl[-1]["f0"] + tl[-1]["nf"]) / tl[-1]["fps"]


def captions(tl):
    """[(start, end, text)] in seconds for the whole video; never overlapping, always increasing."""
    out = []
    for it in tl:
        fps, last = it["fps"], min(it["nf"], max(it["caps"][-1][0] + 1, round(it["spoken"] * it["fps"])))
        for i, (f, text) in enumerate(it["caps"]):
            end = it["caps"][i + 1][0] if i + 1 < len(it["caps"]) else last
            if end > f:
                out.append(((it["f0"] + f) / fps, (it["f0"] + end) / fps, text))
    return out


def srt_text(caps):
    return "\n".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}\n" for i, (a, b, text) in enumerate(caps, 1))


def chapters(tl, total=None):
    """YouTube chapters: [{"start": whole seconds, "title": heading}], first at 0.

    YouTube only accepts 3 or more chapters of 10 s or more each, so a short scene is
    folded into the one before it (a short title scene into the one after it). If fewer
    than 3 chapters are left the list is empty: put no chapters in the description.
    """
    total = total_seconds(tl) if total is None else total
    out, hook = [], False
    for it in tl:
        sc = it["scene"]
        if sc["type"] == "end":
            continue
        start = int(round(it["start"]))
        title = re.sub(r"[<>]", "", str(sc.get("heading") or "")).strip()[:100] or f"Part {len(out) + 1}"
        if not out:
            hook = sc["type"] == "title"
            out.append({"start": 0, "title": "Intro" if hook else title})
        elif hook and len(out) == 1 and start < CHAPTER_MIN:
            out[0]["title"], hook = title, False
        elif start - out[-1]["start"] >= CHAPTER_MIN:
            out.append({"start": start, "title": title})
    while len(out) > 1 and total - out[-1]["start"] < CHAPTER_MIN:
        out.pop()
    return out if len(out) >= CHAPTER_COUNT else []


def chapter_lines(chaps):
    """Chapters as description text, one '0:00 Title' per line."""
    def stamp(s):
        return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"
    return "\n".join(f"{stamp(c['start'])} {c['title']}" for c in chaps)


# ---------- building a video ----------

def _ff(cmd):
    try:
        return run(cmd)
    except SystemExit as e:
        raise RenderError(str(e)) from None
    except RenderError:
        raise
    except Exception as e:
        raise RenderError(f"{type(e).__name__}: {e}") from e


def _need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise RenderError(f"{tool} is not installed. See README, 'Install'.")


def _workdir(ep):
    BUILD.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", str(ep["id"]))
    return Path(tempfile.mkdtemp(prefix=f"{safe}-", dir=BUILD))     # unique, so parallel renders never collide


def draw_frames(ep, cfg, tl, G, work, tag="f", fade=0.2):
    """Draw every still the video needs. Returns [(png path, frames to hold it)]."""
    fps = tl[0]["fps"]
    spans = [(it["f0"], it["nf"]) for it in tl]
    real = sum(1 for it in tl if it["scene"]["type"] != "end")
    step = max(1, round(fade * fps / 3)) if fade > 0 else 0
    frames, prev, pending = [], None, []
    with ThreadPoolExecutor(4) as pool:
        def emit(img, n):
            path = Path(work) / f"{tag}{len(frames):04}.png"
            frames.append((path, n))
            pending.append(pool.submit(img.save, path, compress_level=1))
            if len(pending) > 8:
                pending.pop(0).result()
        for si, it in enumerate(tl):
            scene = it["scene"]
            plan = plan_scene(ep, scene, G)
            base = draw_base(ep, cfg, G, scene, plan, f"{si + 1} / {real}" if scene["type"] != "end" else None)
            items = plan["items"]
            reveals = [min(it["nf"] - 1, round((0.6 + it["spoken"] * 0.6 * i / max(items, 1)) * fps)) for i in range(items)]
            cuts = sorted({0, *(f for f, _ in it["caps"]), *reveals})
            for ci, f in enumerate(cuts):
                end = cuts[ci + 1] if ci + 1 < len(cuts) else it["nf"]
                shown = sum(1 for r in reveals if r <= f)
                img, d = draw_scene(ep, scene, plan, base, G, shown)
                draw_caption(d, next((c for cf, c in reversed(it["caps"]) if cf <= f), ""), G)
                draw_progress(d, ep, G, spans, it["f0"] + f)
                if ci == 0 and prev is not None and step and end - f > 3 * step:    # gentle fade in
                    for k in (1, 2, 3):
                        emit(Image.blend(prev, img, k / 4), step)
                    f += 3 * step
                emit(img, end - f)
                prev = img
        for job in pending:
            job.result()
    return frames


def probe(path):
    """{'duration', 'width', 'height', 'video', 'audio'} read back from a finished file."""
    data = json.loads(_ff(["ffprobe", "-v", "error", "-show_entries",
                           "format=duration:stream=codec_type,width,height", "-of", "json", path]))
    kinds = [s.get("codec_type") for s in data.get("streams", [])]
    vid = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"duration": float(data.get("format", {}).get("duration") or 0), "video": "video" in kinds,
            "audio": "audio" in kinds, "width": vid.get("width"), "height": vid.get("height")}


def check_video(path, seconds, W, H):
    """Raise RenderError unless the file is a W x H video with sound of the expected length."""
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise RenderError(f"{path.name}: ffmpeg wrote no video")
    info = probe(path)
    wrong = []
    if not info["video"]:
        wrong.append("no video stream")
    if not info["audio"]:
        wrong.append("no audio stream")
    if abs(info["duration"] - seconds) > 0.5:
        wrong.append(f"is {info['duration']:.2f} s long, expected {seconds:.2f} s")
    if info["video"] and (info["width"], info["height"]) != (W, H):
        wrong.append(f"is {info['width']}x{info['height']}, expected {W}x{H}")
    if wrong:
        raise RenderError(f"{path.name} failed its check: " + "; ".join(wrong))
    return info


def encode(frames, tl, video, work, v, tag=""):
    """Hold each still for its frames, lay the narration under it, write an mp4."""
    fps, total = tl[0]["fps"], tl[-1]["f0"] + tl[-1]["nf"]
    if sum(n for _, n in frames) != total:
        raise RenderError("internal error: frames do not add up to the timeline")
    listing = Path(work) / f"{tag}frames.txt"
    listing.write_text("".join(f"file '{p}'\nduration {n / fps:.6f}\n" for p, n in frames) + f"file '{frames[-1][0]}'\n")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listing]
    graph = [f"[0:v]format=yuv420p,fps={fps}[v]"]       # convert each still once, then repeat it
    if any(it["wav"] for it in tl):
        n_in, labels = 1, []
        for i, it in enumerate(tl):
            n = round(it["nf"] * 48000 / fps)            # this scene's exact length in samples
            if it["wav"]:
                cmd += ["-i", it["wav"]]
                src, n_in = f"[{n_in}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_len={n},", n_in + 1
            else:
                src = "anullsrc=r=48000:cl=stereo,aformat=sample_fmts=fltp,"
            graph.append(f"{src}atrim=end_sample={n},asetpts=N/SR/TB[a{i}]")
            labels.append(f"[a{i}]")
        graph.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1[a]")
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        graph.append("[1:a]anull[a]")
    cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", str(v["preset"]), "-crf", str(v["crf"]), "-g", str(fps * 5),
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{total / fps:.6f}", "-movflags", "+faststart", video]
    _ff(cmd)
    return total / fps


def _end_scene(ep, cfg, short=False):
    channel = str(cfg.get("channel_name", "the channel"))
    if short:
        main = thumbnail_text(ep)[0]
        return {"type": "end", "heading": "Want the full lesson?", "lines": [main, f"Watch it on {channel} with a grown-up"],
                "narration": "Watch the full lesson on the channel, together with a grown-up."}
    return {"type": "end", "heading": "Great job!", "lines": ["Now build it yourself with a grown-up.", f"More lessons on {channel}"],
            "narration": "Great job! Now try building it yourself, together with a grown-up."}


def _voiced(cfg, tl):
    """True when the narration is a real voice (not silence standing in for one)."""
    if not any(it["wav"] for it in tl):
        return False
    check = getattr(_tts, "voice_on", None)
    return bool(check(cfg)) if check else True


def _place(src, dest):
    shutil.move(str(src), str(dest))


def render(ep, cfg, out_dir):
    """Render one episode into out_dir. Returns (path of video.mp4, its length in seconds).

    Raises LayoutError when something would be clipped (unless video.strict_layout is
    false) and RenderError when ffmpeg fails or the finished file is not what was asked for.
    """
    _need_ffmpeg()
    v = settings(cfg)
    W, H, fps = int(v["width"]), int(v["height"]), int(v["fps"])
    problems = layout_problems(ep, cfg)
    if problems and v["strict_layout"]:
        raise LayoutError(f"{ep['id']}: not rendered, {len(problems)} layout problem(s): " + "; ".join(problems))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    work = _workdir(ep)
    try:
        G = geometry(W, H)
        scenes = list(ep["scenes"]) + ([_end_scene(ep, cfg)] if v["end_card"] else [])
        tl = timeline(scenes, cfg, work, fps)
        frames = draw_frames(ep, cfg, tl, G, work, fade=float(v["fade_seconds"]))
        seconds = encode(frames, tl, work / "video.mp4", work, v)
        check_video(work / "video.mp4", seconds, W, H)
        caps, chaps = captions(tl), chapters(tl)
        (work / "captions.srt").write_text(srt_text(caps))
        (work / "chapters.json").write_text(json.dumps(chaps, indent=2))
        make_thumbnail(ep, cfg, work / "thumbnail.jpg")
        short = None
        if v["shorts"]:
            short = render_short(ep, cfg, out_dir, _work=work)
        meta = {"id": ep["id"], "title": ep.get("title"), "track": ep.get("track"), "duration": round(seconds, 3),
                "width": W, "height": H, "fps": fps, "has_audio": _voiced(cfg, tl), "scenes": len(ep["scenes"]),
                "end_card": bool(v["end_card"]), "captions": len(caps), "chapters": len(chaps),
                "chapters_text": chapter_lines(chaps), "layout_problems": problems,
                "files": {"video": "video.mp4", "captions": "captions.srt", "thumbnail": "thumbnail.jpg",
                          "chapters": "chapters.json", "short": short.name if short else None}}
        (work / "meta.json").write_text(json.dumps(meta, indent=2))
        for name in ("captions.srt", "chapters.json", "thumbnail.jpg", "meta.json", "video.mp4"):
            _place(work / name, out_dir / name)
        (out_dir / "thumbnail.png").unlink(missing_ok=True)     # older renders left a PNG; the JPEG replaces it
        return out_dir / "video.mp4", seconds
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---------- vertical Short ----------

NOT_THE_IDEA = re.compile(r"^(set ?up|set the|before you|check|test|pause|did you spot|the fix)", re.I)


def short_scenes(ep, cfg):
    """The teaser: the hook, the one key idea, and a 'full lesson on the channel' card.

    The key idea is the first explain scene that is not setup or testing (or the safety rule
    if there is none). Set "short_scene": N in the episode JSON to pick scene N yourself.
    """
    scenes = ep["scenes"]
    pick = ep.get("short_scene")
    if isinstance(pick, int) and 1 < pick <= len(scenes) and scenes[pick - 1].get("bullets"):
        key = scenes[pick - 1]
    else:
        listed = [s for s in scenes if s.get("bullets")]
        key = next((s for s in listed if s["type"] == "explain" and not NOT_THE_IDEA.match(s.get("heading") or "")), None) \
            or next((s for s in listed if s["type"] == "safety"), None) or next(iter(listed), None)
    if not key or scenes[0]["type"] != "title":
        return None
    return [scenes[0], dict(key), _end_scene(ep, cfg, short=True)]


def render_short(ep, cfg, out_dir, _work=None):
    """Write short.mp4 (1080x1920, under 60 s) into out_dir. Returns its path, or None if no Short can be made."""
    _need_ffmpeg()
    v = settings(cfg)
    side, fps = min(int(v["width"]), int(v["height"])), int(v["fps"])
    W, H = side, int(round(side * 16 / 9 / 2)) * 2
    G = geometry(W, H)
    scenes = short_scenes(ep, cfg)
    if not scenes:
        print(f"  no Short for {ep['id']}: it has no title + explain scenes to build one from")
        return None
    problems = [msg for sc in scenes for msg in scene_problems(ep, sc, G)]
    if problems:
        print(f"  no Short for {ep['id']}: " + "; ".join(problems))
        return None
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    work = _work or _workdir(ep)
    try:
        while True:
            tl = timeline(scenes, cfg, work, fps, tag="s")
            if total_seconds(tl) <= SHORT_MAX:
                break
            sentences = re.split(r"(?<=[.!?])\s+", scenes[1]["narration"].strip())
            if len(sentences) < 2:
                print(f"  no Short for {ep['id']}: it would be {total_seconds(tl):.0f} s, over the {SHORT_MAX:.0f} s limit")
                return None
            scenes[1]["narration"] = " ".join(sentences[:-1])       # say a little less and try again
        frames = draw_frames(ep, cfg, tl, G, work, tag="s", fade=float(v["fade_seconds"]))
        seconds = encode(frames, tl, work / "short.mp4", work, v, tag="s")
        check_video(work / "short.mp4", seconds, W, H)
        _place(work / "short.mp4", out_dir / "short.mp4")
        return out_dir / "short.mp4"
    finally:
        if not _work:
            shutil.rmtree(work, ignore_errors=True)
