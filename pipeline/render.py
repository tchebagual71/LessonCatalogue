"""Turn an episode JSON into an MP4 (plus captions .srt and a thumbnail).

Frames are drawn with Pillow only when something on screen changes, then ffmpeg
holds each frame for its duration, so a 3-minute video is about 100 images.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .common import BUILD, ROOT

BG, PANEL, INK, DIM = "#0f1226", "#1b2040", "#f4f6ff", "#9aa3c7"
ACCENT = {"roblox": "#4cc9f0", "roblox-safety": "#ff9f1c", "minecraft": "#7bd657", "ai-basics": "#c77dff", "bug-hunt": "#ff5d73"}
TRACK_LABEL = {"roblox": "ROBLOX STUDIO", "roblox-safety": "ROBLOX SAFETY",
               "minecraft": "MINECRAFT JAVA", "ai-basics": "AI SIDEKICK", "bug-hunt": "BUG HUNTERS"}
SYNTAX = {"comment": "#7c86b0", "string": "#b9f18c", "number": "#ffc66d", "keyword": "#ff7ab6", "builtin": "#4cc9f0"}
LUAU_KW = set("and break continue do else elseif end false for function if in local nil not or repeat return then true until while".split())
LUAU_BUILTIN = set("game script workspace task print warn pcall Instance Vector3 CFrame Color3 BrickColor Enum math string table os tostring tonumber pairs ipairs".split())
TOKEN = re.compile(r"(?P<comment>--.*|//.*|#.*$)|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>[A-Za-z_]\w*)")

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/Library/Fonts", "/System/Library/Fonts/Supplemental",
             "C:/Windows/Fonts", str(ROOT / "fonts")]
FONT_FILES = {"bold": ["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"],
              "regular": ["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"],
              "mono": ["DejaVuSansMono.ttf", "Menlo.ttc", "Courier New.ttf", "consola.ttf"]}
_font_cache = {}


def font(kind, size):
    key = (kind, size)
    if key not in _font_cache:
        for d in FONT_DIRS:
            for name in FONT_FILES[kind]:
                p = Path(d) / name
                if p.is_file():
                    _font_cache[key] = ImageFont.truetype(str(p), size)
                    return _font_cache[key]
        sys.exit(f"No {kind} font found. Put a .ttf in {ROOT / 'fonts'} named {FONT_FILES[kind][0]}")
    return _font_cache[key]


def wrap(text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def caption_chunks(narration, max_words=13):
    """Split narration into short caption chunks, breaking at sentence ends where possible."""
    chunks = []
    for sentence in re.split(r"(?<=[.!?])\s+", narration.strip()):
        words = sentence.split()
        while words:
            chunks.append(" ".join(words[:max_words]))
            words = words[max_words:]
    return chunks


# ---------- drawing ----------

def base_frame(ep, scene, cfg, W, H):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    accent = ACCENT.get(ep["track"], "#4cc9f0")
    d.rectangle([0, 0, 18, H], fill=accent)
    d.text((70, 44), cfg["channel_name"], font=font("bold", 30), fill=DIM)
    label = TRACK_LABEL.get(ep["track"], ep["track"].upper())
    lw = font("bold", 26).getlength(label)
    d.rounded_rectangle([W - 90 - lw - 40, 36, W - 90, 86], 25, fill=accent)
    d.text((W - 90 - lw - 20, 45), label, font=font("bold", 26), fill=BG)
    if scene["type"] != "title" and scene.get("heading"):
        tag = {"safety": "SAFETY CHECK", "prompt": "ASK THE AI", "recap": "RECAP"}.get(scene["type"])
        y = 120
        if tag:
            d.text((70, y), tag, font=font("bold", 28), fill=accent)
            y += 44
        for line in wrap(scene["heading"], font("bold", 60), W - 180)[:2]:
            d.text((70, y), line, font=font("bold", 60), fill=INK)
            y += 74
        scene["_top"] = y + 26
    return img


def draw_caption(d, text, W, H):
    d.rectangle([18, H - 170, W, H], fill="#090b18")
    lines = wrap(text, font("regular", 40), W - 240)[:2]
    y = H - 85 - len(lines) * 26
    for line in lines:
        w = font("regular", 40).getlength(line)
        d.text(((W - w) / 2 + 9, y), line, font=font("regular", 40), fill=INK)
        y += 52


def draw_title(d, ep, scene, W, H):
    accent = ACCENT.get(ep["track"], "#4cc9f0")
    lines = wrap(scene.get("heading") or ep["title"], font("bold", 96), W - 320)[:4]
    y = (H - 170 - len(lines) * 116) / 2 - 20
    for line in lines:
        d.text((150, y), line, font=font("bold", 96), fill=INK)
        y += 116
    d.rectangle([150, y + 18, 330, y + 28], fill=accent)
    d.text((150, y + 54), "Watch and build with a grown-up", font=font("regular", 40), fill=DIM)


def draw_bullets(d, ep, scene, shown, W, H):
    accent = ACCENT.get(ep["track"], "#4cc9f0")
    y = scene.get("_top", 260)
    fnt = font("regular", 48)
    for bullet in scene.get("bullets", [])[:shown]:
        d.ellipse([84, y + 20, 108, y + 44], fill=accent)
        for line in wrap(bullet, fnt, W - 330):
            d.text((140, y), line, font=fnt, fill=INK)
            y += 62
        y += 26


def draw_code(d, ep, scene, shown, W, H):
    accent = ACCENT.get(ep["track"], "#4cc9f0")
    is_prompt = scene["type"] == "prompt"
    top = scene.get("_top", 260)
    x0, x1, y1 = 70, W - 90, H - 200
    d.rounded_rectangle([x0, top, x1, y1], 22, fill=PANEL)
    header = "You type this to the AI:" if is_prompt else scene.get("where", scene.get("language", ""))
    d.text((x0 + 30, top + 18), header, font=font("bold", 28), fill=accent)
    body_top, pad = top + 70, 34
    if is_prompt:
        fnt = font("regular", 42)
        lines = wrap(scene["code"], fnt, x1 - x0 - 2 * pad)
        y = body_top
        for line in lines[:shown]:
            d.text((x0 + pad, y), line, font=fnt, fill=INK)
            y += 56
        return
    lines = scene["code"].replace("\t", "    ").split("\n")
    longest = max(len(l) for l in lines) + 4
    size = 36
    while size > 18 and (font("mono", size).getlength("M") * longest > x1 - x0 - 2 * pad
                         or len(lines) * size * 1.38 > y1 - body_top - 20):
        size -= 1
    fnt, cw, lh = font("mono", size), font("mono", size).getlength("M"), size * 1.38
    lang = scene.get("language")
    for i, line in enumerate(lines[:shown]):
        y = body_top + i * lh
        d.text((x0 + pad, y), f"{i + 1:>2}", font=fnt, fill="#4a5380")
        xo = x0 + pad + cw * 4
        d.text((xo, y), line, font=fnt, fill=INK)
        if lang == "text":
            continue
        for m in TOKEN.finditer(line):
            kind, tok = m.lastgroup, m.group()
            if kind == "comment":
                if lang == "luau" and not tok.startswith("--"):
                    continue
                if lang in ("json", "java") and tok.startswith("#"):
                    continue
            if kind == "word":
                kind = "keyword" if tok in LUAU_KW else "builtin" if tok in LUAU_BUILTIN else None
                if lang != "luau" or not kind:
                    continue
            d.text((xo + cw * m.start(), y), tok, font=fnt, fill=SYNTAX[kind])
            if kind == "comment":
                break


def reveal_count(scene, W):
    if scene["type"] == "prompt":
        return len(wrap(scene["code"], font("regular", 42), W - 160 - 68))
    if scene["type"] == "code":
        return scene["code"].count("\n") + 1
    return len(scene.get("bullets", []))


# ---------- audio ----------

def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"Command failed: {' '.join(map(str, cmd[:4]))} ...\n{res.stderr[-800:]}")
    return res.stdout


def speak(text, wav, cfg):
    """Return narration length in seconds. Writes wav only when a voice engine is on."""
    tts = cfg["tts"]
    if tts["engine"] == "none":
        return max(2.5, len(text.split()) / tts["words_per_second"])
    if tts["engine"] == "piper":
        model = ROOT / tts["piper_model"]
        if not model.is_file():
            sys.exit(f"Voice model not found: {model}. See README, 'Voice'.")
        res = subprocess.run([sys.executable, "-m", "piper", "--model", str(model), "--output_file", str(wav)],
                             input=text, capture_output=True, text=True)
        if res.returncode != 0:
            sys.exit("piper failed: " + res.stderr[-600:])
        return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
    sys.exit(f"Unknown tts engine {tts['engine']!r}")


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


# ---------- main ----------

def render(ep, cfg, out_dir):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not installed. See README, 'Install'.")
    W, H = cfg["video"]["width"], cfg["video"]["height"]
    work = BUILD / ep["id"]
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    frames, audio_parts, srt, clock, n_img = [], [], [], 0.0, 0
    for si, scene in enumerate(ep["scenes"]):
        wav = work / f"voice{si:02}.wav"
        spoken = speak(scene["narration"], wav, cfg)
        dur = spoken + 0.8
        if cfg["tts"]["engine"] != "none":
            padded = work / f"audio{si:02}.wav"
            run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "apad", "-t", f"{dur:.3f}",
                 "-ar", "48000", "-ac", "2", padded])
            audio_parts.append(padded)

        chunks = caption_chunks(scene["narration"])
        total_words = sum(len(c.split()) for c in chunks)
        cap_times, t = [], 0.0
        for c in chunks:
            cap_times.append(t)
            t += spoken * len(c.split()) / total_words
        for i, c in enumerate(chunks):
            end = cap_times[i + 1] if i + 1 < len(chunks) else spoken
            srt.append(f"{len(srt) + 1}\n{srt_time(clock + cap_times[i])} --> {srt_time(clock + end)}\n{c}\n")

        base = base_frame(ep, scene, cfg, W, H)
        items = reveal_count(scene, W)
        rev_times = [0.6 + (spoken * 0.6) * i / max(items, 1) for i in range(items)]
        cuts = sorted({0.0, *cap_times, *rev_times})
        for ci, start in enumerate(cuts):
            end = cuts[ci + 1] if ci + 1 < len(cuts) else dur
            if end - start < 0.04:
                continue
            img = base.copy()
            d = ImageDraw.Draw(img)
            shown = sum(1 for r in rev_times if r <= start + 1e-6)
            if scene["type"] == "title":
                draw_title(d, ep, scene, W, H)
            elif scene["type"] in ("code", "prompt"):
                draw_code(d, ep, scene, shown, W, H)
            else:
                draw_bullets(d, ep, scene, shown, W, H)
            if si == 0 and ci == 0:
                img.save(out_dir / "thumbnail.png", compress_level=1)
            cap = max(i for i, ct in enumerate(cap_times) if ct <= start + 1e-6)
            draw_caption(d, chunks[cap], W, H)
            path = work / f"f{n_img:04}.png"
            img.save(path, compress_level=1)
            frames.append((path, end - start))
            n_img += 1
        clock += dur

    listing = "".join(f"file '{p}'\nduration {d:.3f}\n" for p, d in frames) + f"file '{frames[-1][0]}'\n"
    (work / "frames.txt").write_text(listing)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", work / "frames.txt"]
    if audio_parts:
        (work / "audio.txt").write_text("".join(f"file '{p}'\n" for p in audio_parts))
        cmd += ["-f", "concat", "-safe", "0", "-i", work / "audio.txt"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    video = out_dir / "video.mp4"
    cmd += ["-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "160k", "-t", f"{clock:.3f}", "-movflags", "+faststart", video]
    run(cmd)
    (out_dir / "captions.srt").write_text("\n".join(srt))
    return video, clock
