"""Upload approved episodes to YouTube with the official Data API, unattended.

Sign-in happens once, on the owner's machine: `python tools/youtube_auth.py` writes
secrets/token.json. After that this module only ever refreshes that token; it never
opens a browser, so it is safe under cron or CI. In CI, put the contents of
token.json in the YOUTUBE_TOKEN_JSON environment variable instead of a file.

For each folder in review/approved/ it sends the video, then the thumbnail, the
captions, the playlist entry and the optional Short. review/approved/<id>/youtube.json
is written the moment a video id exists, so a rerun after a crash picks up the
remaining steps and never uploads the same video twice.
"""
import json
import os
import random
import shutil
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from .common import REVIEW, ROOT
from .youtube_meta import build_video_body, next_slots

SCOPE_UPLOAD = "https://www.googleapis.com/auth/youtube.upload"
SCOPE_MANAGE = "https://www.googleapis.com/auth/youtube.force-ssl"   # captions and playlists need this
SCOPES = [SCOPE_UPLOAD, SCOPE_MANAGE]
SECRETS = ROOT / "secrets"

# Quota units per call (Data API default allowance: 10,000 a day, reset at midnight Pacific).
COSTS = {"videos.insert": 1600, "thumbnails.set": 50, "captions.insert": 400,
         "playlists.insert": 50, "playlists.list": 1, "playlistItems.insert": 50, "playlistItems.list": 1}
QUOTA_REASONS = {"quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded"}
RETRY_STATUS = {429, 500, 502, 503, 504}
THUMBNAIL_MAX_BYTES = 2 * 1024 * 1024
STEPS = ("thumbnail", "captions", "playlist", "short")


class UploadSetupError(RuntimeError):
    """Uploading cannot start at all: no credentials, made_for_kids undecided, bad config."""


class QuotaStop(Exception):
    """YouTube (or our own budget) says no more API calls today."""


# ---------- small file helpers ----------

def _read_json(path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def _write_json(path, data):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    os.replace(tmp, path)   # atomic: a crash never leaves half a state file


def _log(event, **fields):
    row = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "event": event, **fields}
    with open(REVIEW / "upload_log.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")


# ---------- sign-in ----------

def is_interactive():
    """True only when a person is at a terminal. CI and cron are never interactive."""
    import sys
    if os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS"):
        return False
    return bool(sys.stdin and sys.stdin.isatty() and sys.stdout and sys.stdout.isatty())


def load_token_info():
    """Token dict from YOUTUBE_TOKEN_JSON or secrets/token.json. Raises UploadSetupError if neither."""
    raw, where = os.environ.get("YOUTUBE_TOKEN_JSON"), "YOUTUBE_TOKEN_JSON"
    if not raw:
        path, where = SECRETS / "token.json", "secrets/token.json"
        if not path.is_file():
            raise UploadSetupError(
                "No YouTube sign-in found. On your own computer run `python tools/youtube_auth.py` once; "
                "it writes secrets/token.json. For CI, store that file's contents in the "
                "YOUTUBE_TOKEN_JSON secret. Upload never opens a browser by itself.")
        raw = path.read_text()
    try:
        info = json.loads(raw)
    except ValueError:
        raise UploadSetupError(f"{where} is not valid JSON. Re-run `python tools/youtube_auth.py`.") from None
    if not info.get("client_id") or not info.get("client_secret"):
        client = os.environ.get("YOUTUBE_CLIENT_SECRET_JSON")
        if not client and (SECRETS / "client_secret.json").is_file():
            client = (SECRETS / "client_secret.json").read_text()
        try:
            client = next(iter(json.loads(client).values())) if client else {}
        except (ValueError, AttributeError, StopIteration):
            raise UploadSetupError("YOUTUBE_CLIENT_SECRET_JSON / secrets/client_secret.json is not a "
                                   "Google OAuth client file.") from None
        info = {**info, "client_id": info.get("client_id") or client.get("client_id"),
                "client_secret": info.get("client_secret") or client.get("client_secret")}
    missing = [k for k in ("refresh_token", "client_id", "client_secret") if not info.get(k)]
    if missing:
        raise UploadSetupError(f"{where} has no {', '.join(missing)}. Re-run `python tools/youtube_auth.py`.")
    return info


def granted_scopes(info):
    scopes = info.get("scopes") or info.get("scope") or []
    return set(scopes.split() if isinstance(scopes, str) else scopes)


def can_manage(scopes):
    """Captions and playlists need more than the old upload-only scope. Unknown scopes: assume yes."""
    return not scopes or bool(scopes & {SCOPE_MANAGE, "https://www.googleapis.com/auth/youtube",
                                        "https://www.googleapis.com/auth/youtubepartner"})


def load_credentials():
    """Return (credentials, scopes). Refreshes silently; never starts a browser sign-in."""
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    info = load_token_info()
    scopes = granted_scopes(info)
    if scopes and not can_manage(scopes) and SCOPE_UPLOAD not in scopes:
        raise UploadSetupError("The saved YouTube sign-in does not allow uploads. "
                               "Re-run `python tools/youtube_auth.py`.")
    # No scopes argument: refresh with exactly what was granted, or Google answers invalid_scope.
    creds = Credentials.from_authorized_user_info(info)
    try:
        creds.refresh(Request())
    except RefreshError as e:
        raise UploadSetupError(
            f"YouTube refused the saved sign-in ({e}). The refresh token was revoked or has expired "
            "(tokens from an OAuth app still in 'Testing' expire after 7 days; set the app to "
            "'In production'). Re-run `python tools/youtube_auth.py` on your own computer and, for CI, "
            "update the YOUTUBE_TOKEN_JSON secret.") from None
    return creds, scopes


def _build_service(creds):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


# ---------- errors, retries, quota ----------

def _error_info(e):
    """(http status, reason) for a googleapiclient HttpError; (None, None) for anything else."""
    status = getattr(getattr(e, "resp", None), "status", None)
    reason = None
    try:
        content = e.content.decode() if isinstance(e.content, bytes) else e.content
        reason = json.loads(content)["error"]["errors"][0]["reason"]
    except Exception:
        pass
    return (int(status) if status else None), reason


def _is_quota(e):
    return _error_info(e)[1] in QUOTA_REASONS


def _is_retriable(e):
    status = _error_info(e)[0]
    if status is not None:
        return status in RETRY_STATUS
    return isinstance(e, (OSError, EOFError)) or type(e).__module__.startswith(("httplib2", "http.client"))


def _resumable(request, sleep=time.sleep, retries=8):
    """Send a resumable upload chunk by chunk; back off and continue on 5xx and network errors."""
    response, failures = None, 0
    while response is None:
        try:
            _, response = request.next_chunk()
            failures = 0
        except Exception as e:
            if _is_quota(e):
                raise QuotaStop(str(e)) from None
            if not _is_retriable(e) or failures >= retries:
                raise
            failures += 1
            sleep(min(2 ** failures, 64) + random.random())
    return response


def _call(request):
    """Run a small (non-video) request; the client library retries 5xx/429 itself."""
    try:
        return request.execute(num_retries=4)
    except Exception as e:
        if _is_quota(e):
            raise QuotaStop(str(e)) from None
        raise


def _quota_day(now):
    return now.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")


def _quota_used(run):
    q = _read_json(REVIEW / "quota.json", {})
    return q.get("used", 0) if q.get("date") == _quota_day(run["now"]) else 0


def _cost(run, call):
    return {**COSTS, **(run["cfg"].get("quota", {}).get("costs") or {})}.get(call, 1)


def _spend(run, call):
    """Count a call against today's local estimate (a guide only; Google keeps the real count)."""
    if not run["dry_run"]:
        _write_json(REVIEW / "quota.json", {"date": _quota_day(run["now"]),
                                            "used": _quota_used(run) + _cost(run, call)})


def _check_budget(run, call):
    budget = run["cfg"].get("quota", {}).get("daily_units", 10000)
    if not run["dry_run"] and _quota_used(run) + _cost(run, call) > budget:
        raise QuotaStop(f"local quota budget reached ({_quota_used(run)} of {budget} units used today)")


def _media(path, resumable=False, chunk_mb=8, mimetype=None):
    from googleapiclient.http import MediaFileUpload
    if resumable:
        return MediaFileUpload(str(path), mimetype=mimetype, chunksize=chunk_mb * 1024 * 1024, resumable=True)
    return MediaFileUpload(str(path), mimetype=mimetype)


def _insert_video(run, body, path):
    _check_budget(run, "videos.insert")
    request = run["yt"].videos().insert(
        part="snippet,status", body=body,
        media_body=_media(path, True, run["cfg"].get("upload_chunk_mb", 8), "video/mp4"))
    response = _resumable(request, run["sleep"])
    _spend(run, "videos.insert")
    return response


# ---------- scheduling ----------

def _schedule_mode(cfg):
    mode = cfg.get("publish", "private")
    if mode not in ("private", "schedule"):
        raise UploadSetupError(f"config.yaml: publish must be 'private' or 'schedule', not {mode!r}.")
    if mode == "schedule" and not (cfg.get("schedule") or {}).get("days"):
        raise UploadSetupError("config.yaml: publish is 'schedule' but schedule.days is empty.")
    return mode


def _next_slot(run):
    """Next free publish slot, or None when videos are left for a person to publish."""
    if run["mode"] != "schedule":
        return None
    s = run["cfg"]["schedule"]
    return next_slots(1, run["last_slot"], s["days"], s.get("time", "16:00"), s.get("timezone", "UTC"),
                      s.get("min_lead_minutes", 60), run["now"])[0]


def _take_slot(run, slot):
    if slot is not None:
        run["last_slot"] = slot
        if not run["dry_run"]:
            _write_json(REVIEW / "schedule.json", {"last_slot": slot.isoformat()})


# ---------- the steps after the video itself ----------

def _thumbnail_file(folder):
    return next((p for p in (folder / "thumbnail.jpg", folder / "thumbnail.png") if p.is_file()), None)


def caption_body(video_id, cfg):
    return {"snippet": {"videoId": video_id, "language": cfg.get("video_language", "en"),
                        "name": cfg.get("caption_track_name", "English"), "isDraft": False}}


def playlist_body(title, cfg):
    return {"snippet": {"title": title, "defaultLanguage": cfg.get("video_language", "en")},
            "status": {"privacyStatus": cfg.get("playlist_privacy", "private")}}


def playlist_item_body(playlist_id, video_id):
    return {"snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}


def playlist_title(track, cfg):
    custom = (cfg.get("playlist_titles") or {}).get(track)
    return custom or f"{cfg.get('channel_name', 'Lessons')}: {str(track).replace('-', ' ').title()}"


def _known_playlist(track, cfg):
    return (cfg.get("playlists") or {}).get(track) or _read_json(REVIEW / "playlists.json", {}).get(track)


def _step_thumbnail(run, folder, ep, state):
    path = _thumbnail_file(folder)
    if not path:
        return "skipped", "no thumbnail.jpg"
    if path.stat().st_size > THUMBNAIL_MAX_BYTES:
        return "skipped", f"{path.name} is over YouTube's 2 MB limit"
    _call(run["yt"].thumbnails().set(videoId=state["video_id"], media_body=_media(path)))
    _spend(run, "thumbnails.set")
    return "done", path.name


def _step_captions(run, folder, ep, state):
    path = folder / "captions.srt"
    if not path.is_file():
        return "skipped", "no captions.srt"
    if not run["can_manage"]:
        return "skipped", "sign-in lacks the youtube.force-ssl scope; re-run tools/youtube_auth.py"
    try:
        _call(run["yt"].captions().insert(part="snippet", body=caption_body(state["video_id"], run["cfg"]),
                                          media_body=_media(path, mimetype="application/octet-stream")))
    except Exception as e:
        if _error_info(e)[0] != 409:    # 409: this track is already there from an interrupted run
            raise
    _spend(run, "captions.insert")
    return "done", path.name


def _step_playlist(run, folder, ep, state):
    cfg, yt, track = run["cfg"], run["yt"], ep.get("track")
    pid = _known_playlist(track, cfg)
    if not pid and not cfg.get("auto_create_playlists"):
        return "skipped", f"no playlist set for track {track!r}"
    if not run["can_manage"]:
        return "skipped", "sign-in lacks the youtube.force-ssl scope; re-run tools/youtube_auth.py"
    if not pid:
        title, token = playlist_title(track, cfg), None
        while not pid:      # reuse a playlist with this title before making a second one
            page = _call(yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token))
            _spend(run, "playlists.list")
            pid = next((p["id"] for p in page.get("items", []) if p["snippet"]["title"] == title), None)
            token = page.get("nextPageToken")
            if not token:
                break
        if not pid:
            pid = _call(yt.playlists().insert(part="snippet,status", body=playlist_body(title, cfg)))["id"]
            _spend(run, "playlists.insert")
        _write_json(REVIEW / "playlists.json", {**_read_json(REVIEW / "playlists.json", {}), track: pid})
    found = _call(yt.playlistItems().list(part="id", playlistId=pid, videoId=state["video_id"], maxResults=1))
    _spend(run, "playlistItems.list")
    if not found.get("items"):
        _call(yt.playlistItems().insert(part="snippet", body=playlist_item_body(pid, state["video_id"])))
        _spend(run, "playlistItems.insert")
    return "done", pid


def _short_publish_at(run, state):
    """The Short goes out with its main video, unless that moment has already passed."""
    try:
        when = datetime.fromisoformat(state["publish_at"])
    except (KeyError, TypeError, ValueError):
        return None
    return when if when > run["now"] else None


def _step_short(run, folder, ep, state):
    path = folder / "short.mp4"
    if not path.is_file():
        return "skipped", "no short.mp4"
    if not run["cfg"].get("upload_shorts", True):
        return "skipped", "upload_shorts is false"
    if not state.get("short_video_id"):
        body = build_video_body(ep, run["cfg"], publish_at=_short_publish_at(run, state), short=True)
        state["short_video_id"] = _insert_video(run, body, path)["id"]
        _write_json(folder / "youtube.json", state)     # before anything else can go wrong
        _log("short_uploaded", id=ep["id"], video_id=state["short_video_id"])
    return "done", state["short_video_id"]


STEP_FUNCS = {"thumbnail": _step_thumbnail, "captions": _step_captions,
              "playlist": _step_playlist, "short": _step_short}


def _run_steps(run, folder, ep, state, result):
    """Do every unfinished step. One failing step never stops the others or loses the upload."""
    steps = state.setdefault("steps", {})
    for name in STEPS:
        rec = steps.get(name, {})
        if rec.get("status") in ("done", "skipped") or run["stop"]:
            continue
        try:
            status, detail = STEP_FUNCS[name](run, folder, ep, state)
            rec = {"status": status, "detail": detail, "attempts": rec.get("attempts", 0) + 1}
        except QuotaStop as e:
            run["stop"] = str(e)
            rec = {"status": "failed", "detail": f"quota: {e}", "attempts": rec.get("attempts", 0)}
        except Exception as e:
            rec = {"status": "failed", "detail": f"{type(e).__name__}: {e}", "attempts": rec.get("attempts", 0) + 1}
        steps[name] = rec
        _write_json(folder / "youtube.json", state)
        _log("step", id=ep["id"], step=name, **rec)
        # A missing optional file or a switched-off feature is normal; anything else is worth a note.
        if rec["status"] == "failed" or (rec["status"] == "skipped" and not rec["detail"].startswith(("no ", "upload_shorts"))):
            result["warnings"].append(f"{name} {rec['status']}: {rec['detail']}")


def _steps_open(state, max_attempts):
    """Steps worth another try on the next run."""
    return [n for n in STEPS if n not in state.get("steps", {})
            or (state["steps"][n]["status"] == "failed" and state["steps"][n].get("attempts", 0) < max_attempts)]


# ---------- dry run ----------

def _file_note(path):
    return f"{path.name} ({path.stat().st_size} bytes)" if path and path.is_file() else None


def plan(folder, ep, cfg, body, video_id="<new video id>"):
    """Every request a real run would send for this episode, as plain data."""
    out = {"videos.insert": {"part": "snippet,status", "body": body, "media": _file_note(folder / "video.mp4")}}
    if _thumbnail_file(folder):
        out["thumbnails.set"] = {"videoId": video_id, "media": _file_note(_thumbnail_file(folder))}
    if (folder / "captions.srt").is_file():
        out["captions.insert"] = {"part": "snippet", "body": caption_body(video_id, cfg),
                                  "media": _file_note(folder / "captions.srt")}
    pid = _known_playlist(ep.get("track"), cfg)
    if not pid and cfg.get("auto_create_playlists"):
        out["playlists.insert"] = {"part": "snippet,status", "body": playlist_body(playlist_title(ep.get("track"), cfg), cfg),
                                   "note": "only if no playlist with this title exists yet"}
        pid = "<new playlist id>"
    if pid:
        out["playlistItems.insert"] = {"part": "snippet", "body": playlist_item_body(pid, video_id)}
    if (folder / "short.mp4").is_file() and cfg.get("upload_shorts", True):
        short = build_video_body(ep, cfg, short=True)
        short["status"] = {**body["status"]}
        out["videos.insert (short)"] = {"part": "snippet,status", "body": short, "media": _file_note(folder / "short.mp4")}
    return out


# ---------- one episode, then all of them ----------

def _load_episode(folder):
    ep = json.loads((folder / "episode.json").read_text())
    meta = _read_json(folder / "meta.json", {})
    if isinstance(meta, dict):      # the renderer may refine these; the episode stays the fallback
        ep.update({k: meta[k] for k in ("title", "description", "tags") if meta.get(k)})
    ep.setdefault("id", folder.name)
    return ep


def _upload_one(run, folder):
    cfg = run["cfg"]
    result = {"id": folder.name, "status": "failed", "video_id": None, "error": None, "warnings": []}
    try:
        ep = _load_episode(folder)
        state = _read_json(folder / "youtube.json", {})
        if not state.get("video_id"):
            if not (folder / "video.mp4").is_file():
                raise FileNotFoundError("video.mp4 is missing")
            if run["cap"] is not None and run["new"] >= run["cap"]:
                return {**result, "status": "skipped", "error": f"limit of {run['cap']} uploads per run reached"}
            slot = _next_slot(run)
            chapters = _read_json(folder / "chapters.json", [])
            body = build_video_body(ep, cfg, chapters if isinstance(chapters, list) else [], slot)
            if run["dry_run"]:
                _take_slot(run, slot)
                run["new"] += 1
                print(f"--- dry run: {folder.name} ---")
                print(json.dumps(plan(folder, ep, cfg, body), indent=2, ensure_ascii=False))
                return {**result, "status": "dry-run", "publish_at": body["status"].get("publishAt")}
            video_id = _insert_video(run, body, folder / "video.mp4")["id"]
            state = {"video_id": video_id, "privacy": body["status"]["privacyStatus"],
                     "publish_at": slot.isoformat() if slot else None, "title": body["snippet"]["title"],
                     "uploaded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "steps": {}}
            _write_json(folder / "youtube.json", state)     # first thing after the id exists
            _take_slot(run, slot)
            run["new"] += 1
            _log("uploaded", id=ep["id"], video_id=video_id, privacy=state["privacy"], publish_at=state["publish_at"])
            print(f"Uploaded {ep['id']} as {state['privacy']}"
                  + (f", publishing {state['publish_at']}" if slot else "") + f": video id {video_id}")
        elif run["dry_run"]:
            todo = _steps_open(state, cfg.get("substep_max_attempts", 3))
            print(f"--- dry run: {folder.name} is already uploaded as {state['video_id']}; "
                  f"steps still to do: {', '.join(todo) or 'none'} ---")
            return {**result, "status": "dry-run", "video_id": state["video_id"]}
        result.update(status="uploaded", video_id=state["video_id"], publish_at=state.get("publish_at"))
        _run_steps(run, folder, ep, state, result)
        if state.get("short_video_id"):
            result["short_video_id"] = state["short_video_id"]
        open_steps = _steps_open(state, cfg.get("substep_max_attempts", 3))
        if open_steps:
            result["pending_steps"] = open_steps      # stays in approved/; the next run finishes it
        else:
            dest = REVIEW / "uploaded" / folder.name
            if dest.exists():
                dest = REVIEW / "uploaded" / f"{folder.name}-{state['video_id']}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(folder), str(dest))
        for w in result["warnings"]:
            print(f"  note ({folder.name}): {w}")
    except QuotaStop as e:
        run["stop"] = str(e)
        result.update(status="skipped", error=f"quota: {e}")
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
        if not run["dry_run"]:
            _log("failed", id=folder.name, error=result["error"])
        print(f"FAILED {folder.name}: {result['error']}")
    return result


def upload_approved(cfg, dry_run=False, limit=None, *, service=None, now=None, sleep=time.sleep):
    """Upload everything in review/approved/. Returns one dict per episode:
    {id, status: uploaded|skipped|failed|dry-run, video_id, error, warnings, ...}.

    Raises UploadSetupError when nothing can be uploaded at all (made_for_kids not
    decided, no sign-in, bad config). A problem with one episode is reported in its
    dict and the run carries on. `service`, `now` and `sleep` exist for tests.
    """
    mode = _schedule_mode(cfg)
    if cfg.get("made_for_kids") not in (True, False):
        if not dry_run:
            raise UploadSetupError(
                "Set made_for_kids to true or false in config.yaml before uploading. "
                "YouTube requires this declaration and it is your legal call, not the pipeline's.")
        print("DRY RUN ONLY: made_for_kids is not set in config.yaml, so a real upload would refuse to start. "
              "Shown below with made_for_kids false as a placeholder.")
        cfg = {**cfg, "made_for_kids": False}
    approved = REVIEW / "approved"
    folders = sorted(p for p in approved.iterdir() if p.is_dir()) if approved.is_dir() else []
    if not folders:
        print("Nothing in review/approved.")
        return []
    scopes_ok = True
    if not dry_run and service is None:
        creds, scopes = load_credentials()
        service, scopes_ok = _build_service(creds), can_manage(scopes)
    now = now or datetime.now(timezone.utc)
    try:
        last = datetime.fromisoformat(_read_json(REVIEW / "schedule.json", {})["last_slot"])
    except (KeyError, TypeError, ValueError):
        last = None
    cap = limit if limit is not None else cfg.get("max_uploads_per_run")
    run = {"cfg": cfg, "yt": service, "dry_run": dry_run, "now": now, "sleep": sleep, "mode": mode,
           "can_manage": scopes_ok, "cap": cap, "new": 0, "last_slot": last, "stop": None}
    results = []
    for folder in folders:
        if run["stop"]:
            results.append({"id": folder.name, "status": "skipped", "video_id": None,
                            "error": f"quota: {run['stop']}", "warnings": []})
            continue
        results.append(_upload_one(run, folder))
    if run["stop"]:
        print(f"Stopped for today: {run['stop']}. Episodes left in review/approved go up on the next run.")
        _log("quota_stop", reason=run["stop"])
    return results
