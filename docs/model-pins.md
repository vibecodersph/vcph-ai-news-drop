# Model pins

Checked against the providers' live model lists and release notes on **2026-11-26**. Re-check before changing anything, and date the change.

## Live pins

| Job | Provider ID | Version | Why this one |
|---|---|---|---|
| Voice, angle, caption | `deepseek-flash` | DeepSeek V4.1 Flash, 2026-10-17 | Newest model on the API. Best Taglish register of the two. |
| Vision QA on cards | `deepseek-flash` | same | The only DeepSeek model that sees images. `deepseek-v4-pro` silently ignores them. |
| Still poster | `gpt-image-2.6-sunburst` | Images 2.6, 2026-11-04 | Highest detail, best consistency, baked typography. |
| GIF | `gpt-image-2.6-sunburst` | same | Native `output_format: gif`. Six frames at 768x960. |
| Draft image | `gpt-image-2.6-flare` | same | Faster and cheaper feel at low quality, good enough to test a premise. |

Reasoning effort: `max` for voice, `high` for vision QA. Those are the values the live engine already uses.

## The DeepSeek "update" question

There is nothing newer to move to.

- The API exposes exactly two ids: `deepseek-flash` and `deepseek-v4-pro`.
- `deepseek-flash` is V4.1 Flash 1017 (2026-10-17), newer than V4 Pro GA (2026-08-13).
- The 2026-11-13 release added app APIs (web search, URL reading, file input, safety, OCR, ASR, TTS), not a model.

The only real improvement available from that release is wiring `deepseek_web_search` and `deepseek_read_url` into the research step so the pipeline reads the article itself. That is a code change in `~/projects/vcphos/ai_news_discord.py`, not an env pin.

## How the live engine reads these

`C:\Users\viron\.hermes\.env` holds the pins for the 09:00 daily run:

```
VCPH_VOICE_MODEL=deepseek-flash
VCPH_QA_MODEL=deepseek-flash
VCPH_IMAGE_MODEL=gpt-image-2.6-sunburst
VCPH_IMAGE_QUALITY=high
```

Rollback is env-only and takes effect on the next 09:00 run: set `VCPH_IMAGE_MODEL=gpt-image-2.5-sunburst` (the previous pin) and leave the rest alone. The engine also accepts `output_format: jpeg`, `size: 1536x1920`, `quality: high` unchanged on 2.6, verified with a live call on 2026-11-26.

## Evidence

- OpenAI model list on 2026-11-26 includes `gpt-image-2.6-flare` and `gpt-image-2.6-sunburst` (created 2026-11-04). `gpt-image-2.5-*` still listed.
- DeepSeek `/models` on 2026-11-26 returns `deepseek-flash` and `deepseek-v4-pro` only.
- `1536x1920` on `gpt-image-2.6-sunburst` returned a valid image in 24.4 s.
- Six-frame GIF at `768x960` returned a valid 672 KB animated GIF in 21.3 s.
