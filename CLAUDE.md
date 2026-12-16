# Working in this repo

The product is `lesson-plans/`: shooting plans for an educational channel about using
AI for everyday things and for making games. The owner films them himself (his own
narration and screen recordings). Audience: teens and adults who want to learn to code
and make things with AI. Not directed at children. Start with `lesson-plans/README.md`
(rules and syllabus) and `lesson-plans/TEMPLATE.md` (the exact plan format).

- Every plan has a working `example/`. Run it; record exactly what was run under
  "Verification status". Check all plans with `python tools/check_plans.py`.
- The presenter wants to learn too: "New to you?" in each plan must really teach.
- No web addresses in plans, no AI product names, prices or model names, no secrets,
  original games only.

Older material, kept as source and tooling: `catalogue/` (58 short lessons from the
owner's kids' classes; the Roblox and Minecraft plans are built from them), `episodes/`
and `pipeline/` (`run.py`: an auto-video pipeline with checks, voice, renderer and a
YouTube uploader). The rules below apply to that material.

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
