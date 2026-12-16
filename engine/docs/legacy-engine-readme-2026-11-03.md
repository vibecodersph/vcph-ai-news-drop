# VCPH Daily Drop — Windows 11 PC Setup (native, no WSL)

Runs the same production pipeline that lived on the Hostinger VPS (now retired).
Target: **Windows 11 + Git for Windows (Git Bash) + Python 3.11**. The pipeline
only needs `curl` from the shell (both ships with Git for Windows), so no WSL
or VM is required. Scheduling uses Windows Task Scheduler (most reliable always-on).

## Prerequisites (one time)

1. Git for Windows (`https://git-scm.com/download/win`) — provides `bash`, `curl`, `cp`.
2. Python 3.11 from python.org (check "Add to PATH").
3. Pillow for the legacy compositor / brand lock:
   ```bash
   python -m pip install pillow
   ```
   (or use the repo venv: `python -m venv .venv && .venv/Scripts/python -m pip install pillow`)

## Install the pipeline

```bash
git clone https://github.com/vibecodersph/vcph-daily-drop.git
cd vcph-daily-drop
mkdir -p ~/.hermes/state ~/.hermes/logs ~/.hermes/assets
```
The script expects its state at `C:\Users\<you>\.hermes\` (same layout as the VPS):
`state/vcph_posted_content.sqlite3`, `logs/`, and `assets/vibecodersph_logo.png`
(copy the logo from the Mac package folder).

## Secrets

1. Copy your `daily-drop.env` (from the Mac package folder) to
   `C:\Users\<you>\.hermes\.env` (LF endings, `KEY=value` lines).
2. See `.env.example` in this repo for the full key list, including the
   **DeepSeek vision QA** settings (`VCPH_QA_BASE_URL=https://api.deepseek.com`,
   `VCPH_QA_MODEL=deepseek-flash`). Do not commit the env file.

## Scheduling (Windows Task Scheduler, survives reboot)

Create these tasks (`taskschd.msc` → Create Task, or `schtasks /create`):

**1. Daily Drop — 09:00 daily**
- Program: `C:\Program Files\Git\bin\bash.exe`
- Arguments: `-lc "C:/Users/<you>/projects/vcph-daily-drop/vcph_run_local.sh >> ~/.hermes/logs/daily-drop.log 2>&1"`
- Run only when user is logged on (desktop box), start on battery disabled.

**2. Watchdog — 10:10 daily**
- Program: `C:\Program Files\Git\bin\bash.exe`
- Arguments: `-lc "/c/Users/<you>/projects/vcph-daily-drop/vcph_watchdog.sh >> ~/.hermes/logs/watchdog.log 2>&1"`

**3. Backup — 02:30 daily**
- Arguments: `-lc "/c/Users/<you>/projects/vcph-daily-drop/vcph_backup_db.sh >> ~/.hermes/logs/backup.log 2>&1"`

**4. Git sync — 11:00 daily**
- Arguments: `-lc "/c/Users/<you>/projects/vcph-daily-drop/vcph_git_sync.sh >> ~/.hermes/logs/git-sync.log 2>&1"`

## Verify once (manual tests)

```bash
# 1. No-secrets smoke test: feed collection + selection only, no API spend, no posting.
cd ~/projects/vcph-daily-drop
VCPH_SOURCE_AUDIT_ONLY=1 python ai_news_discord.py

# 2. Full run (needs the env file). Watch for:
#    Posted poster to Telegram (status 200, photo verified)
#    Posted poster to Discord (HTTP 200, attachment verified)
#    [facebook] publish/comment helper completed ... "published"
```

## Model pins (verified 2026-11-03)

| Role | Env var | Current id | Why |
|---|---|---|---|
| Voice rewrite | `VCPH_VOICE_MODEL` | `deepseek-flash` | DeepSeek-V4.1-Flash-1017 (2026-10-17); no newer official release |
| Cover visual QA | `VCPH_QA_MODEL` | `deepseek-flash` | the only DeepSeek model with vision; `deepseek-v4-pro` cannot see images |
| Cover image | `VCPH_IMAGE_MODEL` | `gpt-image-2.6-sunburst` | top GPT Image 2.6 tier (updated 2026-11-26; was 2.5-sunburst) |
| Cover quality | `VCPH_IMAGE_QUALITY` | `high` | `low|medium|high|xhigh|max` (2.5+ adds xhigh/max) |

Both ids were checked against the providers' live model lists on 2026-11-03;
sources are in `docs/model-research-2026-11-03.md`. Sunburst generated a
1536x1920 cover in 34s and passed the visual QA gate in a same-prompt test.

**2026-11-26 update:** the image pin moved to `gpt-image-2.6-sunburst` (Images
2.6, released 2026-11-04). The request shape is unchanged (`size 1536x1920`,
`quality high`, `output_format jpeg`, `n 1`), verified with a live call that
returned crisp lettering in 29s. Rollback is one line in `~/.hermes/.env`:
`VCPH_IMAGE_MODEL=gpt-image-2.5-sunburst`. DeepSeek needs no change; there is
no newer model than V4.1-Flash-1017 on the API (checked 2026-11-26).

Rollback is env-only and takes effect on the next 09:00 run: set
`VCPH_IMAGE_MODEL=gpt-image-2.5-flare` (previous) in `~/.hermes/.env`. Use a
dated snapshot (`gpt-image-2.5-sunburst-2026-09-08`) only when output must be
reproducible; the floating alias follows provider updates.

## Facebook caption shape v3 (2026-11-03)

Captions are shaped deterministically in `build_facebook_followup_message`:

1. **Hook first, no brand and no date.** The first visible line is a single
   sentence built on the most surprising concrete fact of story #1. The old
   `🌀 The Daily Drop, <date>` marquee used to sit above the hook; it now lives in
   a closing signature line, so the two lines Facebook shows before "See more"
   carry the hook, not the date.
2. **A take, not a list.** One point-of-view paragraph (two in essay mode) on why
   the story matters to a Filipino builder.
3. `Also in the drop: …` names stories 2-5 in one semicolon run.
4. `Sagot sa comments: <question>?`, answerable in three words.
5. Signature: `🌀 The Daily Drop · <Mon D> · Sources in the first comment.`
6. Up to 5 hashtags, always last.

Mode switch: `VCPH_CAPTION_MODE=punchy` (default, ~650-char brief) or `essay`
(~1000-char brief, two-paragraph take). The voice model writes the copy;
`_shape_facebook_caption` enforces the six-block shape (models do not reliably
produce blank-line paragraph breaks) and `_fit_facebook_caption` trims runaway
captions to `VCPH_FB_CAPTION_MAX_CHARS`. Deterministic tests:
`python tests/test_caption_shape.py`.

## Cover concept: scroll-stopper (2026-11-03)

The cover brief now treats the hero image as the scroll-stopper, not an
editorial illustration: one deadpan-absurd but literally true premise about
story #1, literalized at impossible scale or as one human reaction, readable in
under a second at phone-thumbnail size. The composition instruction keeps the
bottom 28% and left 45% visually calm because the hero line, deck, and lower
story list sit there, and it forbids text inside the artwork. Sample covers from
the same stories: `TV that ate the wall` (a 115-inch panel swallowing a modest
Filipino living room).

## Visual QA retries (2026-11-03)

Visual QA stays advisory (a failed cover still posts), but it now regenerates
before delivery: `VCPH_COVER_QA_MAX_RETRIES=2` in `~/.hermes/.env` enables up to
two retries. The first retry keeps the story's art direction and adds the QA
correction directive; the last retry forces the safe fallback style. Provider
outages (`qa_api_error`, empty response, missing key) are retried once and then
treated as "no verdict", not as a cover failure, so a QA outage cannot force a
needless regeneration. `VCPH_DISABLE_QA_REGEN=1` disables regeneration per run.
Hard content holds also now gate Facebook: before 2026-11-03 a held issue
(#150) still auto-published to FB.

## AI-slop QA (2026-11-03)

The QA rubric had no checks for the two most common "AI slop" tells, so a cover
with invented Apple-logo boxes and a teacher posed against a laptop lid passed.
Added to `build_cover_qa_rubric` (all fail the gate):

- `fake_product_branding`: invented/mangled logos, wordmarks, labels or branded
  retail packaging. Real brand packaging must never be rendered.
- `prop_orientation_incoherent`: someone facing a laptop lid, typing on a closed
  device, or holding a screen away from themselves.
- `uncanny_object_stack`: rows/piles/grids of identical objects; warehouse
  repetition used as a visual shortcut.
- `uncanny_ai_texture`: rubbery plastic skin, melted or merged materials,
  over-glossy stock-photo perfection, uncanny repetition.

The cover prompt now carries a PROP AND PERSON PHYSICS block: screen faces the
person using it (3/4 rear view preferred), one or two real props, plain
unbranded cardboard only, branded devices rendered as generic hardware, and
scale is literalized with composition instead of repeated units. The retry
correction block gained BRANDING / PROP PHYSICS / MATERIAL AND REPETITION repair
directives for these codes.

Vision QA reliability: the DeepSeek vision call takes 11-51s and was hitting the
old 60s curl timeout, producing fake `qa_api_error` results. Timeout is now 120s
(curl) / 130s (subprocess), `VCPH_QA_REASONING_EFFORT=high` (was `max`), and an
empty response logs its curl exit code and stderr instead of a blind error.
Verified on the slop cover: flagged `fake_product_branding`,
`uncanny_object_stack`, `uncanny_ai_texture`; the corrected cover passes.

## News sourcing (2026-11-03)

Registry v2.3: 54 sources, 49 OK / 0 dead / 1 quiet (Together AI blog). Run the
audit any time (weekly is recommended; feed rot is the slow failure mode behind a
weak PH pool):

```bash
python vcph_feed_audit.py --max-age-hours 120 --md docs/feed-audit-2026-11-03.md
```

What changed and why:

- **Pruned 12 dead/stale/duplicate feeds**: BusinessMirror (403 on every run),
  VentureBeat AI (429 on every run), arXiv cs.AI (empty feed), Google DeepMind
  RSS (broken XML), Qwen Blog (moved, 406 days stale), Cloudflare AI, GitHub AI&ML
  and Replicate (stale), duplicate Hugging Face and Inquirer entries.
- **Added**: Wired AI, arXiv cs.LG, and PH discovery: Gadget Pilipinas,
  NoypiGeeks, Tech Pilipinas, plus Google News searches (AI Pilipinas, AI
  Philippines, PH AI policy, PH AI jobs, PH tech, Maya AI PH, AI BPO PH).
- **Google News handling**: the real publisher is parsed from `<source>` or the
  ` - Publisher` title suffix, so the links comment credits the actual outlet
  (Manila Bulletin, Rappler, ...) instead of the query label, and the same story
  seen via a publisher feed and a discovery query dedupes. Queries use
  `when:7d` / `when:14d` so they cannot quietly fill the pool with old results.
- **PH-first, not PH-only**: lead scoring gives a fresh PH story +25, and PH keeps
  2 slots. A PH story must now come from a PH publisher, name a PH keyword in the
  title, and hit an AI/concrete-tech signal. Utility company names alone no longer
  qualify (a Meralco media-literacy launch used to take a slot).
- **Scoring fixes**: arXiv research no longer gets the model-launch bonus (every
  paper's "Announce Type: new" was faking a launch verb, and any Qwen mention in
  an abstract was +60), and word-boundary matching stops "apple" matching
  "Rappler" / "meta" matching "metadata". Cross-publisher duplicate titles are one
  story (the Apple/DepEd story arrived from 7 outlets).
- **PH lead example**: in the 2026-11-03 dry run the hero became "Apple is sending
  170,000 MacBooks to Filipino public school teachers" (PHP publisher, local
  stakes) with OpenAI, VSTECS, Squarespace and Astra/Qwen still in the drop.
- **Cover brief LOCAL GROUNDING**: when story #1 is Philippine-based, the hero
  scene sits in one understated local setting (public school classroom, condo,
  barangay office) with at most one small detail, and the prompt forbids flags,
  signage, tourism-poster styling and stereotyping. Global stories stay neutral.

## What's what

| File | Role |
|---|---|
| `ai_news_discord.py` | The whole pipeline: 54 registry sources, DeepSeek V4.1-Flash voice rewrite, GPT Image 2.5 Sunburst cover (rotating art styles), DeepSeek vision QA gate, delivery to Telegram + Discord + Facebook |
| `vcph_source_registry.json` | Feeds list v2.3 with tier/verify metadata, PH publisher + Google News discovery |
| `vcph_feed_audit.py` | Read-only feed health audit (dead/stale/duplicate detection, JSON + markdown report) |
| `vcph_facebook_publish_latest.py` | FB page post + links comment helper |
| `vcph_run_local.sh` | Local launcher: loads `~/.hermes/.env`, runs the pipeline, logs |
| `vcph_watchdog.sh` | Alerts your Telegram if the gateway/issue/delivery/API key breaks |
| `vcph_backup_db.sh` | Daily SQLite archive backup |
| `vcph_git_sync.sh` | Auto-push of script changes to GitHub |
| `.env.example` | Local secrets checklist (names only) |

## Notes

- The visual QA gate is provider-configurable: OpenAI by default, Gemini via
  `VCPH_QA_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`,
  or DeepSeek vision via `VCPH_QA_BASE_URL=https://api.deepseek.com` +
  `VCPH_QA_MODEL=deepseek-flash`. DeepSeek vision is the cheapest option and
  only works on `deepseek-flash`; `deepseek-v4-pro` silently ignores images.
- DeepSeek model ids: the API accepts only `deepseek-flash` (currently
  DeepSeek-V4.1-Flash-1017, release 2026-10-17) and `deepseek-v4-pro`. Dated ids
  such as `deepseek-v4-flash-1017` are rejected with an invalid-request error.
  Optional thinking budget per call: `VCPH_VOICE_REASONING_EFFORT` and
  `VCPH_QA_REASONING_EFFORT` (`low|medium|high|max`, unset = API default high).
- The retired VPS git history is fully mirrored in this repo.
- Key rotation ledger: `KEY_ROTATION.md`.
