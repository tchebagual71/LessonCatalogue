"""CLI flows on a temporary home, with generate / verify / render / upload stubbed out."""
import json
import os

import pytest
import yaml

import run
from pipeline import autopilot as A
from pipeline import common as C

TOPICS = """# backlog (comment must survive)
- id: t-01
  track: roblox
  title: "First"
  goal: "g"
  done: false
- id: t-02
  track: roblox
  title: "Second"
  goal: "g"
  done: false   # keep me
- id: t-03
  track: minecraft
  title: "Third"
  goal: "g"
"""


def episode(ep_id, **extra):
    return {"id": ep_id, "track": "roblox", "title": f"Episode {ep_id}", "description": "d", "tags": [],
            "scenes": [{"type": "title", "heading": "h", "narration": "n"},
                       {"type": "prompt", "heading": "h", "code": "ask", "narration": "n"},
                       {"type": "safety", "heading": "h", "bullets": ["b"], "narration": "n"}], **extra}


class World:
    """A temp home plus stubs; counters say which stages really ran."""

    def __init__(self, tmp, monkeypatch):
        self.home, self.mp = tmp, monkeypatch
        self.cfg = {"model": "m", "max_code_lines_per_scene": 22, "made_for_kids": True, "upload_privacy": "private",
                    "autopilot": {"auto_approve": True, "ai_review": False}}
        self.reports = {}                # id -> verify result
        self.layout = {}                 # id -> layout problems
        self.rendered, self.generated, self.uploaded = [], [], []
        self.render_fail = set()
        (tmp / "topics.yaml").write_text(TOPICS)
        self.save_cfg()

        from pipeline import generate, render, upload, verify
        monkeypatch.setattr(verify, "verify", lambda ep, cfg: dict(self.reports.get(ep["id"], {"errors": [], "warnings": [], "unchecked": []})))
        monkeypatch.setattr(render, "render", self._render)
        monkeypatch.setattr(render, "layout_problems", lambda ep, cfg: list(self.layout.get(ep["id"], [])), raising=False)
        monkeypatch.setattr(upload, "upload_approved", self._upload)
        monkeypatch.setattr(generate, "generate", self._generate)
        monkeypatch.setattr(generate, "api_available", lambda: False)
        monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
        monkeypatch.delenv("GITHUB_ACTIONS", raising=False)

    def save_cfg(self):
        (self.home / "config.yaml").write_text(yaml.safe_dump(self.cfg))

    def script(self, ep_id, **extra):
        C.write_json(C.episode_path(ep_id), episode(ep_id, **extra))

    def _render(self, ep, cfg, out_dir):
        if ep["id"] in self.render_fail:
            raise SystemExit("ffmpeg fell over")
        self.rendered.append(ep["id"])
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "video.mp4").write_bytes(b"mp4")
        return out_dir / "video.mp4", 42.0

    def _upload(self, cfg, dry_run=False, limit=None):
        out = []
        for ep_id in C.stage_ids("approved"):
            if dry_run:
                out.append({"id": ep_id, "status": "dry_run"})
                continue
            assert (C.REVIEW / "approved" / ep_id / "video.mp4").is_file()
            self.uploaded.append(ep_id)
            folder = C.move_stage(ep_id, "approved", "uploaded")
            C.write_json(folder / "youtube.json", {"video_id": "vid-" + ep_id})
            out.append({"id": ep_id, "status": "uploaded", "video_id": "vid-" + ep_id})
        return out

    def _generate(self, topic, cfg, fix_notes=None, client=None):
        self.generated.append((topic["id"], fix_notes))
        C.write_json(C.episode_path(topic["id"]), episode(topic["id"], generated_by="m", draft=len(self.generated)))
        return C.episode_path(topic["id"])

    def run(self, *argv):
        try:
            return run.main(list(argv)) or 0
        except SystemExit as err:
            return err.code

    def done(self):
        return [t["id"] for t in C.load_topics() if t.get("done")]

    def last_run(self):
        return C.read_json(sorted((C.REVIEW / "runs").glob("*.json"))[-1])


@pytest.fixture
def w(tmp_path, monkeypatch):
    old = C.set_home(tmp_path)
    C.ensure_dirs()
    yield World(tmp_path, monkeypatch)
    C.set_home(old)
    if old == C.ROOT:
        os.environ.pop("KIDCODE_HOME", None)


# ---------------------------------------------------------------- make / render / verify

def test_make_batch_reuses_existing_scripts_without_a_key(w, capsys):
    w.script("t-01"), w.script("t-02")
    assert w.run("make", "--count", "2") == 0
    assert w.generated == [] and w.rendered == ["t-01", "t-02"]
    assert C.stage_ids("pending") == ["t-01", "t-02"] and w.done() == ["t-01", "t-02"]
    assert "# backlog (comment must survive)" in (w.home / "topics.yaml").read_text()
    assert "done: true   # keep me" in (w.home / "topics.yaml").read_text()
    # no script and no key for t-03: reported, not marked done, exit code 1
    assert w.run("make") == 1
    assert "no API key" in capsys.readouterr().out and "t-03" not in w.done()


def test_make_feeds_checker_errors_back_to_the_model(w):
    from pipeline import generate
    w.mp.setattr(generate, "api_available", lambda: True)
    calls = iter([{"errors": ["scene 2: uses wait()"], "warnings": []}, {"errors": [], "warnings": []}])
    from pipeline import verify
    w.mp.setattr(verify, "verify", lambda ep, cfg: next(calls))
    assert w.run("make") == 0
    assert w.generated == [("t-01", None), ("t-01", "- scene 2: uses wait()")]
    assert C.stage_ids("pending") == ["t-01"] and not C.stage_ids("needs_fix")


def test_hand_written_script_is_never_regenerated_and_lands_in_needs_fix(w):
    from pipeline import generate
    w.mp.setattr(generate, "api_available", lambda: True)
    w.script("t-01")
    w.reports["t-01"] = {"errors": ["no safety scene"], "warnings": [], "unchecked": []}
    assert w.run("make") == 1
    assert w.generated == [] and w.rendered == []
    assert C.read_json(C.REVIEW / "needs_fix" / "t-01" / "report.json")["errors"] == ["no safety scene"]
    assert w.done() == []
    assert w.run("make", "--regen") == 1 and len(w.generated) == 3      # first draft + fix_retries (2)


def test_ai_review_issues_drive_the_fix_loop(w):
    from pipeline import generate, review_ai
    w.cfg["autopilot"]["ai_review"] = True
    verdicts = iter([{"pass": False, "issues": [{"severity": "blocking", "scene": 2, "problem": "code differs"}], "sha": "a"},
                     {"pass": True, "issues": [], "sha": "b"}])
    w.mp.setattr(generate, "api_available", lambda: True)
    w.mp.setattr(review_ai, "review", lambda topic, ep, cfg, client=None: next(verdicts))
    path, ep, report, notes = A.prepare({"id": "t-01", "track": "roblox", "title": "First"}, w.cfg)
    assert w.generated == [("t-01", None), ("t-01", "- AI review: scene 2: code differs")]
    assert report["ai_review"]["pass"] is True and ep["draft"] == 2


def test_verify_prints_a_table_and_fails_on_errors(w, capsys):
    w.script("t-01"), w.script("t-02")
    (C.EPISODES / "broken.json").write_text("{not json")
    w.reports["t-02"] = {"errors": ["contains a link"], "warnings": ["w1"], "unchecked": ["Luau syntax"]}
    assert w.run("verify", "--all") == 1
    out = capsys.readouterr().out
    assert "t-02: ERROR: contains a link" in out and "broken: ERROR: cannot load episode" in out
    assert "3 checked, 2 failed" in out and w.rendered == []
    assert w.run("verify", str(C.episode_path("t-01"))) == 0


def test_render_all_skips_approved_and_survives_a_bad_episode(w):
    for i in ("t-01", "t-02", "t-03"):
        w.script(i)
    w.layout["t-02"] = ["scene 2: code runs off the screen"]
    assert w.run("render", "--all") == 1
    assert w.rendered == ["t-01", "t-03"] and C.stage_ids("needs_fix") == ["t-02"]
    assert w.run("approve", "t-01") == 0
    w.layout.clear()
    assert w.run("render", "--all", "--jobs", "1") == 0
    assert w.rendered == ["t-01", "t-03", "t-02"]            # t-01 approved: skipped; t-03 unchanged: reused
    assert C.stage_ids("needs_fix") == [] and C.stage_ids("approved") == ["t-01"]


# ---------------------------------------------------------------- autopilot

def test_autopilot_happy_path_uploads_marks_done_and_says_only_machine_checks(w, capsys):
    w.script("t-01"), w.script("t-02")
    assert w.run("autopilot", "--count", "2") == 0
    assert w.uploaded == ["t-01", "t-02"] and w.done() == ["t-01", "t-02"]
    gate = C.read_json(C.REVIEW / "uploaded" / "t-01" / "gate.json")
    assert gate["approved"] and gate["play_tested"] is False and "passed the machine checks" in gate["statement"]
    summary = w.last_run()
    assert [e["status"] for e in summary["episodes"]] == ["uploaded", "uploaded"] and summary["exit_code"] == 0
    assert "passed the machine checks" in summary["statement"] and "NOT run in Roblox Studio" in summary["statement"]
    out = capsys.readouterr().out
    assert "Uploaded: t-01, t-02" in out and "passed the machine checks" in out


def test_gate_holds_unchecked_items_and_later_runs_move_on_without_redoing(w, capsys):
    w.script("t-01"), w.script("t-02")
    w.reports["t-01"] = {"errors": [], "warnings": [], "unchecked": ["Luau syntax (luau-compile missing)"]}
    assert w.run("autopilot") == 1
    gate = C.read_json(C.REVIEW / "pending" / "t-01" / "gate.json")
    assert gate["approved"] is False and gate["reasons"] == ["not checked: Luau syntax (luau-compile missing)"]
    assert "passed the machine checks" not in gate["statement"]
    assert w.last_run()["needs_human"][0]["id"] == "t-01" and "Needs a human" in capsys.readouterr().out
    # next run: t-01 is still held (not rendered again), t-02 goes through, exit code 0
    assert w.run("autopilot") == 0
    assert w.rendered == ["t-01", "t-02"] and w.uploaded == ["t-02"]
    assert [i["id"] for i in w.last_run()["still_waiting"]] == ["t-01"]
    # the owner allows that gap: the held episode is released without a new render
    w.cfg["autopilot"]["allow_unchecked"] = ["luau syntax"]
    w.save_cfg()
    assert w.run("autopilot") == 0
    assert w.rendered == ["t-01", "t-02"] and w.uploaded == ["t-02", "t-01"]
    assert C.read_json(C.REVIEW / "uploaded" / "t-01" / "gate.json")["unchecked_but_allowed"]


def test_gate_requirements():
    cfg = {"autopilot": {"auto_approve": True, "require": {"max_warnings": 1}}}
    base = {"errors": [], "warnings": [], "unchecked": [], "layout": []}
    assert A.gate(base, cfg)["approved"]
    assert "2 warnings, the limit is 1" in A.gate({**base, "warnings": ["a", "b"]}, cfg)["reasons"]
    assert A.gate({**base, "layout": ["x"]}, cfg)["reasons"] == ["layout problem: x"]
    assert A.gate({**base, "errors": ["x"]}, cfg)["reasons"] == ["error: x"]
    failed = {"pass": False, "issues": [{"severity": "blocking", "scene": 1, "problem": "claims it was tested"}]}
    assert A.gate({**base, "ai_review": failed}, cfg)["reasons"] == ["AI review: scene 1: claims it was tested"]
    assert A.gate({**base, "ai_review": {"pass": True, "issues": []}}, cfg)["ai_review"] == "passed"
    off = A.gate(base, {"autopilot": {"auto_approve": False}})
    assert off["passes_machine_checks"] and not off["approved"] and "auto_approve is off" in off["reasons"][0]
    assert A.gate(base, {})["approved"] is False            # the default is a person approves


def test_no_api_key_means_ai_review_is_unchecked_not_passed(w):
    w.cfg["autopilot"]["ai_review"] = True
    w.save_cfg()
    w.script("t-01")
    assert w.run("autopilot") == 1
    reasons = C.read_json(C.REVIEW / "pending" / "t-01" / "gate.json")["reasons"]
    assert reasons == ["not checked: AI review skipped: no ANTHROPIC_API_KEY"]


def test_made_for_kids_null_stops_before_upload_without_failing(w, capsys):
    w.cfg["made_for_kids"] = None
    w.save_cfg()
    w.script("t-01")
    assert w.run("autopilot") == 0
    assert C.stage_ids("approved") == ["t-01"] and w.uploaded == [] and w.done() == []
    assert w.last_run()["upload"]["status"] == "blocked" and "made_for_kids" in capsys.readouterr().out
    assert w.run("upload") != 0 and w.uploaded == []          # the manual command refuses too
    w.cfg["made_for_kids"] = False
    w.save_cfg()
    assert w.run("autopilot", "--count", "0") == 0 and w.uploaded == ["t-01"] and w.done() == ["t-01"]


def test_rerun_after_a_crash_continues_and_never_duplicates(w):
    w.script("t-01")
    w.render_fail.add("t-01")
    assert w.run("autopilot") == 1 and w.last_run()["episodes"][0]["status"] == "failed"
    w.render_fail.clear()
    assert w.run("autopilot") == 0 and w.rendered == ["t-01"] and w.uploaded == ["t-01"]
    # crashed after upload but before the topic was marked done: nothing is redone, the flag is repaired
    C.set_topic_done("t-01", False)
    assert w.run("autopilot", "--count", "0") == 0
    assert w.rendered == ["t-01"] and w.uploaded == ["t-01"] and w.done() == ["t-01"]


def test_finished_render_is_reused_and_approved_copy_without_video_is_rendered_for_upload(w):
    w.script("t-01"), w.script("t-02")
    folder = C.REVIEW / "pending" / "t-01"                   # crashed between render and gate
    folder.mkdir(parents=True)
    (folder / "video.mp4").write_bytes(b"mp4")
    C.write_json(folder / "episode.json", episode("t-01"))
    folder = C.REVIEW / "approved" / "t-02"                  # approved on another machine, video not committed
    folder.mkdir(parents=True)
    C.write_json(folder / "episode.json", episode("t-02"))
    assert w.run("autopilot") == 0
    assert w.rendered == ["t-02"] and sorted(w.uploaded) == ["t-01", "t-02"]


def test_a_renderer_that_edits_the_episode_in_place_does_not_cause_a_second_render(w):
    from pipeline import render
    inner = w._render
    w.mp.setattr(render, "render", lambda ep, cfg, out: (ep["scenes"].append({"type": "recap"}), inner(ep, cfg, out))[1])
    w.script("t-01")
    assert w.run("render", "--all") == 0
    assert C.read_json(C.REVIEW / "pending" / "t-01" / "episode.json") == episode("t-01")
    assert w.run("autopilot") == 0 and w.rendered == ["t-01"]


def test_dry_run_approves_uploads_and_marks_nothing(w):
    w.script("t-01")
    assert w.run("autopilot", "--dry-run") == 0
    assert C.stage_ids("pending") == ["t-01"] and not C.stage_ids("approved")
    assert w.uploaded == [] and w.done() == [] and w.last_run()["episodes"][0]["status"] == "would_approve"
    assert not (C.REVIEW / "pending" / "t-01" / "gate.json").exists()
    assert w.run("autopilot") == 0 and w.rendered == ["t-01"] and w.uploaded == ["t-01"]


def test_lock_stops_overlapping_runs_and_a_dead_lock_is_taken_over(w, capsys):
    w.script("t-01")
    with C.lock("autopilot"):
        assert w.run("autopilot") == 0
        assert "Another autopilot run is in progress" in capsys.readouterr().out and w.rendered == []
        with pytest.raises(C.LockHeld):
            with C.lock("autopilot"):
                pass
    assert not (C.BUILD / "autopilot.lock").exists()
    (C.BUILD / "autopilot.lock").write_text(json.dumps({"pid": 2 ** 22 + 12345, "time": 0}))
    assert w.run("autopilot") == 0 and w.uploaded == ["t-01"]


def test_step_summary_is_written_for_github(w, tmp_path):
    step = tmp_path / "step.md"
    w.mp.setenv("GITHUB_STEP_SUMMARY", str(step))
    w.script("t-01")
    assert w.run("autopilot") == 0
    assert "KidCode autopilot" in step.read_text() and "passed the machine checks" in step.read_text()


# ---------------------------------------------------------------- approve / reject / status / upload

def test_reject_moves_to_needs_fix_with_the_note_and_autopilot_leaves_it_alone(w):
    w.script("t-01"), w.script("t-02")
    assert w.run("make") == 0 and w.done() == ["t-01"]
    assert w.run("reject", "t-01", "narration says wait instead of task.wait") == 0
    note = C.read_json(C.REVIEW / "needs_fix" / "t-01" / "rejected.json")
    assert note["reason"] == "narration says wait instead of task.wait" and note["was"] == "pending"
    assert C.stage_ids("pending") == [] and w.done() == []
    assert w.run("reject", "nope", "x") != 0
    assert w.run("autopilot") == 0                            # skips the rejected one, does t-02
    assert w.uploaded == ["t-02"] and w.rendered == ["t-01", "t-02"]
    w.script("t-01", tags=["fixed"])                          # the person fixes the script
    assert w.run("autopilot") == 0 and w.uploaded == ["t-02", "t-01"]
    assert not C.stage_ids("needs_fix")


def test_status_json(w, capsys):
    w.cfg["autopilot"]["auto_approve"] = False
    w.save_cfg()
    w.script("t-01")
    w.run("autopilot")
    capsys.readouterr()
    assert w.run("status", "--json") == 0
    data = json.loads(capsys.readouterr().out)
    assert data["counts"] == {"needs_fix": 0, "pending": 1, "approved": 0, "uploaded": 0}
    assert data["backlog"] == ["t-01", "t-02", "t-03"] and data["topics"] == {"total": 3, "done": 0}
    assert data["held"][0]["id"] == "t-01" and "auto_approve is off" in data["held"][0]["why"][0]
    assert data["last_run"]["exit_code"] == 1 and data["auto_approve"] is False
    assert w.run("status") == 0 and "pending" in capsys.readouterr().out


def test_approve_all_passing_only_takes_episodes_that_pass_the_checks(w, capsys):
    w.cfg["autopilot"]["auto_approve"] = False
    w.save_cfg()
    w.script("t-01"), w.script("t-02")
    w.reports["t-02"] = {"errors": [], "warnings": [], "unchecked": ["java code (never machine-checked)"]}
    assert w.run("render", "--all") == 0
    assert w.run("approve", "--all-passing") == 0
    assert C.stage_ids("approved") == ["t-01"] and C.stage_ids("pending") == ["t-02"]
    assert "passed the machine checks" in C.read_json(C.REVIEW / "approved" / "t-01" / "gate.json")["approved_by"]
    assert w.run("approve", "t-02") == 0
    assert C.read_json(C.REVIEW / "approved" / "t-02" / "gate.json")["approved_by"] == "a person (run.py approve)"
    assert w.run("approve", "missing") != 0


def test_upload_command_passes_flags_and_copes_with_an_old_uploader(w, capsys):
    from pipeline import upload
    w.script("t-01")
    w.run("render", "--all"), w.run("approve", "t-01")
    assert w.run("upload", "--dry-run", "--limit", "1") == 0 and w.uploaded == []
    assert "t-01: dry_run" in capsys.readouterr().out
    seen = []
    w.mp.setattr(upload, "upload_approved", lambda cfg: seen.append("old") and None)
    assert w.run("upload", "--dry-run") == 0 and seen == []   # old uploader has no dry run: it is not called
    assert "would_upload" in capsys.readouterr().out
    w.mp.setattr(upload, "upload_approved", lambda cfg, dry_run=False, limit=None: (_ for _ in ()).throw(SystemExit("no token")))
    assert "no token" in str(w.run("upload"))


# ---------------------------------------------------------------- common helpers

def test_set_topic_done_is_careful_with_the_file(w):
    path = w.home / "topics.yaml"
    assert C.mark_topic_done("t-03") is True                  # had no done: line at all
    assert C.mark_topic_done("t-03") is True                  # twice is fine
    assert C.mark_topic_done("nope") is False
    assert [t.get("done") for t in C.load_topics()] == [False, False, True]
    assert path.read_text().count("done: true") == 1 and path.read_text().startswith("# backlog")
    path.write_bytes(b'- id: "a-1"\r\n  done: false\r\n- id: a-10\r\n  done: false\r\n')
    assert C.set_topic_done("a-10") and b"\r\n" in path.read_bytes()
    assert [t["done"] for t in C.load_topics()] == [False, True]
    assert C.set_topic_done("a-1") and C.find_topic("a-1")["done"] is True


def test_schema_is_strict_on_required_fields_and_open_to_extras():
    ep = episode("x-1", generated_by="m", thumbnail={"text": "hi"})
    ep["scenes"][1]["highlight"] = [1, 2]
    assert C.schema_problems(ep) == []
    assert "missing 'title'" in C.schema_problems({**ep, "title": ""})
    assert any("narration" in p for p in C.schema_problems({**ep, "scenes": [{"type": "title"}]}))
    assert any("id may only" in p for p in C.schema_problems({**ep, "id": "../etc"}))
    assert C.schema_problems([]) == ["episode must be a JSON object"]
    with pytest.raises(ValueError):
        C.episode_path("../x")
