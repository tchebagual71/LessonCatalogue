# Working in this repo

Kids' coding curriculum (ages 8-12) in `catalogue/`, and a Python pipeline that
turns lessons into videos (`run.py`, `pipeline/`).

- Lessons are the product. Correct, workable code matters more than volume.
- Lesson headings must stay in the form `## <id>: Title` (for example
  `## rbx-06: The Speed Pad`); `pipeline/generate.py` finds lessons by that heading.
  Keep the `###` parts in the same order in every lesson.
- When a lesson is added, renamed, or removed, update `topics.yaml` and
  `catalogue/README.md` to match.
- Roblox code is current Luau: `task.wait`, never `wait`/`spawn`. Minecraft is
  Java Edition, pinned to the version stated at the top of the Minecraft track.
- Do not mark a lesson as tested unless it was run in Roblox Studio or Minecraft.
  Record what was and was not confirmed in that track's "Verification notes".
- Kid safety: no links in lessons, no asking viewers for personal details, no
  free-Robux or cheat-tool content, AI use always with a grown-up.
- Never commit keys. `secrets/` and `.env` are ignored.
- Smoke test: `python run.py render episodes/rbx-safe-coins.json`
- Tests: `python -m pytest tests -q` and `python run.py verify --all`. Episode code
  must be the lesson's code verbatim; fix the lesson first, then the episode.
