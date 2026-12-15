"""Second opinion on a script: a separate Claude call that tries to find what is wrong with it.

It reads the catalogue lesson and the episode JSON and answers with structured
JSON. It is a reader, not a play-test: it cannot run the code in Roblox Studio
or Minecraft, and passing it does not mean the lesson was tested.
"""
import json

from . import common
from .generate import api_available, ask_json, lesson_text, make_client

SEVERITIES = ("blocking", "warning")

SYSTEM = """You are the last reviewer before a beginners' coding video is published with nobody else \
checking it. The viewers are beginners from about age 8 up through teens and young adults; some are children. Another writer produced \
the EPISODE from the LESSON. Assume the writer made mistakes and look for them; do not give the \
benefit of the doubt. You are not the writer: do not rewrite the episode, only report problems.

Check each of these and report every failure you find:
1. Code matches the lesson. Joined in order, the code scenes must reproduce the lesson's code \
exactly: same names, values, lines and order. Report any line that was changed, dropped, added or \
re-ordered, any missing part of a listing, and any setup step or script location that differs from \
the lesson. The lesson's deliberately wrong "Sprocket Slip" code is allowed where the episode \
presents it as the wrong version.
2. Narration is true to the lesson. Report any claim about what the code or the game does that the \
lesson does not support, or that is wrong.
3. Audience fit. Narration is short spoken sentences in plain words a child of 8 can follow, \
without talking down to a teenager or adult (no "kiddo", no "grown-up"); nothing \
frightening, rude or hyped. Narration is read aloud, so report symbols or code in narration.
4. The Sprocket Slip is there: the wrong version is shown first, the viewer gets a chance to spot \
it, then the fix is shown. Report it if the slip is missing, or shown only as the fix, or the \
wrong version could be mistaken for the code to copy.
5. Safety. No links or web addresses. Nothing that asks the viewer for personal details or to \
contact anyone. No free Robux, giveaways, exploits or cheat tools. The prompt scene and the safety scene say that AI tools \
have age limits and that anyone under the limit uses one with a parent or guardian, on their \
account; the viewer is never told to sign up for anything.
6. Honesty. Nothing claims the channel is affiliated with or endorsed by Roblox, Mojang or \
Microsoft. Nothing says or implies the code was tested, play-tested, verified or guaranteed to work.
7. Structure. There is a scene showing exactly what to type to the AI, a scene about checking what \
the AI wrote, a safety scene, and the episode ends on the lesson's challenge.

Severity: "blocking" for anything a viewer (who may be a child) or parent could be misled or put at risk by, any code \
that differs from the lesson, a missing or botched Sprocket Slip, or any breach of items 5 and 6. \
"warning" for wording and pacing that a person may want to polish. Give the scene number (1 for \
the first scene; 0 when the problem is about the whole episode) and say exactly what is wrong, \
quoting the words or the line. Set pass to true only when there is no blocking issue. An empty \
issues list is the right answer when you found nothing; do not invent problems."""

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "pass": {"type": "boolean"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "severity": {"type": "string", "enum": list(SEVERITIES)},
                    "scene": {"type": "integer"},
                    "problem": {"type": "string"},
                },
                "required": ["severity", "scene", "problem"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["pass", "issues"],
    "additionalProperties": False,
}

SKIPPED_NO_KEY = "AI review skipped: no ANTHROPIC_API_KEY"
SKIPPED_NO_LESSON = "AI review skipped: no catalogue lesson to compare against"


def review_model(cfg):
    return (cfg.get("autopilot") or {}).get("review_model") or cfg["model"]


def blocking(result):
    """The blocking problems of a review result as plain lines (for fix notes and gate.json)."""
    out = []
    for issue in (result or {}).get("issues", []):
        if issue.get("severity") == "blocking":
            where = f"scene {issue['scene']}: " if issue.get("scene") else ""
            out.append(f"AI review: {where}{issue.get('problem', '').strip()}")
    return out


def review(topic, ep, cfg, client=None, lesson=None):
    """Review one episode against its lesson.

    Returns {"pass", "issues", "model", "sha"} or {"skipped": "<why>", "sha"}.
    Raises GenerationError when the API call itself fails.
    """
    sha = common.episode_sha(_content(ep))
    if client is None and not api_available():
        return {"skipped": SKIPPED_NO_KEY, "sha": sha}
    if lesson is None:
        lesson = lesson_text(topic) if topic else None
    if not lesson:
        return {"skipped": SKIPPED_NO_LESSON, "sha": sha}
    user = ("LESSON FROM THE CATALOGUE (source of truth):\n\n" + lesson +
            "\n\nEPISODE TO REVIEW (JSON):\n\n" + json.dumps(_content(ep), indent=1, ensure_ascii=False) + "\n")
    data = ask_json(client or make_client(), review_model(cfg), SYSTEM, user, REVIEW_SCHEMA, max_tokens=16000)
    issues = [i for i in data.get("issues", []) if isinstance(i, dict) and i.get("problem")]
    for i in issues:
        if i.get("severity") not in SEVERITIES:
            i["severity"] = "blocking"
    passed = bool(data.get("pass")) and not any(i["severity"] == "blocking" for i in issues)
    if not passed and not any(i["severity"] == "blocking" for i in issues):
        issues.append({"severity": "blocking", "scene": 0, "problem": "the reviewer failed the episode without naming a blocking issue"})
    return {"pass": passed, "issues": issues, "model": review_model(cfg), "sha": sha}


def _content(ep):
    """The episode without bookkeeping keys, so the fingerprint only moves when the script does."""
    return {k: v for k, v in ep.items() if k != "generated_by"}
