"""Compare an episode with the catalogue lesson it was scripted from.

Episodes must show the lesson's code as written. The lesson is the vetted source,
so every code line on screen has to come from one of its fenced code blocks.
"""
import difflib
import re

from .common import ROOT, load_topics

# Lesson parts whose code is wrong on purpose (the viewer spots or fixes it).
DEMO_SECTIONS = {"Sprocket Slip", "The broken code", "What goes wrong", "Hint ladder", "The bug",
                 "Common mistake", "Challenge"}


def norm(line):
    """Ignore tabs vs spaces, indentation width and trailing space."""
    return " ".join(line.split())


def _lines(code):
    return [n for n in map(norm, code.splitlines()) if n]


def find_lesson(ep_id, root=None):
    """Return {'file', 'text', 'blocks', 'prompt'} for '## <id>: Title', or None if no lesson has that id."""
    root = root or ROOT
    files = []
    try:
        files = [t["lesson_file"] for t in load_topics() if t["id"] == ep_id and t.get("lesson_file")]
    except (OSError, KeyError, TypeError):
        pass
    paths = [root / f for f in files] + sorted((root / "catalogue").glob("*.md"))
    for path in paths:
        if not path.is_file():
            continue
        m = re.search(rf"^## {re.escape(ep_id)}: .*?(?=^## |\Z)", path.read_text(), re.M | re.S)
        if m:
            lesson = parse_lesson(m.group())
            lesson["file"] = str(path.relative_to(root))
            return lesson
    return None


def parse_lesson(text):
    """Split a lesson into fenced code blocks (with the '###' part each sits in) and its Ask Sprocket prompt."""
    blocks, prompt, section, fence, buf = [], [], "", None, []
    for line in text.splitlines():
        m = re.match(r"\s*```\s*(\w*)\s*$", line)
        if m and fence is None:
            fence, buf = m.group(1) or "text", []
        elif m:
            blocks.append({"section": section, "lang": fence, "code": "\n".join(buf)})
            if section == "Ask Sprocket":
                prompt += buf
            fence = None
        elif fence is not None:
            buf.append(line)
        elif line.startswith("### "):
            section = line[4:].strip()
        elif section == "Ask Sprocket" and line.lstrip().startswith(">"):
            prompt.append(line.lstrip()[1:])
    return {"text": text, "blocks": blocks, "prompt": norm(" ".join(prompt))}


def _contains(block_lines, scene_lines):
    n = len(scene_lines)
    return any(block_lines[i:i + n] == scene_lines for i in range(len(block_lines) - n + 1))


def _prose(text):
    """Lesson text with markdown marks removed, for matching quoted speech and file paths."""
    return norm(re.sub(r"[`*]|^\s*>", "", text, flags=re.M))


def code_fidelity(code, lesson, lang=""):
    """Where does this scene's code come from?

    Scenes with language 'text' (folder trees, example chats) may also quote the lesson's
    sentences, with an optional speaker label such as 'Sprocket:' in front.

    missing  - code lines that are in no lesson code block (should be empty)
    parents  - lesson blocks holding the scene as one unbroken run of lines
    quoted   - True when a 'text' scene quotes the lesson's sentences rather than a code block
    demo     - True when the code only exists in a wrong-on-purpose part of the lesson
    """
    scene = _lines(code)
    good, demo = set(), set()
    for b in lesson["blocks"]:
        (demo if b["section"] in DEMO_SECTIONS else good).update(_lines(b["code"]))
    missing = [ln for ln in scene if ln not in good and ln not in demo]
    quoted = False
    if missing and lang == "text":
        prose = _prose(lesson["text"])
        missing = [ln for ln in missing if _prose(re.sub(r"^\w[\w-]*:\s+", "", ln)) not in prose]
        quoted = not missing
    parents = [b for b in lesson["blocks"] if _contains(_lines(b["code"]), scene)]
    return {
        "missing": missing,
        "parents": parents,
        "quoted": quoted,
        "demo": bool(scene) and not missing and not all(ln in good for ln in scene),
    }


def prompt_similarity(prompt, lesson):
    """0..1: how close the episode's prompt scene is to the lesson's Ask Sprocket text. None if the lesson has none."""
    if not lesson["prompt"]:
        return None
    words = lambda s: re.findall(r"[a-z0-9']+", s.lower())
    return difflib.SequenceMatcher(None, words(lesson["prompt"]), words(prompt), autojunk=False).ratio()
