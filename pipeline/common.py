"""Shared helpers: paths, config, topics, episode schema check, atomic writes, lock.

ROOT is the code checkout (catalogue/, pipeline/). HOME is where state lives
(episodes/, review/, build/, topics.yaml). They are the same folder unless the
environment variable KIDCODE_HOME points somewhere else (tests, a scratch run).
"""
import hashlib
import json
import os
import re
import shutil
import time
from contextlib import contextmanager
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("KIDCODE_HOME") or ROOT).resolve()
EPISODES = HOME / "episodes"
REVIEW = HOME / "review"
BUILD = HOME / "build"

STAGES = ("needs_fix", "pending", "approved", "uploaded")
SCENE_TYPES = {"title", "explain", "prompt", "code", "safety", "recap"}
CODE_LANGS = {"luau", "json", "mcfunction", "java", "text"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def set_home(path):
    """Point episodes/, review/ and build/ at another folder. Returns the old home.

    Modules that did `from .common import REVIEW` keep the value they imported, so
    code that must follow the switch reads `common.REVIEW` at call time. The
    environment variable is set too, so worker processes start in the same home.
    """
    global HOME, EPISODES, REVIEW, BUILD
    old = HOME
    HOME = Path(path).resolve()
    EPISODES, REVIEW, BUILD = HOME / "episodes", HOME / "review", HOME / "build"
    os.environ["KIDCODE_HOME"] = str(HOME)
    return old


def ensure_dirs():
    for stage in STAGES + ("runs",):
        (REVIEW / stage).mkdir(parents=True, exist_ok=True)
    EPISODES.mkdir(parents=True, exist_ok=True)


def _home_file(name):
    """HOME/<name> when it exists, else the copy in the checkout."""
    p = HOME / name
    return p if p.is_file() else ROOT / name


def load_config():
    return yaml.safe_load(_home_file("config.yaml").read_text(encoding="utf-8")) or {}


def topics_path():
    return _home_file("topics.yaml")


def load_topics():
    return yaml.safe_load(topics_path().read_text(encoding="utf-8")) or []


def find_topic(topic_id, topics=None):
    """The topic dict with this id, or None."""
    return next((t for t in (topics if topics is not None else load_topics()) if t.get("id") == topic_id), None)


def set_topic_done(topic_id, done=True, path=None):
    """Set `done:` for one topic, keeping the file's comments, order and line endings.

    Returns True when the file now says what was asked (changed or already so),
    False when the topic is not in the file. A topic with no `done:` line gets one.
    """
    path = Path(path) if path else topics_path()
    raw = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.splitlines()
    value = "true" if done else "false"
    start = None
    for i, line in enumerate(lines):
        m = re.match(r"^-\s+id:\s*(.*?)\s*(?:#.*)?$", line)
        if not m:
            continue
        if start is not None:  # reached the next topic without finding done:
            end = i
            break
        if m.group(1).strip("'\"") == topic_id:
            start = i
    else:
        end = len(lines)
    if start is None:
        return False
    for i in range(start + 1, end):
        m = re.match(r"^(\s+done:\s*)(\S+)(.*)$", lines[i])
        if m:
            if m.group(2) == value:
                return True
            lines[i] = m.group(1) + value + m.group(3)
            break
    else:
        while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].lstrip().startswith("#")):
            end -= 1  # keep blank lines and comments that belong to the next topic below the new line
        indent = re.match(r"^(\s*)", lines[start + 1]).group(1) if end > start + 1 else "  "
        lines.insert(end, f"{indent or '  '}done: {value}")
    atomic_write(path, newline.join(lines) + newline)
    return True


def mark_topic_done(topic_id):
    """Flip done: false -> true for one topic. Safe to call twice."""
    return set_topic_done(topic_id, True)


def episode_path(ep_id):
    if not ID_RE.match(str(ep_id)):
        raise ValueError(f"not a valid episode id: {ep_id!r}")
    return EPISODES / f"{ep_id}.json"


def load_episode(path):
    ep = json.loads(Path(path).read_text(encoding="utf-8"))
    problems = schema_problems(ep)
    if problems:
        raise ValueError(f"{path}: " + "; ".join(problems))
    return ep


def schema_problems(ep):
    """Return a list of human-readable problems; empty list means the shape is fine.

    Strict on what every stage relies on, silent about extra keys: an episode or a
    scene may carry optional fields (tags, where, bullets, notes for the renderer).
    """
    if not isinstance(ep, dict):
        return ["episode must be a JSON object"]
    out = []
    for key in ("id", "title", "description", "track", "scenes"):
        if not ep.get(key):
            out.append(f"missing '{key}'")
    for key in ("id", "title", "description", "track"):
        if ep.get(key) and not isinstance(ep[key], str):
            out.append(f"'{key}' must be text")
    if isinstance(ep.get("id"), str) and not ID_RE.match(ep["id"]):
        out.append("id may only hold letters, digits, '-' and '_'")
    if "tags" in ep and not (isinstance(ep["tags"], list) and all(isinstance(t, str) for t in ep["tags"])):
        out.append("'tags' must be a list of text")
    scenes = ep.get("scenes") or []
    if not isinstance(scenes, list) or not all(isinstance(sc, dict) for sc in scenes):
        return out + ["'scenes' must be a list of objects"]
    if scenes and scenes[0].get("type") != "title":
        out.append("first scene must be type 'title'")
    for n, sc in enumerate(scenes, 1):
        t = sc.get("type")
        if t not in SCENE_TYPES:
            out.append(f"scene {n}: unknown type {t!r}")
        if not sc.get("narration") or not isinstance(sc["narration"], str):
            out.append(f"scene {n}: missing narration")
        if t in ("code", "prompt") and not (sc.get("code") and isinstance(sc["code"], str)):
            out.append(f"scene {n}: type '{t}' needs 'code'")
        if t == "code" and sc.get("language") not in CODE_LANGS:
            out.append(f"scene {n}: language must be one of {sorted(CODE_LANGS)}")
        for key in ("heading", "where"):
            if key in sc and not isinstance(sc[key], str):
                out.append(f"scene {n}: '{key}' must be text")
        if "bullets" in sc and not (isinstance(sc["bullets"], list) and all(isinstance(b, str) for b in sc["bullets"])):
            out.append(f"scene {n}: 'bullets' must be a list of text")
    return out


def episode_sha(ep):
    """Stable fingerprint of an episode's content, for 'has this changed since we checked it?'."""
    return hashlib.sha256(json.dumps(ep, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def atomic_write(path, text):
    """Write a text file so a crash never leaves it half-written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def write_json(path, data):
    atomic_write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read_json(path, default=None):
    """Parsed JSON, or `default` when the file is missing or broken."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def stage_of(ep_id):
    """Which review folder holds this id, furthest along first; None when it is in none."""
    for stage in reversed(STAGES):
        if (REVIEW / stage / ep_id).is_dir():
            return stage
    return None


def stage_ids(stage):
    folder = REVIEW / stage
    return sorted(p.name for p in folder.iterdir() if p.is_dir()) if folder.is_dir() else []


def move_stage(ep_id, src, dst):
    """Move review/<src>/<id> to review/<dst>/<id>, replacing an older copy there."""
    a, b = REVIEW / src / ep_id, REVIEW / dst / ep_id
    if b.exists():
        shutil.rmtree(b)
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(a), str(b))
    return b


class LockHeld(RuntimeError):
    pass


def _pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (PermissionError, OSError):
        return True
    return True


@contextmanager
def lock(name="autopilot", stale_hours=6):
    """Hold build/<name>.lock for the length of the block; raise LockHeld if another run has it.

    A lock left by a process that died (or one older than stale_hours) is taken over.
    """
    BUILD.mkdir(parents=True, exist_ok=True)
    path = BUILD / f"{name}.lock"
    for attempt in (1, 2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            info = read_json(path, {}) or {}
            age = time.time() - info.get("time", 0)
            alive = isinstance(info.get("pid"), int) and _pid_alive(info["pid"])
            if attempt == 1 and (not alive or age > stale_hours * 3600):
                path.unlink(missing_ok=True)
                continue
            raise LockHeld(f"{path} is held by pid {info.get('pid')} (started {age / 60:.0f} min ago)")
    with os.fdopen(fd, "w") as f:
        json.dump({"pid": os.getpid(), "time": time.time()}, f)
    try:
        yield path
    finally:
        path.unlink(missing_ok=True)
