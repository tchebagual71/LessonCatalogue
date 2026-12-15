"""Tests for the narration voice. Run: python -m pytest tests/test_tts.py

Synthesis tests are skipped when no voice engine (or ffmpeg) is installed.
"""
import shutil
import sys
import threading
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import tts  # noqa: E402
from pipeline.tts import TTSError, normalise  # noqa: E402

HAVE_FFMPEG = shutil.which("ffmpeg") is not None
HAVE_ESPEAK = tts.espeak_binary() is not None and HAVE_FFMPEG
HAVE_PIPER = tts.piper_problem(tts.settings({})) is None and HAVE_FFMPEG
needs_espeak = pytest.mark.skipif(not HAVE_ESPEAK, reason="espeak-ng or ffmpeg not installed")
needs_piper = pytest.mark.skipif(not HAVE_PIPER, reason="piper voice not installed (bash tools/install_voice.sh)")
needs_voice = pytest.mark.skipif(not (HAVE_ESPEAK or HAVE_PIPER), reason="no voice engine installed")


def cfg_for(tmp_path, **over):
    return {"tts": {"engine": "auto", "cache_dir": str(tmp_path / "cache"), **over}}


# ---------- normalisation ----------

@pytest.mark.parametrize("text,spoken", [
    ("Use task.wait(0.5), never wait()!", "Use task dot wait 0.5, never wait!"),
    ("Open pack.mcmeta now.", "Open pack dot M C meta now."),
    ("Save it as spawn_coin.mcfunction.", "Save it as spawn coin dot M C function."),
    ("The RemoteEvent lives in ReplicatedStorage.", "The Remote Event lives in Replicated Storage."),
    ("Find leaderstats in the Explorer.", "Find leader stats in the Explorer."),
    ("A ScreenGui holds the button.", "A Screen gooey holds the button."),
    ("Call onTouch from goGhost.", "Call on Touch from go Ghost."),
    ("HTTPService is off.", "HTTP Service is off."),
    ("Vector3.new makes a size.", "Vector 3 dot new makes a size."),
    ("coins += 1", "coins plus equals 1"),
    ("if coins == 10 then", "if coins equals equals 10 then"),
    ("speed ~= 16", "speed is not equal to 16"),
    ("x = 2", "x equals 2"),
    ("Type /give @a diamond 5.", "Type slash give at a diamond 5."),
    ("Look in data/coins/function.", "Look in data slash coins slash function."),
    ("Wait 5s then 1s more.", "Wait 5 seconds then 1 second more."),
    ("Play it at 2x speed, 50% done.", "Play it at 2 times speed, 50 percent done."),
    ("That is from Java 1.12.", "That is from Java 1 point 12."),
    ("Minecraft Java Edition 26.4 datapack", "Minecraft Java Edition 26 point 4 datapack"),
    ("part:Destroy() removes it.", "part colon Destroy removes it."),
    ("Free Robux is always a scam.", "Free Roe bucks is always a scam."),
    ("A kid and a grown-up — together.", "A kid and a grown-up, together."),
    ("Say `print` out **loud**.", "Say print out loud."),
])
def test_normalise(text, spoken):
    assert normalise(text) == spoken


def test_normalise_leaves_plain_sentences_alone():
    for s in ["Ask a grown-up before you make an account.", "Luau is the language Roblox uses.",
              "Wait 0.5 seconds, then press Play.", "It's 26 blocks tall, isn't it?", "AI can be wrong. Check its work!"]:
        assert normalise(s) == s


def test_normalise_extra_pronunciations_win():
    assert normalise("Sprocket uses Robux.", {"Sprocket": "Sprokket", "Robux": "R bucks"}) == "Sprokket uses R bucks."


def test_normalise_drops_emoji_and_is_stable():
    once = normalise("Great job \U0001F600 coders… see task.wait and leaderstats!")
    assert "\U0001F600" not in once and "..." in once
    assert normalise(once) == once


def test_sentences():
    assert tts.sentences("Version 26 point 4 is new. Ready? Go! ...") == ["Version 26 point 4 is new.", "Ready?", "Go!"]


def test_real_episode_narration_has_nothing_unspeakable():
    import json
    eps = sorted((Path(__file__).resolve().parent.parent / "episodes").glob("*.json"))
    for path in eps:
        try:
            scenes = json.loads(path.read_text()).get("scenes", [])
        except ValueError:
            continue            # being written right now by someone else; the schema check covers it
        for sc in scenes:
            spoken = normalise(sc.get("narration", ""))
            assert tts.sentences(spoken), f"{path.name}: nothing to say in {sc.get('narration')!r}"
            assert not set(spoken) & set("=+<>_/\\{}[]()@#~^*`|"), f"{path.name}: {spoken!r}"


# ---------- engine selection ----------

def test_none_gives_estimate_and_no_file(tmp_path):
    wav = tmp_path / "v.wav"
    cfg = {"tts": {"engine": "none", "words_per_second": 2.0}}
    assert tts.resolve_engine(cfg) == "none"
    assert tts.speak("one two three four five six seven eight nine ten", wav, cfg) == 5.0
    assert tts.speak("short", wav, cfg) == 2.5
    assert not wav.exists()


def test_unknown_engine_raises(tmp_path):
    with pytest.raises(TTSError):
        tts.speak("hello", tmp_path / "v.wav", {"tts": {"engine": "robotvoice"}})


def test_piper_without_model_raises_not_exits(tmp_path):
    cfg = {"tts": {"engine": "piper", "piper_model": str(tmp_path / "missing.onnx")}}
    with pytest.raises(TTSError, match="install_voice"):
        tts.speak("hello", tmp_path / "v.wav", cfg)


def test_auto_prefers_piper_then_espeak_then_none(tmp_path, monkeypatch, capsys):
    cfg = cfg_for(tmp_path)
    monkeypatch.setattr(tts, "piper_problem", lambda t: None)
    monkeypatch.setattr(tts, "espeak_binary", lambda: "/usr/bin/espeak-ng")
    assert tts.resolve_engine(cfg) == "piper"
    monkeypatch.setattr(tts, "piper_problem", lambda t: "voice model not found")
    tts._warned.clear()
    assert tts.resolve_engine(cfg) == "espeak"
    assert "VOICE WARNING" in capsys.readouterr().err
    monkeypatch.setattr(tts, "espeak_binary", lambda: None)
    assert tts.resolve_engine(cfg) == "none"
    assert "SILENT" in capsys.readouterr().err
    assert tts.voice_on(cfg) is False


def test_auto_with_no_voice_writes_silence_of_estimated_length(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "piper_problem", lambda t: "voice model not found")
    monkeypatch.setattr(tts, "espeak_binary", lambda: None)
    wav = tmp_path / "v.wav"
    secs = tts.speak("one two three", wav, cfg_for(tmp_path))
    assert secs == 2.5 and abs(tts.wav_seconds(wav) - 2.5) < 0.01
    with wave.open(str(wav)) as w:
        assert w.getframerate() == 48000


def test_require_voice_raises_when_nothing_installed(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "piper_problem", lambda t: "voice model not found")
    monkeypatch.setattr(tts, "espeak_binary", lambda: None)
    with pytest.raises(TTSError, match="require_voice"):
        tts.speak("hello", tmp_path / "v.wav", cfg_for(tmp_path, require_voice=True))


def test_run_raises_instead_of_exiting():
    with pytest.raises(tts.CommandError):
        tts.run([sys.executable, "-c", "import sys; sys.exit(3)"])
    with pytest.raises(tts.CommandError):
        tts.run(["definitely-not-a-real-command-xyz"])
    assert tts.run([sys.executable, "-c", "print('ok')"]).strip() == "ok"


# ---------- cache ----------

def test_cache_key_changes_with_everything_that_changes_the_sound():
    base = tts.settings({"tts": {"engine": "espeak"}})
    k = tts.cache_key("espeak", "Hello there.", base)
    assert k == tts.cache_key("espeak", "Hello there.", dict(base))
    assert k != tts.cache_key("espeak", "Hello there!", base)
    for key, val in [("rate", 0.8), ("sentence_pause", 0.6), ("lead_silence", 0.0), ("loudness_lufs", -20),
                     ("espeak_voice", "en-gb"), ("espeak_wpm", 120)]:
        assert k != tts.cache_key("espeak", "Hello there.", {**base, key: val}), key


def test_cache_hit_skips_synthesis_and_synth_failure_leaves_nothing(tmp_path, monkeypatch):
    """Uses a fake engine, so it runs everywhere."""
    calls = []

    def fake(engine, text, out, settings):
        calls.append(text)
        tts._write_wav(out, b"\x10\x10" * 48000, 48000)
    monkeypatch.setattr(tts, "resolve_engine", lambda cfg: "espeak")
    monkeypatch.setattr(tts, "_synthesise", fake)
    cfg = cfg_for(tmp_path)
    a, b = tmp_path / "out" / "a.wav", tmp_path / "out" / "b.wav"
    assert tts.speak("Use task.wait here.", a, cfg) == 1.0
    assert tts.speak("Use task.wait here.", b, cfg) == 1.0
    assert calls == ["Use task dot wait here."]
    assert a.read_bytes() == b.read_bytes()
    assert len(list((tmp_path / "cache").glob("*.wav"))) == 1

    def broken(engine, text, out, settings):
        Path(out).write_bytes(b"")
        raise TTSError("engine blew up")
    monkeypatch.setattr(tts, "_synthesise", broken)
    c = tmp_path / "out" / "c.wav"
    with pytest.raises(TTSError):
        tts.speak("A different line.", c, cfg)
    assert not c.exists()
    assert not [p for p in (tmp_path / "cache").iterdir() if p.name.startswith(".")], "temp files left behind"
    assert len(list((tmp_path / "cache").glob("*.wav"))) == 1


def test_damaged_cache_entry_is_rebuilt_and_empty_audio_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "resolve_engine", lambda cfg: "espeak")
    monkeypatch.setattr(tts, "_synthesise", lambda e, t, out, s: tts._write_wav(out, b"\x10\x10" * 24000, 48000))
    cfg = cfg_for(tmp_path)
    wav = tmp_path / "a.wav"
    tts.speak("Hello.", wav, cfg)
    entry = next((tmp_path / "cache").glob("*.wav"))
    entry.write_bytes(b"")                      # e.g. the disk filled up
    assert tts.speak("Hello.", wav, cfg) == 0.5
    assert entry.stat().st_size > 44

    monkeypatch.setattr(tts, "_synthesise", lambda e, t, out, s: tts._write_wav(out, b"", 48000))
    with pytest.raises(TTSError, match="empty"):
        tts.speak("Never zero length.", tmp_path / "z.wav", cfg)
    assert not (tmp_path / "z.wav").exists()


def test_parallel_speak_is_safe(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "resolve_engine", lambda cfg: "espeak")
    monkeypatch.setattr(tts, "_synthesise", lambda e, t, out, s: tts._write_wav(out, b"\x10\x10" * 48000, 48000))
    cfg, errors = cfg_for(tmp_path), []

    def work(i):
        try:
            assert tts.speak("Same line for everyone.", tmp_path / f"w{i % 3}.wav", cfg) == 1.0
        except Exception as e:  # noqa: BLE001
            errors.append(e)
    threads = [threading.Thread(target=work, args=(i,)) for i in range(12)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert not errors
    assert all(tts.wav_seconds(tmp_path / f"w{i}.wav") == 1.0 for i in range(3))


# ---------- real synthesis ----------

def check_real_audio(wav, secs):
    with wave.open(str(wav)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (48000, 1, 2)
        assert abs(w.getnframes() / 48000 - secs) < 0.001
        first = w.readframes(int(48000 * 0.2))
    assert secs > 1.0
    assert max(first) == 0, "the first 0.2 s should be the silent lead-in"
    lufs, peak = tts._loudness(wav)
    assert -18.0 < lufs < -14.0, lufs
    assert peak <= 0.0


@needs_espeak
def test_espeak_synthesis(tmp_path):
    wav = tmp_path / "e.wav"
    cfg = cfg_for(tmp_path, engine="espeak")
    secs = tts.speak("Welcome back, coders! Today we use task.wait to make a coin spin.", wav, cfg)
    check_real_audio(wav, secs)
    slow = tts.speak("Welcome back, coders! Today we use task.wait to make a coin spin.", tmp_path / "s.wav",
                     cfg_for(tmp_path, engine="espeak", rate=0.7))
    assert slow > secs


@needs_piper
def test_piper_synthesis(tmp_path):
    wav = tmp_path / "p.wav"
    cfg = cfg_for(tmp_path, engine="piper")
    secs = tts.speak("Welcome back, coders! Today we use task.wait to make a coin spin.", wav, cfg)
    check_real_audio(wav, secs)
    with pytest.raises(TTSError, match="out of range"):
        tts.speak("Hello there.", tmp_path / "x.wav", cfg_for(tmp_path, engine="piper", piper_speaker=99999))


@needs_voice
def test_sentence_pause_makes_audio_longer(tmp_path):
    text = "One. Two. Three. Four."
    short = tts.speak(text, tmp_path / "a.wav", cfg_for(tmp_path, sentence_pause=0.0, cache=False))
    long = tts.speak(text, tmp_path / "b.wav", cfg_for(tmp_path, sentence_pause=0.5, cache=False))
    assert 1.2 < long - short < 1.8
