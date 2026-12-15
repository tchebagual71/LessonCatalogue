"""Where everything goes on screen, and whether it fits. Measuring only.

Nothing here draws, writes a file or calls ffmpeg, so `layout_problems(ep, cfg)` is
cheap enough to run on every episode before rendering. render.py draws from the
same plans, so what is checked here is what ends up in the video.

All sizes are written for a 1080-pixel-high frame and scaled to the real one.
"""
import re
from pathlib import Path
from types import SimpleNamespace

from PIL import ImageFont

from .common import ROOT


class RenderError(RuntimeError):
    """The video could not be made (missing tool, ffmpeg failure, bad output)."""


class LayoutError(RenderError):
    """Something would be clipped or too small to read."""


# kind of text -> (largest, smallest readable) font size in pixels at 1080p
SIZES = {"title": (96, 56), "heading": (60, 40), "bullet": (48, 34), "prompt": (42, 30),
         "code": (36, 22), "caption": (40, 32), "where": (28, 22)}
# a heading gives up size only while the body under it is smaller than this
COMFORT = {"bullet": 42, "prompt": 36, "code": 27}
WRAP_BELOW = 30                 # code that would be smaller than this wraps its long lines instead
TAGS = {"safety": "SAFETY CHECK", "prompt": "ASK THE AI", "recap": "RECAP"}
CAPTION_WORDS, CAPTION_CHARS = 13, 84
PROMPT_HEADER = "You type this to the AI:"
TITLE_SUB = "Watch and build with a grown-up"

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/Library/Fonts", "/System/Library/Fonts/Supplemental",
             "C:/Windows/Fonts", str(ROOT / "fonts")]
FONT_FILES = {"bold": ["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"],
              "regular": ["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"],
              "mono": ["DejaVuSansMono.ttf", "Menlo.ttc", "Courier New.ttf", "consola.ttf"]}
_font_cache, _wrap_cache, _glyph_cache = {}, {}, {}


def font(kind, size):
    key = (kind, int(size))
    if key not in _font_cache:
        for d in FONT_DIRS:
            for name in FONT_FILES[kind]:
                p = Path(d) / name
                if p.is_file():
                    _font_cache[key] = ImageFont.truetype(str(p), key[1])
                    return _font_cache[key]
        raise RenderError(f"No {kind} font found. Put a .ttf in {ROOT / 'fonts'} named {FONT_FILES[kind][0]}")
    return _font_cache[key]


def wrap(text, fnt, width):
    """Word-wrap to a pixel width. Keeps line breaks; a word wider than the line is split."""
    key = (text, fnt.path, fnt.size, int(width))
    if key in _wrap_cache:
        return _wrap_cache[key]
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = f"{cur} {word}".strip()
            if fnt.getlength(trial) <= width:
                cur = trial
                continue
            if cur:
                lines.append(cur)
            cur = word
            while fnt.getlength(cur) > width and len(cur) > 1:
                n = len(cur) - 1
                while n > 1 and fnt.getlength(cur[:n]) > width:
                    n -= 1
                lines.append(cur[:n])
                cur = cur[n:]
        if cur:
            lines.append(cur)
    if len(_wrap_cache) > 20000:
        _wrap_cache.clear()
    _wrap_cache[key] = lines
    return lines


def words_fit(text, fnt, width):
    """True when no single word is wider than the line (so wrap() will not have to split one)."""
    return all(fnt.getlength(w) <= width for w in text.split())


def _greedy(words, max_words, max_chars):
    chunks, cur = [], []
    for word in words:
        if cur and (len(cur) >= max_words or len(" ".join(cur + [word])) > max_chars):
            chunks.append(cur)
            cur = []
        cur.append(word)
    return chunks + ([cur] if cur else [])


def caption_chunks(narration, max_words=CAPTION_WORDS, max_chars=CAPTION_CHARS):
    """Split narration into caption chunks of at most two 42-character lines.

    Breaks at sentence ends; a long sentence is cut into even pieces so no caption is one orphan word.
    """
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", narration.strip()):
        words = sentence.split()
        chunks = _greedy(words, max_words, max_chars)
        if len(chunks) > 1:
            n, total = len(chunks), len(sentence)
            even, cur, seen = [], [], 0
            for word in words:
                cur.append(word)
                seen += len(word) + 1
                if len(even) < n - 1 and seen >= total * (len(even) + 1) / n:
                    even.append(cur)
                    cur = []
            even += [cur] if cur else []
            if all(len(c) <= max_words and len(" ".join(c)) <= max_chars for c in even):
                chunks = even
        out += [" ".join(c) for c in chunks]
    return out


def missing_glyphs(text, kind="regular"):
    """Characters the font cannot draw (they would show as empty boxes), e.g. emoji."""
    fnt = font(kind, 40)

    def sig(ch):
        m = fnt.getmask(ch)
        return m.size, bytes(m)
    if kind not in _glyph_cache:
        _glyph_cache[kind] = {"\U000f0000": sig("\U000f0000")}
    seen, blank = _glyph_cache[kind], _glyph_cache[kind]["\U000f0000"]
    out = []
    for ch in dict.fromkeys(text):
        if ch.isspace() or ch.isascii():
            continue
        if ch not in seen:
            seen[ch] = sig(ch)
        if seen[ch] == blank:
            out.append(ch)
    return out


# ---------- geometry ----------

def geometry(W, H):
    """Fixed regions of the frame. Works for landscape (lesson) and tall (Short) frames."""
    s = min(W, H) / 1080
    tall = H > W

    def p(v):
        return int(round(v * s))
    g = SimpleNamespace(W=W, H=H, s=s, p=p, tall=tall, bar=p(18), x0=p(70 if not tall else 60),
                        x1=W - p(90 if not tall else 60), head_y=p(44 + (120 if tall else 0)))
    # the caption band; on a tall frame it sits above the area the Shorts buttons cover
    g.cap_y0, g.cap_y1 = (H - p(640), H - p(390)) if tall else (H - p(170), H)
    g.cap_lines = 4 if tall else 2
    g.cap_w = W - p(200 if tall else 240)
    g.body_bottom = g.cap_y0 - p(18)
    g.head_lines = 3 if tall else 2
    return g


def fit_caption(text, G):
    """(font size, lines) for one caption chunk; size is None when it cannot fit."""
    hi, lo = SIZES["caption"]
    lines = []
    for size in range(hi, lo - 1, -2):
        lines = wrap(text, font("regular", G.p(size)), G.cap_w)
        if len(lines) <= G.cap_lines:
            return size, lines
    return None, lines


def _head(scene, G, size):
    """Heading lines, the y of the first one and the y where the body may start."""
    p = G.p
    y = G.head_y + p(72) + (p(44) if TAGS.get(scene["type"]) else 0)
    width = G.x1 - G.x0 - (p(170) if scene["type"] == "prompt" else 0)   # room for Sprocket
    lines = wrap(scene.get("heading") or "", font("bold", p(size)), width)
    shown = lines[:G.head_lines]
    return lines, y, y + len(shown) * p(size * 1.23) + p(size * 0.4)


def _bullets(scene, G, top, size):
    p = G.p
    fnt, lh, gap = font("regular", p(size)), p(size * 1.3), p(size * 0.55)
    tx = G.x0 + p(70)
    rows, y = [], top
    for bullet in scene.get("bullets") or []:
        lines = wrap(str(bullet), fnt, G.x1 - tx - p(24))
        rows.append((y, lines))
        y += len(lines) * lh + gap
    bottom = y - gap if rows else top
    return bottom <= G.body_bottom, {"size": size, "rows": rows, "lh": lh, "tx": tx, "bottom": bottom, "items": len(rows)}


def _where(scene, G):
    text = PROMPT_HEADER if scene["type"] == "prompt" else str(scene.get("where") or scene.get("language") or "")
    hi, lo = SIZES["where"]
    width = G.x1 - G.x0 - G.p(60) - (G.p(130) if scene["type"] == "prompt" else 0)
    for size in range(hi, lo - 1, -2):
        if font("bold", G.p(size)).getlength(text) <= width:
            return text, size, True
    return text, lo, False


def _prompt(scene, G, top, size):
    p = G.p
    fnt, lh, pad = font("regular", p(size)), p(size * 1.34), p(34)
    lines = wrap(scene.get("code") or "", fnt, G.x1 - G.x0 - 2 * pad)
    body_top = top + p(66)
    bottom = body_top + len(lines) * lh + p(22)
    return bottom <= G.body_bottom, {"size": size, "lines": lines, "lh": lh, "pad": pad, "top": top,
                                    "body_top": body_top, "bottom": bottom, "items": len(lines)}


def code_rows(lines, max_cols):
    """Screen rows for code: [(line index, from, to, indent, is first row)]. Long lines continue on the next row."""
    rows, max_cols = [], max(8, max_cols)
    for n, line in enumerate(lines):
        start, ind, first = 0, 0, True
        while True:
            rest, room = line[start:], max_cols - ind
            if len(rest) <= room:
                rows.append((n, start, len(line), ind, first))
                break
            cut = rest.rfind(" ", 1, room + 1)
            if cut <= len(rest) - len(rest.lstrip()):       # no space to break at (or only the indent)
                cut = room
            rows.append((n, start, start + cut, ind, first))
            start += cut
            while start < len(line) and line[start] == " ":
                start += 1
            if first:
                ind, first = min(len(line) - len(line.lstrip()) + 4, max_cols // 2), False
            if start >= len(line):
                break
    return rows


def _code(scene, G, top, size, soft_wrap=False):
    p = G.p
    lines = (scene.get("code") or "").replace("\t", "    ").split("\n")
    fnt = font("mono", p(size))
    cw, lh, pad = fnt.getlength("M"), max(1, p(size * 1.28)), p(34)
    body_top = top + p(60)
    max_cols = int((G.x1 - G.x0 - 2 * pad) // cw) - 4          # 4 = line number gutter
    max_rows = int((G.body_bottom - p(14) - body_top) // lh)
    rows = code_rows(lines, max_cols) if soft_wrap else [(n, 0, len(l), 0, True) for n, l in enumerate(lines)]
    bottom = body_top + len(rows) * lh + p(14)
    fits = len(rows) <= max_rows and (soft_wrap or max(len(l) for l in lines) <= max_cols)
    return fits, {"size": size, "lines": lines, "rows": rows, "lh": lh, "cw": cw, "pad": pad, "top": top,
                  "body_top": body_top, "bottom": bottom, "items": len(lines), "max_rows": max_rows}


def _fit_code(scene, G, top):
    """Biggest code font that fits. Long lines wrap onto a second row rather than shrink everything."""
    hi, lo = SIZES["code"]
    plain = next(((s, pl) for s in range(hi, lo - 1, -1) for ok, pl in [_code(scene, G, top, s)] if ok), None)
    if plain and plain[0] >= WRAP_BELOW:
        return plain
    wrapped = next(((s, pl) for s in range(WRAP_BELOW, lo - 1, -1) for ok, pl in [_code(scene, G, top, s, True)] if ok), None)
    if wrapped and (not plain or wrapped[0] > plain[0] + 1):
        return wrapped
    return plain or (0, _code(scene, G, top, lo, True)[1])


_BODY = {"bullet": _bullets, "prompt": _prompt}


def _fit_body(kind, scene, G, top):
    if kind == "code":
        return _fit_code(scene, G, top)
    hi, lo = SIZES[kind]
    for size in range(hi, lo - 1, -1):
        ok, plan = _BODY[kind](scene, G, top, size)
        if ok:
            return size, plan
    return 0, plan


def _plan_title(ep, scene, G):
    p = G.p
    text = scene.get("heading") or ep.get("title") or ""
    top, bottom = G.head_y + p(80), G.body_bottom
    if G.tall:
        mascot = p(360)
        tx, tw, extra = G.x0 + p(20), G.x1 - G.x0 - p(40), p(110) + p(50) + int(mascot * 1.3)
    else:
        mascot = p(400)
        tx = p(150)
        tw, extra = G.x1 - mascot - p(90) - tx, p(110)
    hi, lo = SIZES["title"]
    for size in range(hi, lo - 1, -4):
        lines = wrap(text, font("bold", p(size)), tw)
        block = len(lines) * p(size * 1.2) + extra
        if block <= bottom - top and (size == lo or words_fit(text, font("bold", p(size)), tw)):
            break
    problems = []
    if block > bottom - top:
        problems.append(f"title is too long: {len(lines)} lines at the smallest size ({lo}px) do not fit; shorten the heading")
        lines = lines[:max(1, (bottom - top - extra) // p(lo * 1.2))]
        block = len(lines) * p(lo * 1.2) + extra
    return {"kind": "title", "size": size, "lines": lines, "lh": p(size * 1.2), "tx": tx, "mascot": mascot,
            "y": top + (bottom - top - block) // 2, "items": 0, "problems": problems}


def plan_scene(ep, scene, G):
    """Decide font sizes and positions for one scene. plan['problems'] lists what will not fit."""
    kind = scene["type"]
    if kind == "title":
        return _plan_title(ep, scene, G)
    if kind == "end":
        return {"kind": "end", "items": 0, "problems": []}
    body = kind if kind in ("code", "prompt") else "bullet"
    hi, lo = SIZES["heading"]
    best = None
    for hs in range(hi, lo - 1, -4):
        lines, y, top = _head(scene, G, hs)
        if len(lines) > G.head_lines and hs > lo:
            continue
        bsize, bplan = _fit_body(body, scene, G, top)
        if best is None or bsize > best[0]:
            best = (bsize, hs, lines, y, bplan)
        if bsize >= COMFORT[body]:
            break
    bsize, hs, lines, y, bplan = best
    problems = []
    if len(lines) > G.head_lines:
        problems.append(f"heading needs {len(lines)} lines at the smallest size ({lo}px), only {G.head_lines} fit; shorten it")
    if not bsize:
        small = SIZES[body][1]
        if body == "code":
            n, rows = len(bplan["lines"]), len(bplan["rows"])
            wrapped = f" ({rows} rows once long lines wrap)" if rows > n else ""
            problems.append(f"code would need a font under {small}px: {n} lines{wrapped}, room for {bplan['max_rows']} rows; "
                            "split the scene or shorten it")
        elif body == "prompt":
            room = max(0, (G.body_bottom - bplan["body_top"] - G.p(22)) // bplan["lh"])
            problems.append(f"prompt wraps to {len(bplan['lines'])} lines at the smallest size ({small}px), "
                            f"only {room} fit ({len(scene.get('code') or '')} characters); shorten it")
        else:
            over = bplan["bottom"] - G.body_bottom
            problems.append(f"bullets run {round(over / G.s)}px past the caption bar at the smallest size ({small}px); "
                            "use fewer or shorter bullets")
    plan = {"kind": body, "tag": TAGS.get(kind), "head_size": hs, "head_lines": lines[:G.head_lines], "head_y": y,
            "problems": problems, **bplan}
    if body != "bullet":
        plan["where"], plan["where_size"], ok = _where(scene, G)
        if not ok:
            problems.append(f"the label above the code is too long to show in full ({len(plan['where'])} characters)")
    return plan


def scene_problems(ep, scene, G):
    """Everything wrong with one scene's layout: clipped text, too-small text, undrawable characters."""
    out = list(plan_scene(ep, scene, G)["problems"])
    for chunk in caption_chunks(scene.get("narration") or ""):
        if fit_caption(chunk, G)[0] is None:
            out.append(f"a caption does not fit in {G.cap_lines} lines: {chunk[:40]!r}...")
            break
    shown = " ".join([scene.get("heading") or "", scene.get("narration") or "", str(scene.get("where") or ""),
                      *map(str, scene.get("bullets") or [])])
    code = scene.get("code") or ""
    bad = missing_glyphs(shown + (code if scene["type"] == "prompt" else ""))
    bad += [c for c in missing_glyphs(code, "mono") if c not in bad] if scene["type"] == "code" else []
    if bad:
        out.append("characters the video font cannot draw (they show as boxes): " + " ".join(bad[:8]))
    return out


def layout_problems(ep, cfg):
    """List what would be clipped or unreadable if this episode were rendered. Empty list = safe.

    Each entry names the scene, e.g. "scene 4 (prompt): prompt wraps to 31 lines ...".
    Cheap: fonts are measured, nothing is drawn or written.
    """
    v = (cfg or {}).get("video") or {}
    G = geometry(int(v.get("width", 1920)), int(v.get("height", 1080)))
    out = []
    for n, scene in enumerate(ep.get("scenes") or [], 1):
        try:
            found = scene_problems(ep, scene, G)
        except RenderError:
            raise
        except Exception as e:      # a malformed scene must not crash the checker
            found = [f"layout could not be worked out ({type(e).__name__}: {e})"]
        out += [f"scene {n} ({scene.get('type')}): {msg}" for msg in found]
    return out
