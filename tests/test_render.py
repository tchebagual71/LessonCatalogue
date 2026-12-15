"""Tests for the renderer: layout checks, captions, chapters, and one tiny real render.

Run:  python -m pytest tests/test_render.py
The end-to-end tests need ffmpeg and are skipped without it.
"""
import copy
import json
import shutil
import sys
import uuid
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import render as R  # noqa: E402
from pipeline.layout import LayoutError, RenderError, caption_chunks, geometry, layout_problems, plan_scene  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="ffmpeg not installed")


def cfg(**video):
    return {"channel_name": "Code Together",
            "video": {"width": 1920, "height": 1080, **video},
            "tts": {"engine": "none", "words_per_second": 2.6}}


def good_episode():
    words = "The server is in charge of the game so it makes the big choices for every player. " * 2
    return {
        "id": "test-ep", "track": "roblox", "title": "The Speed Pad: Your First If Statement", "description": "d",
        "scenes": [
            {"type": "title", "heading": "The Speed Pad", "narration": "Today we build a speed pad. Grab a grown-up and open Studio."},
            {"type": "explain", "heading": "What is an if statement?", "narration": words,
             "bullets": ["An if statement asks a question", "The code inside only runs when the answer is yes"]},
            {"type": "code", "heading": "The pad script", "language": "luau", "where": "Script inside SpeedPad",
             "code": "local pad = script.Parent\n\npad.Touched:Connect(function(hit)\n\tprint(hit.Name) -- who touched it\nend)",
             "narration": words},
            {"type": "prompt", "heading": "Ask Sprocket", "narration": words,
             "code": "Explain this Roblox script line by line in simple words. What does Touched do?"},
            {"type": "safety", "heading": "Check it yourself", "narration": words,
             "bullets": ["Read every line", "Use AI with a grown-up"]},
            {"type": "recap", "heading": "What we learned", "narration": words,
             "bullets": ["if asks a question", "Touched runs when something bumps the part"]},
        ]}


def with_scene(**changes):
    ep = good_episode()
    for n, change in changes.items():
        ep["scenes"][int(n[1:]) - 1].update(change)
    return ep


# ---------- layout ----------

def test_good_episode_has_no_layout_problems():
    assert layout_problems(good_episode(), cfg()) == []


def test_layout_check_is_pure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ep = good_episode()
    before = copy.deepcopy(ep)
    layout_problems(ep, cfg())
    assert ep == before, "the episode must not be changed by checking it"
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("scene,change,expect", [
    (3, {"code": "\n".join(f"print({i})" for i in range(40))}, "40 lines"),
    (3, {"code": "\n".join("local x = " + "1 + " * 60 + "1" for _ in range(14))}, "rows once long lines wrap"),
    (4, {"code": "Please explain this carefully. " * 80}, "prompt wraps"),
    (2, {"bullets": ["This bullet goes on and on about servers and clients and never stops talking. " * 3] * 8}, "bullets run"),
    (5, {"heading": "A heading that is far too long to read " * 6}, "heading needs"),
    (2, {"bullets": ["Great job \u4e2d\u6587"]}, "cannot draw"),
    (1, {"heading": "An opening title that just keeps going and going " * 8}, "title is too long"),
])
def test_bad_scenes_are_reported_with_their_scene_number(scene, change, expect):
    problems = layout_problems(with_scene(**{f"s{scene}": change}), cfg())
    assert len(problems) >= 1
    assert all(p.startswith(f"scene {scene} (") for p in problems), problems
    assert any(expect in p for p in problems), problems


def test_code_font_never_below_readable_minimum():
    G = geometry(1920, 1080)
    ep = with_scene(s3={"code": "\n".join("x = 1" for _ in range(22))})     # the configured maximum, 22 lines
    plan = plan_scene(ep, ep["scenes"][2], G)
    assert plan["problems"] == [] and plan["size"] >= 22
    ep = with_scene(s3={"code": "\n".join("x = 1" for _ in range(60))})
    plan = plan_scene(ep, ep["scenes"][2], G)
    assert plan["problems"] and plan["size"] == 22, "it reports the problem instead of shrinking further"


def test_a_long_code_line_wraps_instead_of_shrinking_or_clipping():
    G = geometry(1920, 1080)
    line = "execute as @a at @s if block ~ ~-1 ~ minecraft:gold_block run effect give @s minecraft:jump_boost 1 5 true " * 2
    ep = with_scene(s3={"code": line.strip(), "language": "mcfunction"})
    plan = plan_scene(ep, ep["scenes"][2], G)
    assert plan["problems"] == [] and plan["size"] >= 28 and len(plan["rows"]) > 1
    assert "".join(line[a:b] for _, a, b, _, _ in plan["rows"]).replace(" ", "") == line.replace(" ", ""), "no text lost"
    width = G.x1 - G.x0 - 2 * plan["pad"]
    assert all((ind + b - a + 4) * plan["cw"] <= width for _, a, b, ind, _ in plan["rows"]), "every row fits the panel"


def test_text_shrinks_before_it_is_a_problem():
    G = geometry(1920, 1080)
    ep = with_scene(s2={"bullets": ["A fairly long bullet about how the server and the client talk to each other"] * 5})
    plan = plan_scene(ep, ep["scenes"][1], G)
    assert plan["problems"] == [] and 34 <= plan["size"] < 48
    assert plan["bottom"] <= G.body_bottom, "bullets stay above the caption bar"
    ep = with_scene(s4={"code": "Tell me what this script does and why. " * 24})
    plan = plan_scene(ep, ep["scenes"][3], G)
    assert plan["problems"] == [] and 30 <= plan["size"] < 42 and plan["bottom"] <= G.body_bottom


def test_strict_layout_stops_a_bad_render(tmp_path):
    bad = with_scene(s3={"code": "\n".join("x = 1" for _ in range(60))})
    with pytest.raises(LayoutError, match="scene 3"):
        R.render(bad, cfg(), tmp_path / "out")
    assert not (tmp_path / "out" / "video.mp4").exists()


# ---------- captions and chapters (no ffmpeg needed) ----------

def test_caption_chunks_are_short_and_keep_every_word():
    text = good_episode()["scenes"][1]["narration"] + " Supercalifragilistic words, and a very long sentence " * 5
    chunks = caption_chunks(text)
    assert " ".join(chunks).split() == text.split()
    assert all(len(c) <= 84 and len(c.split()) <= 13 for c in chunks)


def test_caption_times_are_monotonic(tmp_path):
    tl = R.timeline(good_episode()["scenes"], cfg(), tmp_path, 30)
    caps = R.captions(tl)
    assert len(caps) > 6
    last_end = 0.0
    for start, end, text in caps:
        assert start >= last_end - 1e-9 and end > start and text
        last_end = end
    assert last_end <= R.total_seconds(tl)
    srt = R.srt_text(caps)
    assert srt.startswith("1\n00:00:00,000 --> ") and srt.count(" --> ") == len(caps)


def check_chapters(chaps, total):
    assert chaps == [] or len(chaps) >= 3
    if chaps:
        assert chaps[0]["start"] == 0
        starts = [c["start"] for c in chaps] + [total]
        assert all(b - a >= 10 for a, b in zip(starts, starts[1:])), starts
        assert all(isinstance(c["start"], int) and c["title"] and "<" not in c["title"] for c in chaps)


def test_chapters_are_valid_for_youtube(tmp_path):
    ep = good_episode()
    tl = R.timeline(ep["scenes"] + [R._end_scene(ep, cfg())], cfg(), tmp_path, 30)
    chaps = R.chapters(tl)
    check_chapters(chaps, R.total_seconds(tl))
    assert len(chaps) == 5 and chaps[0]["title"] == "What is an if statement?"     # short title scene folded in
    assert R.chapter_lines(chaps).splitlines()[0] == "0:00 What is an if statement?"


def test_short_scenes_merge_and_tiny_videos_get_no_chapters(tmp_path):
    ep = good_episode()
    for sc in ep["scenes"][1:]:
        sc["narration"] = "Short one."                  # 3.3 s scenes: several must merge into each chapter
    tl = R.timeline(ep["scenes"] * 3, cfg(), tmp_path, 30)
    chaps = R.chapters(tl)
    check_chapters(chaps, R.total_seconds(tl))
    assert 3 <= len(chaps) < len(tl)
    assert R.chapters(R.timeline(ep["scenes"][:3], cfg(), tmp_path, 30)) == []


# ---------- real renders, small and quick ----------

def fake_voice(text, wav, cfg_):
    """Stands in for a voice engine: writes a wav as long as the text would take to say."""
    seconds = 1.0 + len(text.split()) / 4.0 + 0.0137         # deliberately not a whole number of frames
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(b"\x00\x20" * int(22050 * seconds))
    return seconds


@needs_ffmpeg
def test_end_to_end_render_writes_everything_the_uploader_needs(tmp_path):
    ep, c = good_episode(), cfg(width=640, height=360, fps=10, shorts=True)
    ep["id"] = f"test-ep-{uuid.uuid4().hex[:8]}"          # unique, so tests running side by side do not clash
    video, seconds = R.render(ep, c, tmp_path / "out")
    out = tmp_path / "out"
    assert video == out / "video.mp4"
    assert sorted(p.name for p in out.iterdir()) == ["captions.srt", "chapters.json", "meta.json", "short.mp4",
                                                     "thumbnail.jpg", "video.mp4"]
    info = R.probe(video)
    assert info["video"] and info["audio"] and (info["width"], info["height"]) == (640, 360)
    assert abs(info["duration"] - seconds) < 0.5
    meta = json.loads((out / "meta.json").read_text())
    assert meta["duration"] == pytest.approx(seconds, abs=0.01) and meta["scenes"] == 6
    assert (meta["width"], meta["height"], meta["has_audio"]) == (640, 360, False)
    assert meta["files"]["short"] == "short.mp4"
    chaps = json.loads((out / "chapters.json").read_text())
    check_chapters(chaps, seconds)
    assert len(chaps) == meta["chapters"] >= 3
    from PIL import Image
    with Image.open(out / "thumbnail.jpg") as im:
        assert im.size == (1280, 720) and im.format == "JPEG"
    assert (out / "thumbnail.jpg").stat().st_size < 2_000_000
    short = R.probe(out / "short.mp4")
    assert (short["width"], short["height"]) == (360, 640) and short["duration"] < 60 and short["audio"]
    assert not list(R.BUILD.glob(ep["id"] + "-*")), "the work folder is removed afterwards"


@needs_ffmpeg
def test_voice_and_picture_stay_the_same_length(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "speak", fake_voice)
    monkeypatch.setattr(R, "_voiced", lambda cfg_, tl: True)
    ep, c = good_episode(), cfg(width=480, height=270, fps=10, end_card=False)
    ep["scenes"] = ep["scenes"][:3]
    video, seconds = R.render(ep, c, tmp_path / "out")
    expected = sum(-(-(fake_voice(s["narration"], tmp_path / "x.wav", c) + R.PAUSE) * 10 // 1) / 10 for s in ep["scenes"])
    assert seconds == pytest.approx(expected, abs=1e-6)
    streams = json.loads(R.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", video]))
    lengths = {s["codec_type"]: float(s["duration"]) for s in streams["streams"]}
    assert abs(lengths["video"] - seconds) < 0.11 and abs(lengths["audio"] - seconds) < 0.11
    assert json.loads((tmp_path / "out" / "meta.json").read_text())["has_audio"] is True


@needs_ffmpeg
def test_a_wrong_output_is_an_error_not_a_silent_pass(tmp_path):
    ep, c = good_episode(), cfg(width=480, height=270, fps=10, end_card=False)
    ep["scenes"] = ep["scenes"][:2]
    video, seconds = R.render(ep, c, tmp_path / "out")
    R.check_video(video, seconds, 480, 270)
    with pytest.raises(RenderError, match="expected"):
        R.check_video(video, seconds + 5, 480, 270)
    with pytest.raises(RenderError, match="expected 1920x1080"):
        R.check_video(video, seconds, 1920, 1080)


def test_parallel_renders_get_their_own_work_folders():
    a, b = R._workdir({"id": "same-id"}), R._workdir({"id": "same-id"})
    try:
        assert a != b and a.is_dir() and b.is_dir()
    finally:
        shutil.rmtree(a)
        shutil.rmtree(b)
