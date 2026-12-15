"""Script generation and the AI review, with a fake client. The live Claude API is never called here."""
import json
from types import SimpleNamespace

import pytest

from pipeline import common as C
from pipeline import generate as G
from pipeline import review_ai

CFG = {"model": "test-model", "max_code_lines_per_scene": 22}
TOPIC = {"id": "t-01", "track": "roblox", "title": "Hello", "goal": "Learn print"}
EPISODE = {
    "id": "wrong-id", "track": "wrong", "title": "Hello, Studio!", "description": "A first script.", "tags": ["roblox"],
    "scenes": [
        {"type": "title", "heading": "Hello", "narration": "Hi there.", "bullets": [], "code": "", "language": "luau"},
        {"type": "prompt", "heading": "Ask", "code": "Explain print", "narration": "Ask with a grown-up."},
        {"type": "code", "heading": "Code", "language": "luau", "where": "ServerScriptService",
         "code": "print(\"hi\")", "narration": "This prints a message."},
        {"type": "safety", "heading": "Safe", "bullets": ["Ask a grown-up"], "narration": "Stay safe."},
    ],
}


def reply(data, stop="end_turn", category=None):
    text = data if isinstance(data, str) else json.dumps(data)
    return SimpleNamespace(stop_reason=stop, stop_details=SimpleNamespace(category=category),
                           content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)])


class FakeClient:
    """Stands in for anthropic.Anthropic(): client.messages.stream(...) as a context manager."""

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []
        self.messages = self

    def stream(self, **kwargs):
        self.calls.append(kwargs)
        item = self.replies.pop(0)
        if isinstance(item, Exception):
            raise item
        return SimpleNamespace(__enter__=None, get_final_message=lambda: item) if False else _Stream(item)


class _Stream:
    def __init__(self, item):
        self.item = item

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get_final_message(self):
        return self.item


@pytest.fixture
def home(tmp_path):
    old = C.set_home(tmp_path)
    yield tmp_path
    C.set_home(old)


def test_system_prompt_states_the_audience_once_and_keeps_the_hard_rules():
    text = G.system_prompt(CFG)
    assert "9-14" not in text and "aged 8-12" in text
    for phrase in ("exactly as written", "Sprocket Slip", "more than 22 lines", "verbatim, contiguous", 'language "text"',
                   "read aloud", "at most 4", "under 70 characters", "No links", "parent or", "affiliated"):
        assert phrase in text, phrase


def test_generate_writes_the_episode_and_sends_a_cached_schema_bound_request(home):
    client = FakeClient(reply(EPISODE))
    path = G.generate(TOPIC, CFG, fix_notes="- scene 2: too long", client=client)
    ep = json.loads(path.read_text())
    assert path == home / "episodes" / "t-01.json"
    assert (ep["id"], ep["track"], ep["generated_by"]) == ("t-01", "roblox", "test-model")
    assert "bullets" not in ep["scenes"][0] and "language" not in ep["scenes"][0]   # empty and stray fields dropped
    assert C.schema_problems(ep) == []
    call = client.calls[0]
    assert call["model"] == "test-model"
    assert call["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert call["output_config"]["format"] == {"type": "json_schema", "schema": G.EPISODE_SCHEMA}
    assert "scene 2: too long" in call["messages"][0]["content"] and "Topic id: t-01" in call["messages"][0]["content"]


def test_schema_objects_are_closed():
    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "object":
                assert node["additionalProperties"] is False and node["required"]
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(G.EPISODE_SCHEMA)
    walk(review_ai.REVIEW_SCHEMA)


def test_cut_off_reply_is_retried_with_more_room_then_reported(home):
    client = FakeClient(reply("{\"id\": \"t", stop="max_tokens"), reply(EPISODE))
    G.generate(TOPIC, CFG, client=client)
    assert client.calls[1]["max_tokens"] == 2 * client.calls[0]["max_tokens"]

    client = FakeClient(*[reply("{", stop="max_tokens")] * 3)
    with pytest.raises(G.GenerationError, match="cut off"):
        G.ask_json(client, "m", "s", "u", {}, attempts=3)
    assert not (home / "episodes" / "x.json").exists()


def test_refusal_and_wrong_shape_write_nothing(home):
    with pytest.raises(G.GenerationError, match="declined"):
        G.generate(TOPIC, CFG, client=FakeClient(reply("", stop="refusal", category="general_harms")))
    bad = {**EPISODE, "scenes": [{"type": "explain", "heading": "x", "narration": "no title scene"}]}
    with pytest.raises(G.GenerationError, match="wrong shape"):
        G.generate(TOPIC, CFG, client=FakeClient(reply(bad)))
    assert not (home / "episodes" / "t-01.json").exists()


def test_transient_api_errors_are_retried_and_others_are_not():
    anthropic = pytest.importorskip("anthropic")
    blip = anthropic.APIConnectionError(message="connection dropped", request=None)
    client = FakeClient(blip, reply({"ok": True}))
    assert G.ask_json(client, "m", "s", "u", {}, pause=0) == {"ok": True}
    client = FakeClient(ValueError("bad request"), reply({"ok": True}))
    with pytest.raises(G.GenerationError, match="bad request"):
        G.ask_json(client, "m", "s", "u", {}, pause=0)
    assert len(client.calls) == 1


def test_lesson_text_reads_one_section_of_the_real_catalogue():
    topic = next(t for t in C.load_topics() if t["id"] == "rbx-06")
    text = G.lesson_text(topic)
    assert text.startswith("## rbx-06: ") and "\n## " not in text
    assert G.lesson_text({"id": "x"}) is None
    with pytest.raises(ValueError):
        G.lesson_text({"id": "nope-99", "lesson_file": topic["lesson_file"]})


def test_review_passes_fails_and_never_trusts_a_pass_with_blocking_issues():
    ep = {**EPISODE, "id": "t-01"}
    ok = review_ai.review(TOPIC, ep, CFG, client=FakeClient(reply({"pass": True, "issues": []})), lesson="## t-01: x")
    assert ok["pass"] is True and ok["model"] == "test-model" and ok["sha"]
    issue = {"severity": "blocking", "scene": 3, "problem": "code differs from the lesson"}
    client = FakeClient(reply({"pass": True, "issues": [issue, {"severity": "warning", "scene": 1, "problem": "long"}]}))
    bad = review_ai.review(TOPIC, ep, CFG, client=client, lesson="## t-01: x")
    assert bad["pass"] is False
    assert review_ai.blocking(bad) == ["AI review: scene 3: code differs from the lesson"]
    call = client.calls[0]
    assert call["system"][0]["text"] == review_ai.SYSTEM != G.SYSTEM
    assert "## t-01: x" in call["messages"][0]["content"] and '"scenes"' in call["messages"][0]["content"]
    vague = review_ai.review(TOPIC, ep, CFG, client=FakeClient(reply({"pass": False, "issues": []})), lesson="l")
    assert vague["pass"] is False and review_ai.blocking(vague)


def test_review_is_skipped_not_faked_without_a_key_or_a_lesson(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    assert review_ai.review(TOPIC, EPISODE, CFG)["skipped"] == review_ai.SKIPPED_NO_KEY
    got = review_ai.review(TOPIC, EPISODE, CFG, client=FakeClient())
    assert got["skipped"] == review_ai.SKIPPED_NO_LESSON and "pass" not in got
