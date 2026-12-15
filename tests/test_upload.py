"""Tests for the upload stage. A fake service stands in for YouTube; nothing touches the network."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import httplib2
import pytest
from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import upload  # noqa: E402
from pipeline import youtube_meta as meta  # noqa: E402

NOW = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)   # a Tuesday, 07:00 in New York


def http_error(status, reason="backendError"):
    body = json.dumps({"error": {"errors": [{"reason": reason}], "message": reason}}).encode()
    return HttpError(httplib2.Response({"status": status}), body)


class FakeRequest:
    def __init__(self, yt, call, kwargs):
        self.yt, self.call, self.kwargs = yt, call, kwargs

    def _run(self):
        self.yt.calls.append((self.call, self.kwargs))
        queue = self.yt.fail.get(self.call) or []
        if queue:
            raise queue.pop(0)
        return self.yt.respond(self.call, self.kwargs)

    def execute(self, num_retries=0):
        return self._run()

    def next_chunk(self):
        return None, self._run()


class FakeResource:
    def __init__(self, yt, name):
        self.yt, self.name = yt, name

    def __getattr__(self, method):
        return lambda **kwargs: FakeRequest(self.yt, f"{self.name}.{method}", kwargs)


class FakeYouTube:
    """Records every call. `fail` maps a call name to a list of exceptions to raise, one per call."""

    def __init__(self):
        self.calls, self.fail, self.n = [], {}, 0
        self.playlists_existing, self.items = [], set()

    def __getattr__(self, name):
        return lambda: FakeResource(self, name)

    def names(self):
        return [c for c, _ in self.calls]

    def sent(self, call):
        return [k for c, k in self.calls if c == call]

    def respond(self, call, kw):
        self.n += 1
        if call == "playlists.list":
            return {"items": self.playlists_existing}
        if call == "playlistItems.list":
            return {"items": [{"id": "x"}] if (kw["playlistId"], kw["videoId"]) in self.items else []}
        if call == "playlistItems.insert":
            s = kw["body"]["snippet"]
            self.items.add((s["playlistId"], s["resourceId"]["videoId"]))
        return {"id": f"{call.split('.')[0][:3]}{self.n}"}


@pytest.fixture
def review(tmp_path, monkeypatch):
    for stage in ("approved", "uploaded"):
        (tmp_path / stage).mkdir()
    monkeypatch.setattr(upload, "REVIEW", tmp_path)
    monkeypatch.setattr(upload, "SECRETS", tmp_path / "secrets")
    monkeypatch.delenv("YOUTUBE_TOKEN_JSON", raising=False)
    monkeypatch.delenv("YOUTUBE_CLIENT_SECRET_JSON", raising=False)
    return tmp_path


def episode(review, ep_id, track="roblox", short=False, extras=True):
    folder = review / "approved" / ep_id
    folder.mkdir()
    ep = {"id": ep_id, "track": track, "title": f"Lesson {ep_id}", "description": "Build a thing.",
          "tags": ["roblox studio", "luau"], "scenes": []}
    (folder / "episode.json").write_text(json.dumps(ep))
    (folder / "video.mp4").write_bytes(b"\0" * 64)
    (folder / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nHi\n")
    if extras:
        (folder / "thumbnail.jpg").write_bytes(b"\xff\xd8\xff" + b"\0" * 32)
        (folder / "chapters.json").write_text(json.dumps(
            [{"start": 0, "title": "Intro"}, {"start": 30, "title": "Build"}, {"start": 95.5, "title": "Test"}]))
    if short:
        (folder / "short.mp4").write_bytes(b"\0" * 16)
    return folder


def cfg(**over):
    base = {"made_for_kids": False, "upload_privacy": "private", "youtube_category_id": "27",
            "channel_name": "Code Together", "playlists": {"roblox": "PL_ROBLOX"}}
    return {**base, **over}


def run(config, yt=None, **kw):
    return upload.upload_approved(config, service=yt, now=NOW, sleep=lambda s: None, **kw)


# ---------- metadata ----------

def test_title_is_cleaned_and_capped():
    t = meta.clean_title("Make a <b>Speed Pad</b> " + "very " * 40 + "fast")
    assert len(t) <= 100 and "<" not in t and ">" not in t and t.endswith("...")
    short = meta.clean_title("x" * 200, meta.SHORTS_TAG)
    assert len(short) <= 100 and short.endswith(" #Shorts")


def test_description_has_no_links_or_angle_brackets_and_fits_in_bytes():
    ep = {"title": "T", "tags": [],
          "description": "See https://example.com/x and www.site.org or youtu.be/abc <script> " + "é" * 6000}
    d = meta.build_video_body(ep, cfg(), chapters=[{"start": 0, "title": "Intro"}, {"start": 20, "title": "A"},
                                                   {"start": 40, "title": "B"}])["snippet"]["description"]
    assert len(d.encode("utf-8")) <= 5000
    for bad in ("http", "www.", "youtu.be", "example.com", "<", ">"):
        assert bad not in d
    assert "0:00 Intro" in d                                  # chapters survive the cut
    assert d.endswith("Not affiliated with Roblox, Mojang, or Microsoft.")   # so does the footer


def test_footer_line_is_not_repeated():
    line = "Not affiliated with Roblox, Mojang, or Microsoft."
    d = meta.build_description("Hello. " + line, None, meta.DEFAULT_FOOTER)
    assert d.count(line) == 1 and "parent or guardian" in d


def test_tags_fit_youtube_budget():
    tags = meta.clean_tags(["Roblox Studio", "roblox studio", "a,b", "<x>"] + [f"tag number {i}" for i in range(80)])
    assert tags[:3] == ["Roblox Studio", "a b", "x"]
    assert sum(len(t) + (2 if " " in t else 0) for t in tags) + len(tags) - 1 <= 500
    assert len(tags) < 83


def test_body_fields():
    body = meta.build_video_body({"title": "T", "description": "D", "tags": ["a"]},
                                 cfg(made_for_kids=True, contains_synthetic_media=False))
    assert body["snippet"]["categoryId"] == "27"
    assert body["snippet"]["defaultLanguage"] == body["snippet"]["defaultAudioLanguage"] == "en"
    assert body["status"] == {"privacyStatus": "private", "selfDeclaredMadeForKids": True,
                              "containsSyntheticMedia": False}
    assert "containsSyntheticMedia" not in meta.build_video_body({"title": "T"}, cfg())["status"]
    with pytest.raises(ValueError):
        meta.build_video_body({"title": "T"}, cfg(made_for_kids=None))


def test_scheduled_body_is_private_with_utc_publish_time():
    when = datetime(2026, 12, 16, 16, 0, tzinfo=meta.ZoneInfo("America/New_York"))
    status = meta.build_video_body({"title": "T"}, cfg(upload_privacy="public"), publish_at=when)["status"]
    assert status["privacyStatus"] == "private" and status["publishAt"] == "2026-12-16T21:00:00Z"


def test_chapters_formatting():
    assert meta.timestamp(0) == "0:00" and meta.timestamp(75) == "1:15" and meta.timestamp(3725) == "1:02:05"
    lines = meta.chapter_lines([{"start": 61.9, "title": "Build <it>"}, {"start": 0, "title": "Intro"},
                                {"start": 65, "title": "too close"}, {"start": 130, "title": "Test"}])
    assert lines == ["0:00 Intro", "1:01 Build it", "2:10 Test"]
    assert meta.chapter_lines([{"start": 5, "title": "A"}, {"start": 30, "title": "B"}, {"start": 60, "title": "C"}]) == []
    assert meta.chapter_lines([{"start": 0, "title": "A"}, {"start": 30, "title": "B"}]) == []
    assert meta.chapter_lines(None) == []


# ---------- schedule ----------

def test_slots_are_consecutive_and_in_local_time():
    slots = meta.next_slots(4, None, ["mon", "wed", "fri"], "16:00", "America/New_York", now=NOW)
    assert [s.strftime("%a %d %H:%M") for s in slots] == ["Wed 16 16:00", "Fri 18 16:00", "Mon 21 16:00", "Wed 23 16:00"]
    assert slots[0].astimezone(timezone.utc).hour == 21
    more = meta.next_slots(1, slots[-1], ["mon", "wed", "fri"], "16:00", "America/New_York", now=NOW)
    assert more[0].strftime("%a %d") == "Fri 25"


def test_slot_respects_lead_time_and_stale_state():
    late = datetime(2026, 12, 16, 20, 30, tzinfo=timezone.utc)       # Wed 15:30 New York: too close to 16:00
    assert meta.next_slots(1, None, ["wed"], "16:00", "America/New_York", 60, late)[0].day == 23
    old = datetime(2026, 1, 1, tzinfo=timezone.utc)                 # a last slot long in the past is ignored
    assert meta.next_slots(1, old, ["wed"], 960, "America/New_York", 60, NOW)[0].day == 16


def test_batch_gets_consecutive_slots_and_state_persists(review):
    for i in range(3):
        episode(review, f"rbx-0{i}")
    yt = FakeYouTube()
    c = cfg(publish="schedule", schedule={"days": ["mon", "wed", "fri"], "time": "16:00", "timezone": "America/New_York"})
    results = run(c, yt)
    sent = [k["body"]["status"] for k in yt.sent("videos.insert")]
    assert [s["publishAt"] for s in sent] == ["2026-12-16T21:00:00Z", "2026-12-18T21:00:00Z", "2026-12-21T21:00:00Z"]
    assert all(s["privacyStatus"] == "private" for s in sent)
    assert [r["status"] for r in results] == ["uploaded"] * 3
    episode(review, "rbx-09")                                        # a later run carries on from the saved slot
    run(c, yt)
    assert yt.sent("videos.insert")[-1]["body"]["status"]["publishAt"] == "2026-12-23T21:00:00Z"


def test_failed_upload_does_not_use_up_a_slot(review):
    episode(review, "a")
    episode(review, "b")
    yt = FakeYouTube()
    yt.fail["videos.insert"] = [http_error(400, "invalidTitle")]
    results = run(cfg(publish="schedule", schedule={"days": ["wed"], "time": "16:00", "timezone": "UTC"}), yt)
    assert [r["status"] for r in results] == ["failed", "uploaded"]
    assert results[1]["publish_at"].startswith("2026-12-16")


# ---------- the whole flow ----------

def test_full_upload_runs_every_step_and_moves_the_folder(review):
    episode(review, "rbx-01", short=True)
    yt = FakeYouTube()
    (r,) = run(cfg(), yt)
    assert r["status"] == "uploaded" and r["video_id"] and r["error"] is None and r["warnings"] == []
    assert yt.names() == ["videos.insert", "thumbnails.set", "captions.insert",
                          "playlistItems.list", "playlistItems.insert", "videos.insert"]
    main, short = yt.sent("videos.insert")
    assert "0:00 Intro\n0:30 Build\n1:35 Test" in main["body"]["snippet"]["description"]
    assert short["body"]["snippet"]["title"].endswith("#Shorts")
    assert yt.sent("captions.insert")[0]["body"]["snippet"]["language"] == "en"
    assert yt.sent("playlistItems.insert")[0]["body"]["snippet"]["playlistId"] == "PL_ROBLOX"
    moved = review / "uploaded" / "rbx-01"
    state = json.loads((moved / "youtube.json").read_text())
    assert state["video_id"] == r["video_id"] and state["short_video_id"] == r["short_video_id"]
    assert not (review / "approved" / "rbx-01").exists()
    log = [json.loads(line) for line in (review / "upload_log.jsonl").read_text().splitlines()]
    assert [row["event"] for row in log][:1] == ["uploaded"] and len(log) == 6


def test_optional_files_missing_is_fine(review):
    episode(review, "ai-01", track="ai-basics", extras=False)
    (review / "approved" / "ai-01" / "captions.srt").unlink()
    yt = FakeYouTube()
    (r,) = run(cfg(), yt)
    assert r["status"] == "uploaded" and yt.names() == ["videos.insert"]
    assert (review / "uploaded" / "ai-01").is_dir()


def test_substep_failure_keeps_the_upload_and_is_retried(review):
    episode(review, "rbx-01")
    yt = FakeYouTube()
    yt.fail["thumbnails.set"] = [http_error(403, "forbidden")]
    (r,) = run(cfg(), yt)
    assert r["status"] == "uploaded" and r["pending_steps"] == ["thumbnail"]
    assert any("thumbnail failed" in w for w in r["warnings"])
    assert "captions.insert" in yt.names() and "playlistItems.insert" in yt.names()   # later steps still ran
    assert (review / "approved" / "rbx-01" / "youtube.json").is_file()
    (r2,) = run(cfg(), yt)                                           # rerun: only the thumbnail, no second video
    assert r2["video_id"] == r["video_id"] and yt.names().count("videos.insert") == 1
    assert yt.names()[-1] == "thumbnails.set" and (review / "uploaded" / "rbx-01").is_dir()


def test_substep_that_keeps_failing_is_given_up_on(review):
    episode(review, "rbx-01")
    yt = FakeYouTube()
    yt.fail["thumbnails.set"] = [http_error(403, "forbidden") for _ in range(5)]
    for _ in range(2):
        (r,) = run(cfg(substep_max_attempts=2), yt)
    assert r["status"] == "uploaded" and "pending_steps" not in r
    state = json.loads((review / "uploaded" / "rbx-01" / "youtube.json").read_text())
    assert state["steps"]["thumbnail"]["status"] == "failed" and state["steps"]["captions"]["status"] == "done"


def test_resume_after_crash_never_uploads_twice(review):
    folder = episode(review, "rbx-01", short=True)
    (folder / "youtube.json").write_text(json.dumps(
        {"video_id": "VID1", "steps": {"thumbnail": {"status": "done", "detail": "", "attempts": 1}}}))
    yt = FakeYouTube()
    (r,) = run(cfg(), yt, limit=0)                                   # limit only counts new videos
    assert r["status"] == "uploaded" and r["video_id"] == "VID1"
    assert "thumbnails.set" not in yt.names()
    assert [k["body"]["snippet"]["title"] for k in yt.sent("videos.insert")] == ["Lesson rbx-01 #Shorts"]
    assert yt.sent("captions.insert")[0]["body"]["snippet"]["videoId"] == "VID1"


def test_video_id_is_saved_before_the_other_steps(review, monkeypatch):
    folder = episode(review, "rbx-01")
    seen = {}

    def crash(run_, folder_, ep, state, result):
        seen["state"] = json.loads((folder / "youtube.json").read_text())
        raise KeyboardInterrupt

    monkeypatch.setattr(upload, "_run_steps", crash)
    with pytest.raises(KeyboardInterrupt):
        run(cfg(), FakeYouTube())
    assert seen["state"]["video_id"] and folder.is_dir()


def test_playlist_item_is_not_added_twice(review):
    folder = episode(review, "rbx-01")
    (folder / "youtube.json").write_text(json.dumps({"video_id": "VID1"}))
    yt = FakeYouTube()
    yt.items.add(("PL_ROBLOX", "VID1"))
    run(cfg(), yt)
    assert "playlistItems.insert" not in yt.names()


def test_playlist_is_created_once_and_remembered(review):
    episode(review, "mc-01", track="minecraft")
    episode(review, "mc-02", track="minecraft")
    yt = FakeYouTube()
    run(cfg(auto_create_playlists=True), yt)
    assert yt.names().count("playlists.insert") == 1 and yt.names().count("playlists.list") == 1
    made = yt.sent("playlists.insert")[0]["body"]
    assert made["snippet"]["title"] == "Code Together: Minecraft" and made["status"]["privacyStatus"] == "private"
    saved = json.loads((review / "playlists.json").read_text())["minecraft"]
    assert {k["body"]["snippet"]["playlistId"] for k in yt.sent("playlistItems.insert")} == {saved}


def test_existing_playlist_with_same_title_is_reused(review):
    episode(review, "mc-01", track="minecraft")
    yt = FakeYouTube()
    yt.playlists_existing = [{"id": "PL_OLD", "snippet": {"title": "Code Together: Minecraft"}}]
    run(cfg(auto_create_playlists=True), yt)
    assert "playlists.insert" not in yt.names()
    assert yt.sent("playlistItems.insert")[0]["body"]["snippet"]["playlistId"] == "PL_OLD"


def test_no_playlist_configured_is_skipped_not_failed(review):
    episode(review, "bug-01", track="bug-hunt")
    yt = FakeYouTube()
    (r,) = run(cfg(), yt)
    assert r["status"] == "uploaded" and not any(n.startswith("playlist") for n in yt.names())
    assert (review / "uploaded" / "bug-01").is_dir()


# ---------- reliability ----------

def test_upload_retries_server_and_network_errors(review):
    episode(review, "rbx-01", extras=False)
    yt, naps = FakeYouTube(), []
    yt.fail["videos.insert"] = [http_error(503), ConnectionResetError("reset"), http_error(500)]
    (r,) = upload.upload_approved(cfg(), service=yt, now=NOW, sleep=naps.append)
    assert r["status"] == "uploaded" and yt.names().count("videos.insert") == 4
    assert len(naps) == 3 and naps[0] < naps[1] < naps[2]


def test_one_bad_episode_does_not_stop_the_rest(review):
    episode(review, "a")
    (review / "approved" / "a" / "video.mp4").unlink()
    episode(review, "b")
    (review / "approved" / "b" / "episode.json").write_text("{not json")
    episode(review, "c")
    results = run(cfg(), FakeYouTube())
    assert [r["status"] for r in results] == ["failed", "failed", "uploaded"]
    assert "video.mp4" in results[0]["error"] and (review / "approved" / "a").is_dir()


def test_quota_exceeded_stops_cleanly(review):
    for name in ("a", "b", "c"):
        episode(review, name)
    yt = FakeYouTube()
    yt.fail["videos.insert"] = [http_error(403, "quotaExceeded")]
    results = run(cfg(), yt)
    assert [r["status"] for r in results] == ["skipped", "skipped", "skipped"]
    assert all("quota" in r["error"] for r in results) and yt.names() == ["videos.insert"]
    assert sorted(p.name for p in (review / "approved").iterdir()) == ["a", "b", "c"]
    assert not (review / "approved" / "a" / "youtube.json").exists()


def test_quota_exceeded_in_a_substep_keeps_the_video_and_stops(review):
    episode(review, "a")
    episode(review, "b")
    yt = FakeYouTube()
    yt.fail["captions.insert"] = [http_error(403, "quotaExceeded")]
    results = run(cfg(), yt)
    assert results[0]["status"] == "uploaded" and results[0]["pending_steps"] == ["captions", "playlist", "short"]
    assert results[1]["status"] == "skipped" and yt.names().count("videos.insert") == 1
    (r,) = [x for x in run(cfg(), yt) if x["id"] == "a"]             # next day: finishes without a new video
    assert r["video_id"] == results[0]["video_id"] and (review / "uploaded" / "a").is_dir()


def test_local_quota_budget_stops_before_spending(review):
    for name in ("a", "b", "c"):
        episode(review, name, extras=False)
    yt = FakeYouTube()
    results = run(cfg(quota={"daily_units": 4500}, max_uploads_per_run=10), yt)
    assert [r["status"] for r in results] == ["uploaded", "uploaded", "skipped"]
    assert yt.names().count("videos.insert") == 2


def test_max_uploads_per_run_and_limit(review):
    for name in ("a", "b", "c"):
        episode(review, name, extras=False)
    yt = FakeYouTube()
    results = run(cfg(max_uploads_per_run=2), yt)
    assert [r["status"] for r in results] == ["uploaded", "uploaded", "skipped"] and "limit" in results[2]["error"]
    episode(review, "d", extras=False)
    assert [r["status"] for r in run(cfg(max_uploads_per_run=2), yt, limit=1)] == ["uploaded", "skipped"]


def test_requests_are_valid_for_the_real_client_library(review):
    """Same flow through the real google client (built from its bundled API description) over fake HTTP.
    Proves method names, parameters and the resumable protocol are right; it is still not YouTube."""
    from googleapiclient.discovery import build
    from googleapiclient.http import HttpMockSequence

    episode(review, "rbx-01")
    http = HttpMockSequence([
        ({"status": "200", "location": "https://upload.invalid/session"}, ""),   # videos.insert: open session
        ({"status": "503"}, ""),                                                 # first chunk fails
        ({"status": "308", "range": "bytes=0-31"}, ""),                          # library asks how far it got
        ({"status": "200"}, json.dumps({"id": "VID9"})),                         # rest of the file
        ({"status": "200"}, "{}"),                                               # thumbnails.set
        ({"status": "200"}, json.dumps({"id": "CAP1"})),                         # captions.insert
        ({"status": "200"}, json.dumps({"items": []})),                          # playlistItems.list
        ({"status": "200"}, json.dumps({"id": "PLI1"})),                         # playlistItems.insert
    ])
    yt = build("youtube", "v3", http=http, developerKey="x", cache_discovery=False)
    (r,) = run(cfg(), yt)
    assert r == {"id": "rbx-01", "status": "uploaded", "video_id": "VID9", "error": None, "warnings": [],
                 "publish_at": None}
    uris = [req[0] for req in http.request_sequence]
    assert "/upload/youtube/v3/videos" in uris[0] and "uploadType=resumable" in uris[0]
    assert "/upload/youtube/v3/thumbnails/set" in uris[4] and "videoId=VID9" in uris[4]
    assert "/upload/youtube/v3/captions" in uris[5] and "playlistItems" in uris[6]
    assert json.loads(http.request_sequence[0][2])["status"]["selfDeclaredMadeForKids"] is False


# ---------- guards ----------

def test_made_for_kids_must_be_decided(review):
    episode(review, "rbx-01")
    yt = FakeYouTube()
    with pytest.raises(upload.UploadSetupError, match="made_for_kids"):
        run(cfg(made_for_kids=None), yt)
    assert yt.calls == [] and (review / "approved" / "rbx-01").is_dir()


def test_bad_publish_mode_is_a_setup_error(review):
    with pytest.raises(upload.UploadSetupError):
        run(cfg(publish="public"), FakeYouTube())
    with pytest.raises(upload.UploadSetupError):
        run(cfg(publish="schedule"), FakeYouTube())


def test_dry_run_sends_nothing_and_writes_nothing(review, capsys):
    episode(review, "rbx-01", short=True)
    before = sorted(str(p.relative_to(review)) for p in review.rglob("*"))
    c = cfg(publish="schedule", schedule={"days": ["wed"], "time": "16:00", "timezone": "UTC"})
    (r,) = upload.upload_approved(c, dry_run=True, now=NOW)          # no service, no credentials needed
    assert r["status"] == "dry-run" and r["video_id"] is None and r["publish_at"] == "2026-12-16T16:00:00Z"
    assert sorted(str(p.relative_to(review)) for p in review.rglob("*")) == before
    out = capsys.readouterr().out
    shown = json.loads(out[out.index("{"):])
    assert list(shown) == ["videos.insert", "thumbnails.set", "captions.insert", "playlistItems.insert",
                           "videos.insert (short)"]
    assert shown["videos.insert"]["body"] == meta.build_video_body(
        json.loads((review / "approved" / "rbx-01" / "episode.json").read_text()), c,
        json.loads((review / "approved" / "rbx-01" / "chapters.json").read_text()),
        datetime(2026, 12, 16, 16, 0, tzinfo=timezone.utc))


def test_dry_run_matches_what_a_real_run_sends(review, capsys):
    episode(review, "rbx-01")
    upload.upload_approved(cfg(), dry_run=True, now=NOW)
    out = capsys.readouterr().out
    shown = json.loads(out[out.index("{"):])
    yt = FakeYouTube()
    run(cfg(), yt)
    assert yt.sent("videos.insert")[0]["body"] == shown["videos.insert"]["body"]
    vid = yt.sent("captions.insert")[0]["body"]["snippet"]["videoId"]
    assert yt.sent("captions.insert")[0]["body"] == json.loads(
        json.dumps(shown["captions.insert"]["body"]).replace("<new video id>", vid))


def test_dry_run_with_made_for_kids_unset_warns_instead_of_uploading(review, capsys):
    episode(review, "rbx-01")
    (r,) = upload.upload_approved(cfg(made_for_kids=None), dry_run=True, now=NOW)
    assert r["status"] == "dry-run" and "made_for_kids is not set" in capsys.readouterr().out


# ---------- sign-in ----------

TOKEN = {"refresh_token": "r", "client_id": "c", "client_secret": "s",
         "scopes": [upload.SCOPE_UPLOAD, upload.SCOPE_MANAGE]}


def test_no_credentials_is_a_clear_setup_error_not_a_browser(review):
    episode(review, "rbx-01")
    with pytest.raises(upload.UploadSetupError, match="youtube_auth.py"):
        upload.upload_approved(cfg(), now=NOW)


def test_token_from_env_and_client_secret_from_env(review, monkeypatch):
    monkeypatch.setenv("YOUTUBE_TOKEN_JSON", json.dumps({"refresh_token": "r"}))
    with pytest.raises(upload.UploadSetupError, match="client_id"):
        upload.load_token_info()
    monkeypatch.setenv("YOUTUBE_CLIENT_SECRET_JSON", json.dumps({"installed": {"client_id": "c", "client_secret": "s"}}))
    assert upload.load_token_info() == {"refresh_token": "r", "client_id": "c", "client_secret": "s"}


def test_token_from_file(review):
    (review / "secrets").mkdir()
    (review / "secrets" / "token.json").write_text(json.dumps(TOKEN))
    assert upload.load_token_info()["refresh_token"] == "r"


def test_old_upload_only_token_skips_captions_and_playlists(review, monkeypatch):
    old = {upload.SCOPE_UPLOAD}
    assert not upload.can_manage(old) and upload.can_manage(set(TOKEN["scopes"])) and upload.can_manage(set())
    episode(review, "rbx-01")
    yt = FakeYouTube()
    monkeypatch.setattr(upload, "load_credentials", lambda: (object(), old))
    monkeypatch.setattr(upload, "_build_service", lambda creds: yt)
    (r,) = upload.upload_approved(cfg(), now=NOW, sleep=lambda s: None)
    assert r["status"] == "uploaded" and yt.names() == ["videos.insert", "thumbnails.set"]
    assert sum("youtube.force-ssl" in w for w in r["warnings"]) == 2


def test_refresh_failure_is_a_setup_error(review, monkeypatch):
    from google.auth.exceptions import RefreshError
    from google.oauth2.credentials import Credentials

    def refuse(self, request):
        raise RefreshError("invalid_grant")

    monkeypatch.setenv("YOUTUBE_TOKEN_JSON", json.dumps(TOKEN))
    monkeypatch.setattr(Credentials, "refresh", refuse)
    with pytest.raises(upload.UploadSetupError, match="invalid_grant"):
        upload.load_credentials()


def test_ci_is_never_interactive(monkeypatch):
    monkeypatch.setenv("CI", "true")
    assert upload.is_interactive() is False
