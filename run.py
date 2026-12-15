#!/usr/bin/env python3
"""KidCode pipeline.

  python run.py make [--count N | --all] [--regen]   script, check and render the next topic(s) -> review/pending/
  python run.py verify [FILE | --all] [-v]           checks only, no render; exit code 1 on any error
  python run.py render FILE | --all [--jobs N]       check and render episode JSON -> review/pending/
  python run.py status [--json]                      what is waiting where
  python run.py approve ID | --all-passing           review/pending -> review/approved
  python run.py reject ID "reason"                   -> review/needs_fix, with your note
  python run.py upload [--dry-run] [--limit N]       upload everything in review/approved/ to YouTube
  python run.py autopilot [--count N] [--dry-run]    the unattended loop: script -> checks -> render ->
                                                     approve gate -> upload -> mark done -> run summary

`make` reuses episodes/<id>.json when it exists, so no API key is needed for
scripts that are already written. Auto-approval means "passed the machine
checks"; no lesson is play-tested in Roblox Studio or Minecraft by this tool.
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from pipeline import autopilot as A
from pipeline import common as C


def _print_result(r):
    for w in r["warnings"]:
        print(f"  {r['id']}: warning: {w}")
    for e in r["errors"]:
        print(f"  {r['id']}: ERROR: {e}")
    if r["status"] == "pending":
        took = f" ({r['seconds']:.0f}s of video)" if r["seconds"] else f" ({r['detail']})" if r["detail"] else ""
        print(f"{r['id']}: rendered{took}. Watch review/pending/{r['id']}/video.mp4, then: python run.py approve {r['id']}")
    elif r["status"] == "needs_fix":
        print(f"{r['id']}: not rendered. {r['detail']}")
    else:
        print(f"{r['id']}: {r['status']}. {r['detail']}")


def _render_job(path, force):
    """Runs in a worker process: load the config there and build one episode."""
    try:
        return A.build_episode(path, C.load_config(), force=force)
    except (Exception, SystemExit) as err:  # noqa: BLE001 - one bad episode never kills the batch
        return {"id": Path(path).stem, "status": "failed", "errors": [f"{type(err).__name__}: {err}"],
                "warnings": [], "unchecked": [], "seconds": None, "detail": ""}


def cmd_render(args, cfg):
    files = sorted(C.EPISODES.glob("*.json")) if args.all else [Path(args.file)] if args.file else []
    if not files:
        sys.exit("Nothing to render. Give a FILE or --all.")
    if not args.all and not files[0].is_file():
        sys.exit(f"No such file: {files[0]}")
    results = []
    if args.jobs > 1 and len(files) > 1:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            jobs = [pool.submit(_render_job, str(f), args.force) for f in files]
            for job in as_completed(jobs):
                results.append(job.result())
                _print_result(results[-1])
    else:
        for f in files:
            results.append(_render_job(str(f), args.force))
            _print_result(results[-1])
    bad = sorted(r["id"] for r in results if r["status"] in ("needs_fix", "failed"))
    if len(files) > 1:
        tally = {st: sum(r["status"] == st for r in results) for st in ("pending", "skipped", "needs_fix", "failed")}
        print("Done: " + ", ".join(f"{n} {st}" for st, n in tally.items() if n))
    return 1 if bad else 0


def cmd_verify(args, cfg):
    files = [Path(args.file)] if args.file else sorted(C.EPISODES.glob("*.json"))
    if not files:
        sys.exit("No episode files found.")
    rows, failed = [], 0
    for f in files:
        ep, report = A.check_file(f, cfg)
        rows.append((ep["id"] if ep else f.stem, report))
        failed += bool(A.blocking(report))
    width = max(len(r[0]) for r in rows)
    print(f"{'episode':<{width}}  result  errors  layout  warnings  unchecked")
    for ep_id, rep in rows:
        bad = A.blocking(rep)
        print(f"{ep_id:<{width}}  {'FAIL' if bad else 'ok':<6}  {len(rep['errors']):>6}  {len(rep['layout']):>6}  "
              f"{len(rep['warnings']):>8}  {len(rep['unchecked']):>9}")
    for ep_id, rep in rows:
        for line in A.blocking(rep):
            print(f"  {ep_id}: ERROR: {line}")
        if args.verbose:
            for kind in ("warnings", "unchecked"):
                for line in rep[kind]:
                    print(f"  {ep_id}: {kind.rstrip('s')}: {line}")
    unchecked = sum(len(r[1]["unchecked"]) for r in rows)
    print(f"{len(rows)} checked, {failed} failed, {unchecked} items could not be machine-checked"
          + ("" if args.verbose or not unchecked else " (-v lists them)") + ".")
    print("These are machine checks. No lesson was run in Roblox Studio or Minecraft.")
    return 1 if failed else 0


def cmd_make(args, cfg):
    topics = [t for t in C.load_topics() if not t.get("done")]
    if not topics:
        sys.exit("No topics left. Add more to topics.yaml.")
    todo = topics if args.all else topics[:args.count]
    failed = []
    for topic in todo:
        print(f"Episode {topic['id']}: {topic['title']}")
        try:
            path, ep, report, notes = A.prepare(topic, cfg, regen=args.regen)
            for note in notes:
                print(f"  {note}")
            if ep is None or A.blocking(report):
                for e in A.blocking(report):
                    print(f"  ERROR: {e}")
                if path:
                    print(f"  Not rendered. See {A.to_needs_fix(topic['id'], path, report)}")
                failed.append(topic["id"])
                continue
            from pipeline import review_ai
            for line in review_ai.blocking(report.get("ai_review")):
                print(f"  {line}")
            result = A.build_episode(path, cfg, report=report, ep=ep)
            _print_result(result)
        except (Exception, SystemExit) as err:  # noqa: BLE001 - keep going with the next topic
            print(f"  ERROR: {type(err).__name__}: {err}")
            failed.append(topic["id"])
            continue
        if result["status"] in ("pending", "skipped"):
            C.mark_topic_done(topic["id"])
        else:
            failed.append(topic["id"])
    if failed:
        print("Needs a look: " + ", ".join(failed))
    return 1 if failed else 0


def status_data():
    topics = C.load_topics()
    stages = {st: C.stage_ids(st) for st in C.STAGES}
    held = []
    for st in ("needs_fix", "pending"):
        for ep_id in stages[st]:
            folder = C.REVIEW / st / ep_id
            gate = C.read_json(folder / "gate.json", {}) or {}
            rejected = C.read_json(folder / "rejected.json", {}) or {}
            report = C.read_json(folder / "report.json", {}) or {}
            why = ([f"rejected: {rejected['reason']}"] if rejected.get("reason") else []) \
                + (gate.get("reasons") or []) + (A.blocking({"errors": report.get("errors", []), "layout": report.get("layout", [])}) if st == "needs_fix" else [])
            held.append({"id": ep_id, "where": st, "why": why})
    runs = sorted((C.REVIEW / "runs").glob("*.json")) if (C.REVIEW / "runs").is_dir() else []
    last = C.read_json(runs[-1], {}) if runs else {}
    return {
        "stages": stages,
        "counts": {st: len(ids) for st, ids in stages.items()},
        "backlog": [t["id"] for t in topics if not t.get("done")],
        "topics": {"total": len(topics), "done": sum(bool(t.get("done")) for t in topics)},
        "scripts": len(list(C.EPISODES.glob("*.json"))),
        "held": held,
        "made_for_kids_set": A.made_for_kids_set(C.load_config()),
        "auto_approve": bool(A.settings(C.load_config())["auto_approve"]),
        "last_run": {k: last.get(k) for k in ("started", "finished", "dry_run", "exit_code")} if last else None,
    }


def cmd_status(args, cfg):
    data = status_data()
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    for st in C.STAGES:
        print(f"{st:10} {data['counts'][st]:3}  {', '.join(data['stages'][st])}")
    print(f"{'backlog':10} {len(data['backlog']):3}  {', '.join(data['backlog'])}")
    print(f"topics done {data['topics']['done']} of {data['topics']['total']}; {data['scripts']} scripts in episodes/")
    if not data["made_for_kids_set"]:
        print("made_for_kids is null in config.yaml: upload will refuse until the owner sets it.")
    if data["last_run"]:
        print(f"last autopilot run: {data['last_run']['started']} (exit code {data['last_run']['exit_code']})")
    return 0


def cmd_approve(args, cfg):
    if args.all_passing:
        approved, kept = [], []
        for ep_id in C.stage_ids("pending"):
            folder = C.REVIEW / "pending" / ep_id
            ep, report = A.check_file(folder / "episode.json", cfg)
            if ep is not None:
                A.add_review(report, (C.read_json(folder / "report.json", {}) or {}).get("ai_review"))
            decision = A.gate(report, cfg, ep)
            if ep is None or not decision["passes_machine_checks"]:
                kept.append(ep_id)
                continue
            C.write_json(folder / "gate.json", {**decision, "approved": True, "statement": A.MACHINE_CHECKS_ONLY,
                                                "reasons": [], "approved_by": "run.py approve --all-passing (passed the machine checks)",
                                                "decided_at": A.now()})
            C.move_stage(ep_id, "pending", "approved")
            approved.append(ep_id)
        print(f"Approved {len(approved)} that passed the machine checks: {', '.join(approved) or '-'}")
        if kept:
            print(f"Left in pending ({len(kept)}): {', '.join(kept)}. See gate reasons with: python run.py status --json")
        print(A.MACHINE_CHECKS_ONLY.split(". ", 1)[1])
        return 0
    if not args.id:
        sys.exit("Give an episode ID or --all-passing.")
    src = C.REVIEW / "pending" / args.id
    if not C.ID_RE.match(args.id) or not src.is_dir():
        sys.exit(f"No pending episode called {args.id}. Try: python run.py status")
    old = C.read_json(src / "gate.json", {}) or {}
    C.write_json(src / "gate.json", {**old, "approved": True, "approved_by": "a person (run.py approve)",
                                     "play_tested": old.get("play_tested", False), "decided_at": A.now()})
    C.move_stage(args.id, "pending", "approved")
    print(f"Approved {args.id}. Upload with: python run.py upload")
    return 0


def cmd_reject(args, cfg):
    stage = C.stage_of(args.id) if C.ID_RE.match(args.id) else None
    if stage not in ("pending", "approved"):
        sys.exit(f"No pending or approved episode called {args.id}. Try: python run.py status")
    dest = C.move_stage(args.id, stage, "needs_fix")
    (dest / "gate.json").unlink(missing_ok=True)
    C.write_json(dest / "rejected.json", {"reason": args.reason, "rejected_at": A.now(), "was": stage})
    if C.find_topic(args.id):
        C.set_topic_done(args.id, False)  # back into the backlog, so the fixed script is picked up again
    print(f"Rejected {args.id}: {args.reason}\nFix episodes/{args.id}.json, then: python run.py render episodes/{args.id}.json")
    return 0


def cmd_upload(args, cfg):
    waiting = C.stage_ids("approved")
    if not waiting:
        print("Nothing in review/approved.")
        return 0
    if not A.made_for_kids_set(cfg) and not args.dry_run:
        sys.exit("Set made_for_kids to true or false in config.yaml before uploading. "
                 "YouTube requires this declaration and it is your legal call, not the pipeline's.")
    try:
        results = A.call_upload(cfg, dry_run=args.dry_run, limit=args.limit)
    except RuntimeError as err:
        sys.exit(f"Upload stopped: {err}")
    for r in results:
        print(f"  {r.get('id')}: {r.get('status')}" + (f" {r.get('video_id')}" if r.get("video_id") else "")
              + (f" ({r['error']})" if r.get("error") else ""))
    if not args.dry_run:
        for ep_id in C.stage_ids("uploaded"):
            topic = C.find_topic(ep_id)
            if topic and not topic.get("done"):
                C.mark_topic_done(ep_id)
    return 1 if any(r.get("error") or r.get("status") in ("error", "failed") for r in results) else 0


def cmd_autopilot(args, cfg):
    _, code = A.run(cfg, count=args.count, dry_run=args.dry_run)
    return code


def parser():
    p = argparse.ArgumentParser(prog="run.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("make", help="script, check and render the next topic(s)")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--count", type=int, default=1, help="how many backlog topics (default 1)")
    g.add_argument("--all", action="store_true", help="every topic left in the backlog")
    s.add_argument("--regen", action="store_true", help="write the script again with the API even if episodes/<id>.json exists")
    s.set_defaults(fn=cmd_make)
    s = sub.add_parser("verify", help="run the checks only")
    s.add_argument("file", nargs="?")
    s.add_argument("--all", action="store_true", help="every file in episodes/ (the default when no FILE is given)")
    s.add_argument("-v", "--verbose", action="store_true", help="also list warnings and unchecked items")
    s.set_defaults(fn=cmd_verify)
    s = sub.add_parser("render", help="check and render episode JSON")
    s.add_argument("file", nargs="?")
    s.add_argument("--all", action="store_true", help="every file in episodes/")
    s.add_argument("--jobs", type=int, default=1, help="render this many episodes at once")
    s.add_argument("--force", action="store_true", help="render again even if already rendered, approved or uploaded")
    s.set_defaults(fn=cmd_render)
    s = sub.add_parser("status", help="what is waiting where")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_status)
    s = sub.add_parser("approve", help="move a pending episode to approved")
    s.add_argument("id", nargs="?")
    s.add_argument("--all-passing", action="store_true", help="approve every pending episode that passes the gate's machine checks")
    s.set_defaults(fn=cmd_approve)
    s = sub.add_parser("reject", help="send an episode back with a note")
    s.add_argument("id")
    s.add_argument("reason")
    s.set_defaults(fn=cmd_reject)
    s = sub.add_parser("upload", help="upload approved episodes")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_upload)
    s = sub.add_parser("autopilot", help="the unattended loop")
    s.add_argument("--count", type=int, help="topics to work on this run (default: autopilot.count in config.yaml)")
    s.add_argument("--dry-run", action="store_true", help="script, check and render, but approve, upload and mark nothing")
    s.set_defaults(fn=cmd_autopilot)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if not args.cmd:
        sys.exit(__doc__)
    cfg = C.load_config()
    C.ensure_dirs()
    return args.fn(args, cfg)


if __name__ == "__main__":
    sys.exit(main())
