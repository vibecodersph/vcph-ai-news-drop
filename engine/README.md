# VCPH Daily Drop Engine

The production engine for the Vibe Coders PH AI News Drop. It fetches the source registry, selects five stories, rewrites them in the VCPH voice, generates a 1536x1920 poster, runs visual QA, delivers to Facebook, Discord and Telegram, and archives the issue. A machine-readable public archive is exported to [`../public`](../public).

The canonical agent brief is [`../AGENTS.md`](../AGENTS.md). The project-level overview is [`../README.md`](../README.md).

## What runs on this PC

| Job | How | When |
|---|---|---|
| Daily drop | `engine\vcph_daily.bat` | Windows task `VCPH Daily Drop`, 09:00 daily |
| Database backup | `engine\vcph_backup.bat` | `VCPH Daily Drop Backup`, 02:30 daily |
| Watchdog | `engine\vcph_watchdog.bat` | `VCPH Daily Drop Watchdog`, 10:10 daily |
| Public feed sync | `engine\vcph_gitsync.bat` | `VCPH Daily Drop GitSync`, 11:00 daily |

Runtime state and secrets live in [`../var`](../var) (gitignored):

```
var/
  .env                          real secrets, never commit
  state/vcph_posted_content.sqlite3
  state/vcph_issues/            per-issue poster and Facebook report
  state/vcph_issue_number.txt
  state/backups/                30 days of SQLite backups
  logs/                         daily-drop.log, watchdog.log, backup.log, git-sync.log
```

The old Hermes state is retired for this engine. Three compatibility links stay because other projects still read the daily drop's reports:

- `.hermes/state/vcph_issues` is a directory junction to `var/state/vcph_issues`, so the Reel runners can count the Daily Drop card.
- `.hermes/state/vcph_posted_content.sqlite3` and `.hermes/state/vcph_issue_number.txt` are hard links to the new files.

Remove those links only after those consumers are moved to the new path.

## Fresh setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r engine\requirements.txt
Copy-Item engine\.env.example var\.env
```

Fill `var\.env` with the real keys. Never print, copy into a chat, or commit that file.

A safe feed check that fetches and ranks sources without calling the voice or image models and without posting:

```powershell
$env:VCPH_SOURCE_AUDIT_ONLY = "1"
.\.venv\Scripts\python.exe engine\ai_news_discord.py
Remove-Item Env:VCPH_SOURCE_AUDIT_ONLY
```

A full manual run posts to the configured channels. Use the Windows task when the scheduled run is due.

## Model pins (verified against live provider model lists on 2026-12-16)

| Job | Provider id | Why |
|---|---|---|
| Voice, angle, caption | `deepseek-flash` | DeepSeek V4.1 Flash 1017. Best Taglish register of the two DeepSeek ids. |
| Vision QA on posters | `deepseek-flash` | The only DeepSeek model that reads images. |
| Still poster | `gpt-image-2.6-sunburst` | Highest detail, baked typography, 1536x1920. |
| GIF / sprite strip | `gpt-image-2.6-sunburst` | Native animated GIF; 768x960, six frames. |
| Draft image | `gpt-image-2.6-flare` | Faster and cheaper for testing a premise. |
| Fallback poster painter | `gemini-nano-banana-3` | Used when the OpenAI image call fails. Nano Banana 3 can also produce layered SVG with editable text, which is a future poster format. |
| Audio theme (optional) | `lyria-4` | 45 seconds to 5 minutes, 48 kHz stereo. Draft output stays in `var/audio/`. |

Full notes and sources: [`../docs/model-pins.md`](../docs/model-pins.md). Production reads these pins from `var\.env`; the no-env fallbacks in the code are documented in `ai_news_discord.py`.

## RSS sources

`vcph_source_registry.json` is version 2.4 (2026-12-16), 59 sources. It covers first-party lab feeds, builder/operator feeds, Philippine tech and policy, global AI media, and the daily tool/job slot.

Audit feed health any time:

```powershell
.\.venv\Scripts\python.exe engine\vcph_feed_audit.py --max-age-hours 168 --md docs\feed-audit-YYYY-MM-DD.md
```

A DEAD result means no items were parsed. STALE means the newest item is older than the window. Neither one by itself means the source should be removed; review the URL and the publisher first.

## Public archive

```powershell
.\.venv\Scripts\python.exe engine\vcph_export_public.py
```

This writes:

- `public/feed.xml`, the RSS feed
- `public/index.json` and `public/latest.json`, machine-readable issue data
- `public/issues/issue-N.md`, one Markdown page per delivered issue
- `public/images/issue-N.jpg`, a 1080-wide poster thumbnail

The export excludes held issues, QA notes, local paths, receipts and secrets. The 11:00 task runs the export and pushes only `public/`.

## Audio theme (optional, no posting)

```powershell
.\.venv\Scripts\python.exe engine\vcph_audio_theme.py
```

This calls Lyria 4 through the Gemini Interactions API and writes a 45-second instrumental draft to `var/audio/`. It is not part of the daily drop. No audio is published until it is reviewed and approved.

## Tests

```powershell
.\.venv\Scripts\python.exe -m py_compile engine\ai_news_discord.py engine\vcph_export_public.py engine\vcph_audio_theme.py
.\.venv\Scripts\python.exe engine\tests\test_caption_shape.py
.\.venv\Scripts\python.exe engine\tests\test_history_dedupe.py
```

## Files

| File | Role |
|---|---|
| `ai_news_discord.py` | Source collection, scoring, voice rewrite, cover render, QA, delivery and archive |
| `vcph_source_registry.json` | Feed registry v2.4 |
| `vcph_feed_audit.py` | Read-only feed health audit |
| `vcph_env.py` | Project paths and env loading |
| `vcph_export_public.py` | Public archive export |
| `vcph_audio_theme.py` | Lyria 4 instrumental draft generator |
| `vcph_backup.py` | SQLite backup and retention |
| `vcph_watchdog.py` | Daily issue and provider health check |
| `vcph_gitsync.py` | Public archive export, commit and push |
| `vcph_facebook_publish_latest.py` | Facebook page post and source comment |
| `vcph_redeliver_issue.py` | Re-deliver an archived issue to Telegram and Discord |
| `vcph_watch_recover.py` | Manual DeepSeek recovery watcher |
| `voice/vibecodersph-voice.md` | Vendored VCPH voice guide |
| `tests/test_caption_shape.py` | Deterministic caption-shape tests |

## History

This engine lived in `C:\Users\viron\projects\vcphos` through 2026-12-15, with state under `C:\Users\viron\.hermes`. It was brought into this project on 2026-12-16 so the whole AI News Drop could be read, run and edited from one standalone repository. The previous engine README is preserved at [`docs/legacy-engine-readme-2026-11-03.md`](docs/legacy-engine-readme-2026-11-03.md).
