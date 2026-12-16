# Model research — Viron daily-news pipeline (2026-11-03)

All sources accessed **2026-11-03** (Asia/Manila). Web-only research: no paid API calls, no `.env`/repo edits other than this file. "Official" = OpenAI/DeepSeek docs, changelog, model pages. "Third-party" = blog/aggregator (labeled).

## Verdict — model IDs to put in production

| Role | Recommended model ID | Why | Price | Source |
|---|---|---|---|---|
| Story voice rewrite (text) | `deepseek-flash` (= DeepSeek-V4.1-Flash-1017) | Current official Flash generation (2026-10-17); call method and pricing unchanged at the -1017 update; 1M context / 384K max output. `deepseek-v4-pro` is the only other official ID and is the older V4-Pro-0813 generation | $0.15 in / $0.60 out per 1M tok off-peak; $0.30 / $1.20 peak (cache-miss); cache-hit $0.003 / $0.006 | [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing) |
| Cover visual QA (vision) | `deepseek-flash` (same ID; vision is enabled on it) | Only DeepSeek model with vision; feature table lists `deepseek-v4-pro` Vision "Not supported" | image ≤1,024 tok + text per call ⇒ est. $0.001–0.005/call | [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing), [Vision guide](https://api-docs.deepseek.com/guides/vision) |
| 4:5 text-heavy magazine cover | `gpt-image-2.5-sunburst`; pin `gpt-image-2.5-sunburst-2026-09-08` when output must be reproducible | Higher-quality 2.5 tier ("most capable model for image generation and editing"); same token price as Flare, so the quality step costs latency, not money | $8/M image in, $30/M image out; calculator est. high $0.053 / xhigh $0.094 / max $0.211 per 1024² | [Sunburst page](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst), [pricing](https://developers.openai.com/api/docs/pricing) |
| Speed-only fallback | `gpt-image-2.5-flare` | "Fast, high-quality everyday image generation"; quality "comparable to GPT Image 2" | same token rates as Sunburst | [Flare page](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare), [prompting guide](https://developers.openai.com/api/docs/guides/image-prompting) |
| Do not use for production | `chatgpt-image-latest`, `gpt-image-1`, `gpt-image-1.5`, `gpt-image-1-mini` | Deprecated/retired aliases — `gpt-image-1` shut down 2026-10-23; other three shut down 2026-12-01 | — | [Deprecations](https://developers.openai.com/api/docs/deprecations) |

Changes vs today's pipeline: (1) DeepSeek unchanged — `deepseek-flash` is current and has no released successor; (2) cover model should move **flare → sunburst** and set `quality`/`size` explicitly; (3) no public GPT Image 3 exists to switch to.

## 1. gpt-image-2.5 "flare" vs "sunburst"

- **Flare** = `gpt-image-2.5-flare`, "Fast, high-quality everyday image generation", "our fastest model"; prompting guide: **small model, optimized for speed**, image quality *comparable to GPT Image 2*.
- **Sunburst** = `gpt-image-2.5-sunburst`, "Our most capable model for image generation and editing"; prompting guide: **base model, optimized for quality**, image quality *higher than GPT Image 2*. Official model-selection rule: "Choose Sunburst for workflows where editing precision matters most, and Flare for fast, high-quality everyday image generation."
- Optimizations the docs actually state: **speed vs quality/editing precision**. Official docs do **not** assign typography, photorealism, or art-direction specializations to either variant. Do not treat "flare = art/photoreal, sunburst = text" as documented fact (unconfirmed).
- Text rendering is a documented **shared** limitation of GPT Image models: "Although significantly improved, the model can still struggle with precise text placement and clarity." The official mitigation is prompting (exact copy in quotes, position/typography, "no extra text") plus using medium/high quality for small text — i.e. the documented lever is the **quality setting**, not the variant.
- Newer/superseding: **neither**. Both released 2026-09-08 in the same launch; parallel tiers, same per-token price. Dated pins (`-2026-09-08`) are **snapshots** that freeze that version; the undated alias floats to future snapshots.
- **Verdict for a 4:5 premium cover with native headline text: Sunburst at high/xhigh/max** (higher quality ceiling, zero price delta; slower). Third-party evidence agrees but is not official: Apidog (2026-09-09) reports Arena text-to-image rank Sunburst #1 (1421) vs Flare #2 (1399) — community votes, not an official typography benchmark. Note the third-party claim that 2.5 quality labels were remapped (2.5 `high` ≈ old gpt-image-2 `medium` token budget; 2.5 `max` ≈ old `high`); use `max` for a final premium cover if you want the old top-tier budget.
- 4:5 has no preset size. Official custom-size rules (multiples of 16, ratio 1:3–3:1, edges ≤3840, total pixels 655,360–8,294,400; >3,686,400 = experimental) allow **1536×1920 (exactly 4:5, 2.95 MP, non-experimental)**, or 2048×2560 (experimental).

## 2. Anything above gpt-image-2.5 / meaning of chatgpt-image-latest

- **No official image model above 2.5.** Model catalog lists only `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare` (current) and `gpt-image-2` (previous). There is **no gpt-image-3 / 2.6 / 3.0** in the catalog, pricing, changelog, or API reference.
- Rumor only: codenames `aurora-red-alpha` / `aurora-green-alpha` / `aurora-blue-alpha` briefly appeared in OpenAI's API model list around mid-October 2026 (TestingCatalog, reported by 智东西 2026-10-19); OpenAI announced nothing. **Unconfirmed**, no usable ID.
- **chatgpt-image-latest** = a deprecated alias that "points to the Image snapshot previously used in ChatGPT" (exact underlying snapshot not disclosed). Status: **Deprecated**; the page itself recommends **GPT-Image-2.5 Sunburst for API use**; shutdown date 2026-12-01. Inputs text+image, outputs image+text; image output $32/M tokens (vs $30/M for 2.5). **Not appropriate for API production.**
- Warning: `GET /v1/models` listing ≠ callable/current. `gpt-image-1` still appears in the API's model enum yet was shut down 2026-10-23; `gpt-image-1.5`, `gpt-image-1-mini`, `chatgpt-image-latest` shut down 2026-12-01.

## 3. Image API parameters confirmed for gpt-image-2.5 (official only)

`POST /v1/images/generations` — confirmed for `gpt-image-2.5-sunburst` / `-flare` (and their `-2026-09-08` snapshots):
- `model` (2.5 IDs above), `prompt` (≤32,000 chars), `n` (1–10), `stream` (bool), `partial_images` (0–3)
- `size`: `auto`; presets 1024×1024, 1536×1024, 1024×1536; custom `WIDTHxHEIGHT` (both divisible by 16, ratio 1:3–3:1, max 3840×2160, >2560×1440 experimental; total pixels 655,360–8,294,400)
- `quality`: `low` / `medium` / `high` / **`xhigh`** / **`max`** / `auto` (2.5 adds xhigh+max; default `auto`). (`standard`/`hd` also appear in the enum, but the docs list low/medium/high as the supported set for GPT Image models, plus 2.5's xhigh/max.)
- `background`: `auto` / `opaque` / `transparent` (2.5 supports both; transparent requires `png`/`webp`)
- `output_format`: `png` (default) / `jpeg` / `webp`; `output_compression` 0–100 (jpeg/webp only)
- `moderation`: `auto` / `low`; `safety_identifier` (≤128 chars) — **`user` is deprecated**, use safety_identifier
- Legacy/unsupported for GPT Image models: `response_format`, `style`; images always return base64 (`b64_json`)
- Requirement: OpenAI may require **API Organization Verification** before GPT Image models work
- Text guidance (prompting guide): quote exact wording, state position/typography and "no extra text", spell unusual names, then check legibility; use medium/high quality for small/dense text.

## 4. DeepSeek current models and mappings (2026-11)

- Official IDs only: **`deepseek-flash`** → served by **DeepSeek-V4.1-Flash-1017** (released 2026-10-17); **`deepseek-v4-pro`** → **DeepSeek-V4-Pro-0813** (GA 2026-08-13). Both: 1M context, 384K max output, thinking mode default **on** (default effort `high`).
- "deepseek-flash = V4.1-Flash-1017": **yes, confirmed official.** Dated API IDs are not documented; `deepseek-v4-flash` and `deepseek-v4-flash-vision-exp` remain accepted as legacy names but the underlying models were retired 2026-09-10 and requests route to V4.1-Flash-1017 at Flash price.
- Anything newer out: **no official release after 2026-10-17** — change log/news latest entries are 2026-10-17. No V4.2, no V5, no V4.1-Pro, no pro/flash successor, no dated `-1017` API ID. (README claim that dated IDs are rejected: no dated ID is documented, but rejection behavior is not officially confirmed — see unconfirmed list.)
- **Vision: yes** — `deepseek-flash` accepts JPEG/PNG/GIF/WebP via OpenAI-compatible Chat Completions (content block `image_url`, base64/data URL, public URL, or Files API `file_id`); images only in `user` messages. `deepseek-v4-pro`: **vision not supported**.
- Vision limits relevant to cover QA: images are auto-resized so total pixels ≈1300×1300 and capped at **1,024 tokens/image**; `detail: low` pre-downscales to 512×512; `detail: high`/`original` "keeps the original image"; 48 MiB body, 32 MiB/image (inline/URL), 64 MiB via file_id, 600 images/request.
- **`reasoning_effort` valid values** (official): documented control values `low` / `high` / `max`. Accepted and mapped: `minimal`→low, `low`→low, `medium`→high, `high`→high, `xhigh`→high, `max`→max, `ultra`→max. So "max" is valid (current pipeline setting); "medium" is accepted but internally equals high. Thinking mode ignores `temperature`, `presence_penalty`, `frequency_penalty`; `top_p` only applies in thinking mode for flash (0.95–1.0 floor). With `tools`, prior `reasoning_content` must be sent back or the API returns 400.

## 5. Migration / deprecation / limits to respect (2026-09 → 2026-11)

**OpenAI**
- 2026-09-08: GPT Image 2.5 (Sunburst + Flare) released; new `xhigh`/`max` quality; GPT Image 2 token rates; Batch **is** supported and listed at half rate ($4/M in, $15/M out).
- 2026-09-02: new error semantics — 429 `slow_down` (traffic ramp) and 503 `server_is_overloaded`; honor `Retry-After`.
- 2026-10-06: API usage tiers simplified 5→3 (**Build / Launch / Grow**). Image-model rate limits (TPM/IPM): Build 250,000 / 20; Launch 3,000,000 / 150; Grow 8,000,000 / 250.
- Deprecations: `gpt-image-1` shut down **2026-10-23**; `gpt-image-1.5`, `gpt-image-1-mini`, `chatgpt-image-latest` shut down **2026-12-01**; replacement for all = `gpt-image-2.5-sunburst` or `-flare`.
- Parameter: `user` deprecated → `safety_identifier`; `response_format`/`style` unsupported on GPT Image models. Transparent background: full support on 2.5, preview on `gpt-image-2`.
- Org verification may be required for GPT Image models; image prompts can take up to ~2 minutes.

**DeepSeek**
- 2026-09-10: V4.1-Flash replaced V4-Flash and V4-Flash-Vision-Exp; legacy names temporarily routed. V4-Pro API service continues past 2026-09-14 (billing unchanged).
- 2026-10-17: V4.1-Flash-1017 update — API calling method and pricing unchanged.
- Search & Fetch billing **started 2026-10-31 16:00 UTC** (2026-11-01 00:00 Beijing) at $0.75/1,000 requests; server-side tool calls are billed from that time.
- Pricing: peak/off-peak (off-peak = half of peak). **Peak = 01:00–04:00 and 06:00–10:00 UTC, Mon–Fri** (excluding Chinese holidays) = **09:00–12:00 and 14:00–18:00 Manila** — schedule the daily run outside those windows to halve text cost.
- Limits: concurrency `deepseek-flash` 2,500 / `deepseek-v4-pro` 500 per account (HTTP 429 above); server closes connection if inference has not started within 10 minutes; keep-alive blank lines on non-streaming requests.
- Legacy `deepseek-chat`/`deepseek-reasoner` were discontinued 2026-07-24 (before this window).

## 6. Prices (per call / per image; published rates only, estimates marked)

| Model | Published rate | Per-call / per-image estimate |
|---|---|---|
| `deepseek-flash` (text rewrite) | $0.15 cache-miss in / $0.60 out per 1M tok off-peak; $0.30 / $1.20 peak; cached in $0.003 / $0.006 | Est. $0.001–0.003/rewrite off-peak, $0.002–0.006 peak (2–4K in, 1–2K out) |
| `deepseek-flash` (vision QA) | same token rates; image ≤1,024 tok + prompt tokens | Est. $0.001–0.005/QA call (reasoning output dominates) |
| `gpt-image-2.5-sunburst` / `-flare` | $8/M image in, $30/M image out, $2/M cached; text in $5/M; Batch $4/M in, $15/M out | Third-party calculator est. per image: low $0.006, medium $0.013, high $0.053, xhigh $0.094, max $0.211 (1024²); 1536×1024: high $0.041, max $0.165. 1536×1920 (4:5) not published — use calculator |
| `gpt-image-2` | same standard rates ($8 / $30; batch $4 / $15) | old `high` ≈ $0.211 at 1024² |
| `chatgpt-image-latest` (deprecated) | per-image published: high 1024² $0.133, 1024×1536 $0.200; medium 1024² $0.034; low $0.009 | — |
| `deepseek-v4-pro` (if ever used) | $0.66 in / $1.98 out off-peak; $1.32 / $3.96 peak; cached $0.022 / $0.044 | 4.4× Flash input, 3.3× output; no vision |

QA-on-every-cover vs sampling: QA ≈ **$0.001–0.005** vs a max-quality cover ≈ **$0.21** ⇒ QA is ~0.5–2.5% of cover cost. **Cost is not a reason to sample QA**; keep QA on every cover. The bigger levers: cover quality tier, explicit 1536×1920 size, Batch API (half price), and (optionally) lower QA `reasoning_effort`. Latency (up to ~2 min/image; Sunburst slower than Flare) is the real constraint.

## Unconfirmed / not officially stated

1. **No official claim that Flare or Sunburst is specialized for typography, photorealism, or art direction** — only speed vs quality/editing precision. Third-party Arena scores (Sunburst ahead on text-to-image and edits) are community votes, not text-fidelity benchmarks.
2. **Per-image dollar prices for 2.5 are not published** — only per-token rates. The per-image figures are calculator estimates reported by Apidog (2026-09-09); 4:5 custom-size cost is unconfirmed.
3. **GPT-Image-3**: only unconfirmed codename sighting (`aurora-*-alpha`, TestingCatalog via 智东西 2026-10-19); no OpenAI announcement, no usable ID.
4. **Exact snapshot behind `chatgpt-image-latest`** is not disclosed ("snapshot previously used in ChatGPT").
5. Exact launch-post positioning wording ("high-volume" vs "premium visual workflows") not read first-hand; post body was not retrievable — quotes via Apidog and 智东西.
6. **DeepSeek dated-ID rejection**: no dated API ID is documented; the claim that `deepseek-v4-flash-1017` is rejected is not officially confirmed (safe action: use `deepseek-flash`).
7. Whether `detail: "original"` prevents DeepSeek's documented auto-resize for fine headline text — docs state both behaviors; needs a local test. Recommendation: for text QA, send a **cropped headline region** as a second image (each image stays ≤1,024 tokens) rather than relying on full-cover downscaling.
8. Third-party claim that 2.5 quality labels were remapped (2.5 `high` ≈ old `medium` budget) is a calculator analysis, not official; verify with `usage.output_tokens`.
9. DeepSeek per-call costs are computed estimates from published token rates; actual token counts vary by prompt/reasoning.
10. Flare-vs-Sunburst latency delta: docs say Sunburst is the quality tier / Flare the fastest, but no official per-workload speed numbers.

## Key sources (accessed 2026-11-03)

Official OpenAI: [GPT-Image-2.5 Sunburst](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) · [GPT-Image-2.5 Flare](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare) · [GPT-Image-2](https://developers.openai.com/api/docs/models/gpt-image-2) · [chatgpt-image-latest](https://developers.openai.com/api/docs/models/chatgpt-image-latest) · [All models](https://developers.openai.com/api/docs/models/all) · [Pricing](https://developers.openai.com/api/docs/pricing) · [Image generation guide](https://developers.openai.com/api/docs/guides/image-generation) · [Image prompting](https://developers.openai.com/api/docs/guides/image-prompting) · [Create image reference](https://developers.openai.com/api/reference/resources/images/methods/generate) · [Changelog](https://developers.openai.com/api/docs/changelog) · [Deprecations](https://developers.openai.com/api/docs/deprecations) · [Launch post, 2026-09-08](https://openai.com/index/introducing-chatgpt-images-2-5/)
Official DeepSeek: [First API call](https://api-docs.deepseek.com/) · [Models & Pricing](https://api-docs.deepseek.com/quick_start/pricing) · [Vision](https://api-docs.deepseek.com/guides/vision) · [Thinking Mode](https://api-docs.deepseek.com/guides/thinking_mode) · [Rate limits](https://api-docs.deepseek.com/quick_start/rate_limit) · [Change log](https://api-docs.deepseek.com/updates) · [V4.1-Flash-1017 release](https://api-docs.deepseek.com/news/news261017)
Third-party (labeled): [Apidog, Flare vs Sunburst vs gpt-image-2, 2026-09-09](https://apidog.com/blog/gpt-image-2-5-flare-vs-sunburst-vs-gpt-image-2/) · [智东西, Aurora codenames, 2026-10-19](https://zhidx.com/p/602295.html)
