# AGENTS.md

Operating brief for any agent working on the Vibe Coders PH AI News Drop. It is the canonical entrypoint for this repository. Cursor, Codex and most AGENTS.md readers load it automatically. Claude Code loads `CLAUDE.md`, which imports this file.

Read this, then [`README.md`](README.md), [`engine/README.md`](engine/README.md), [`docs/model-pins.md`](docs/model-pins.md), and the latest published issue at [`public/latest.md`](public/latest.md).

The local production home on Viron's PC is `C:\Users\viron\projects\vcph-ai-news-drop`. The public repository is <https://github.com/vibecodersph/vcph-ai-news-drop>. The public feed is <https://raw.githubusercontent.com/vibecodersph/vcph-ai-news-drop/main/public/feed.xml>.

## Mission

Keep the Vibe Coders PH AI News Drop worth stopping for. One absurd but literally true premise, told the way a Filipino builder would tell it, with an opinion and not a press release.

## Canonical homes

| Thing | Where |
|---|---|
| Engine | [`engine/`](engine) |
| Runtime secrets and state | `var/` on Viron's PC, gitignored |
| Editorial editions | [`editions/`](editions) |
| Inbound links and takes | [`inbound/`](inbound) |
| Research and audits | [`docs/`](docs) |
| Public archive | [`public/`](public) |
| Still and GIF tooling | [`scripts/`](scripts) |
| Wordmark and templates | [`assets/`](assets) |

The engine does not read `~/.hermes` any more. Three compatibility links remain for other projects that still read the Daily Drop's reports: `.hermes/state/vcph_issues` points to `var/state/vcph_issues`, and the old database and issue counter paths are hard links to `var/state/`. Do not rebuild the engine around those links. They are for the Reel runners, the V2 scripts and the growth scoreboard only.

## What posts, and who approves

The scheduled 09:00 Daily Drop runs on Viron's standing approval and posts automatically to Facebook, Discord and Telegram. That standing approval covers the existing daily lane only.

Nothing else posts without Viron's yes on the exact caption and first comment. This includes manual runs, new formats, new lanes, a changed voice, or a change to what the daily engine sends.

The public archive is generated from already delivered issues. It is not a new approval step and it never publishes held issues.

## Hard rules (a failure, not a preference)

1. **No em dashes and no en dashes** anywhere in published copy.
2. **No colons in prose.** Headlines and captions read like a person typing on a phone.
3. **English tech nouns stay English.** `cloud`, `server`, `model`, `repo`, `prompt`, `token`. Never `ulap`, `talaksan`, `sapot-lugulan`.
4. **Never announce the opinion.** No `Ito ang take namin`, `Ang take ko`, `Para sa amin`. State the view as a plain sentence and let the evidence carry it.
5. **Never invent a first-person memory** or a quote from a private person. Reactions are evidence of a mood, paraphrased.
6. **AI and builder news only.** No consumer gadget launches, no matter how funny the toilet is.
7. **Two independent sources** for every fact on the card and in the caption. Check the Page's last 7 days so a story is not repeated.
8. **The premise is the news.** If the poster needs the caption to explain it, the poster is wrong.
9. **No real person, no brand logo, no app icon** in generated art. Every figure is invented and fictional.
10. **Nothing new posts without Viron's yes** on the exact caption and first comment. The scheduled 09:00 Daily Drop runs daily on the standing approval from 2026-10-09.

## Voice

A normal citizen who is also a columnist. Hook, story, punchline. The opinion is in front and the numbers are in the sources comment, one or two in the whole piece at most. Reads as Filipino, not as translated English: build the line on a construction people already know and say it out loud before it goes on a card. The vendored guide is [`engine/voice/vibecodersph-voice.md`](engine/voice/vibecodersph-voice.md).

On Viron's PC, load `viron-creative-direction` for taste questions and `deadpan-poster` for still cards. On any other machine, this file and the docs are the source of truth.

## Lane A. Daily still poster

The proven path, and the default.

1. Pick the story. Two sources, not already on the Page in the last 7 days, AI or builder news.
2. Write the premise in one sentence. If it is a thing a reader can hold, use *tiny head*. If it is a number or verdict, use *object head*. If it is scale or a crowd, use *colossal object*.
3. Write the prompt with the exact word whitelist, the palette (max four colours), the clean futuristic set, and an empty darker bottom-right corner.
4. Generate with `gpt-image-2.6-sunburst`, `1536x1920`, `quality high`, `output_format jpeg`.
5. Overlay the wordmark, no plate and no full-width gradient. Only a faint glow behind the mark.
6. Read every word against the whitelist. Check the 320px thumbnail. Then caption and first comment.

## Lane B. SPRITE STRIP (the GIF)

Native GPT Image 2.6, reference-conditioned, no animation code. Full guide: [`docs/format-sprite-strip.md`](docs/format-sprite-strip.md).

1. The cast is in `editions/2026-11-26-coder-run/cast.png`: tarsier, coder girl, masked fighter, CRT robot. The coder girl is the protagonist.
2. Crop the character. Do not describe the character from text alone; the strip will lose the face and clothes.
3. Call `POST /v1/images/edits` with the cropped character as `image`, `model=gpt-image-2.6-sunburst`, `size=768x960`, `quality=high`, `output_format=gif`, `frame_count=6`, and the strip prompt from `editions/2026-11-26-coder-run/prompt.md`. Change only the action, not the stage.
4. **Check the loop.** Frame six against frame one must sit in the same difference range as the other transitions. If it spikes, trim to the true cycle.
5. **Fix drifted colour only.** If a stripe comes back in the wrong hue, remap that one hue. Do not touch the art.
6. Stamp the wordmark only: `scripts/gif_loop.py --logo ... --logo-mode light --logo-width 0.26 --no-colour-match --no-close --mp4 ... --repeat 4`.
7. Gate it: character readable at 320 px, full body, no cropped limbs, clean loop, no text in the art.
8. The GIF goes to Facebook, X, Discord and Telegram. The MP4 goes to Instagram.

Nine frames at 768x960 is accepted by the API but comes back cropped and washed. Do not use it.

## Lane C. Inbound take

Viron drops a YouTube link, an article, a post, a screenshot. He wants the Page's version of it, in our voice, with our opinion.

1. Save the link and his exact words in `inbound/YYYY-MM-DD-slug.md` from the template.
2. Get the material. For YouTube, load the `watch` skill for the transcript and frames. For an article, fetch the page and the primary source it cites.
3. Build a fact table. Claim, source, link, confidence. Anything single-sourced is marked and does not go on the card.
4. Find the angle, not the summary. What does this change for a Filipino builder, student, VA, or small team? What is the contrarian read that is still true?
5. Choose the format. Still poster by default. GIF only if the premise is physical. Carousel or Reel only if the story has steps.
6. Make it, gate it, then bring Viron the card plus three caption options and the first comment.

## Engine operations

The daily engine is [`engine/ai_news_discord.py`](engine/ai_news_discord.py). It collects the registry, ranks and dedupes, rewrites in the VCPH voice, paints the cover, runs QA, delivers and archives.

- Task `VCPH Daily Drop` runs `engine\vcph_daily.bat` at 09:00 daily.
- The windows `VCPH Daily Drop Backup` (02:30), `VCPH Daily Drop Watchdog` (10:10) and `VCPH Daily Drop GitSync` (11:00) keep their names and times.
- `engine\vcph_gitsync.py` exports the public archive and pushes only `public/`. It never stages editorial drafts or code.
- Secrets and state are under `var/`. Never print, commit or paste `var/.env`.
- The engine is portable: `VCPH_HOME` can point at another runtime folder, and no executable engine file reads `~/.hermes`.
- Source registry: [`engine/vcph_source_registry.json`](engine/vcph_source_registry.json) v2.4 (2026-12-16), 59 sources.
- Feed audit: `.\.venv\Scripts\python.exe engine\vcph_feed_audit.py --max-age-hours 168`.
- Tests: compile, `engine\tests\test_caption_shape.py`, and `engine\tests\test_history_dedupe.py`. A safe, no-spend run is `VCPH_SOURCE_AUDIT_ONLY=1` around the engine.
- Before changing code or automation, load the `ponytail` skill. The smallest change that fully works is the house rule.

The engine README and the model pins have the exact commands, environment keys and rollback values.

## Gates before anything is called ready

| Gate | How |
|---|---|
| Words | Read every word on the card against the whitelist. A misspelled card is never shown as ready. |
| Thumbnail | 320px wide, premise readable in one second, headline not clipped. |
| Caption | No em dash, no colon in prose, no banned phrases, hook in the first line, question at the end. |
| File size | GIF under 8 MB. Poster preview under 1 MB when committed. |
| Repeat | The story is not on the Page in the last 7 days. |
| Sources | Two independent links, in the first comment. |
| Engine | Source audit returns five stories, caption tests pass, and the feed audit has no DEAD source. |
| Public archive | Run the exporter. Never hand-edit `public/`. |

## Files

```
AGENTS.md            this brief
CLAUDE.md            Claude Code import plus local skill pointers
README.md            project overview and public access
llms.txt             agent-readable index
engine/              production engine, tests, source registry, voice guide
editions/            one folder per drop: prompt, poster, gif, caption, sources
inbound/             the links Viron drops, one file each
docs/                research, model pins, feed audits, legacy documents
public/              generated public archive, feed and issue pages
scripts/             GIF and production tools
assets/              VCPH wordmark and templates
var/                 runtime secrets, state and logs (gitignored)
```

## Models and commands

Full evidence and rollback: [`docs/model-pins.md`](docs/model-pins.md).

| Job | Model |
|---|---|
| Voice, angle, caption | `deepseek-flash` (DeepSeek V4.1 Flash 1017), reasoning `max` |
| Vision QA on the card | `deepseek-flash`, reasoning `high` |
| Still poster | `gpt-image-2.6-sunburst`, 1536x1920, high |
| GIF | `gpt-image-2.6-sunburst`, 768x960, six frames |
| Fast draft image | `gpt-image-2.6-flare` |
| Gemini fallback painter | `gemini-nano-banana-3` |
| Optional audio theme | `lyria-4` |

Pillow lives in the project `.venv`. Pass native Windows paths to scripts, never `~/...`.

## Do not touch

- The live Windows task `VCPH Daily Drop` or the script it runs during its 09:00 window.
- `var/.env`. Read it, never print it, never commit it.
- The voice guide [`engine/voice/vibecodersph-voice.md`](engine/voice/vibecodersph-voice.md) without Viron's approval.
- `public/` by hand. Change the exporter and rerun it.
- The `.hermes` compatibility links until the Reel runners, V2 scripts and growth scoreboard are moved to the new paths.
- `vcph-drop-v2` while its queue task is armed, unless the task itself is the subject.

## Known traps

- GPT Image 2.6 GIF is a sprite sheet, not video. Six frames is the practical ceiling at poster-ish sizes, and the sheet must stay under 3840 px on its longest edge. Two- and four-frame requests do not buy a bigger frame; the packer still reserves four columns.
- Six panels rarely contain six unique poses. Compare them pairwise and cut to the real cycle before shipping.
- Nine frames at 768x960 passes the API and fails the eye: cropped character, washed stripes.
- The model drifts the global tint between frames. Check the loop before calling it done.
- Frame six never exactly equals frame one. Either trim to the cycle or let `gif_loop.py` append frame one.
- Instagram will not take a GIF in the feed. Post the MP4.
- Facebook treats a GIF post as a photo, not a video, in some surfaces. Watch the reach before betting a slot on it.
- `deepseek-v4-pro` silently ignores image input. Vision QA stays on `deepseek-flash`.
- The source fetcher needs gzip handling and a retry. Some publishers also reject the default user agent; those exceptions live in the registry.
- History dedupe uses title similarity plus a distinctive-terms guard. `tests/test_history_dedupe.py` covers the Samsung/Home Credit true repeat and the Codex, Google and ModelScope lookalike pairs that must not be skipped.

## Approved and current

- **2026-10-09.** The Daily Drop stays daily at 09:00 and the Facebook card does not count against the Reel runners' gap or daily cap.
- **2026-11-26.** The editorial work moved out of Hermes into this workspace. Stills use GPT Image 2.6 Sunburst; the sprite strip is the GIF lane. Nine-frame GIFs at poster size are ruled out.
- **2026-12-16.** The engine and state moved from `vcphos` and `~/.hermes` into this project. The source registry was refreshed to v2.4. GPT Image 2.6 Sunburst and DeepSeek Flash stay the pins. Nano Banana 3 becomes the fallback painter and Lyria 4 powers an optional local audio draft. The project is public at <https://github.com/vibecodersph/vcph-ai-news-drop>.

Older entry points are preserved: the previous editorial README and brief are in `docs/legacy-editorial-readme-2026-11-26.md` and `docs/legacy-agents-2026-11-26.md`. The previous engine README is in `engine/docs/legacy-engine-readme-2026-11-03.md`.
