# Model pins

Checked against the providers' live model lists and release notes on **2026-12-16**. Re-check before changing anything, and date the change.

## Live pins

| Job | Provider id | Version | Why this one |
|---|---|---|---|
| Voice, angle, caption | `deepseek-flash` | DeepSeek V4.1 Flash 1017, 2026-10-17 | Newest model on the DeepSeek API. Best Taglish register of the two ids. |
| Vision QA on posters | `deepseek-flash` | same | The only DeepSeek model that reads images. `deepseek-v4-pro` silently ignores them. |
| Still poster | `gpt-image-2.6-sunburst` | Images 2.6, 2026-11-04 | Highest detail, best consistency, baked typography. |
| GIF / sprite strip | `gpt-image-2.6-sunburst` | same | Native animated GIF. Six frames at 768x960. |
| Draft image | `gpt-image-2.6-flare` | same | Faster and cheaper for testing a premise. |
| Gemini fallback painter | `gemini-nano-banana-3` | Nano Banana 3 | Used when the OpenAI image call fails. Generates clean text and is the route to editable layered SVG later. |
| Audio theme (optional) | `lyria-4` | Lyria 4 | 48 kHz stereo, roughly 45 seconds to 5 minutes. Not part of the daily drop. |

Reasoning effort: `max` for voice, `high` for vision QA. Those are the values the live engine already uses.

## Evidence from 2026-12-16

- OpenAI `GET /v1/models` returned **94 ids**, including `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, GPT-6.3 Astra, and the newer text/audio families. GPT Image 2.6 Sunburst was already the production pin since 2026-11-26.
- Gemini `models` returned **50 ids**, including `gemini-nano-banana-3`, `lyria-4`, `gemini-3.8-flash-tts`, `gemini-4-neon` and `gemini-omni-1.2-flash`.
- DeepSeek still returned exactly **two ids**: `deepseek-flash` and `deepseek-v4-pro`. There is no newer text model to move to.
- A live Nano Banana 3 call at 1536x1920 returned a correct poster test with crisp text (`NANO BANANA 3 TEST`). The result is at `var/test/nano-banana-3-test.jpg` on Viron's PC. It is a synthetic test, not a real issue, so it does not replace the poster pin yet.
- A live Lyria 4 call returned a 40.896 s MP3, 48 kHz stereo, about 193 kbps, 987,683 bytes. The draft is at `var/audio/daily-drop-theme-2026-12-16.mp3` on Viron's PC.

## Why not switch the voice model

Newer text models exist on other providers. The voice pin is not a gap in the model list; it is a voice choice. The Drop's Taglish register was tuned on DeepSeek Flash, and no new tag, caption or cover tests were run against GPT-6.3 Astra or Gemini 4. A switch without an A/B would risk the register the page is known for. Keep the pin and test a challenger only with the same stories and the same gate.

## Nano Banana 3

The model is available on the live API as of 2026-12-16. The Google Cloud developer guide is dated 2026-12-09. The useful capability beyond a normal image model is **layered SVG output with live editable text** and scene-aware effects. That would let us change copy or localise a card without regenerating the whole picture. The model also supports 4K and 8K output. Its documented weakness is small text at 1K.

Our position: keep GPT Image 2.6 Sunburst as the primary poster painter until a real-issue A/B proves Nano Banana 3 better on the Daily Drop's baked typography and art direction. Use Nano Banana 3 now as the automatic fallback when the OpenAI call fails. The engine reads `VCPH_GEMINI_IMAGE_MODEL`, set to `gemini-nano-banana-3` in `var/.env`.

The next experiment worth running: generate one current issue as a layered SVG, swap the text, and compare the result against the GPT Image 2.6 card at 320 px and full size.

## Lyria 4

Lyria 4 is available through the Gemini Interactions API at `v1beta/interactions`. The docs list roughly 45 seconds to 5 minutes, 48 kHz stereo MP3 or WAV, instrumental audio references, and multi-turn or stem edits. The listed price is **$0.10 per request**, including each edit turn.

Current use: `engine/vcph_audio_theme.py` produces an optional 45-second instrumental theme and writes it to `var/audio/`. It never posts and is not connected to the daily engine. The first draft is 40.9 s, so treat the requested duration as approximate and check the real file. The next useful step is a 45-second vertical "Drop Radio" cut with the poster still, a short voiceover, and this bed.

Lyria 4 output carries a SynthID watermark and C2PA provenance. Keep that metadata if a theme is distributed.

## How the live engine reads these

`var/.env` holds the pins for the 09:00 daily run:

```
VCPH_VOICE_MODEL=deepseek-flash
VCPH_QA_MODEL=deepseek-flash
VCPH_IMAGE_MODEL=gpt-image-2.6-sunburst
VCPH_IMAGE_QUALITY=high
VCPH_GEMINI_IMAGE_MODEL=gemini-nano-banana-3
```

Rollback is env-only and takes effect on the next 09:00 run.

- Image: set `VCPH_IMAGE_MODEL=gpt-image-2.5-sunburst` (the previous pin).
- Gemini fallback: set `VCPH_GEMINI_IMAGE_MODEL=gemini-nano-banana-2.1` (the previous fallback).
- Use a dated snapshot (`gpt-image-2.6-sunburst-...`) only when output must be reproducible. The floating alias follows provider updates.

## Sources

- OpenAI, *Introducing Images 2.6*, 2026-11-04: <https://openai.com/index/introducing-images-2-6/>
- Google Cloud, *Announcing Nano Banana 3*: <https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3>
- Google Cloud, *Developer's guide to Nano Banana 3*, 2026-12-09: <https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3>
- Google DeepMind, *Nano Banana 3 model card*: <https://deepmind.google/models/model-cards/nano-banana-3/>
- Google DeepMind, *Lyria 4: Evolving music generation into co-production*, 2026-12-15: <https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/>
- Google AI Studio, *Generate and edit music with Lyria*: <https://aistudio.google.com/docs/music-generation>
- DeepSeek API news, *V4.1 Flash 1017*, 2026-10-17: <https://api-docs.deepseek.com/news/news261017/>
- DeepSeek API news, *Full-suite app API*, 2026-11-13: <https://api-docs.deepseek.com/news/news261113/>
