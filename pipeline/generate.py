"""Write one episode script (JSON) for a topic, using the Claude API.

Needs ANTHROPIC_API_KEY in the environment. Never put the key in a file here.
The reply is constrained to a JSON schema, so it always parses; a reply that was
cut off or declined raises GenerationError instead of writing a broken file.
"""
import json
import os
import re
import time

from . import common
from .common import ROOT, schema_problems

MAX_TOKENS = 32000        # room for the model's thinking plus an episode of about 5k tokens
MAX_TOKENS_CEILING = 64000

SYSTEM = """You write scripts for short educational coding videos. The viewers are beginners of any age \
from about 8 up: kids, teens and young adults. Write so a 9-year-old can follow and a 19-year-old \
does not feel talked down to: clear, direct, friendly, never babyish. Address the viewer as \
"you"; do not call them a kid or a child, and do not say "grown-up". The series teaches Roblox (Luau) scripting, Minecraft Java \
Edition commands and datapacks, and how to use AI assistants well and safely.

Hard rules:
- You are given a LESSON from the channel's vetted catalogue. Script that lesson. Use its code \
exactly as written: do not rewrite, shorten, or "improve" the code, names, or setup steps. \
Your job is pacing and narration, not new material.
- The show has a recurring robot AI sidekick called Sprocket who is helpful but not always \
right. Include the lesson's "Sprocket Slip": show the wrong version, let the viewer spot it, \
then show the fix. Keep the lesson's hook as the cold open, and end on its challenge.
- Teach ONE idea per episode. 7 to 11 scenes. Each narration is 2-4 short spoken sentences, \
plain words, no slang, no hype.
- Narration is read aloud by a voice and shown as captions. Write only words a person can say: \
no symbols, operators, brackets, code, file paths or emoji in narration. Say "equals" or \
"the dot", name a line by what it does, and spell out anything a voice would stumble on.
- The title is under 70 characters. Bullets: at most 4 per scene, each one short line \
(about 8 words), not a copy of the narration.
- Code must be correct and complete enough to paste and run. Roblox code is Luau for Roblox \
Studio; say exactly where the script goes (for example ServerScriptService) in "where". Use \
current APIs (task.wait, never wait or spawn). Minecraft content is Java Edition; state the game \
version the lesson is pinned to, or say the viewer must check it.
- Never put more than {max_lines} lines of code in one scene. When the lesson's code is longer, \
split it across consecutive code scenes: each scene holds a verbatim, contiguous slice of the \
lesson's code, in order, with nothing left out, reworded or re-indented, and the slices together \
are the whole listing. A slice that could not compile on its own (it opens a block that closes \
in a later scene, or the other way round) is given language "text"; a slice that is complete on \
its own keeps its real language.
- Include one 'prompt' scene showing the exact words to type to an AI assistant (the lesson's \
"Ask Sprocket" prompt), and one scene that shows how to CHECK what the AI wrote (read it, test \
it, ask it to explain).
- Include one 'safety' scene. For game code: the server decides, never trust what a player's \
device sends, filter player text, never store passwords or personal details.
- AI tools have age limits. In the prompt scene's narration and in the safety scene, say so in \
words close to: \"AI tools have age limits. If you are under the limit, use one with a parent or guardian, on their account.\" Never tell the viewer to sign up for anything.
- Never ask viewers for personal information. Never mention free Robux, giveaways, exploits, \
executors, or cheating tools. No links or web addresses anywhere.
- Do not claim to be affiliated with Roblox, Mojang, or Microsoft. Do not say or imply that the \
code was tested, play-tested or guaranteed to work; say "test it" instead.
- If you are not sure an API or version detail is right, leave it out rather than guess.

Shape of the episode you return:
- id and track are copied from the topic. description is 2-3 sentences for the video description. \
tags is 4 to 8 short search phrases.
- The first scene is type "title" (heading, narration).
- "explain", "safety" and "recap" scenes have heading, bullets, narration.
- "prompt" scenes have heading, code (the words to type to the AI), narration.
- "code" scenes have heading, language (luau, json, mcfunction, java or text), where (the place \
this file or script goes), code, narration. Indent code with tab characters exactly as the lesson does."""

_SCENE = {
    "type": "object",
    "properties": {
        "type": {"type": "string", "enum": sorted(common.SCENE_TYPES)},
        "heading": {"type": "string"},
        "bullets": {"type": "array", "items": {"type": "string"}},
        "language": {"type": "string", "enum": sorted(common.CODE_LANGS)},
        "where": {"type": "string"},
        "code": {"type": "string"},
        "narration": {"type": "string"},
    },
    "required": ["type", "heading", "narration"],
    "additionalProperties": False,
}
EPISODE_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "track": {"type": "string"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "scenes": {"type": "array", "items": _SCENE},
    },
    "required": ["id", "track", "title", "description", "tags", "scenes"],
    "additionalProperties": False,
}


class GenerationError(RuntimeError):
    """The model call did not produce a usable reply (declined, cut off, wrong shape, API down)."""


def api_available():
    """True when the environment holds a credential the Anthropic SDK can use."""
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def make_client():
    import anthropic  # imported here so rendering works without the package

    # The SDK already retries rate limits, overload and 5xx with backoff; give it a few more tries.
    return anthropic.Anthropic(max_retries=5)


def _transient(err):
    """Worth one more whole-request attempt? (The SDK cannot resume a stream that broke part-way.)"""
    try:
        import anthropic
    except ImportError:
        return False
    if isinstance(err, (anthropic.APIConnectionError, anthropic.RateLimitError)):
        return True
    return isinstance(err, anthropic.APIStatusError) and getattr(err, "status_code", 0) >= 500


def ask_json(client, model, system, user, schema, max_tokens=MAX_TOKENS, attempts=3, pause=5.0):
    """One model call that returns a dict matching `schema`. Raises GenerationError otherwise.

    The long system prompt is marked for prompt caching, so a batch of episodes
    (and the fix-up retries) only pays full price for it once every few minutes.
    """
    last = None
    for attempt in range(1, attempts + 1):
        try:
            with client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": user}],
                output_config={"format": {"type": "json_schema", "schema": schema}},
            ) as stream:
                reply = stream.get_final_message()
        except Exception as err:  # noqa: BLE001 - sorted into retry / give up just below
            if not _transient(err) or attempt == attempts:
                raise GenerationError(f"Claude API call failed: {type(err).__name__}: {err}") from err
            last = err
            time.sleep(pause * attempt)
            continue
        stop = getattr(reply, "stop_reason", None)
        if stop == "refusal":
            details = getattr(reply, "stop_details", None)
            raise GenerationError(f"the model declined this request ({getattr(details, 'category', None) or 'no category given'})")
        if stop == "max_tokens":
            if max_tokens < MAX_TOKENS_CEILING and attempt < attempts:
                max_tokens = min(max_tokens * 2, MAX_TOKENS_CEILING)
                last = GenerationError("reply was cut off")
                continue
            raise GenerationError(f"reply was cut off at max_tokens={max_tokens}; nothing was saved")
        text = "".join(b.text for b in reply.content if getattr(b, "type", "") == "text")
        try:
            data = json.loads(text)
        except ValueError as err:
            raise GenerationError(f"reply was not valid JSON (stop_reason={stop}): {err}") from err
        if not isinstance(data, dict):
            raise GenerationError("reply was JSON but not an object")
        return data
    raise GenerationError(f"gave up after {attempts} attempts: {last}")


def lesson_text(topic):
    """Pull this topic's section ('## <id>: Title' up to the next '## ') from its catalogue file.

    Returns None when the topic names no lesson file.
    """
    rel = topic.get("lesson_file")
    if not rel:
        return None
    path = ROOT / rel
    if not path.is_file():
        raise ValueError(f"lesson file {rel} does not exist")
    text = path.read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(topic['id'])}: .*?(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise ValueError(f"{rel} has no section '## {topic['id']}: ...'")
    return m.group().strip()


def system_prompt(cfg):
    return SYSTEM.format(max_lines=cfg.get("max_code_lines_per_scene", 22))


def user_prompt(topic, lesson=None, fix_notes=None):
    user = (
        f"Topic id: {topic['id']}\nTrack: {topic['track']}\n"
        f"Working title: {topic['title']}\nGoal: {topic.get('goal', '')}\n"
    )
    if lesson:
        user += "\nLESSON FROM THE CATALOGUE (source of truth):\n\n" + lesson + "\n"
    if fix_notes:
        user += ("\nA checker rejected your last draft. Write the whole episode again and fix "
                 "these problems, without changing the lesson's code:\n" + fix_notes + "\n")
    return user


def generate(topic, cfg, fix_notes=None, client=None):
    """Script one topic and return the path of the written episode JSON.

    `client` is for tests; by default a real Anthropic client is made from the environment.
    """
    client = client or make_client()
    ep = ask_json(client, cfg["model"], system_prompt(cfg),
                  user_prompt(topic, lesson_text(topic), fix_notes), EPISODE_SCHEMA)
    ep["id"], ep["track"] = topic["id"], topic["track"]
    for sc in ep.get("scenes") or []:  # the schema lets every scene carry every field; drop empty ones
        for key in ("bullets", "language", "where", "code"):
            if key in sc and not sc[key]:
                del sc[key]
        if sc.get("type") != "code":
            sc.pop("language", None)
            sc.pop("where", None)
    problems = schema_problems(ep)
    if problems:
        raise GenerationError("episode has the wrong shape: " + "; ".join(problems))
    # Marks the file as machine-written, so a later run may regenerate it. Hand-written
    # episodes do not carry this key and are never overwritten without --regen.
    ep["generated_by"] = cfg["model"]
    path = common.episode_path(ep["id"])
    common.write_json(path, ep)
    return path
