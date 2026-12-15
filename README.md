# LessonCatalogue

A 58-lesson curriculum that teaches kids aged 8-12 (watching with a grown-up) to
code in Roblox and Minecraft and to use AI assistants well, plus a pipeline that
turns each lesson into a video.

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
realistic mistake per lesson, and the kid catches it. That is how the series
teaches checking AI output.

The Minecraft track is pinned to Java Edition 26.4 (datapack format 129).
Re-check the pin when a new version ships.

## The video pipeline

    topics.yaml -> script (Claude API) -> checks -> video -> review/pending
                                        you watch it -> approve -> YouTube

`topics.yaml` lists the 58 lessons as the episode backlog. `make` scripts an
episode from its lesson and is told not to change the lesson's code.
Nothing is uploaded until you approve it.

### Install

1. Python 3.10+ and ffmpeg (`brew install ffmpeg`, or `winget install ffmpeg`).
2. `pip install -r requirements.txt`
3. Try it with no keys: `python run.py render episodes/rbx-safe-coins.json`
   The video lands in `review/pending/rbx-safe-coins/`.

### Commands

    python run.py make            script, check and render the next lesson
    python run.py render FILE     check and render an episode JSON you edited
    python run.py status          what is waiting where
    python run.py approve ID      you watched it and it is good
    python run.py upload          upload approved videos to YouTube

`make` needs `ANTHROPIC_API_KEY` in the environment. Never put keys in a file
in this repo; `secrets/` and `.env` are git-ignored.

### Checks before rendering

- Luau syntax, if `luau-compile` is installed (official luau-lang/luau releases
  on GitHub; set its path in `config.yaml`). Without it you get a warning and
  the code is NOT syntax-checked.
- JSON parses. Old Roblox calls (`wait`, `spawn`) are rejected.
- Banned wording: free Robux, cheating tools, links, asking for personal details.
- Every episode needs an "ask the AI" scene and a safety scene.

These catch broken code and unsafe wording. They cannot tell whether a lesson
is right; that is what the play-test and your review are for.

### Voice

Default is `tts.engine: none`: silent video with captions on screen. For a free
local voice set `engine: piper`, download a voice (`.onnx` and `.onnx.json`)
from the rhasspy/piper-voices page on Hugging Face into `voices/`, and point
`piper_model` at the `.onnx`.

### YouTube

1. Google Cloud console: create a project, enable "YouTube Data API v3", create
   an OAuth client of type "Desktop app", save it as `secrets/client_secret.json`.
2. In `config.yaml` set `made_for_kids` to true or false. Upload refuses to run
   until you do. This is a legal declaration (COPPA); read YouTube's "made for
   kids" help page before choosing.
3. `python run.py approve <id>` then `python run.py upload`. The first run opens
   your browser so you can sign in.

Videos upload as `private`. New API projects can only upload private videos
until Google audits the project, so publish from YouTube Studio at first.

### Schedule

Run `make` unattended; keep `approve` and `upload` for a person.

    # cron: draft one episode every Mon/Wed/Fri at 6:10am
    10 6 * * 1,3,5 cd /path/to/LessonCatalogue && /usr/bin/python3 run.py make >> make.log 2>&1

## What has been tested

- Tested: rendering, captions, the review queue, the wording checks, and that
  all 58 lessons load into the script generator.
- Written but never run: script generation (needs an API key), the piper voice,
  the Luau syntax check, YouTube upload.
- Not built: Instagram upload, a vertical Shorts layout, thumbnail upload.

Not affiliated with Roblox, Mojang, or Microsoft.
