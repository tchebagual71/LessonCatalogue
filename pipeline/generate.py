"""Write one episode script (JSON) for a topic, using the Claude API.

Needs ANTHROPIC_API_KEY in the environment. Never put the key in a file here.
"""
import json
import re

from .common import EPISODES, ROOT, schema_problems

SYSTEM = """You write scripts for short educational coding videos that a child (about 9-14) \
aged 8-12 watches TOGETHER WITH A GROWN-UP. The series teaches how to use AI assistants to help write \
Roblox (Luau) scripts and Minecraft Java Edition datapacks/mods, and how to do it safely.

Hard rules:
- You are given a LESSON from the channel's vetted catalogue. Script that lesson. Use its code \
exactly as written: do not rewrite, shorten, or "improve" the code, names, or setup steps. \
Your job is pacing and narration, not new material.
- The show has a recurring robot AI sidekick called Sprocket who is helpful but not always \
right. Include the lesson's "Sprocket Slip": show the wrong version, let the viewer spot it, \
then show the fix. Keep the lesson's hook as the cold open, and end on its challenge.
- Teach ONE idea per episode. 7 to 11 scenes. Each narration is 2-4 short spoken sentences, \
plain words, no slang, no hype.
- Code must be correct and complete enough to paste and run. Roblox code is Luau for Roblox \
Studio; say exactly where the script goes (for example ServerScriptService). Prefer current \
APIs (task.wait, not wait). Minecraft content is Java Edition; state the game version the \
pack format matches, or say the viewer must check it.
- Never put more than {max_lines} lines of code in one scene. Split long code across scenes.
- Include one 'prompt' scene showing the exact words to type to an AI assistant, and one \
scene that shows how to CHECK what the AI wrote (read it, test it, ask it to explain).
- Include one 'safety' scene. For game code: the server decides, never trust what a player's \
device sends, filter player text, never store passwords or personal details.
- AI tools have age limits. Always frame AI use as something done with a parent or \
guardian on the grown-up's account. Never tell a child to sign up for anything.
- Never ask viewers for personal information. Never mention free Robux, giveaways, exploits, \
executors, or cheating tools. No links.
- Do not claim to be affiliated with Roblox, Mojang, or Microsoft.
- If you are not sure an API or version detail is right, leave it out rather than guess.

Return ONLY a JSON object, no markdown fence, with this shape:
{{
  "id": "<topic id>", "track": "<track>", "title": "<under 70 chars>",
  "description": "<2-3 sentences for the video description>",
  "tags": ["..."],
  "scenes": [
    {{"type": "title", "heading": "...", "narration": "..."}},
    {{"type": "explain", "heading": "...", "bullets": ["...", "..."], "narration": "..."}},
    {{"type": "prompt", "heading": "...", "code": "<what to type to the AI>", "narration": "..."}},
    {{"type": "code", "heading": "...", "language": "luau|json|mcfunction|java|text", \
"where": "<where this file or script goes>", "code": "...", "narration": "..."}},
    {{"type": "safety", "heading": "...", "bullets": ["..."], "narration": "..."}},
    {{"type": "recap", "heading": "...", "bullets": ["..."], "narration": "..."}}
  ]
}}
The first scene must be type "title". Use \\t for indentation inside code strings."""


def _extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("model reply held no JSON object")
    return json.loads(text[start : end + 1])


def lesson_text(topic):
    """Pull this topic's section ('## <id>: Title' up to the next '## ') from its catalogue file."""
    rel = topic.get("lesson_file")
    if not rel:
        return None
    text = (ROOT / rel).read_text()
    m = re.search(rf"^## {re.escape(topic['id'])}: .*?(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise ValueError(f"{rel} has no section '## {topic['id']}: ...'")
    return m.group().strip()


def generate(topic, cfg, fix_notes=None):
    """Return the path of the written episode JSON."""
    import anthropic  # imported here so rendering works without the package

    client = anthropic.Anthropic()
    user = (
        f"Topic id: {topic['id']}\nTrack: {topic['track']}\n"
        f"Working title: {topic['title']}\nGoal: {topic['goal']}\n"
    )
    lesson = lesson_text(topic)
    if lesson:
        user += "\nLESSON FROM THE CATALOGUE (source of truth):\n\n" + lesson + "\n"
    if fix_notes:
        user += "\nA checker rejected your last draft. Fix these problems:\n" + fix_notes
    reply = client.messages.create(
        model=cfg["model"],
        max_tokens=8000,
        system=SYSTEM.format(max_lines=cfg["max_code_lines_per_scene"]),
        messages=[{"role": "user", "content": user}],
    )
    text = "".join(b.text for b in reply.content if getattr(b, "type", "") == "text")
    ep = _extract_json(text)
    ep["id"], ep["track"] = topic["id"], topic["track"]
    problems = schema_problems(ep)
    if problems:
        raise ValueError("episode has the wrong shape: " + "; ".join(problems))
    EPISODES.mkdir(exist_ok=True)
    path = EPISODES / f"{ep['id']}.json"
    path.write_text(json.dumps(ep, indent=2))
    return path
