"""Shared helpers: paths, config, episode schema check."""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
EPISODES = ROOT / "episodes"
REVIEW = ROOT / "review"
BUILD = ROOT / "build"

SCENE_TYPES = {"title", "explain", "prompt", "code", "safety", "recap"}
CODE_LANGS = {"luau", "json", "mcfunction", "java", "text"}


def load_config():
    return yaml.safe_load((ROOT / "config.yaml").read_text())


def load_topics():
    return yaml.safe_load((ROOT / "topics.yaml").read_text())


def mark_topic_done(topic_id):
    """Flip done: false -> true for one topic, keeping the file's comments."""
    path = ROOT / "topics.yaml"
    lines = path.read_text().splitlines()
    inside = False
    for i, line in enumerate(lines):
        if line.startswith("- id:"):
            inside = line.split(":", 1)[1].strip() == topic_id
        elif inside and line.strip().startswith("done:"):
            lines[i] = line.split("done:")[0] + "done: true"
            break
    path.write_text("\n".join(lines) + "\n")


def load_episode(path):
    ep = json.loads(Path(path).read_text())
    problems = schema_problems(ep)
    if problems:
        raise ValueError(f"{path}: " + "; ".join(problems))
    return ep


def schema_problems(ep):
    """Return a list of human-readable problems; empty list means the shape is fine."""
    out = []
    for key in ("id", "title", "description", "track", "scenes"):
        if not ep.get(key):
            out.append(f"missing '{key}'")
    scenes = ep.get("scenes") or []
    if scenes and scenes[0].get("type") != "title":
        out.append("first scene must be type 'title'")
    for n, sc in enumerate(scenes, 1):
        t = sc.get("type")
        if t not in SCENE_TYPES:
            out.append(f"scene {n}: unknown type {t!r}")
        if not sc.get("narration"):
            out.append(f"scene {n}: missing narration")
        if t in ("code", "prompt") and not sc.get("code"):
            out.append(f"scene {n}: type '{t}' needs 'code'")
        if t == "code" and sc.get("language") not in CODE_LANGS:
            out.append(f"scene {n}: language must be one of {sorted(CODE_LANGS)}")
    return out
