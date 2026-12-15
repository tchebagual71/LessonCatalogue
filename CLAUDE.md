# Working in this repo

Beginners' coding curriculum in `catalogue/` (audience: about age 8 up through teens
and young adults; write so a 9-year-old can follow and a 19-year-old is not talked
down to; say "you", not "kids" or "grown-up"), and a Python pipeline that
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
- Safety (children are in the audience): no links in lessons, no asking viewers for
  personal details, no free-Robux or cheat-tool content. AI tools have age limits:
  anyone under the limit uses one with a parent or guardian, on their account.
- Never commit keys. `secrets/` and `.env` are ignored.
- Smoke test: `python run.py render episodes/rbx-safe-coins.json`
- Tests: `python -m pytest tests -q` and `python run.py verify --all`. Episode code
  must be the lesson's code verbatim; fix the lesson first, then the episode.
