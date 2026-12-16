# VCPH AI News Drop

The dedicated studio for the **Vibe Coders PH AI News Drop**: the daily AI card, the GIF version of it, and the ad-hoc drops where Viron sends a YouTube link or an article and we turn it into the Page's own take.

Moved here on **2026-11-26** because the work used to run through Hermes. DeepSeek Harness is the home now. The tooling inside is the same DeepSeek models, plus GPT Image 2.6 for the pictures.

## What runs today (read this before touching anything)

| System | Where | Status on 2026-11-26 |
|---|---|---|
| **Daily Drop engine** | `C:\Users\viron\projects\vcphos` | **LIVE.** Windows task `VCPH Daily Drop`, 09:00 daily. Issue 200 posted 2026-11-26 09:03 to Facebook, Discord, Telegram. Do not edit the script during a run. |
| **V2 visual factory** | `C:\Users\viron\projects\vcph-drop-v2` | Dormant. Queue exhausted; last ledger entry 2026-10-15. Task `VCPH-Drop-V2-Queue` still wakes at 11:00, 14:30, 18:30 and finds nothing. |
| **This workspace** | `C:\Users\viron\projects\vcph-ai-news-drop` | The editorial and production home: docs, prompts, drops, GIF work, new formats. Nothing here posts by itself. |

Secrets stay in `C:\Users\viron\.hermes\.env` until the Hermes paths are retired. Never print a key.

## The three formats

1. **Still poster** (the proven one). GPT Image 2.6 Sunburst draws the whole 1536x1920 card, words baked in. Code adds only the wordmark. This is what the daily engine posts.
2. **SPRITE STRIP** (the GIF). An original pixel-art game cast, four characters on a striped platformer stage. The coder girl runs in place as a six-frame native GPT Image 2.6 sprite strip, conditioned on her concept art so the face and jacket survive. Guide: [`docs/format-sprite-strip.md`](docs/format-sprite-strip.md).
3. **Inbound take** (new). Viron drops a link. We pull the facts, find the Filipino builder angle, and make a poster or a sprite strip plus caption and first comment in the Page's voice.

The full reasoning, the measured limits of GIF output, and the format decision are in [`docs/2026-11-26-gif-and-model-research.md`](docs/2026-11-26-gif-and-model-research.md).

## Quick start

**Add this folder as a DSH workspace.** The project list is owned by the running app, so this folder has to be opened once: workspace switcher, open folder, `C:\Users\viron\projects\vcph-ai-news-drop`.

**Make a SPRITE STRIP GIF:**

1. Generate or reuse a character concept sheet (`editions\2026-11-26-coder-run\cast.png`).
2. Crop one character.
3. Send it to `POST /v1/images/edits` with `model=gpt-image-2.6-sunburst`, `size=768x960`, `quality=high`, `output_format=gif`, `frame_count=6`, plus the strip prompt in `editions\2026-11-26-coder-run\prompt.md`.
4. Check the loop, fix any drifted stripe colour, then stamp the wordmark:

```powershell
$py = "C:\Users\viron\projects\carousel-app\.venv\Scripts\python.exe"
& $py scripts\gif_loop.py --gif raw.gif --out poster.gif `
    --logo assets\vibecodersph_logo.png --logo-mode light --logo-width 0.26 `
    --no-colour-match --no-close --mp4 poster.mp4 --repeat 4
```

**Make a still poster:** load the `deadpan-poster` skill and follow it. Model pin is `gpt-image-2.6-sunburst`.

## Model pins

`deepseek-flash` (DeepSeek V4.1 Flash, 2026-10-17) for voice and vision QA. `gpt-image-2.6-sunburst` for pictures. `gpt-image-2.6-flare` when speed matters more than detail. Details and rollback: [`docs/model-pins.md`](docs/model-pins.md).

## Layout

```
AGENTS.md            operating brief every agent reads first
README.md            this file
assets/              VCPH wordmark
docs/                research, model pins, format decisions
editions/            one folder per drop: prompt, poster, gif, caption, sources
inbound/             the links Viron drops, one file each
scripts/             gif_loop.py and future tools
```

## Open decisions

- **Which engine owns the daily slot.** The Hermes-era `vcphos` task and `~/.hermes` state are still the production path. Moving the run itself into DSH is a separate, bigger job than moving the workspace.
- **The cast.** Four original characters exist. The coder girl is the proposed protagonist. They need names, and a decision on who leads the drop.
- **GIF cadence.** The sprite strip is the game lane. The still poster stays for stories that need one specific object or a number.
- **Instagram.** It needs the MP4 twin; there is no direct GIF upload to the feed.
