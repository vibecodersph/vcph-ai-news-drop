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
2. **ATTRACT MODE** (the GIF). A code-drawn arcade screen: bone marquee, magenta stripes, a loading bar that becomes the story, a spinning token, and the VCPH mark composited in code. Built by `scripts/attract_mode.py` from a small copy file, 900x1125 and about 1.2 MB. This replaced the AI-animated poster, which drifted and looked weird. Guide: [`docs/format-attract-mode.md`](docs/format-attract-mode.md).
3. **Inbound take** (new). Viron drops a link. We pull the facts, find the Filipino builder angle, and make a poster or an ATTRACT MODE screen plus caption and first comment in the Page's voice.

The full reasoning, the measured limits of GIF output, and the format decision are in [`docs/2026-11-26-gif-and-model-research.md`](docs/2026-11-26-gif-and-model-research.md).

## Quick start

**Add this folder as a DSH workspace.** The project list is owned by the running app, so this folder has to be opened once: workspace switcher, open folder, `C:\Users\viron\projects\vcph-ai-news-drop`.

**Make an ATTRACT MODE GIF:**

```powershell
$py = "C:\Users\viron\projects\carousel-app\.venv\Scripts\python.exe"
& $py scripts\attract_mode.py `
    --copy editions\2026-11-27-<slug>\copy.json `
    --gif editions\2026-11-27-<slug>\poster.gif `
    --mp4 editions\2026-11-27-<slug>\poster.mp4 `
    --poster editions\2026-11-27-<slug>\poster.png
```

Copy `editions\2026-11-26-attract-mode\copy.json` as the starting point.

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
- **GIF cadence.** Recommendation: GIF when the premise is physical, still when it is a number or a verdict. Not every day.
- **Instagram.** It needs the MP4 twin; there is no direct GIF upload to the feed.
