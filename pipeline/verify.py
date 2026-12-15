"""Check an episode before it is rendered.

verify(ep, cfg) returns a report:
  errors     - anything here blocks rendering
  warnings   - worth a look, does not block
  unchecked  - things that could NOT be machine-checked this run (tool missing, no lesson
               to compare with). Do not auto-approve an episode while this is non-empty.
  notes      - findings that are expected (the lesson's wrong-on-purpose code)
  checks     - short summary of what was checked

The checks prove the code on screen is the vetted lesson's code, that it parses, and
that the wording is safe. They do not prove the code was run in Roblox Studio or
Minecraft: that is recorded in the catalogue's Verification notes, not here.
"""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import check_lesson, check_minecraft
from .check_safety import BANNED, episode_texts, scan  # noqa: F401  (BANNED kept importable from here)
from .common import ROOT

OLD_ROBLOX = [(r"(?<![.\w:])wait\s*\(", "uses wait(); use task.wait()"),
              (r"(?<![.\w:])spawn\s*\(", "uses spawn(); use task.spawn()"),
              (r"(?<![.\w:])delay\s*\(", "uses delay(); use task.delay()")]
DEFAULTS = {"min_scenes": 7, "max_scenes": 11, "narration_warn_words": 90, "narration_max_words": 160,
            "prompt_min_similarity": 0.6}
_AI = re.compile(r"\bAI\b|\bA\.I\.|\b(Sprocket|chatbot|assistant)\b")
_GROWN_UP = re.compile(r"\b(grown-?\s?ups?|parents?|guardians?|adults?)\b", re.I)
_CHECKING = re.compile(r"\b(check\w*|test\w*|read\w*|spot\w*|catch\w*|notic\w*|mistakes?|wrong|slips?|explain\w*|"
                       r"verif\w*|prove\w*|bugs?|fix\w*)\b", re.I)
# Characters a voice reads badly or skips. Quotes, dashes and the usual punctuation are fine.
_TTS_BAD = re.compile(r"[`_{}\[\]<>=|\\~^*#@/]|[^\x00-ɏ‐-‧]")


def find_luau_compile(cfg):
    """Look at the config path, then PATH, then tools/bin/. Returns a path or None."""
    tool = str((cfg.get("tools") or {}).get("luau_compile") or "luau-compile")
    for cand in (tool, ROOT / tool, ROOT / "tools" / "bin" / "luau-compile", ROOT / "tools" / "bin" / "luau-compile.exe"):
        found = shutil.which(str(cand))
        if found:
            return found
    return None


def _luau_error(code, exe):
    """Return None if the code compiles, else the compiler's first message."""
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f:
        f.write(code)
    try:
        res = subprocess.run([exe, "--null", f.name], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"luau-compile did not run: {e}"
    finally:
        Path(f.name).unlink(missing_ok=True)
    if res.returncode == 0:
        return None
    msg = (res.stderr or res.stdout).strip().splitlines()
    return re.sub(r"^.*?\.luau", "", msg[0]) if msg else "unknown"


def _strip_luau(code):
    """Drop comments and string contents so words inside them are not read as code."""
    code = re.sub(r"--\[(=*)\[.*?\]\1\]|\[(=*)\[.*?\]\2\]", " ", code, flags=re.S)
    return re.sub(r"\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`|--[^\n]*", '""', code)


def _lint_code(code, lang, where, tools):
    """Return (errors, warnings, unchecked) for one piece of code. tools = {'luau': exe or None, 'pin': {...} or None}."""
    errors, warnings, unchecked = [], [], []
    if lang in ("luau", "lua"):
        if tools["luau"]:
            problem = _luau_error(code, tools["luau"])
            if problem:
                errors.append("Luau syntax error " + problem)
        else:
            unchecked.append("Luau syntax (luau-compile missing; run tools/install_luau.sh)")
        bare = _strip_luau(code)
        errors += [why for pattern, why in OLD_ROBLOX if re.search(pattern, bare)]
    elif lang == "json":
        try:
            obj = json.loads(code)
        except ValueError as e:
            return [f"JSON does not parse: {e}"], warnings, unchecked
        if check_minecraft.is_pack_mcmeta(obj, where):
            if tools["pin"]:
                errors, warnings = check_minecraft.check_pack_mcmeta(obj, tools["pin"])
            else:
                unchecked.append(f"pack.mcmeta format (no version pin found in {check_minecraft.TRACK_FILE})")
    elif lang == "mcfunction":
        errors, warnings = check_minecraft.lint_mcfunction(code, where)
    return errors, warnings, unchecked


def _check_structure(ep, opts, footer, errors, warnings):
    scenes = ep["scenes"]
    kinds = [sc["type"] for sc in scenes]
    for needed in ("prompt", "safety"):
        if needed not in kinds:
            errors.append(f"no '{needed}' scene")
    if not opts["min_scenes"] <= len(scenes) <= opts["max_scenes"]:
        errors.append(f"{len(scenes)} scenes; an episode needs {opts['min_scenes']} to {opts['max_scenes']}")

    title, desc, tags = ep["title"], ep["description"], [str(t) for t in ep.get("tags") or []]
    if len(title) > 100:
        errors.append("title is over YouTube's 100-character limit")
    elif len(title) > 70:
        warnings.append(f"title is {len(title)} characters; over 70 gets cut off in search results")
    desc = (desc + "\n\n" + footer).strip()  # the upload step adds config's description_footer
    if len(desc) > 5000:
        errors.append("description is over YouTube's 5000-character limit")
    for name, text in (("title", title), ("description", desc), ("tags", " ".join(tags))):
        if "<" in text or ">" in text:
            errors.append(f"{name} contains '<' or '>', which YouTube rejects")
    # YouTube counts the commas between tags, and quotes around any tag with a space.
    tag_chars = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)
    if tag_chars > 500:
        errors.append(f"tags add up to {tag_chars} characters; YouTube's limit is 500")
    if any("," in t for t in tags):
        errors.append("a tag contains a comma")
    if not re.search(r"not\s+affiliated", desc, re.I):
        warnings.append("neither the description nor config's description_footer says 'Not affiliated with ...'")

    for n, sc in enumerate(scenes, 1):
        words = len(sc["narration"].split())
        if words > opts["narration_max_words"]:
            errors.append(f"scene {n}: narration is {words} words; the limit is {opts['narration_max_words']}")
        elif words > opts["narration_warn_words"]:
            warnings.append(f"scene {n}: narration is {words} words; long for one screen")
        odd = sorted(set(_TTS_BAD.findall(sc["narration"])))
        if odd:
            warnings.append(f"scene {n}: narration has characters a voice may stumble on: {' '.join(odd)}")


def _check_ai_framing(ep, errors):
    """AI tools have age limits (under the limit: with a parent or guardian), and the episode must show how to check what the AI wrote."""
    spoken = [" ".join([sc.get("heading", ""), sc["narration"], *sc.get("bullets", [])]) for sc in ep["scenes"]]
    if not any(_GROWN_UP.search(s) for s in spoken):
        errors.append("no scene says that viewers under an AI tool's age limit use it with a parent or guardian")
    for n, (sc, text) in enumerate(zip(ep["scenes"], spoken), 1):
        if sc["type"] == "prompt" and not _GROWN_UP.search(text):
            errors.append(f"scene {n}: the prompt scene must say that viewers under the AI tool's age limit ask with a parent or guardian")
    if not any(sc["type"] != "prompt" and _AI.search(s) and _CHECKING.search(s) for sc, s in zip(ep["scenes"], spoken)):
        errors.append("no scene shows how to check what the AI wrote (read it, test it, ask it to explain)")


def verify(ep, cfg):
    """Return {'errors', 'warnings', 'unchecked', 'notes', 'checks'}. Any error blocks rendering."""
    errors, warnings, unchecked, notes = [], [], [], []
    opts = {**DEFAULTS, **(cfg.get("checks") or {})}
    limit = cfg["max_code_lines_per_scene"]
    tools = {"luau": find_luau_compile(cfg), "pin": check_minecraft.version_pin(ROOT)}
    lesson = check_lesson.find_lesson(ep["id"], ROOT)
    counts = {}

    _check_structure(ep, opts, str(cfg.get("description_footer") or ""), errors, warnings)
    _check_ai_framing(ep, errors)
    for label, text in episode_texts(ep):
        for why in scan(text):
            if f"{label}: {why}" not in errors:
                errors.append(f"{label}: {why}")
    if not lesson:
        warnings.append(f"no catalogue lesson '## {ep['id']}: ...'; the code was not compared with a vetted lesson")
        unchecked.append(f"lesson fidelity (no catalogue lesson for '{ep['id']}')")

    for n, sc in enumerate(ep["scenes"], 1):
        code = sc.get("code", "")
        if sc["type"] == "prompt" and re.search(r"^\s*(#{2,}\s|```)", code, re.M):
            errors.append(f"scene {n}: the prompt holds lesson markup ('###' or a code fence); it should be only the words to type")
        if sc["type"] == "prompt" and lesson:
            score = check_lesson.prompt_similarity(code, lesson)
            if score is not None and score < opts["prompt_min_similarity"]:
                warnings.append(f"scene {n}: prompt is only {score:.0%} like the lesson's Ask Sprocket text")
        if sc["type"] != "code":
            continue
        lang, where = sc["language"], sc.get("where", "")
        counts[lang] = counts.get(lang, 0) + 1
        lines = code.count("\n") + 1
        if lines > limit:
            errors.append(f"scene {n}: {lines} code lines, limit is {limit}")
        if not where.strip():
            warnings.append(f"scene {n}: does not say where this code goes")

        source = check_lesson.code_fidelity(code, lesson, lang) if lesson else None
        if source and source["missing"]:
            shown = "; ".join(repr(ln) for ln in source["missing"][:3])
            errors.append(f"scene {n}: {len(source['missing'])} code line(s) are not in the lesson's code: {shown}")
        elif source and not source["parents"] and not source["quoted"]:
            warnings.append(f"scene {n}: code lines are all from the lesson but not one unbroken run of a lesson "
                            "code block (lines dropped, reordered or merged?)")
        elif not source and lang in ("mcfunction", "java"):
            unchecked.append(f"{lang} code (no lesson to compare with; test it in the game)")
        if lang == "java" and source:
            unchecked.append("java code (never machine-checked)")

        found, soft, skipped = _lint_code(code, lang, where, tools)
        unchecked += skipped
        if found and source and source["demo"]:
            notes += [f"scene {n}: {e} (expected: the lesson shows this code as the wrong version)" for e in found]
        elif found and source and any(not _lint_code(b["code"], lang, where, tools)[0] for b in source["parents"]):
            notes.append(f"scene {n}: part of a longer lesson code block; the whole block passes")
        else:
            errors += [f"scene {n}: {e}" for e in found]
        warnings += [f"scene {n}: {w}" for w in soft]

    return {
        "errors": errors,
        "warnings": warnings,
        "unchecked": list(dict.fromkeys(unchecked)),
        "notes": notes,
        "checks": {
            "lesson": lesson["file"] if lesson else None,
            "luau_compile": tools["luau"],
            "minecraft_pin": tools["pin"],
            "code_scenes": counts,
        },
    }
