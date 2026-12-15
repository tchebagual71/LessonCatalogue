#!/usr/bin/env python3
"""KidCode pipeline.

  python run.py make            write, check and render the next topic -> review/pending/
  python run.py render FILE     check and render an episode JSON you wrote or edited
  python run.py status          show what is waiting where
  python run.py approve ID      you watched it and it is good -> review/approved/
  python run.py upload          upload everything in review/approved/ to YouTube
"""
import json
import shutil
import sys
from pathlib import Path

from pipeline.common import REVIEW, load_config, load_episode, load_topics, mark_topic_done
from pipeline.verify import verify


def build(ep_path, cfg):
    """Check then render one episode. Returns True when it reached review/pending."""
    from pipeline.render import render

    ep = load_episode(ep_path)
    report = verify(ep, cfg)
    for w in report["warnings"]:
        print("  warning:", w)
    if report["errors"]:
        dest = REVIEW / "needs_fix" / ep["id"]
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy(ep_path, dest / "episode.json")
        (dest / "report.json").write_text(json.dumps(report, indent=2))
        for e in report["errors"]:
            print("  ERROR:", e)
        print(f"Not rendered. See {dest}")
        return False, report
    dest = REVIEW / "pending" / ep["id"]
    video, seconds = render(ep, cfg, dest)
    shutil.copy(ep_path, dest / "episode.json")
    (dest / "report.json").write_text(json.dumps(report, indent=2))
    print(f"Rendered {video} ({seconds:.0f}s). Watch it, then: python run.py approve {ep['id']}")
    return True, report


def cmd_make(cfg):
    from pipeline.generate import generate

    topic = next((t for t in load_topics() if not t.get("done")), None)
    if not topic:
        sys.exit("No topics left. Add more to topics.yaml.")
    print(f"Writing episode: {topic['title']}")
    notes = None
    for attempt in (1, 2):  # one retry, feeding the checker's errors back to the model
        path = generate(topic, cfg, fix_notes=notes)
        ok, report = build(path, cfg)
        if ok:
            mark_topic_done(topic["id"])
            return
        notes = "\n".join(report["errors"])
    sys.exit("Still failing after one retry; left in review/needs_fix for you to look at.")


def cmd_status():
    for stage in ("needs_fix", "pending", "approved", "uploaded"):
        names = sorted(p.name for p in (REVIEW / stage).iterdir() if p.is_dir())
        print(f"{stage:10} {len(names):3}  {', '.join(names)}")
    left = [t["id"] for t in load_topics() if not t.get("done")]
    print(f"{'backlog':10} {len(left):3}  {', '.join(left)}")


def cmd_approve(ep_id):
    src = REVIEW / "pending" / ep_id
    if not src.is_dir():
        sys.exit(f"No pending episode called {ep_id}. Try: python run.py status")
    shutil.move(str(src), str(REVIEW / "approved" / ep_id))
    print(f"Approved {ep_id}. Upload with: python run.py upload")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    cfg = load_config()
    for stage in ("needs_fix", "pending", "approved", "uploaded"):
        (REVIEW / stage).mkdir(parents=True, exist_ok=True)
    cmd = args[0]
    if cmd == "make":
        cmd_make(cfg)
    elif cmd == "render" and len(args) == 2:
        ok, _ = build(Path(args[1]), cfg)
        sys.exit(0 if ok else 1)
    elif cmd == "status":
        cmd_status()
    elif cmd == "approve" and len(args) == 2:
        cmd_approve(args[1])
    elif cmd == "upload":
        from pipeline.upload import upload_approved
        upload_approved(cfg)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
