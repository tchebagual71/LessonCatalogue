"""Narration voice: turn scene narration into a wav (or just a duration when silent).

Engines (config.yaml, `tts.engine`):
  auto    piper if the voice model is installed, else espeak, else silence (loud warning)
  piper   neural voice, local and free; install with tools/install_voice.sh
  espeak  robotic fallback (espeak-ng)
  none    no voice; captions only

What render.py relies on:  run(cmd) -> stdout   and   speak(text, wav, cfg) -> seconds.
speak() writes a 48 kHz wav at `wav` for every engine except `none`.

Try a line by hand:  python -m pipeline.tts "Use task.wait to slow the loop." out.wav
"""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import uuid
import wave
from pathlib import Path

from .common import ROOT

INSTALL_HINT = "Install the voice with: bash tools/install_voice.sh   (see README, 'Voice')"
SAMPLE_RATE = 48000
CACHE_VERSION = 1          # bump when a change here should make old cached audio stale

DEFAULTS = {
    "engine": "auto",
    "require_voice": False,            # true: fail instead of rendering a silent video
    "piper_model": "voices/en_US-libritts-high.onnx",
    "piper_speaker": 22,               # only used by voices with more than one speaker
    "espeak_voice": "en-us",
    "espeak_wpm": 165,                 # espeak words per minute at rate 1.0
    "rate": 0.85,                      # 1.0 = the voice's normal speed; lower is slower
    "sentence_pause": 0.4,             # seconds of quiet between sentences
    "lead_silence": 0.25,              # seconds of quiet before the first word
    "tail_silence": 0.15,
    "loudness_lufs": -16.0,            # target loudness; null turns levelling off
    "cache": True,
    "cache_dir": "build/tts-cache",
    "words_per_second": 2.6,           # timing estimate when there is no voice
    "pronunciations": {},              # extra  word: "how to say it"  pairs
}


class CommandError(RuntimeError):
    """A command line tool (ffmpeg, espeak-ng...) returned an error."""


class TTSError(RuntimeError):
    """Narration could not be made. Never swallowed: a render must not ship broken audio."""


def run(cmd):
    cmd = [str(c) for c in cmd]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        raise CommandError(f"Command not found: {cmd[0]}") from None
    if res.returncode != 0:
        raise CommandError(f"Command failed: {' '.join(cmd[:4])} ...\n{res.stderr[-800:]}")
    return res.stdout


def settings(cfg):
    """The tts block of the config with defaults filled in."""
    return {**DEFAULTS, **((cfg or {}).get("tts") or {})}


# ---------- text normalisation (speech only; captions keep the original text) ----------

# Exact words (case matters) -> how to say them. Add project words in config.yaml under
# tts.pronunciations. "Luau" is left alone on purpose: the voice already says "LOO-ow".
SAY = {
    "e.g.": "for example",
    "i.e.": "that is",
    "etc": "et cetera",
    "vs": "versus",
    "and/or": "and or",
    "mcfunction": "M C function",
    "mcmeta": "M C meta",
    "leaderstats": "leader stats",
    "Robux": "Roe bucks",
    "Enum": "ee num",
    "ipairs": "eye pairs",
    "pcall": "pee call",
    "tostring": "to string",
    "tonumber": "to number",
    "GUI": "gooey",
    "Gui": "gooey",
    "WASD": "W A S D",
    "IDs": "I Dees",
    "json": "JSON",
    "npc": "NPC",
}

# Order matters: longer operators first.
OPERATORS = [
    ("==", "equals equals"), ("~=", "is not equal to"), ("!=", "is not equal to"),
    (">=", "is greater than or equal to"), ("<=", "is less than or equal to"),
    ("+=", "plus equals"), ("-=", "minus equals"), ("*=", "times equals"), ("/=", "divide equals"),
    ("->", "arrow"), ("=", "equals"), ("+", "plus"), ("*", "times"), ("<", "is less than"), (">", "is greater than"),
    ("&", "and"),
]

UNITS = {
    "ms": "millisecond", "s": "second", "sec": "second", "secs": "second", "min": "minute", "mins": "minute",
    "px": "pixel", "fps": "frames per second", "x": "times", "Hz": "hertz", "kHz": "kilohertz",
}
_UNIT_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(" + "|".join(sorted(UNITS, key=len, reverse=True)) + r")\b")
_VERSION_RE = re.compile(r"\b(version|java|edition|minecraft|v)(\s*)(\d+)\.(\d+)(?:\.(\d+))?(?![\d])", re.I)
_VERSION3_RE = re.compile(r"(?<![\d.])(\d+)\.(\d+)\.(\d+)(?![\d])")


def _apply_table(text, table):
    for word in sorted(table, key=len, reverse=True):
        text = re.sub(r"(?<![A-Za-z0-9_])" + re.escape(word) + r"(?![A-Za-z0-9_])", str(table[word]), text)
    return text


def _unit(m):
    word = UNITS[m.group(2)]
    if m.group(1) != "1" and word not in ("times", "frames per second", "hertz", "kilohertz"):
        word += "s"
    return f"{m.group(1)} {word}"


def normalise(text, extra=None):
    """Rewrite narration so a voice reads code words the way a teacher would say them."""
    table = {**SAY, **(extra or {})}
    t = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("…", "...")
    t = re.sub(r"\s*(?:—|–|\s--\s|\s-\s)\s*", ", ", t)          # dashes become a short pause
    t = re.sub(r"`|\*\*|(?<!\w)\*(?=\w)|(?<=\w)\*(?!\w)", "", t)             # markdown marks
    t = _apply_table(t, table)

    # version numbers: "Java 1.12" is "one point twelve", not "one point one two"
    t = _VERSION_RE.sub(lambda m: m.group(1) + (m.group(2) or " ") + " point ".join(g for g in m.groups()[2:] if g), t)
    t = _VERSION3_RE.sub(r"\1 point \2 point \3", t)
    t = _UNIT_RE.sub(_unit, t)
    t = re.sub(r"(\d)\s?%", r"\1 percent", t)

    # code punctuation
    t = re.sub(r"\(\s*\)", "", t)                                          # wait() -> wait
    t = re.sub(r"(?<=\s)\.\.(?=\s)", "dot dot", t)                         # Luau join operator
    for sym, word in OPERATORS:
        t = t.replace(sym, f" {word} ")
    t = re.sub(r"(?<![\w.])-(?=\d)", "minus ", t)
    t = re.sub(r"(?<![\w/])/(?=[A-Za-z])", "slash ", t)                    # /give -> slash give
    t = re.sub(r"(?<=\w)/(?=\w)", " slash ", t)                            # data/coins -> data slash coins
    t = re.sub(r"@(?=[A-Za-z])", "at ", t)                                 # @a -> at a
    t = re.sub(r"#(?=\d)", "number ", t)
    t = re.sub(r"#(?=[A-Za-z])", "hash ", t)
    t = re.sub(r"(?<=[A-Za-z0-9_\)\]])\.(?=[A-Za-z_])", " dot ", t)        # task.wait -> task dot wait
    t = re.sub(r"(?<![\w.])\.(?=[A-Za-z])", "dot ", t)                     # .json -> dot json
    t = re.sub(r"(?<=[A-Za-z_\)\]]):(?=[A-Za-z_])", " colon ", t)          # part:Destroy -> part colon Destroy
    t = re.sub(r"(?<=[A-Za-z0-9])_+(?=[A-Za-z0-9])", " ", t)               # spawn_coin -> spawn coin
    t = t.replace("~", " tilde ").replace("^", " caret ")

    # identifiers: RemoteEvent -> Remote Event, HTTPService -> HTTP Service, Vector3 -> Vector 3
    t = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", t)
    t = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z]{2})", " ", t)
    t = re.sub(r"(?<=[A-Za-z]{2})(?=\d)", " ", t)
    t = _apply_table(t, table)                                             # words freed by the splits (ScreenGui)

    t = re.sub(r"[\[\]{}()<>|\\_*`\"]", " ", t)
    t = "".join(ch for ch in t if ch.isascii() or ch.isalpha())           # emoji and other symbols
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.!?;:])", r"\1", t)
    t = re.sub(r",(?:\s*,)+", ",", t)
    return t.strip(" ,")


def sentences(text):
    """Split normalised text into sentences that have something to say."""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if re.search(r"[A-Za-z0-9]", p)]


# ---------- engine choice ----------

_warned = set()


def _warn(msg):
    if msg not in _warned:
        _warned.add(msg)
        bar = "!" * 72
        print(f"\n{bar}\nVOICE WARNING: {msg}\n{bar}\n", file=sys.stderr, flush=True)


def _piper_module():
    """The piper package, or None. (It was renamed from `piper` to `piper_tts`.)"""
    import importlib
    import warnings
    for name in ("piper_tts", "piper"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mod = importlib.import_module(name)
            if hasattr(mod, "PiperVoice"):
                return mod
        except ImportError:
            continue
    return None


def model_path(tts):
    p = Path(str(tts["piper_model"]))
    return p if p.is_absolute() else ROOT / p


def piper_problem(tts):
    """Why piper cannot be used right now, or None when it is ready."""
    model = model_path(tts)
    if not model.is_file() or model.stat().st_size == 0:
        return f"voice model not found: {model}"
    if not Path(str(model) + ".json").is_file():
        return f"voice model settings not found: {model}.json"
    if _piper_module() is None:
        return "the piper-tts package is not installed (pip install piper-tts)"
    return None


def espeak_binary():
    return shutil.which("espeak-ng") or shutil.which("espeak")


def resolve_engine(cfg):
    """Turn the configured engine into the one really used: 'piper', 'espeak' or 'none'."""
    tts = settings(cfg)
    engine = str(tts["engine"]).lower()
    if engine in ("none", "off", "false"):
        return "none"
    if engine == "piper":
        problem = piper_problem(tts)
        if problem:
            raise TTSError(f"tts.engine is piper but {problem}. {INSTALL_HINT}")
        return "piper"
    if engine == "espeak":
        if not espeak_binary():
            raise TTSError("tts.engine is espeak but espeak-ng is not installed (apt install espeak-ng).")
        return "espeak"
    if engine != "auto":
        raise TTSError(f"Unknown tts engine {tts['engine']!r}. Use auto, piper, espeak or none.")
    problem = piper_problem(tts)
    if problem is None:
        return "piper"
    if espeak_binary():
        _warn(f"using the robotic espeak fallback voice because {problem}. {INSTALL_HINT}")
        return "espeak"
    if tts["require_voice"]:
        raise TTSError(f"No voice available ({problem}; espeak-ng not installed) and tts.require_voice is on. {INSTALL_HINT}")
    _warn(f"NO VOICE: this video will be SILENT ({problem}; espeak-ng not installed). {INSTALL_HINT}")
    return "none"


def voice_on(cfg):
    """True when speak() will produce spoken audio (not silence)."""
    return resolve_engine(cfg) != "none"


# ---------- synthesis: each engine returns (16-bit mono samples as bytes, sample rate) ----------

_voices = {}


def _synth_piper(parts, tts):
    mod = _piper_module()
    model = model_path(tts)
    key = (str(model), model.stat().st_mtime_ns)
    if key not in _voices:
        import logging
        for name in ("piper_tts", "piper"):     # older voices log a harmless "Missing phoneme" line per word
            logging.getLogger(name).setLevel(logging.ERROR)
        _voices[key] = mod.PiperVoice.load(str(model))
    voice = _voices[key]
    kwargs = {"length_scale": float(getattr(voice.config, "length_scale", None) or 1.0) / float(tts["rate"])}
    if int(getattr(voice.config, "num_speakers", 1) or 1) > 1:
        speaker = int(tts["piper_speaker"])
        if not 0 <= speaker < voice.config.num_speakers:
            raise TTSError(f"tts.piper_speaker {speaker} is out of range; this voice has {voice.config.num_speakers} speakers.")
        kwargs["speaker_id"] = speaker
    syn = mod.SynthesisConfig(**kwargs)
    rate, out = None, []
    for part in parts:
        audio = b""
        for chunk in voice.synthesize(part, syn):
            rate = chunk.sample_rate
            audio += chunk.audio_int16_bytes
        out.append(audio)
    return out, rate or voice.config.sample_rate


def _synth_espeak(parts, tts, tmp_dir):
    binary = espeak_binary()
    wpm = max(80, round(float(tts["espeak_wpm"]) * float(tts["rate"])))
    rate, out = 22050, []
    for part in parts:
        tmp = tmp_dir / f".espeak-{uuid.uuid4().hex}.wav"
        try:
            run([binary, "-v", tts["espeak_voice"], "-s", wpm, "-w", tmp, "--", part])
            with wave.open(str(tmp), "rb") as w:
                if w.getnchannels() != 1 or w.getsampwidth() != 2:
                    raise TTSError("espeak wrote audio in a format this pipeline does not expect.")
                rate = w.getframerate()
                out.append(w.readframes(w.getnframes()))
        finally:
            tmp.unlink(missing_ok=True)
    return out, rate


def _trim(pcm, rate, keep=0.03, floor=200):
    """Cut the quiet off both ends of 16-bit mono audio so pauses are the ones we choose."""
    import array
    a = array.array("h")
    a.frombytes(pcm[: len(pcm) // 2 * 2])
    n, step = len(a), max(1, rate // 200)
    start = next((i for i in range(0, n, step) if max(abs(v) for v in a[i:i + step]) > floor), None)
    if start is None:
        return b""
    end = next(i for i in range(n, 0, -step) if max(abs(v) for v in a[max(0, i - step):i]) > floor)
    pad = int(rate * keep)
    return a[max(0, start - pad):min(n, end + pad)].tobytes()


def _write_wav(path, pcm, rate):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def wav_seconds(path):
    """Length of a wav, measured from the file itself."""
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _loudness(path):
    """(integrated LUFS, true peak dB) of a file, measured by ffmpeg. LUFS is -inf for silence."""
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "loudnorm=print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True)
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr)
    if res.returncode != 0 or not found:
        raise TTSError("ffmpeg could not measure narration loudness:\n" + res.stderr[-600:])
    data = json.loads(found.group(0))

    def num(key):
        try:
            return float(data[key])
        except (KeyError, ValueError):
            return -math.inf
    return num("input_i"), num("input_tp")


def _finish(raw, out, tts):
    """Level the loudness and convert to 48 kHz mono 16-bit."""
    filters = []
    target = tts["loudness_lufs"]
    if target is not None:
        lufs, peak = _loudness(raw)
        if not math.isfinite(peak) or peak < -60:
            raise TTSError("the voice engine produced silence.")
        if math.isfinite(lufs) and lufs > -60:
            gain = float(target) - lufs
        else:                                   # too short to measure loudness: level by peak instead
            gain = -3.0 - peak
        gain = max(-30.0, min(30.0, gain))
        filters += [f"volume={gain:.2f}dB", "alimiter=limit=0.89:level=false"]
    filters.append(f"aresample={SAMPLE_RATE}")
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", ",".join(filters),
         "-ar", SAMPLE_RATE, "-ac", "1", "-c:a", "pcm_s16le", "-f", "wav", out])


def _synthesise(engine, text, out, tts):
    parts = sentences(text)
    tmp_dir = Path(out).parent
    try:
        clips, rate = _synth_piper(parts, tts) if engine == "piper" else _synth_espeak(parts, tts, tmp_dir)
    except (TTSError, CommandError):
        raise
    except Exception as e:  # onnxruntime and friends raise many types; keep one clear error for callers
        raise TTSError(f"{engine} could not synthesise {text[:60]!r}: {type(e).__name__}: {e}") from e
    clips = [c for c in (_trim(c, rate) for c in clips) if c]
    if not clips:
        raise TTSError(f"{engine} produced no audio for {text[:60]!r}.")

    def quiet(seconds):
        return b"\0\0" * int(rate * max(0.0, float(seconds)))
    pcm = quiet(tts["lead_silence"]) + quiet(tts["sentence_pause"]).join(clips) + quiet(tts["tail_silence"])
    raw = tmp_dir / f".raw-{uuid.uuid4().hex}.wav"
    try:
        _write_wav(raw, pcm, rate)
        _finish(raw, out, tts)
    finally:
        raw.unlink(missing_ok=True)


def _checked_seconds(path):
    try:
        seconds = wav_seconds(path)
    except (wave.Error, EOFError, OSError) as e:
        raise TTSError(f"narration file {path} is not a readable wav: {e}") from e
    if seconds < 0.05:
        raise TTSError(f"narration file {path} is empty.")
    return seconds


# ---------- cache ----------

def cache_key(engine, text, tts):
    """Everything that changes the sound goes in here. `text` is already normalised."""
    ident = {"v": CACHE_VERSION, "engine": engine, "text": text, "rate": float(tts["rate"]),
             "pause": float(tts["sentence_pause"]), "lead": float(tts["lead_silence"]),
             "tail": float(tts["tail_silence"]), "lufs": tts["loudness_lufs"], "sr": SAMPLE_RATE}
    if engine == "piper":
        model = model_path(tts)
        ident.update(model=model.name, size=model.stat().st_size, speaker=int(tts["piper_speaker"]))
    else:
        ident.update(model=str(tts["espeak_voice"]), wpm=float(tts["espeak_wpm"]))
    return hashlib.sha256(json.dumps(ident, sort_keys=True).encode()).hexdigest()


def _cache_dir(tts):
    p = Path(str(tts["cache_dir"]))
    return p if p.is_absolute() else ROOT / p


def _place(src, dest):
    """Copy src to dest so that dest is never seen half-written (safe with parallel renders)."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.parent / f".{dest.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp"
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


# ---------- the one function the renderer calls ----------

def estimate_seconds(text, tts):
    return max(2.5, len(text.split()) / float(tts["words_per_second"]))


def speak(text, wav, cfg):
    """Return narration length in seconds. Writes `wav` unless tts.engine is none.

    Raises TTSError (never exits) when a voice is configured but audio cannot be made.
    With engine auto and no voice installed, writes silence of the estimated length so
    the render still works, after a loud warning (or raises if tts.require_voice).
    """
    tts = settings(cfg)
    configured = str(tts["engine"]).lower()
    engine = resolve_engine(cfg)
    wav = Path(wav)
    if engine == "none":
        seconds = estimate_seconds(text, tts)
        if configured not in ("none", "off", "false"):
            wav.parent.mkdir(parents=True, exist_ok=True)
            tmp = wav.parent / f".{wav.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp"
            try:
                _write_wav(tmp, b"\0\0" * int(SAMPLE_RATE * seconds), SAMPLE_RATE)
                os.replace(tmp, wav)
            finally:
                tmp.unlink(missing_ok=True)
        return seconds

    spoken = normalise(text, tts["pronunciations"])
    if not sentences(spoken):
        raise TTSError(f"Nothing to say in narration {text[:60]!r}.")

    if not tts["cache"]:
        wav.parent.mkdir(parents=True, exist_ok=True)
        tmp = wav.parent / f".{wav.stem}.{os.getpid()}.{uuid.uuid4().hex}.tmp.wav"
        try:
            _synthesise(engine, spoken, tmp, tts)
            seconds = _checked_seconds(tmp)
            os.replace(tmp, wav)
        finally:
            tmp.unlink(missing_ok=True)
        return seconds

    cache = _cache_dir(tts)
    cache.mkdir(parents=True, exist_ok=True)
    cached = cache / (cache_key(engine, spoken, tts) + ".wav")
    if cached.is_file():
        try:
            _checked_seconds(cached)
        except TTSError:
            cached.unlink(missing_ok=True)      # damaged entry: make it again
    if not cached.is_file():
        tmp = cache / f".{cached.stem}.{os.getpid()}.{uuid.uuid4().hex}.tmp.wav"
        try:
            _synthesise(engine, spoken, tmp, tts)
            _checked_seconds(tmp)
            os.replace(tmp, cached)             # atomic: other renders see all of it or none
        finally:
            tmp.unlink(missing_ok=True)
    _place(cached, wav)
    return _checked_seconds(wav)


def main(argv=None):
    import argparse
    from .common import load_config
    ap = argparse.ArgumentParser(description="Speak one line with the configured voice.")
    ap.add_argument("text")
    ap.add_argument("wav", nargs="?", help="where to write the audio; leave out to only print the spoken text")
    ap.add_argument("--engine", choices=["auto", "piper", "espeak"])
    ap.add_argument("--speaker", type=int, help="piper speaker number, to try other voices")
    ap.add_argument("--rate", type=float)
    args = ap.parse_args(argv)
    cfg = load_config()
    cfg["tts"] = settings(cfg)
    for key, val in (("engine", args.engine), ("piper_speaker", args.speaker), ("rate", args.rate)):
        if val is not None:
            cfg["tts"][key] = val
    print("spoken text:", normalise(args.text, cfg["tts"]["pronunciations"]))
    if args.wav:
        if cfg["tts"]["engine"] == "none":
            cfg["tts"]["engine"] = "auto"
        print("engine:", resolve_engine(cfg))
        print(f"wrote {args.wav}: {speak(args.text, args.wav, cfg):.2f} seconds")


if __name__ == "__main__":
    main()
