# VCPH AI News Drop

The standalone home of the **Vibe Coders PH AI News Drop**: the daily AI and builder news card, the GIF experiments, the live engine, and the public archive.

[Public repository](https://github.com/vibecodersph/vcph-ai-news-drop) · [RSS feed](https://raw.githubusercontent.com/vibecodersph/vcph-ai-news-drop/main/public/feed.xml) · [JSON archive](https://raw.githubusercontent.com/vibecodersph/vcph-ai-news-drop/main/public/index.json) · [Latest drop](https://github.com/vibecodersph/vcph-ai-news-drop/blob/main/public/latest.md)

**For AI agents:** read [`AGENTS.md`](AGENTS.md), then [`llms.txt`](llms.txt). Claude Code loads [`CLAUDE.md`](CLAUDE.md), which imports the same brief.

## What it is

A five-story AI and builder news drop for Filipino developers, students, VAs and small teams. One lead story gets the poster and the opinion. Four more run down the cover. A handful of sources go in the first comment. The page's voice is a normal citizen who also happens to write a column, not a press release.

The full editorial rules, formats and gates are in [`AGENTS.md`](AGENTS.md). The measured GIF research is in [`docs/2026-11-26-gif-and-model-research.md`](docs/2026-11-26-gif-and-model-research.md).

## Read the drop

- **RSS:** <https://raw.githubusercontent.com/vibecodersph/vcph-ai-news-drop/main/public/feed.xml>
- **Machine-readable archive:** <https://raw.githubusercontent.com/vibecodersph/vcph-ai-news-drop/main/public/index.json>
- **Latest issue:** <https://github.com/vibecodersph/vcph-ai-news-drop/blob/main/public/latest.md>
- **All issues:** [`public/index.md`](public/index.md)

The archive starts at issue #124 (September 2026) and is generated from the delivered issues in the engine database. Held issues are excluded. Each issue has a Markdown page, a poster thumbnail and a JSON record with its stories and source links.

## What runs

| System | Where | Status |
|---|---|---|
| **Daily Drop engine** | [`engine/ai_news_discord.py`](engine/ai_news_discord.py) | **LIVE.** Windows task `VCPH Daily Drop`, 09:00 daily. Posts to Facebook, Discord and Telegram. |
| **Public archive** | [`public/`](public) | Generated after every drop; the 11:00 task pushes only this folder. |
| **V2 visual factory** | `C:\Users\viron\projects\vcph-drop-v2` | Dormant. Not on the daily path. |
| **Editorial workspace** | This repository | Brief, prompts, editions, inbound takes, formats and the engine. |

The engine reads secrets and state from `var/`, which is gitignored. A fresh clone creates its own `var/.env`; see [`engine/README.md`](engine/README.md).

## What runs on Viron's PC

The four Windows tasks keep their existing names and times but now point at this project:

| Task | Time | Launcher |
|---|---|---|
| `VCPH Daily Drop` | 09:00 daily | `engine\vcph_daily.bat` |
| `VCPH Daily Drop Backup` | 02:30 daily | `engine\vcph_backup.bat` |
| `VCPH Daily Drop Watchdog` | 10:10 daily | `engine\vcph_watchdog.bat` |
| `VCPH Daily Drop GitSync` | 11:00 daily | `engine\vcph_gitsync.bat` |

The scheduled 09:00 run has standing approval. New formats, manual runs, format changes and edits to the engine's output still need Viron's yes.

## Models (verified 2026-12-16)

| Job | Model |
|---|---|
| Voice, angle, caption | `deepseek-flash` (DeepSeek V4.1 Flash 1017) |
| Vision QA | `deepseek-flash` |
| Still poster | `gpt-image-2.6-sunburst` |
| GIF / sprite strip | `gpt-image-2.6-sunburst`, 768x960, six frames |
| Draft image | `gpt-image-2.6-flare` |
| Gemini fallback painter | `gemini-nano-banana-3` |
| Audio theme (optional) | `lyria-4` |

GPT Image 2.6 Sunburst was already live before this update. Nano Banana 3 is now the fallback painter and was tested on a clean poster prompt; it produced correct lettering. A switch of the primary poster model still needs an A/B against real issues. Lyria 4 is wired to an optional local theme generator; it does not touch the daily drop or publish anything. Sources, evidence and rollback: [`docs/model-pins.md`](docs/model-pins.md).

## Sources

`engine/vcph_source_registry.json` is version 2.4 (2026-12-16), with **59 sources**.

- Added Google DeepMind, Google AI Blog, Meta Newsroom, Microsoft Source AI, Cursor Changelog and ElevenLabs Blog.
- Fixed the TechCrunch AI and arXiv feed URLs.
- Removed the stale NVIDIA Developer AI tag feed; the active NVIDIA Blog remains.
- Added per-feed user agents where a publisher blocks the default one.
- The fetcher now handles gzip XML and retries a failed fetch once.
- History dedupe adds a distinctive-terms guard on top of title similarity, with tests in `engine/tests/test_history_dedupe.py`.
- The 2026-12-16 audit: **51 OK, 0 DEAD, 4 STALE, 4 skipped non-RSS**.

Full results: [`docs/feed-audit-2026-12-16.md`](docs/feed-audit-2026-12-16.md). The before state is preserved at [`docs/feed-audit-2026-12-16-before.md`](docs/feed-audit-2026-12-16-before.md).

## Run and edit

The engine instructions, environment keys and test commands are in [`engine/README.md`](engine/README.md). In short:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r engine\requirements.txt
Copy-Item engine\.env.example var\.env
```

Never commit `var/.env`, tokens or state. The daily run is automatic; a safe source audit that spends nothing is:

```powershell
$env:VCPH_SOURCE_AUDIT_ONLY = "1"
.\.venv\Scripts\python.exe engine\ai_news_discord.py
Remove-Item Env:VCPH_SOURCE_AUDIT_ONLY
```

## The three formats

1. **Still poster.** GPT Image 2.6 Sunburst draws the whole 1536x1920 card with the words baked in. Code adds the wordmark. This is what the daily engine posts.
2. **SPRITE STRIP.** An original pixel-art cast on a striped platformer stage, made as a six-frame reference-conditioned sprite strip. Guide: [`docs/format-sprite-strip.md`](docs/format-sprite-strip.md).
3. **Inbound take.** Viron drops a link, we pull the facts, find the Filipino builder angle, and make a poster or sprite strip plus caption and first comment.

## Open decisions

- **Audio.** A 41-second Lyria 4 instrumental draft was generated in `var/audio/` on Viron's PC. It is local, unapproved, unpublished and not in this repository. The next useful test is a 45-second vertical "Drop Radio" cut with the poster still, a short voiceover and this bed.
- **Poster model A/B.** Test Nano Banana 3 against GPT Image 2.6 Sunburst on two or three real issues before changing the primary.
- **The cast.** Four original characters exist. The coder girl is the proposed protagonist. They need names.
- **GIF cadence.** The sprite strip is the game lane. The still poster stays for stories that need one specific object or a number.
- **PH selection.** The source audit still admits local gadget and financing stories (Infinix HOT 70 Pro, Samsung/Home Credit, Apple Pay) even though the brief says AI and builder news only. Cross-publisher history dedupe is now covered by tests; the next decision is how strict the PH slot should be.
- **Legacy homes.** The old `vcphos` engine checkout and the private `vibecodersph/vcph-daily-drop` mirror remain as history. The live run is here.

## History

The editorial work moved out of Hermes on 2026-11-26. The live engine and its state moved out of `vcphos` and `~/.hermes` on 2026-12-16, along with the source refresh and model update. The full record is in [`docs/2026-12-16-standalone-migration.md`](docs/2026-12-16-standalone-migration.md). Old root documents are preserved at [`docs/legacy-editorial-readme-2026-11-26.md`](docs/legacy-editorial-readme-2026-11-26.md) and [`docs/legacy-agents-2026-11-26.md`](docs/legacy-agents-2026-11-26.md).
