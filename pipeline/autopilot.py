"""The stages of the pipeline and the unattended loop that strings them together.

    script (episodes/<id>.json, or the Claude API) -> machine checks -> AI review
    -> render -> approve gate -> upload -> mark the topic done -> run summary

Every stage looks at what is already on disk before doing work, so running it
again after a crash carries on where it stopped and never does a thing twice.

Honesty rule: nothing here plays a lesson in Roblox Studio or Minecraft. An
episode the gate lets through "passed the machine checks", and that is all the
gate file and the run summary ever say about it.
"""
import copy
import inspect
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import common as C

MACHINE_CHECKS_ONLY = ("Auto-approved means: passed the machine checks. The lesson code was NOT run in "
                       "Roblox Studio or Minecraft by this pipeline, and no person watched the video.")
HELD = "Not approved by the pipeline. A person needs to look at this episode."

DEFAULTS = {
    "auto_approve": False,
    "count": 1,
    "ai_review": True,
    "review_model": None,
    "fix_retries": 2,
    "upload_limit": None,
    "allow_unchecked": [],
    "require": {"no_layout_problems": True, "ai_review_pass": True, "max_warnings": 3},
}


def settings(cfg):
    """The `autopilot:` block of config.yaml with defaults filled in."""
    user = cfg.get("autopilot") or {}
    out = {**DEFAULTS, **{k: v for k, v in user.items() if k != "require"}}
    out["require"] = {**DEFAULTS["require"], **(user.get("require") or {})}
    out["allow_unchecked"] = [str(a) for a in (out.get("allow_unchecked") or [])]
    return out


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _why(err):
    """One line for an exception, including SystemExit raised by older library code."""
    text = str(err.code if isinstance(err, SystemExit) else err).strip()
    return (text.splitlines() or [type(err).__name__])[0][:300] if text else type(err).__name__


# ---------------------------------------------------------------- checks

def check(ep, cfg):
    """Run every machine check on a loaded episode. Never raises.

    Returns {"errors", "warnings", "unchecked", "layout"}. `unchecked` lists what
    could not be machine-checked (for example: no Luau compiler on this machine).
    """
    errors, warnings, unchecked, layout = [], [], [], []
    try:
        from . import verify as V
        got = V.verify(copy.deepcopy(ep), cfg) or {}
        errors += [str(x) for x in got.get("errors", [])]
        warnings += [str(x) for x in got.get("warnings", [])]
        if "unchecked" in got:
            unchecked += [str(x) for x in got["unchecked"] or []]
        else:  # older verify: the "could not check" notes are mixed into the warnings
            unchecked += [w for w in warnings if re.search(r"not\s+(machine-)?checked", w, re.I)]
    except (Exception, SystemExit) as err:  # noqa: BLE001
        errors.append(f"the checker itself failed: {_why(err)}")
    try:
        from . import render as R
        layout_problems = getattr(R, "layout_problems", None)
        if layout_problems is None:
            unchecked.append("layout not checked: this renderer has no layout_problems()")
        else:
            layout += [str(x) for x in layout_problems(copy.deepcopy(ep), cfg) or []]
    except (Exception, SystemExit) as err:  # noqa: BLE001
        unchecked.append(f"layout not checked: {_why(err)}")
    return {"errors": errors, "warnings": warnings, "unchecked": unchecked, "layout": layout}


def check_file(path, cfg):
    """Load and check an episode file. Returns (episode or None, report)."""
    try:
        ep = C.load_episode(path)
    except (OSError, ValueError) as err:
        return None, {"errors": [f"cannot load episode: {_why(err)}"], "warnings": [], "unchecked": [], "layout": []}
    return ep, check(ep, cfg)


def blocking(report):
    """Problems that stop an episode being rendered at all."""
    return list(report["errors"]) + [f"layout: {p}" for p in report.get("layout", [])]


def _stored_review(ep_id):
    for stage in ("pending", "needs_fix", "approved"):
        got = (C.read_json(C.REVIEW / stage / ep_id / "report.json", {}) or {}).get("ai_review")
        if got:
            return got
    return None


def ai_review(topic, ep, cfg, client=None):
    """The AI review result for this episode, from disk when the script has not changed.

    Returns None when the review is switched off; {"skipped": why} when it could not run.
    """
    if not settings(cfg)["ai_review"]:
        return None
    from . import review_ai
    sha = C.episode_sha(review_ai._content(ep))
    old = _stored_review(ep["id"])
    if old and old.get("sha") == sha and "pass" in old:
        return old
    try:
        return review_ai.review(topic, ep, cfg, client=client)
    except (Exception, SystemExit) as err:  # noqa: BLE001
        return {"skipped": f"AI review failed: {_why(err)}", "sha": sha}


def add_review(report, result):
    """Fold an AI review result into a report (skipped reviews become `unchecked` notes)."""
    if result is None:
        return report
    report["ai_review"] = result
    if result.get("skipped"):
        report["unchecked"].append(result["skipped"])
    return report


# ---------------------------------------------------------------- script

def prepare(topic, cfg, regen=False, allow_generate=True, client=None):
    """Get a checked script for a topic: reuse episodes/<id>.json, or write it with the API.

    Checker errors and blocking AI review issues are fed back to the model, up to
    autopilot.fix_retries times. A hand-written episode is never overwritten unless
    `regen` is set. Returns (path or None, episode or None, report, notes).
    """
    from . import generate as G
    from . import review_ai

    s = settings(cfg)
    path = C.episode_path(topic["id"])
    have_api = allow_generate and (client is not None or G.api_available())
    notes, fix_notes = [], None
    must_write = regen or not path.is_file()
    if must_write and not have_api:
        why = "no API key (set ANTHROPIC_API_KEY)" if allow_generate else "generation is off for this step"
        return None, None, {"errors": [f"no script at episodes/{topic['id']}.json and {why}"],
                            "warnings": [], "unchecked": [], "layout": []}, notes
    ep, report = None, None
    for attempt in range(1 + max(0, int(s["fix_retries"]))):
        if must_write:
            try:
                path = Path(G.generate(topic, cfg, fix_notes=fix_notes, client=client))
                notes.append("scripted with the API" if attempt == 0 else f"rewritten with the API (fix attempt {attempt})")
            except (Exception, SystemExit) as err:  # noqa: BLE001
                notes.append(f"script generation failed: {_why(err)}")
                if report is None or not path.is_file():
                    report = {"errors": [f"script generation failed: {_why(err)}"], "warnings": [], "unchecked": [], "layout": []}
                    ep = None
                break
        else:
            notes.append("reused episodes/%s.json" % topic["id"])
        ep, report = check_file(path, cfg)
        problems = blocking(report)
        if ep is not None and not problems:
            result = ai_review(topic, ep, cfg, client=client)
            add_review(report, result)
            problems = review_ai.blocking(result)
        if not problems:
            break
        machine_written = must_write or bool(ep and ep.get("generated_by"))
        if not (have_api and machine_written):
            break
        fix_notes, must_write = "\n".join(f"- {p}" for p in problems), True
    return (path if path.is_file() else None), ep, report, notes


# ---------------------------------------------------------------- render

def is_rendered(folder, ep):
    folder = Path(folder)
    return (folder / "video.mp4").is_file() and C.read_json(folder / "episode.json") == ep


def _write_if_changed(path, data):
    if C.read_json(path) != data:
        C.write_json(path, data)


def to_needs_fix(ep_id, ep_path, report):
    """File a script that failed its checks under review/needs_fix/<id>/ and drop any stale render."""
    dest = C.REVIEW / "needs_fix" / ep_id
    dest.mkdir(parents=True, exist_ok=True)
    if ep_path and Path(ep_path).is_file():
        shutil.copyfile(ep_path, dest / "episode.json")
    _write_if_changed(dest / "report.json", report)
    stale = C.REVIEW / "pending" / ep_id
    if stale.is_dir():
        shutil.rmtree(stale)
    return dest


def render_into(folder, ep, cfg, report=None):
    """Render an episode into a review folder. Returns (seconds, notes). Raises RuntimeError on failure."""
    from . import render as R

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if C.read_json(folder / "episode.json") != ep:
        (folder / "gate.json").unlink(missing_ok=True)  # a decision about an older script
    (folder / "episode.json").unlink(missing_ok=True)   # written last: it marks a finished render
    notes = []
    try:
        video, seconds = R.render(copy.deepcopy(ep), cfg, folder)  # a copy: the saved script must stay as written
    except (Exception, SystemExit) as err:  # noqa: BLE001
        raise RuntimeError(f"render failed: {_why(err)}") from err
    if not (folder / "video.mp4").is_file() and video and Path(video).is_file():
        shutil.copyfile(video, folder / "video.mp4")
    if (cfg.get("video") or {}).get("shorts") and hasattr(R, "render_short"):
        try:
            R.render_short(copy.deepcopy(ep), cfg, folder)
        except (Exception, SystemExit) as err:  # noqa: BLE001
            notes.append(f"Shorts cut not made: {_why(err)}")
    if report is not None:
        C.write_json(folder / "report.json", report)
    C.write_json(folder / "episode.json", ep)
    return float(seconds or 0), notes


def build_episode(ep_path, cfg, force=False, report=None, ep=None):
    """Check one episode file and render it into review/pending/<id>/.

    Returns {"id", "status", "errors", "warnings", "unchecked", "seconds", "detail"} where
    status is pending | needs_fix | failed | skipped. Never raises for a bad episode.
    """
    ep_path = Path(ep_path)
    if report is None:
        ep, report = check_file(ep_path, cfg)
    ep_id = ep["id"] if ep else ep_path.stem
    out = {"id": ep_id, "status": "", "errors": blocking(report), "warnings": list(report["warnings"]),
           "unchecked": list(report["unchecked"]), "seconds": None, "detail": ""}
    stage = C.stage_of(ep_id) if C.ID_RE.match(ep_id) else None
    if stage in ("approved", "uploaded") and not force:
        return {**out, "status": "skipped", "detail": f"already {stage}; use --force to render it again"}
    if out["errors"]:
        if C.ID_RE.match(ep_id):
            out["detail"] = f"see {to_needs_fix(ep_id, ep_path, report)}"
        return {**out, "status": "needs_fix"}
    dest = C.REVIEW / "pending" / ep_id
    if is_rendered(dest, ep) and not force:
        _write_if_changed(dest / "report.json", report)
        out.update(status="pending", detail="already rendered")
    else:
        try:
            seconds, notes = render_into(dest, ep, cfg, report)
        except RuntimeError as err:
            return {**out, "status": "failed", "errors": [str(err)], "detail": str(err)}
        out.update(status="pending", seconds=seconds, detail="; ".join(notes))
    fixed = C.REVIEW / "needs_fix" / ep_id
    if fixed.is_dir():
        shutil.rmtree(fixed)
    return out


# ---------------------------------------------------------------- gate

def gate(report, cfg, ep=None):
    """Decide whether an episode may be approved without a person. Pure: reads nothing, moves nothing.

    `passes_machine_checks` is the requirements alone; `approved` also needs
    autopilot.auto_approve to be true.
    """
    s = settings(cfg)
    req = s["require"]
    reasons, waived = [], []
    reasons += [f"error: {e}" for e in report.get("errors", [])]
    if req.get("no_layout_problems", True):
        reasons += [f"layout problem: {p}" for p in report.get("layout", [])]
    allow = [a.lower() for a in s["allow_unchecked"] if a.strip()]
    for item in report.get("unchecked", []):
        if any(a in item.lower() for a in allow):
            waived.append(item)
        else:
            reasons.append(f"not checked: {item}")
    review = report.get("ai_review")
    if review and "pass" in review and not review["pass"] and req.get("ai_review_pass", True):
        from . import review_ai
        reasons += review_ai.blocking(review) or ["AI review did not pass"]
    limit = req.get("max_warnings")
    count = len(report.get("warnings", []))
    if limit is not None and count > int(limit):
        reasons.append(f"{count} warnings, the limit is {limit}")
    passes = not reasons
    if not s["auto_approve"]:
        reasons.append("auto_approve is off in config.yaml: a person approves every episode")
    approved = passes and bool(s["auto_approve"])
    out = {
        "approved": approved,
        "approved_by": "pipeline (passed the machine checks)" if approved else None,
        "passes_machine_checks": passes,
        "play_tested": False,
        "statement": MACHINE_CHECKS_ONLY if approved else HELD,
        "reasons": reasons,
        "warnings": count,
        "unchecked_but_allowed": waived,
        "ai_review": ("passed" if review.get("pass") else "failed") if review and "pass" in review
                     else (review or {}).get("skipped", "off"),
    }
    if ep is not None:
        out["id"], out["sha"] = ep["id"], C.episode_sha(ep)
    return out


def write_gate(folder, decision):
    """Save gate.json. Returns True when this is the same decision as the one already there."""
    path = Path(folder) / "gate.json"
    old = C.read_json(path, {}) or {}
    same = bool(old) and all(old.get(k) == decision.get(k) for k in ("approved", "reasons", "sha"))
    if not same:
        C.write_json(path, {**decision, "decided_at": now()})
    return same


# ---------------------------------------------------------------- upload

def call_upload(cfg, dry_run=False, limit=None):
    """Call pipeline.upload.upload_approved whatever its vintage. Returns a list of result dicts.

    Raises RuntimeError when the uploader stops (missing credentials, made_for_kids unset, API error).
    """
    waiting = C.stage_ids("approved")
    try:
        from . import upload as U
        params = inspect.signature(U.upload_approved).parameters
        if dry_run and "dry_run" not in params:
            return [{"id": i, "status": "would_upload"} for i in (waiting[:limit] if limit else waiting)]
        kwargs = {k: v for k, v in (("dry_run", dry_run), ("limit", limit)) if k in params}
        got = U.upload_approved(cfg, **kwargs)
    except (Exception, SystemExit) as err:  # noqa: BLE001
        raise RuntimeError(_why(err)) from err
    return [r for r in got if isinstance(r, dict)] if isinstance(got, (list, tuple)) else []


def made_for_kids_set(cfg):
    return cfg.get("made_for_kids") in (True, False)


MADE_FOR_KIDS_MESSAGE = ("Upload stopped: made_for_kids is still null in config.yaml. Declaring whether the "
                         "channel is made for kids is the owner's legal decision (COPPA); the pipeline will not make it.")


def upload_stage(cfg, dry_run, summary):
    """Upload everything in review/approved/, then mark uploaded topics done."""
    s = settings(cfg)
    for ep_id in C.stage_ids("approved"):  # never upload something that is already up
        if (C.REVIEW / "uploaded" / ep_id / "youtube.json").is_file():
            shutil.rmtree(C.REVIEW / "approved" / ep_id)
            summary["notes"].append(f"{ep_id}: already uploaded, removed the duplicate from review/approved")
    waiting = C.stage_ids("approved")
    if waiting and not made_for_kids_set(cfg):
        summary["upload"] = {"status": "blocked", "waiting": waiting, "message": MADE_FOR_KIDS_MESSAGE}
        return
    if waiting and not dry_run:
        for ep_id in waiting:  # a fresh checkout has the approved script but not the video: render it again
            folder = C.REVIEW / "approved" / ep_id
            if (folder / "video.mp4").is_file():
                continue
            try:
                ep = C.load_episode(folder / "episode.json")
                render_into(folder, ep, cfg, C.read_json(folder / "report.json"))
                summary["notes"].append(f"{ep_id}: rendered again for upload (video was not on this machine)")
            except (Exception, SystemExit) as err:  # noqa: BLE001
                summary["needs_human"].append({"id": ep_id, "why": [f"could not render for upload: {_why(err)}"]})
    results, error = [], None
    if waiting:
        try:
            results = call_upload(cfg, dry_run=dry_run, limit=s["upload_limit"])
        except RuntimeError as err:
            error = str(err)
    uploaded = C.stage_ids("uploaded")
    if not dry_run:
        topics = C.load_topics()
        for ep_id in uploaded:
            topic = C.find_topic(ep_id, topics)
            if topic and not topic.get("done"):
                C.mark_topic_done(ep_id)
    done_now = [i for i in waiting if i in uploaded]
    for r in results:
        if r.get("status") in ("error", "failed") or r.get("error"):
            summary["needs_human"].append({"id": r.get("id", "?"), "why": [f"upload failed: {r.get('error') or r.get('status')}"]})
    summary["upload"] = {
        "status": "error" if error else "dry_run" if dry_run and waiting else "ok" if waiting else "nothing_to_upload",
        "uploaded": [] if dry_run else done_now,
        "would_upload": [r.get("id") for r in results] if dry_run else [],
        "still_approved": C.stage_ids("approved"),
        "results": results,
    }
    if error:
        summary["upload"]["message"] = f"Upload stopped: {error}"
        summary["needs_human"].append({"id": "upload", "why": [error]})


# ---------------------------------------------------------------- one topic

def process_topic(topic, cfg, dry_run=False, client=None):
    """Take one topic as far as it can go without a person. Returns a result dict."""
    ep_id = topic["id"]
    res = {"id": ep_id, "title": topic.get("title", ""), "status": "", "stages": [], "reasons": [],
           "carried": False, "worked": False}
    stage = C.stage_of(ep_id)
    if stage == "uploaded":
        return {**res, "status": "uploaded", "stages": ["already uploaded"]}
    if stage == "approved":
        return {**res, "status": "approved", "stages": ["already approved, waiting for upload"]}

    path = C.episode_path(ep_id)
    held = C.REVIEW / "needs_fix" / ep_id
    was_held = stage == "needs_fix" and path.is_file() and C.read_json(held / "episode.json") == C.read_json(path)
    rejected = C.read_json(held / "rejected.json") if was_held else None
    if rejected:
        return {**res, "status": "needs_fix", "carried": True, "stages": ["rejected by a person; script unchanged"],
                "reasons": [f"rejected: {rejected.get('reason', '')}"]}

    path, ep, report, notes = prepare(topic, cfg, allow_generate=not was_held, client=client)
    res["stages"] += notes
    res["worked"] = any(not n.startswith("reused ") for n in notes)
    problems = blocking(report)
    if ep is None or problems:
        if path:
            to_needs_fix(ep_id, path, report)
        return {**res, "status": "needs_fix", "reasons": problems, "carried": was_held and not res["worked"]}
    res["stages"].append("machine checks passed")
    review = report.get("ai_review") or {}
    if "pass" in review:
        res["stages"].append("AI review passed" if review["pass"] else "AI review found blocking issues")

    dest = C.REVIEW / "pending" / ep_id
    if is_rendered(dest, ep):
        _write_if_changed(dest / "report.json", report)
        res["stages"].append("render reused")
    elif (dest / "gate.json").is_file() and C.read_json(dest / "episode.json") == ep and not (dest / "video.mp4").is_file() \
            and not gate(report, cfg, ep)["approved"]:
        # Held earlier, on another machine: the folder was committed without its video. Do not
        # spend a render on it unless the gate would now let it through.
        _write_if_changed(dest / "report.json", report)
        res["stages"].append("render not repeated (still held)")
    else:
        built = build_episode(path, cfg, report=report, ep=ep)
        if built["status"] != "pending":
            return {**res, "status": "failed", "reasons": built["errors"] or [built["detail"]], "worked": True}
        res["worked"] = True
        res["stages"].append(f"rendered ({built['seconds']:.0f}s of video)" if built["seconds"] else "rendered")
    if (C.REVIEW / "needs_fix" / ep_id).is_dir():
        shutil.rmtree(C.REVIEW / "needs_fix" / ep_id)

    decision = gate(report, cfg, ep)
    if dry_run:
        res["stages"].append("gate: would approve (dry run)" if decision["approved"] else "gate: would hold (dry run)")
        return {**res, "status": "would_approve" if decision["approved"] else "pending", "reasons": decision["reasons"]}
    same = write_gate(dest, decision)
    if decision["approved"]:
        C.move_stage(ep_id, "pending", "approved")
        res["stages"].append("gate: approved (passed the machine checks)")
        return {**res, "status": "approved", "worked": True}
    res["stages"].append("gate: held for a person")
    return {**res, "status": "pending", "reasons": decision["reasons"], "carried": same and not res["worked"]}


# ---------------------------------------------------------------- the loop

def run(cfg, count=None, dry_run=False, client=None, out=None):
    """One unattended pass. Returns (summary dict, exit code)."""
    out = out or sys.stdout
    s = settings(cfg)
    count = int(count if count is not None else s["count"])
    summary = {"started": now(), "finished": None, "dry_run": bool(dry_run), "count": count,
               "auto_approve": bool(s["auto_approve"]), "statement": MACHINE_CHECKS_ONLY,
               "episodes": [], "needs_human": [], "still_waiting": [], "upload": {}, "notes": [], "exit_code": 0}
    try:
        with C.lock("autopilot"):
            C.ensure_dirs()
            _loop(cfg, count, dry_run, client, summary)
    except C.LockHeld as err:
        summary["notes"].append(f"Another autopilot run is in progress, so this one did nothing. ({err})")
        summary["finished"] = now()
        print(render_summary(summary), file=out)
        return summary, 0
    summary["finished"] = now()
    summary["exit_code"] = 1 if summary["needs_human"] else 0
    stamp = summary["started"].replace(":", "").replace("-", "")
    C.write_json(C.REVIEW / "runs" / f"{stamp}.json", summary)
    text = render_summary(summary)
    print(text, file=out)
    step = os.environ.get("GITHUB_STEP_SUMMARY")
    if step:
        with open(step, "a", encoding="utf-8") as f:
            f.write("## KidCode autopilot\n\n```\n" + text + "\n```\n")
    if os.environ.get("GITHUB_ACTIONS") and summary["upload"].get("status") == "blocked":
        print("::warning title=Upload blocked::" + summary["upload"]["message"], file=out)
    return summary, summary["exit_code"]


def _loop(cfg, count, dry_run, client, summary):
    worked = 0
    for topic in [t for t in C.load_topics() if not t.get("done")]:
        if worked >= count:
            break
        try:
            res = process_topic(topic, cfg, dry_run=dry_run, client=client)
        except (Exception, SystemExit) as err:  # noqa: BLE001 - one bad topic never stops the batch
            res = {"id": topic.get("id", "?"), "title": topic.get("title", ""), "status": "failed",
                   "stages": [], "reasons": [f"unexpected failure: {type(err).__name__}: {_why(err)}"],
                   "carried": False, "worked": True}
        if res["status"] in ("uploaded", "approved") and not res["worked"]:
            continue  # nothing to do here; the upload stage below deals with these
        if res["carried"]:
            summary["still_waiting"].append({"id": res["id"], "where": res["status"], "why": res["reasons"]})
            continue
        worked += 1
        summary["episodes"].append({k: res[k] for k in ("id", "title", "status", "stages", "reasons")})
        if res["status"] in ("needs_fix", "failed", "pending"):
            summary["needs_human"].append({"id": res["id"], "where": res["status"], "why": res["reasons"]})
    if not worked and not summary["still_waiting"]:
        summary["notes"].append("No topics left to script. Add more to topics.yaml.")
    upload_stage(cfg, dry_run, summary)
    for ep in summary["episodes"]:
        if ep["id"] in summary["upload"].get("uploaded", []):
            ep["status"] = "uploaded"
            ep["stages"].append("uploaded and marked done")


def render_summary(s):
    """The run summary as plain text for a terminal or the GitHub step summary."""
    lines = [f"Autopilot run {s['started']}" + (" (dry run: nothing approved, uploaded or marked done)" if s["dry_run"] else "")]
    for note in s["notes"]:
        lines.append(f"  note: {note}")
    if s["episodes"]:
        lines.append("Episodes worked on:")
    for ep in s["episodes"]:
        lines.append(f"  {ep['id']:<10} {ep['status']:<13} {ep['title']}")
        lines += [f"      - {st}" for st in ep["stages"]]
    up = s.get("upload") or {}
    if up.get("uploaded"):
        lines.append("Uploaded: " + ", ".join(up["uploaded"]))
    if up.get("would_upload"):
        lines.append("Would upload: " + ", ".join(i for i in up["would_upload"] if i))
    if up.get("status") == "blocked":
        lines.append(up["message"])
        lines.append("  Approved and waiting: " + ", ".join(up["waiting"]))
    elif up.get("message"):
        lines.append(up["message"])
    if s["needs_human"]:
        lines.append("Needs a human:")
        for item in s["needs_human"]:
            lines.append(f"  {item['id']} ({item.get('where', 'upload')})")
            lines += [f"      - {w}" for w in item["why"][:12]]
    if s["still_waiting"]:
        lines.append("Still waiting for a human from earlier runs (unchanged, not redone): "
                     + ", ".join(f"{i['id']} ({i['where']})" for i in s["still_waiting"]))
    if not (s["episodes"] or s["needs_human"] or up.get("uploaded") or s["notes"] or up.get("status") == "blocked"):
        lines.append("Nothing to do.")
    lines.append(s["statement"])
    return "\n".join(lines)
