# LessonCatalogue

## Start here: `lesson-plans/`

Shooting plans for an educational channel about **using AI for everyday things and for
making games**, filmed by the owner with his own narration and screen recordings.
47 episodes in six series: working with AI, everyday AI, browser games, Roblox,
Minecraft datapacks, and new tools to level up. Each episode folder has a `plan.md`
(what to build, the exact prompts, what to show and say, how to prove it works on
camera) and an `example/` with a working reference solution.

See [`lesson-plans/README.md`](lesson-plans/README.md) for the syllabus and how to use
a plan. Check the plans with `python tools/check_plans.py`.

## Older material: the kids' class catalogue and the auto-video pipeline

Everything below describes the original 58-lesson catalogue and the pipeline that turns
its lessons into narrated slide videos. It is kept as source material (the Roblox and
Minecraft plans are built from it) and as tooling: the uploader, captions and checks can
be reused for filmed episodes.

A 58-lesson curriculum that teaches beginners of any age (from about 8 up through
teens and young adults; younger learners with a parent or guardian) to
code in Roblox and Minecraft and to use AI assistants well, plus a pipeline that
turns each lesson into a narrated video and can upload it to YouTube on a schedule.

**Status: the lessons were written and hand-traced, not yet run in Roblox Studio
or Minecraft.** Play-test each lesson before recording. Every track file ends
with a "Verification notes" section listing what to check.

## The lessons

Start at [`catalogue/README.md`](catalogue/README.md) for the full index.

| Track | File | Lessons |
|---|---|---|
| Roblox Studio Foundations | [`catalogue/01-roblox-foundations.md`](catalogue/01-roblox-foundations.md) | rbx-01 to rbx-14 |
| Roblox Game Systems and Safety | [`catalogue/02-roblox-systems-and-safety.md`](catalogue/02-roblox-systems-and-safety.md) | safe-01 to safe-12 |
| Minecraft Java: Commands and Datapacks | [`catalogue/03-minecraft-datapacks.md`](catalogue/03-minecraft-datapacks.md) | mc-01 to mc-12 |
| AI Sidekick Skills | [`catalogue/04-ai-sidekick-skills.md`](catalogue/04-ai-sidekick-skills.md) | ai-01 to ai-10 |
| Bug Hunters | [`catalogue/05-bug-hunters.md`](catalogue/05-bug-hunters.md) | bug-01 to bug-10 |

Every lesson has the same parts: hook, one concept, what you build, exact setup,
full code, how it works, an "Ask Sprocket" AI prompt, a "Sprocket Slip", test
steps, a common mistake, a challenge, and a quiz question.

**Sprocket** is the show's robot AI sidekick. Sprocket is helpful but makes one
realistic mistake per lesson, and the viewer catches it. That is how the series
teaches checking AI output.

The Minecraft track is pinned to Java Edition 26.4 (datapack format 129).
Re-check the pin when a new version ships.

## The video pipeline

    topics.yaml -> script -> machine checks -> AI review -> render -> approve gate -> YouTube
                   (episodes/<id>.json)                     (voice, captions,       (private or
                                                             thumbnail, chapters)    scheduled)

All 58 lessons already have a script in `episodes/`, so the pipeline can check and
render every one of them without an API key. New or regenerated scripts are written
with the Claude API and told not to change the lesson's code.

### Install

1. Python 3.10+ and ffmpeg (`brew install ffmpeg`, or `winget install ffmpeg`).
2. `pip install -r requirements.txt`
3. `bash tools/install_luau.sh` (Luau compiler for the Roblox syntax check, into `tools/bin/`)
4. `bash tools/install_voice.sh` (narration voice, about 115 MB, into `voices/`)
5. Try it: `python run.py render episodes/rbx-safe-coins.json`
   The video lands in `review/pending/rbx-safe-coins/`.

### Commands

    python run.py make [--count N | --all] [--regen]   script, check and render the next topic(s)
    python run.py verify [FILE | --all] [-v]           checks only, no render
    python run.py render FILE | --all [--jobs N]       check and render episode JSON
    python run.py status [--json]                      what is waiting where
    python run.py approve ID | --all-passing           review/pending -> review/approved
    python run.py reject ID "reason"                   back to review/needs_fix with your note
    python run.py upload [--dry-run] [--limit N]       upload review/approved to YouTube
    python run.py autopilot [--count N] [--dry-run]    the whole loop, unattended

`make` reuses `episodes/<id>.json` when it exists. Writing a new script needs
`ANTHROPIC_API_KEY` in the environment. Never put keys in a file in this repo;
`secrets/` and `.env` are git-ignored.

### Checks before rendering

Every episode is compared with its catalogue lesson: each line of code on screen must
come from the lesson's code blocks, and the prompt scene should match the lesson's
"Ask Sprocket" text. Luau is compiled with `luau-compile`; old calls (`wait`, `spawn`,
`delay`) are rejected. Minecraft function files are linted and `pack.mcmeta` must match
the version pin at the top of the Minecraft track. Title, description, tags and every
scene are scanned for wording a channel with children in its audience must not publish: links, free Robux,
cheats, giveaways, requests for personal details or comments, off-platform chat, AI use
by under-age viewers without a parent or guardian. Warnings against those things ("never share your password") are
allowed. Structure is checked too (7-11 scenes, a prompt scene, a safety scene, a scene
on checking the AI's work, YouTube's length limits), and the renderer measures every
scene so nothing is clipped or too small to read.

The report lists `errors` (block rendering), `warnings`, and `unchecked` (anything a
machine could not confirm, such as a missing compiler). When an API key is present a
second, adversarial Claude pass reviews each machine-written script against its lesson.

These checks show the code is the vetted lesson's code and that it parses. They do not
run it in Roblox Studio or Minecraft; that is still what the play-test is for.

### What a render produces

`video.mp4` (1080p, narrated, captions on screen), `captions.srt`, a designed
`thumbnail.jpg`, `chapters.json` (YouTube chapters), and `meta.json`. Set
`video.shorts: true` to also get `short.mp4`, a vertical teaser under 60 seconds.

### Voice

`tts.engine: auto` uses the installed Piper voice, falls back to espeak-ng
(`bash tools/install_voice.sh --espeak`), and otherwise makes a silent video with a loud
warning. Set `tts.require_voice: true` to stop with an error instead of ever making a
silent video. Hear a line first:

    python -m pipeline.tts "Use task.wait to slow the loop." out.wav --speaker 22

The voice has 904 speakers (`tts.piper_speaker`); `tts.rate` sets the speed, and words
it says wrongly can be fixed under `tts.pronunciations`. Listen to the voice before you
publish: the default speaker was chosen by a machine measure, not by ear.

Licence: the voice (Piper en_US-libritts-high) was trained on LibriTTS, CC BY 4.0, so
the credit line in `description_footer` must stay. Do not switch to the lessac or ryan
voices for published videos; their training data is not clearly licensed for commercial use.

### YouTube (one-time setup)

1. Google Cloud console: create a project, enable "YouTube Data API v3".
2. OAuth consent screen: user type External, add yourself, set publishing status to
   "In production" (left in "Testing", the sign-in expires after 7 days).
3. Create an OAuth client of type "Desktop app"; save it as `secrets/client_secret.json`.
4. On your own computer: `python tools/youtube_auth.py`. Sign in as the channel owner.
   This writes `secrets/token.json`. Check it with `python tools/youtube_auth.py --check`.
5. In `config.yaml` set `made_for_kids` to true or false. Upload refuses to run until
   you do. This is a legal declaration (COPPA); read YouTube's "made for kids" help
   page before choosing. Optionally set `contains_synthetic_media`, `playlists`, and
   `publish: schedule`.
6. Verify your channel (phone) in YouTube Studio, or custom thumbnails are refused.
7. Try it: `python run.py upload --dry-run` (sends nothing, prints every request).

Each upload sets the title, description with chapters, tags, thumbnail, captions and the
track playlist. Uploads are resumable and never duplicated after a crash, and a run
stops cleanly when the daily API quota is spent. Videos upload as `private`; with
`publish: schedule` each gets the next free slot from `schedule:`. New API projects may
be limited to private uploads until Google audits the project, so test one scheduled
upload before relying on it.

### Autopilot (hands-off)

    python run.py autopilot [--count N] [--dry-run]

Each run takes the next topic(s), uses `episodes/<id>.json` (or writes the script with
the Claude API), runs the checks and the AI review, renders, and applies the approve
gate. Episodes that pass are uploaded and their topic is marked done. Anything else
waits in `review/pending/<id>/` with a `gate.json` that says exactly why, and the run
summary (`review/runs/<time>.json`) lists it under "Needs a human".

To go fully hands-off:

1. Do the YouTube setup above.
2. In GitHub: Settings > Secrets and variables > Actions, add `ANTHROPIC_API_KEY`,
   `YOUTUBE_TOKEN_JSON` (output of `python tools/youtube_auth.py --show`) and
   `YOUTUBE_CLIENT_SECRET_JSON`.
3. Run the "Autopilot" workflow by hand with dry_run ticked, download the artifact,
   and watch and listen to a video.
4. In `config.yaml` set `autopilot.auto_approve: true`, and decide what to list in
   `autopilot.allow_unchecked` (things a machine could not confirm, such as "mcfunction").
5. The workflow (`.github/workflows/autopilot.yml`) then runs Mon/Wed/Fri. A red run
   means something needs you: read the summary, then `python run.py approve ID`, or
   `python run.py reject ID "why"` and fix `episodes/<id>.json`.

Auto-approved means "passed the machine checks". The pipeline does not run any lesson in
Roblox Studio or Minecraft and never says it did. Still a human decision: `made_for_kids`,
the synthetic-media declaration, making videos public, what to allow unchecked, and
play-testing the lessons.

Without GitHub, the same thing from cron:

    10 6 * * 1,3,5 cd /path/to/LessonCatalogue && /usr/bin/python3 run.py autopilot >> autopilot.log 2>&1

## What has been tested

- Tested here: the checks on all 59 scripts, rendering with the Piper voice, captions,
  thumbnails, chapters, Shorts, the review queue, the approve gate, and the uploader
  against a fake YouTube service (`python -m pytest tests`).
- Written but never run for real: script generation and AI review (need an API key),
  YouTube sign-in and upload, the GitHub Actions workflows.
- Not confirmed by a person: how the voice sounds, and every lesson's behaviour in
  Roblox Studio or Minecraft.
- Not built: Instagram upload.

Not affiliated with Roblox, Mojang, or Microsoft.
