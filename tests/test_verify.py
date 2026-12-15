"""Tests for the pre-render checks. Run: python -m pytest tests/test_verify.py -q"""
import copy
import shutil
from pathlib import Path

import pytest

from pipeline import check_lesson, check_minecraft, verify as V
from pipeline.check_safety import scan

REPO = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
LUAU = shutil.which("luau-compile") or next((str(p) for p in [REPO / "tools/bin/luau-compile"] if p.is_file()), None)
needs_luau = pytest.mark.skipif(not LUAU, reason="luau-compile not installed (bash tools/install_luau.sh)")

GOOD_LUAU = ("local brick = script.Parent\n\nwhile true do\n\tbrick.Transparency = 0.5\n\ttask.wait(1)\n"
             "\tbrick.Transparency = 0\n\ttask.wait(1)\nend")
PROMPT = ("I am using Roblox Studio. I have a Script inside a Part. Please make the part blink every second "
          "using task.wait. Explain each line in simple words.")


@pytest.fixture(autouse=True)
def fixture_catalogue(monkeypatch):
    """Point the checks at tests/fixtures so the tests do not depend on the real lessons."""
    monkeypatch.setattr(V, "ROOT", FIXTURES)


def cfg(luau=LUAU, **checks):
    return {"max_code_lines_per_scene": 22, "tools": {"luau_compile": luau or "no-such-luau-compile"},
            "description_footer": "Not affiliated with Roblox, Mojang, or Microsoft.", "checks": checks}


def episode(**changes):
    ep = {
        "id": "fix-01", "track": "roblox", "title": "The Blinking Brick",
        "description": "Make a brick blink with a loop.", "tags": ["roblox studio", "luau"],
        "scenes": [
            {"type": "title", "heading": "The Blinking Brick", "narration": "Grab a grown-up and open Roblox Studio."},
            {"type": "explain", "heading": "Loops", "bullets": ["A loop repeats"], "narration": "A loop repeats lines."},
            {"type": "code", "heading": "The code", "language": "luau", "where": "Script BlinkScript inside the part",
             "code": GOOD_LUAU, "narration": "Here is the whole script."},
            {"type": "prompt", "heading": "Ask Sprocket", "code": PROMPT,
             "narration": "With your grown-up, on their account, type this."},
            {"type": "code", "heading": "Sprocket's version", "language": "luau", "where": "Do not use this one",
             "code": "while true do\n\tbrick.Transparency = 0.5\n\twait(1)\nend", "narration": "Spot the slip."},
            {"type": "explain", "heading": "Check what the AI wrote", "bullets": ["Read it", "Test it"],
             "narration": "Sprocket made a mistake. Read every line and test it."},
            {"type": "safety", "heading": "Stay safe", "bullets": ["Use AI with a grown-up"],
             "narration": "Use AI tools together with a grown-up."},
            {"type": "recap", "heading": "What we learned", "bullets": ["Loops repeat"], "narration": "Great work."},
        ],
    }
    ep.update(changes)
    return ep


def mc_episode():
    ep = episode(id="fixmc-01", track="minecraft")
    ep["scenes"][2] = {"type": "code", "heading": "pack.mcmeta", "language": "json",
                       "where": "File: datapacks/kidcode_pack/pack.mcmeta", "narration": "The pack file.",
                       "code": '{\n\t"pack": {\n\t\t"description": "KidCode pack",\n\t\t"min_format": 129,\n\t\t"max_format": 129\n\t}\n}'}
    ep["scenes"][3]["code"] = ("I am using Minecraft Java Edition 26.4. Please write a function file that says hello "
                               "and gives me five cookies. Explain each line.")
    ep["scenes"][4] = {"type": "code", "heading": "hello", "language": "mcfunction", "narration": "The function.",
                       "where": "datapacks/kidcode_pack/data/kidcode/function/hello.mcfunction",
                       "code": "say Hello from a function!\ngive @s minecraft:cookie 5"}
    return ep


def edit(ep, scene, **changes):
    ep = copy.deepcopy(ep)
    ep["scenes"][scene - 1].update(changes)
    return ep


def errors(ep, **kw):
    return V.verify(ep, cfg(**kw))["errors"]


def has(messages, text):
    return any(text in m for m in messages)


# ---- the whole report ----

@needs_luau
def test_good_episode_is_clean():
    report = V.verify(episode(), cfg())
    assert report["errors"] == [] and report["warnings"] == [] and report["unchecked"] == []
    assert report["checks"]["lesson"] == "catalogue/01-fixture-roblox.md"
    # The slip scene uses wait(): expected, because the lesson shows it as the wrong version.
    assert has(report["notes"], "scene 5: uses wait()")


def test_good_minecraft_episode_is_clean():
    report = V.verify(mc_episode(), cfg())
    assert report["errors"] == [] and report["unchecked"] == []
    assert report["checks"]["minecraft_pin"] == {"version": "26.4", "pack_format": 129}


def test_report_is_json_serialisable():
    import json
    json.dumps(V.verify(episode(), cfg()))


# ---- Luau ----

def test_missing_luau_compile_is_reported_as_unchecked(monkeypatch):
    monkeypatch.setenv("PATH", "")
    report = V.verify(episode(), cfg(luau=None))
    assert has(report["unchecked"], "Luau syntax (luau-compile missing")
    assert report["errors"] == []


def test_luau_compile_is_found_in_tools_bin(tmp_path, monkeypatch):
    exe = tmp_path / "tools" / "bin" / "luau-compile"
    exe.parent.mkdir(parents=True)
    exe.write_text("#!/bin/sh\nexit 0\n")
    exe.chmod(0o755)
    monkeypatch.setattr(V, "ROOT", tmp_path)
    monkeypatch.setenv("PATH", "")
    assert V.find_luau_compile(cfg(luau=None)) == str(exe)
    assert V.find_luau_compile({"tools": {"luau_compile": str(exe)}}) == str(exe)


@needs_luau
def test_luau_syntax_error_blocks():
    ep = episode(id="no-lesson")
    assert not has(errors(ep), "Luau syntax")
    assert has(errors(edit(ep, 3, code="local x = = 1")), "scene 3: Luau syntax error")


@needs_luau
def test_part_of_a_lesson_block_is_not_a_syntax_error():
    report = V.verify(edit(episode(), 3, code="while true do\n\tbrick.Transparency = 0.5\n\ttask.wait(1)"), cfg())
    assert report["errors"] == [] and has(report["notes"], "scene 3: part of a longer lesson code block")


def test_old_roblox_calls_block_but_not_in_comments_or_task():
    ep = episode(id="no-lesson")
    ep = edit(ep, 5, code="task.wait(1)")
    assert not has(errors(edit(ep, 3, code="task.wait(1) -- never wait(1)\ntask.spawn(print)\nobj:wait()")), "uses ")
    assert has(errors(edit(ep, 3, code="wait(1)")), "scene 3: uses wait()")
    assert has(errors(edit(ep, 3, code="spawn(function() end)")), "scene 3: uses spawn()")


def test_too_many_code_lines():
    assert has(errors(edit(episode(), 3, code="\n".join(["task.wait(1)"] * 23))), "23 code lines, limit is 22")


# ---- lesson fidelity ----

def test_changed_code_line_is_an_error():
    found = errors(edit(episode(), 3, code=GOOD_LUAU.replace("0.5", "0.7")))
    assert has(found, "scene 3: 1 code line(s) are not in the lesson's code: 'brick.Transparency = 0.7'")


def test_whitespace_differences_are_ignored():
    assert errors(edit(episode(), 3, code=GOOD_LUAU.replace("\t", "  ").replace("\n", "   \n"))) == []


def test_code_from_another_lesson_is_an_error():
    assert has(errors(edit(episode(), 3, code='print("other lesson")')), "not in the lesson's code")


def test_dropped_line_warns():
    report = V.verify(edit(episode(), 3, code=GOOD_LUAU.replace("\ttask.wait(1)\nend", "end")), cfg())
    assert has(report["warnings"], "scene 3: code lines are all from the lesson but not one unbroken run")


def test_text_scene_may_quote_the_lesson_but_not_invent():
    ep = edit(episode(), 5, language="text", code="Sprocket: Put the script in StarterGui/BlinkScript.")
    assert errors(ep) == []
    assert has(errors(edit(ep, 5, code="Sprocket: Put the script in ServerStorage.")), "not in the lesson's code")


def test_episode_without_a_lesson_is_unchecked_not_an_error():
    report = V.verify(episode(id="hand-written"), cfg())
    assert not has(report["errors"], "lesson")
    assert has(report["warnings"], "no catalogue lesson") and has(report["unchecked"], "lesson fidelity")


def test_prompt_far_from_the_lesson_warns():
    report = V.verify(edit(episode(), 4, code="Write me a whole obby game with shops and pets please."), cfg())
    assert has(report["warnings"], "scene 4: prompt is only")
    assert report["errors"] == [] or not has(report["errors"], "prompt")


def test_prompt_with_lesson_markup_is_an_error():
    assert has(errors(edit(episode(), 4, code=PROMPT + "\n\n### Sprocket Slip\nSprocket writes:")), "lesson markup")


def test_parse_lesson_reads_blocks_and_prompt():
    lesson = check_lesson.find_lesson("fix-01", FIXTURES)
    assert [b["section"] for b in lesson["blocks"]] == ["The code", "Sprocket Slip", "Challenge"]
    assert lesson["prompt"].startswith("I am using Roblox Studio") and "other lesson" not in lesson["text"]
    assert check_lesson.find_lesson("fix-99", FIXTURES) is None


# ---- Minecraft ----

def test_version_pin_is_read_from_the_track_file(tmp_path):
    assert check_minecraft.version_pin(FIXTURES) == {"version": "26.4", "pack_format": 129}
    assert check_minecraft.version_pin(tmp_path) is None
    real = check_minecraft.version_pin(REPO)
    assert real and real["pack_format"] > 0


@pytest.mark.parametrize("pack, problem", [
    ({"description": "x", "min_format": 129, "max_format": 129}, None),
    ({"description": "x", "min_format": [129, 0], "max_format": [130, 0]}, None),
    ({"description": "x", "min_format": 94, "max_format": 101}, "does not include 129"),
    ({"description": "x", "pack_format": 48}, "pack_format is 48"),
    ({"description": "x", "min_format": 129}, "needs both"),
    ({"description": "x"}, "no pack format"),
    ({"min_format": 129, "max_format": 129}, 'needs a "description"'),
])
def test_pack_mcmeta(pack, problem):
    found, _ = check_minecraft.check_pack_mcmeta({"pack": pack}, {"version": "26.4", "pack_format": 129})
    assert has(found, problem) if problem else found == []


def test_pack_mcmeta_wrong_format_blocks_unless_it_is_the_lessons_slip():
    ep = mc_episode()
    wrong = ep["scenes"][2]["code"].replace("129", "94")
    assert has(errors(edit(ep, 3, code=wrong)), "not in the lesson's code")
    assert has(errors(edit(episode(id="no-lesson"), 3, language="json", where="pack.mcmeta", code=wrong)),
               "scene 3: pack.mcmeta min_format/max_format 94-94 does not include 129")
    slip = '{\n  "pack": {\n    "description": "KidCode pack",\n    "pack_format": 48\n  }\n}'
    report = V.verify(edit(ep, 3, code=slip), cfg())
    assert report["errors"] == [] and has(report["notes"], "pack_format is 48")


def test_bad_json_blocks():
    assert has(errors(edit(episode(id="no-lesson"), 3, language="json", code='{"a": 1,}')), "JSON does not parse")


FILE = "datapacks/kidcode_pack/data/kidcode/function/hello.mcfunction"


@pytest.mark.parametrize("code, where, problem", [
    ("say Hello! I'm here (really\n# a comment\ngive @s minecraft:cookie 5", FILE, None),
    ("/give @s minecraft:stick[minecraft:custom_name={text:\"Magic Wand\",italic:false}]", "Type in chat", None),
    ("execute as @a[scores={coins=1..}] at @s run tellraw @s {text:\"It's yours\"}", FILE, None),
    ("execute if entity @a[tag=it] run say I'm it", FILE, None),
    ("$give @s $(item) 1\nreturn run kill @s", FILE, None),
    ("/say hi", FILE, "starts with '/'"),
    ("give @s minecraft:cookie[minecraft:custom_name={text:\"Yum\"} 5", FILE, "'[' is never closed"),
    ("tellraw @a {text:\"hi}", FILE, "quote is never closed"),
    ("give @a[tag=x]] minecraft:cookie", FILE, "unexpected ']'"),
    ("execute as @a at @s run", FILE, "has no command after run"),
    ("execute as @a run execute at @s run ", FILE, "has no command after run"),
    ("testfor @a", FILE, "'testfor' is not a Java Edition command"),
    ("execute as @a run playanimation @s wave", FILE, "'playanimation' is not a Java Edition command"),
])
def test_mcfunction_lint_errors(code, where, problem):
    found, _ = check_minecraft.lint_mcfunction(code, where)
    assert has(found, problem) if problem else found == []


def test_mcfunction_lint_warnings():
    assert has(check_minecraft.lint_mcfunction("gve @s minecraft:cookie", FILE)[1], "'gve' is not a command")
    assert has(check_minecraft.lint_mcfunction("say hi", "Type in chat")[1], "no leading '/'")
    assert check_minecraft.lint_mcfunction("/say hi", "Type in chat") == ([], [])


def test_mcfunction_without_a_lesson_is_unchecked():
    ep = edit(episode(id="no-lesson"), 3, language="mcfunction", where=FILE, code="say hi")
    assert has(V.verify(ep, cfg())["unchecked"], "mcfunction code (no lesson to compare with")
    assert has(errors(edit(ep, 3, code="/say hi")), "scene 3: line 1: starts with '/'")


# ---- safety wording ----

@pytest.mark.parametrize("text", [
    "Get free Robux here!",
    "Download an executor to run it.",
    "Visit www.example.com for more.", "Go to coolsite.gg today", "Link in the description!",
    "Join our Discord server to chat.",
    "DM me your ideas.", "Add me as a friend.",
    "Tell us your age and what school you go to.",
    "Comment your real name below.",
    "Type your password into the box and send it.",
    "What's your address?", "How old are you?",
    "Subscribe and comment your username to enter.",
    "We are giving away a headset this week.", "You could win a prize!",
    "Buy more Robux to unlock it.", "Use star code KIDCODE.",
    "Sign up for an account now.",
    "You can ask the AI by yourself.", "You can do this without a grown-up.", "Use ChatGPT on your own account.",
    "Don't tell your parents about this.", "Keep this secret from your grown-up.",
    "This video is sponsored by a toy company.",
    "That was a stupid mistake.",
    "Do not forget to tell us your address.",
    "Never share your password. Now tell me your password.",
    'loadstring(code)()', "local m = require(123456)", 'game:GetService("HttpService")',
])
def test_unsafe_wording_is_caught(text):
    assert scan(text), text


@pytest.mark.parametrize("text", [
    "Never share your password with anyone.",
    "Do not type your real name, your school, or your address into an AI chat.",
    "Real games never ask for your password or promise free Robux for points. If one does, tell a grown-up.",
    "If a stranger says to move to another app, don't message them. Tell a grown-up.",
    "Never sign up for anything by yourself.",
    "Sign up only with a parent or guardian.",
    "Don't use AI tools without a grown-up.",
    "Use AI with a grown-up, on the grown-up's account.",
    "You ask Sprocket if it is safe to share your real name and your school.",
    "There are no stupid questions.",
    "A comment starts with two dashes. Add a comment above line three.",
    "Tell Sprocket what you want, what you have, and how you will test it.",
    "Not affiliated with Roblox, Mojang, or Microsoft.",
    "The server decides. An exploiter can change what the client sends.",
    'return coinStore:GetAsync("Player_" .. player.UserId)',
    "kill @e[type=minecraft:item,distance=..10]",
    'local Players = game:GetService("Players")\nprint(script.Parent.Name, workspace.Part.Position)',
    "Type your name between the quotes to see it in the Output window.",
])
def test_safe_and_defensive_wording_passes(text):
    assert scan(text) == [], text


def test_wording_is_checked_everywhere():
    assert has(errors(episode(title="Free Robux Brick")), "title: mentions free Robux")
    assert has(errors(episode(description="More at www.example.com")), "description: contains a link")
    assert has(errors(episode(tags=["roblox", "discord"])), "tags: points to an off-platform chat")
    assert has(errors(edit(episode(), 2, bullets=["Tell us your school"])), "scene 2: asks")
    assert has(errors(edit(episode(), 1, heading="DM me")), "scene 1: invites private contact")
    assert has(errors(edit(episode(), 4, code=PROMPT + " My real name is Sam and my password is cat123. Send me your email.")),
               "scene 4: asks")


# ---- structure and quality ----

def test_scene_count_limits():
    ep = episode()
    assert has(errors(dict(ep, scenes=ep["scenes"][:1] + ep["scenes"][2:7])), "6 scenes; an episode needs 7 to 11")
    assert has(errors(dict(ep, scenes=ep["scenes"] + [ep["scenes"][1]] * 4)), "12 scenes")
    assert not has(errors(dict(ep, scenes=ep["scenes"] + [ep["scenes"][1]] * 4), max_scenes=12), "scenes;")


def test_required_scene_types():
    ep = episode()
    assert has(errors(dict(ep, scenes=[s for s in ep["scenes"] if s["type"] != "safety"] + [ep["scenes"][1]])), "no 'safety' scene")
    assert has(errors(dict(ep, scenes=[s for s in ep["scenes"] if s["type"] != "prompt"] + [ep["scenes"][1]])), "no 'prompt' scene")


def test_title_description_and_tag_limits():
    assert has(V.verify(episode(title="T" * 71), cfg())["warnings"], "title is 71 characters")
    assert has(errors(episode(title="T" * 101)), "title is over YouTube's 100-character limit")
    assert has(errors(episode(title="Loops <3")), "title contains '<' or '>'")
    assert has(errors(episode(description="if a > b")), "description contains '<' or '>'")
    assert has(errors(episode(description="d" * 4990)), "description is over YouTube's 5000")  # footer counts too
    assert has(errors(episode(tags=["tag number %03d" % i for i in range(40)])), "YouTube's limit is 500")
    assert has(errors(episode(tags=["a,b"])), "a tag contains a comma")
    assert errors(episode(tags=["t" * 20] * 20)) == []


def test_affiliation_line_is_expected():
    no_footer = dict(cfg(), description_footer="")
    assert has(V.verify(episode(), no_footer)["warnings"], "Not affiliated")
    ep = episode(description="Make a brick blink. Not affiliated with Roblox.")
    assert not has(V.verify(ep, no_footer)["warnings"], "Not affiliated")


def test_narration_length_and_tts_characters():
    report = V.verify(edit(episode(), 2, narration="word " * 91), cfg())
    assert has(report["warnings"], "scene 2: narration is 91 words") and report["errors"] == []
    assert has(errors(edit(episode(), 2, narration="word " * 161)), "scene 2: narration is 161 words; the limit is 160")
    warned = V.verify(edit(episode(), 2, narration="Set brick_size = {1, 2} ✅"), cfg())["warnings"]
    assert has(warned, "scene 2: narration has characters a voice may stumble on")
    assert not has(V.verify(edit(episode(), 2, narration="It’s easy — really! Add 5, then say \"hi\"."), cfg())["warnings"], "stumble")


def test_grown_up_framing_is_required():
    ep = edit(episode(), 4, narration="Type this to the AI.")
    assert has(errors(ep), "scene 4: the prompt scene must say that viewers under the AI tool's age limit ask with a parent or guardian")
    ep = copy.deepcopy(episode())
    for sc in ep["scenes"]:
        sc["narration"] = sc["narration"].replace("grown-up", "friend")
        sc["bullets"] = [b.replace("grown-up", "friend") for b in sc.get("bullets", [])]
    assert has(errors(ep), "no scene says that viewers under an AI tool's age limit use it with a parent or guardian")


def test_check_the_ai_scene_is_required():
    ep = edit(episode(), 6, heading="More loops", bullets=["Loops are fun"], narration="Loops are fun.")
    ep = edit(ep, 5, narration="Here is another one.", heading="Another version")
    assert has(errors(ep), "no scene shows how to check what the AI wrote")
