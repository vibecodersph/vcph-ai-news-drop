# 2026-12-16: the AI News Drop becomes its own project

This is the record of the move, the source and model audit, and the next things worth fixing.

## What was wrong before

- The editorial workspace `vcph-ai-news-drop` existed, but it had no git remote and no second-brain project note. The engine still ran from `C:\Users\viron\projects\vcphos`, and its secrets and state still lived under `C:\Users\viron\.hermes`.
- The daily task ran the Hermes-era batch file, the watchdog and backup scripts pointed at Hermes state, and the old GitSync pushed engine code to the private `vibecodersph/vcph-daily-drop` repository. Nothing public exposed the drops themselves.
- The RSS registry v2.3 had three dead feeds: TechCrunch AI (403), arXiv cs.CL and arXiv cs.LG (403). It had no official Google DeepMind or Google AI source, and it masked the Qwen Research URL as `code=***`.
- GPT Image 2.6 Sunburst was already the production pin. Nano Banana 3 and Lyria 4 were available on the live APIs but unused. The Gemini fallback was still set to Nano Banana 2.1.
- The engine did not handle gzip-compressed XML. Google DeepMind's feed sometimes returned gzip, which produced "not well-formed" warnings and could drop a first-party source for a run.

## What changed

### One project

- The engine was copied from the current `vcphos` working tree into [`../engine/`](../engine). The old private repository history was intentionally not published.
- Runtime secrets and state now live in `var/`: `.env`, the SQLite archive, issue posters, issue counter, receipts and logs.
- No executable engine file references `~/.hermes`. The old shell launchers were replaced with Python helpers and Windows batch wrappers.
- Three compatibility links preserve other projects that still read the Daily Drop's reports:
  - `.hermes/state/vcph_issues` is a directory junction to `var/state/vcph_issues`.
  - `.hermes/state/vcph_posted_content.sqlite3` is a hard link to the new database.
  - `.hermes/state/vcph_issue_number.txt` is a hard link to the new issue counter.
- The four existing tasks keep their names and times and now call the new launchers: Daily Drop at 09:00, Backup at 02:30, Watchdog at 10:10, and GitSync at 11:00.
- The public GitSync task changed purpose. It now runs the public export and commits only `public/`. It no longer auto-commits engine or editorial work.
- The 09:00 window is still protected. No engine code was changed during a run.

### Public access

- The repository is public at <https://github.com/vibecodersph/vcph-ai-news-drop>.
- [`public/feed.xml`](../public/feed.xml) is the RSS feed. [`public/index.json`](../public/index.json) is the machine-readable archive. [`public/latest.md`](../public/latest.md) is the latest issue.
- The first export covered **92 delivered issues**, issues #124 to #216. One held issue was excluded. The archive contains issue pages, 1080-wide poster thumbnails, the RSS feed and JSON.
- The export never includes QA notes, local paths, delivery receipts, secrets or held issues.
- Agents have three entry points: [`AGENTS.md`](../AGENTS.md), [`llms.txt`](../llms.txt), and [`CLAUDE.md`](../CLAUDE.md) for Claude Code.

### Sources: v2.3 to v2.4

| Change | Detail |
|---|---|
| Fixed | TechCrunch AI now uses the working tag feed. arXiv cs.CL and cs.LG now use `rss.arxiv.org`. The Qwen Research URL is no longer masked. |
| Removed | NVIDIA Developer AI, whose tagged feed had gone stale. NVIDIA Blog remains. |
| Added | Google DeepMind, Google AI Blog, Meta Newsroom, Microsoft Source AI, Cursor Changelog, ElevenLabs Blog. |
| User agents | Per-feed user agents for TechCrunch AI, Microsoft Source AI, Cursor Changelog and Fintech News Philippines. |
| Fetcher | Gzip decoding for XML, JSON and HTML responses, plus one retry for a failed fetch. |

Feed audit on 2026-12-16:

| State | Registry | Sources | OK | DEAD | STALE | Skipped non-RSS |
|---|---|---|---|---|---|---|
| Before | v2.3 | 54 | 44 | 3 | 3 | 4 |
| After | v2.4 | 59 | 51 | 0 | 4 | 4 |

The four slow feeds are Together AI Blog, Import AI, Microsoft Source AI and Cursor Changelog. Slow is not dead. The four skipped sources are the Qwen JSON API, Qwen HF models, and the Anthropic and Mistral sitemaps; the engine still uses them through its own collectors.

The source audit now selects Google's Lyria 4 story as the lead, so the new first-party coverage is already working. The full audit is in [`feed-audit-2026-12-16.md`](feed-audit-2026-12-16.md), with the previous state in [`feed-audit-2026-12-16-before.md`](feed-audit-2026-12-16-before.md).

### Models verified live

- OpenAI exposed 94 model ids. GPT Image 2.6 Sunburst and Flare were present, as were GPT-6.3 Astra and the newer text and audio families.
- Gemini exposed 50 model ids, including `gemini-nano-banana-3`, `lyria-4`, the Gemini 4 family and the newer TTS and Omni models.
- DeepSeek exposed exactly two ids: `deepseek-flash` and `deepseek-v4-pro`. The voice and QA pins did not move because there is nothing newer to move to.

One live Nano Banana 3 call produced a correct 1536x1920 test poster with clean lettering. One live Lyria 4 call produced a 40.896-second, 48 kHz stereo MP3 at about 193 kbps. Both are kept in local `var/` only; they are not in the public repo. Details and citations: [`model-pins.md`](model-pins.md).

## Judgment calls

- **Keep GPT Image 2.6 Sunburst as the primary poster model.** It is already battle-tested on the Daily Drop's baked typography. Nano Banana 3's layered SVG with live editable text is promising, but a switch should follow a real-issue A/B, not a synthetic test.
- **Use Nano Banana 3 as the automatic fallback now.** The previous fallback was Nano Banana 2.1. The fallback path now defaults to 3 in code and in `var/.env`.
- **Use Lyria 4 without wiring it into the daily run.** The daily drop has no audio surface today. The optional generator writes a draft theme locally; it does not post. The next format experiment is a 45-second vertical "Drop Radio" cut with the poster still, a short voiceover, and the theme.
- **Keep the public data separate from the posts.** The archive exports delivered issues only and mirrors content that is already public. It does not add a new editorial approval step.

## Open items and next improvements

1. **Cross-publisher repeats: fixed.** The first source audit allowed a Newsbytes rewrite of the Samsung/Home Credit story that was already in issue #216. The history filter now also checks a distinctive-terms guard (three shared terms plus a similarity floor) after the title checks. A stopword layer excludes ordinary verbs and prepositions. The result skips the Samsung, Acer Predator, Asiatel and Visa repeats while no longer skipping the unrelated Google, Codex and ModelScope pairs found in the first live test. Seven tests cover both true repeats and lookalikes.
2. **Tech Pilipinas intermittently returns malformed XML.** The audit still saw 100 items, while the source audit logged a parse warning twice. Add a retry-on-parse or a different feed URL only after checking the response directly.
3. **Audio lane.** Get Viron's ears on the 40.9-second Lyria 4 draft before keeping it. If the direction is right, build the 45-second vertical cut and keep one theme across issues.
4. **Poster A/B.** Run two or three real issues through Nano Banana 3, including its layered SVG output, and compare against GPT Image 2.6 Sunburst at 320 px and full size. Only then consider a primary switch.
5. **Retire the old homes.** After the Reel runners, V2 scripts and growth scoreboard are updated, remove the `.hermes` compatibility links and archive `vcphos` and the private `vcph-daily-drop` mirror. Until then, the links stay.
6. **Two env files while other tools migrate.** The Daily Drop uses `var/.env`; other projects still use `~/.hermes/.env`. Rotate a key in both until those projects are moved. `engine/KEY_ROTATION.md` records this.
7. **A designed public archive.** The current public access is GitHub, raw JSON and RSS. If it needs to be a page a person can browse, add a small static site after the data shape is settled. Do not add a generic design.
8. **PH slot versus the AI-and-builder rule.** The source audits still admit local gadget and financing stories (Infinix HOT 70 Pro, Samsung/Home Credit, Apple Pay) because the PH filter accepts concrete tech as well as AI. That conflicts with the brief's "AI and builder news only" rule. This is an editorial decision for Viron, not a coding fix.

## Verification done

- The engine compiles under the project `.venv`.
- `engine/tests/test_caption_shape.py` and `engine/tests/test_history_dedupe.py` pass.
- A source-audit run in the project exits 0 and selects five stories. After the dedupe guard, it skips the Samsung/Home Credit rewrite and the other recent repeats.
- A full `VCPH_DELIVERY_DRY_RUN=1` run of the engine passed visual and content gates and delivered nothing.
- The feed audit exits 0 with 59 sources and zero DEAD.
- The public export wrote 92 issues and valid RSS/JSON locally.
- The moved database passes `PRAGMA integrity_check`.
- The four task actions point at the new project and the public endpoint responds; see the final verification pass.

## Sources

- Google Cloud, *Announcing Nano Banana 3*: <https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3>
- Google Cloud, *Developer's guide to Nano Banana 3*, 2026-12-09: <https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3>
- Google DeepMind, *Lyria 4: Evolving music generation into co-production*, 2026-12-15: <https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/>
- Google AI Studio, *Generate and edit music with Lyria*: <https://aistudio.google.com/docs/music-generation>
- OpenAI, *Introducing Images 2.6*, 2026-11-04: <https://openai.com/index/introducing-images-2-6/>
- DeepSeek API news, *V4.1 Flash 1017*, 2026-10-17: <https://api-docs.deepseek.com/news/news261017/>
