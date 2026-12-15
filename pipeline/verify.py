"""Check an episode before it is rendered.

Machine checks catch broken syntax and unsafe wording. They do not prove the code
does what the narration says: that is what your review step is for.
"""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

# Things a kids' coding channel should never say, whatever the model wrote.
BANNED = [
    (r"free\s+robux", "mentions free Robux"),
    (r"\b(exploit|executor|script\s*hub|aimbot|dupe\s+glitch)\b", "mentions cheating tools"),
    (r"\b(dm|message)\s+me\b", "invites private contact"),
    (r"\b(tell|send|give|share with)\s+(me|us)\s+your\b", "asks the viewer for something personal"),
    (r"https?://|www\.", "contains a link"),
    (r"\b(sign\s*up|create an account)\b(?!.*(grown-?up|parent|guardian))", "tells the viewer to sign up without a grown-up"),
    (r"\bloadstring\s*\(", "uses loadstring (runs arbitrary code)"),
    (r"\bgetfenv\b|\bsetfenv\b", "uses getfenv/setfenv"),
]
OLD_ROBLOX = [(r"(?<![.\w])wait\s*\(", "uses wait(); use task.wait()"),
              (r"(?<![.\w])spawn\s*\(", "uses spawn(); use task.spawn()")]


def _check_luau(code, tool):
    exe = shutil.which(tool) or (tool if Path(tool).is_file() else None)
    if not exe:
        return None, "luau-compile not installed, Luau syntax NOT checked"
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False) as f:
        f.write(code)
    res = subprocess.run([exe, "--null", f.name], capture_output=True, text=True, timeout=30)
    Path(f.name).unlink(missing_ok=True)
    if res.returncode != 0:
        msg = (res.stderr or res.stdout).strip().splitlines()
        return False, "Luau syntax error: " + (msg[0] if msg else "unknown")
    return True, None


def verify(ep, cfg):
    """Return {'errors': [...], 'warnings': [...]}. Any error blocks rendering."""
    errors, warnings = [], []
    limit = cfg["max_code_lines_per_scene"]
    kinds = {sc["type"] for sc in ep["scenes"]}
    for needed in ("prompt", "safety"):
        if needed not in kinds:
            errors.append(f"no '{needed}' scene")
    if len(ep["title"]) > 100:
        errors.append("title is over YouTube's 100-character limit")

    for n, sc in enumerate(ep["scenes"], 1):
        spoken = " ".join([sc.get("heading", ""), sc["narration"], *sc.get("bullets", [])])
        text = spoken + "\n" + sc.get("code", "")
        for pattern, why in BANNED:
            if re.search(pattern, text, re.I):
                errors.append(f"scene {n}: {why}")
        words = len(sc["narration"].split())
        if words > 90:
            warnings.append(f"scene {n}: narration is {words} words; long for one screen")

        if sc["type"] != "code":
            continue
        code, lang = sc["code"], sc["language"]
        lines = code.count("\n") + 1
        if lines > limit:
            errors.append(f"scene {n}: {lines} code lines, limit is {limit}")
        if lang == "luau":
            ok, note = _check_luau(code, cfg["tools"]["luau_compile"])
            if ok is False:
                errors.append(f"scene {n}: {note}")
            elif ok is None:
                warnings.append(f"scene {n}: {note}")
            for pattern, why in OLD_ROBLOX:
                if re.search(pattern, code):
                    errors.append(f"scene {n}: {why}")
        elif lang == "json":
            try:
                json.loads(code)
            except ValueError as e:
                errors.append(f"scene {n}: JSON does not parse: {e}")
        elif lang in ("java", "mcfunction"):
            warnings.append(f"scene {n}: {lang} is not machine-checked; test it in the game before approving")
    return {"errors": errors, "warnings": warnings}
