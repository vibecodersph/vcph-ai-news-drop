# GIF v2, GPT Image 2.6, and the DeepSeek pin

> **2026-12-16 update.** The engine and state moved out of `vcphos` and `~/.hermes` into this repository, and the public archive was added. Paths and task details in the Historical sections below may refer to the old Hermes-era setup. The current setup is in [`README.md`](../README.md) and [`engine/README.md`](../engine/README.md); the move is recorded in [`2026-12-16-standalone-migration.md`](2026-12-16-standalone-migration.md).

Research and brainstorm, 2026-11-26. Everything below was measured on this PC that day, or is cited from the linked source. Where a number is a third-party guideline rather than an official limit, it says so.

> **Same-day update.** Four directions were tried on 2026-11-26. The AI-animated poster drifted. The code-drawn arcade screen had no character. The first mascot strip was a 3D toy, not a game. The format that stands is an original pixel-art cast with a reference-conditioned sprite strip. See [`format-sprite-strip.md`](format-sprite-strip.md). The measurements below still explain the limits of the native GIF.

## Verdict in one paragraph

**A GIF version of the drop is possible and good.** GPT Image 2.6 generates real animated GIFs natively, and the six-frame ceiling is enough for one clear physical gag. But it is a *different format*, not a higher-fidelity poster: the practical frame is `768x960` or `768x1152`, the motion is stepped like stop-motion, and only small movements survive. The right rule is editorial, not technical. **If the premise is physical, make the GIF. If the premise is a number or a verdict, keep the still poster.** The still stays at 1536x1920 where the type is sharp.

DeepSeek needs no update. `deepseek-flash` is already DeepSeek V4.1 Flash (2026-10-17), the newest model on the API as of today, and DSH is running it with reasoning at `max`.

## 1. What GPT Image 2.6 actually is

Released **2026-11-04** ([OpenAI](https://openai.com/index/introducing-images-2-6/)). The change that matters for us is not the quality bump, it is two new outputs: **native GIF** and **SVG**. The API also splits into two models and adds a `complexity` knob that separates scene planning from pixel rendering.

| Model | What it is good at | Our use |
|---|---|---|
| `gpt-image-2.6-flare` | Speed and layout. Fastest at low quality (reported ~6s) | Drafts, quick text-heavy cards |
| `gpt-image-2.6-sunburst` | Detail and consistency across edit rounds | **Production covers and GIFs** |

Both accept `output_format: png | jpeg | webp | gif | svg`. Omitting it gives PNG. Asking for a GIF in the prompt does nothing; the format is a parameter.

## 2. How the GIF is actually made

This is the finding that decides the whole format.

GPT Image 2.6 does **not** use a video model, temporal diffusion, or interpolation. It draws a **sprite sheet** in a single generation: one image tiled as a grid, six matching poses of the same scene. The API then slices the sheet into frames and assembles the GIF. OpenAI's own cooperative example uses a strict 3 columns x 2 rows, 6-frame sheet ([QbitAI write-up](https://eu.36kr.com/en/p/4056245120521090)).

Consequences, all confirmed by our tests:

- Frames are **keyframes**, so motion is stepped, not smooth. That reads as stop-motion, which suits the deadpan look.
- The whole scene is **redrawn for every frame**, so static parts drift a little (light, tint, a shoulder).
- The frame count and frame size trade off against a **sheet budget**.
- Big transforms destroy consistency. A rotating object turns edge-on and the lettering on it vanishes.

## 3. The measured envelope

Every test below was a real API call from this PC. Requests that failed returned the packing error, which is how the sheet rules became visible.

| # | Size | Frames | Result |
|---|---|---|---|
| 1 | 1024x1024 | 6 | **Fail.** Would need a `4096x2048` sheet; longest edge must be <= 3840 |
| 2 | 1024x1024 | 9 | **Fail.** `3072x3072` exceeds the pixel budget |
| 3 | 768x1152 (2:3) | 6 | **OK**, 252 KB |
| 4 | 960x960 | 6 | **OK**, 215 KB |
| 5 | 768x960 (4:5) | 6 | **OK**, 422 KB at low quality |
| 6 | 1024x1280 (4:5) | 4 | **Fail.** Would need `4096x2560` |
| 7 | 1024x1536 (2:3) | 4 | **Fail.** Would need `4096x3072` |
| 8 | 768x960, Sunburst, medium | 6 | **OK**, 638 KB, **27.3 s** |
| 9 | 768x960, Sunburst, medium, text | 6 | **OK**, 672 KB, **21.3 s** |
| 10 | 1536x1920 still, low | 1 | **OK**, 24.4 s, 1.8 MB PNG |
| 11 | 1536x1920 | 2 | **Fail.** Wants a `6144x3840` sheet |
| 12 | 1024x1280 (4:5) | 2 | **Fail.** Wants a `4096x2560` sheet |
| 13 | 1536x1920 still, high, jpeg | 1 | **OK**, 29.2 s, crisp type |

**Rules of thumb from the failures:**

- Sheet longest edge must be **<= 3840 px**.
- Total sheet pixels are capped at roughly **8 MP** (`3072x3072 = 9.4 MP` fails, `3072x2304 = 7.1 MP` passes).
- Six frames is the practical ceiling for a poster-shaped frame. Nine frames at 1024 wide cannot be packed.
- **Fewer frames do not buy a bigger frame.** Even with two frames the packer reserves a four-wide sheet: `2` frames at `1536x1920` asks for `6144x3840`, and at `1024x1280` it asks for `4096x2560`. Two-and-three-frame flipbooks at poster size are not available.
- So the working GIF is **768x960 or 768x1152, six frames, 180-200 ms per frame**, about a 1.2 s loop.

## 4. What the frames actually look like

Two tests, same premise shape, different motion.

### Test A: a big movement (rotation). Failure.

Prompt asked a giant price tag to turn one slow quarter turn and return to its start, with `P 0` on it. Frames 1, 3 and 6:

![Frame 1](proof/2026-11-26-rotation-frame-1.png)
![Frame 6](proof/2026-11-26-rotation-frame-6.png)

Frame 6 is a thin slab. The lettering is gone, the pose is gone, and the loop does not close. Raw file: [`proof/2026-11-26-rotation-raw.gif`](proof/2026-11-26-rotation-raw.gif).

### Test B: a small movement (a blink), with baked headline. Success.

Same kind of scene, with `FREE` lettered across the top and only a tiny figure blinking.

![Frame 1](proof/2026-11-26-free-frame-1.png)
![Frame 6](proof/2026-11-26-free-frame-6.png)

- **The lettering is pixel-identical in frames 1, 3 and 6.** Same position, same weight, same spelling. Baked text survives small motion.
- **The layout is locked.** Tag, hole, wall, shadow, camera all hold.
- **The tint drifts.** Frame 1 is warmer; frame 6 is lighter and cooler. Played raw, it flickers.
- **Frame 6 is not frame 1.** The figure's head angle differs, so the loop jumps.

The finished, corrected loop is [`proof/2026-11-26-free-loop.gif`](proof/2026-11-26-free-loop.gif), with the MP4 twin at `editions/_proof/poster-loop.mp4`.

**Design law that follows:** keep the headline out of the moving element, keep the motion small and mechanical, and describe the six frames one by one instead of asking for "a seamless loop".

## 5. Fixing what the model gets wrong

`scripts/gif_loop.py` closes the gap between the raw file and something publishable. It does not repaint the art.

1. **Colour-match** every frame to frame one (mean/std per channel). Kills the tint flicker.
2. **Close the loop** by appending frame one as the final frame. Six frames become seven.
3. **Overlay the wordmark** in code, on every frame, with ink chosen from the luminance of the corner behind it. Keeps the brand's coloured diamond and darkens the stencil wordmark on pale cards.
4. **Write the MP4 twin** at 1080x1350 for Instagram, which will not take a GIF in the feed.

Measured output on Test B: **726 KB GIF** (7 frames, 200 ms) and **1.04 MB MP4**. Both under every platform cap below.

The seam is verified, not assumed. Mean pixel difference between the first and last frame is **0.0**; each source frame differs from frame one by about **2.4/255**, which is the motion plus the tint correction. The seven frames side by side:

![Loop contact sheet](proof/2026-11-26-free-loop-contact-sheet.png)

## 6. Platform reality

Third-party platform guides, not official docs. Treat the numbers as working limits to validate with a real post.

| Platform | GIF in a normal post? | Working limit | What we publish |
|---|---|---|---|
| **Facebook** | Yes, autoplays and loops | ~8 MB, ~1280x720 recommended ([Flixly](https://www.flixly.ai/blog/facebook-gif-posts)) | The 768x960 GIF, 726 KB |
| **Instagram** | No. Feed needs MP4 video | 15 s video, 4:5 or 9:16 | The 1080x1350 MP4 |
| **X** | Yes | 15 MB web, 5 MB mobile, 1280x1080, 350 frames, one GIF per post ([Sked](https://skedsocial.com/blog/twitter-post-size-guide)) | The GIF, under 5 MB |
| **LinkedIn** | Inconsistent, some tools refuse it | Treat as unsupported | The MP4 or the still |
| **Discord / Telegram** | Native | File-size caps only | The GIF |

Two things to watch after the first post: Facebook sometimes counts a GIF as a **photo**, not a video, which changes how reach is read; and the 4:5 frame gets cropped in some surfaces, so the headline must sit inside the safe area.

## 7. Three V2 formats, and when to use each

### V2-A. Living Poster (recommended default)

The approved deadpan poster as a six-frame native GIF. One physical gag loops forever while the headline stays still.

- Best for: free tiers, price drops, bans, queues, launches, outages, anything with a verb.
- Cost: one generation per card, ~20-30 s measured.
- Fidelity: 768x960, good on a phone, not a print poster.
- Files: `poster.gif`, `poster.mp4`.

### V2-B. Hero still plus motion clip

Keep the 1536x1920 still for the feed, and animate it into a 3-5 s vertical clip for Reels and Stories with an image-to-video model, or with code in HyperFrames. The still stays the canonical card.

- Best for: the one big story of the week, where the still deserves a Reel.
- Cost: a video generation per clip, plus edit time.
- Fidelity: 1080x1350 and up.

### V2-C. Stop-motion gag

Deliberately stepped, like a flipbook. **Tested and ruled out at poster size.** Two frames at `1536x1920` would need a `6144x3840` sheet, and at `1024x1280` a `4096x2560` one; the packer reserves four columns even for two frames. A flipbook is only possible at the same ~768-wide frame as the six-frame loop, so it buys nothing over V2-A.

- Still useful as an *edit* on a normal still: a two-panel before/after carousel slide, not a GIF.

**The editorial rule.** Physical premise, GIF. Number or verdict, still. If the motion cannot be said in one sentence, it is a still card.

## 8. Brainstorm: premises that want to move

Each is one loop, one action, readable at 320 px.

| # | Story shape | The object | The motion |
|---|---|---|---|
| 1 | A tool goes free | Giant price tag | Flips `999` to `0` |
| 2 | A model gets cheaper | Tag on a stand | Odometer rolls one digit |
| 3 | A new model ships | Model card for a head | Card turns 15 degrees, cursor blinks |
| 4 | An outage | Colossal screen | Flickers twice, goes dark |
| 5 | Everyone gets access | Queue of identical figures | One step forward |
| 6 | An agent does the work | Tiny head with a laptop | Pushes it one inch toward us |
| 7 | AI writes the code | Keyboard | One key presses itself |
| 8 | Jobs get reshaped | ID badge for a head | Swings on a lanyard, settles |
| 9 | A ban or a rule | Rubber stamp | Comes down once |
| 10 | Data-center power | Giant plug | Inserts into a socket |
| 11 | AI in schools | Blackboard | One word erases itself |
| 12 | A benchmark win | Bar-chart head | Grows one notch |
| 13 | Open weights | Shipping box | Lid opens a crack, light leaks |
| 14 | A chatbot misbehaves | Phone screen | Glows once, a single dot appears |
| 15 | A startup raises | Receipt printer | Prints one line |
| 16 | AI video tools | Phone playing a clip | A tiny loop inside the loop |
| 17 | A deadline | Hourglass | One grain falls |
| 18 | A price hike | Handheld tag | Tag tilts up 10 degrees |

Rules that came out of the tests:

- **Reversible beats dramatic.** The loop has to return home without a cut.
- **One action, 1.2 seconds.** Two actions read as chaos at thumbnail size.
- **No text on the moving part.** Put the words on the wall, never on the thing that turns.
- **Small amplitude, big readability.** A 10-degree tilt reads; a 90-degree turn destroys the frame.
- **Describe each frame.** "Frame 1 eyes open, frame 2 eyes half, frame 3 closed, frame 4 half, frame 5 open, frame 6 identical to frame 1" beats "blink once".

## 9. Production recipe

```powershell
# 1. Generate the raw GIF (768x960, six frames)
$body = @{
  model = "gpt-image-2.6-sunburst"
  prompt = "<six-frame script, exact word whitelist, static headline>"
  size = "768x960"
  quality = "medium"
  output_format = "gif"
  frame_count = 6
  frame_duration_ms = 200
} | ConvertTo-Json
# POST https://api.openai.com/v1/images/generations, decode data[0].b64_json

# 2. Close the loop, match the colour, add the wordmark, write the MP4
$py = "C:\Users\viron\projects\carousel-app\.venv\Scripts\python.exe"
& $py scripts\gif_loop.py --gif raw.gif --out editions\<date>-<slug>\poster.gif `
    --logo assets\vibecodersph_logo.png --mp4 editions\<date>-<slug>\poster.mp4
```

Then the usual gates: every word checked against the whitelist, 320 px thumbnail, caption lint, two sources, no repeat in 7 days.

## 10. Costs and timing, honestly

- Six-frame GIF at 768x960, Sunburst medium: **21-27 s** per generation, measured.
- 1536x1920 still at low quality: **24 s**. At high quality, jpeg: **29 s**. The daily engine already tolerates a 300 s curl timeout.
- Per-image pricing was **not** verified here. Do not quote a peso or dollar figure without checking the current OpenAI price sheet.

## 11. Risks

| Risk | Mitigation |
|---|---|
| Tint flicker between frames | `gif_loop.py` colour match |
| Loop seam | Append frame one |
| Baked text breaks in motion | Text stays on static walls, never on the moving object |
| Generation ignores the loop instruction | Six-frame script in the prompt, then check frames 1 and 6 by eye |
| Instagram rejects the GIF | Publish the MP4 twin |
| Facebook counts it as a photo | Compare reach on the first three posts before betting a slot |
| GIF banding on smooth gradients | 128-colour palette without dither; avoid large smooth glows |
| Logo unreadable on a pale corner | Automatic dark ink, brand diamond kept |

## 12. Open questions and next tests

1. **Eight or nine frames at 640x800.** Does more frames buy smoother motion at a smaller size?
2. **Per-frame blink script.** Does naming each frame's eye state make the blink visible, or is the model's motion ceiling the real limit?
3. **Facebook surface.** Does the GIF post show as a photo or a video, and what does that do to reach?
4. **Real cover at high quality.** Run one true daily-cover prompt on `gpt-image-2.6-sunburst` at `1536x1920`, high, and compare typography against 2.5. The synthetic probe already came back crisp in 29.2 s.

## 13. DeepSeek: the model question

The API exposes exactly two models, checked live on 2026-11-26:

| ID | Release | Notes |
|---|---|---|
| `deepseek-flash` | **V4.1 Flash, 2026-10-17** | Latest. The only DeepSeek model with vision. Voice and QA both use it. |
| `deepseek-v4-pro` | V4 Pro GA, 2026-08-13 | Older. Cannot see images. |

The 2026-11-13 release ([DeepSeek news](https://api-docs.deepseek.com/news/news261113/)) added the full app API surface: built-in web search, deep-thinking search, file input, URL reading, safety checks, plus standalone OCR, ASR and TTS. It is **not a new model**. So there is nothing newer to pin, and the honest answer to "update to the latest DeepSeek" is that we are already on it.

What is worth adopting from that release, later: `deepseek_web_search` and `deepseek_read_url` inside the voice call, so the research step reads the article itself instead of only the RSS summary. That is a pipeline code change, not a model change.

DSH itself runs `deepseek-flash` with `reasoningEffort: max` in the desktop profile. No change needed there either.

## 14. Hermes to DSH: what moved and what did not

- **Moved:** the editorial home. This workspace, its brief, its research, its templates and its GIF tooling.
- **Not moved:** the daily run. The `VCPH Daily Drop` Windows task still executes `~/projects/vcphos/vcph_daily.bat` to `vcph_run_local.sh` to `ai_news_discord.py`, reading secrets and state under `C:\Users\viron\.hermes`. Issue 200 posted on 2026-11-26 at 09:03.
- **Retired or dormant:** the V2 queue task still wakes three times a day, but its ledger stopped on 2026-10-15 and the queue has nothing unposted.

Moving the run itself is a separate project: relocate env and state off `~/.hermes`, decide the scheduler, port the 5,900-line engine or rebuild it as a smaller DSH tool. Do not start that on a morning the daily drop is due.

## Sources

- OpenAI, *Introducing Images 2.6*, 2026-11-04: <https://openai.com/index/introducing-images-2-6/>
- QbitAI / 36Kr, *GPT-Image-2.6 full rollout, native GIF and SVG*, 2026-11-05: <https://eu.36kr.com/en/p/4056245120521090>
- DeepSeek API news, *Full-suite app API*, 2026-11-13: <https://api-docs.deepseek.com/news/news261113/>
- DeepSeek API news, *V4.1 Flash 1017*, 2026-10-17: <https://api-docs.deepseek.com/news/news261017/>
- Flixly, *Facebook GIF posts*: <https://www.flixly.ai/blog/facebook-gif-posts>
- Sked Social, *X image size guide 2026*: <https://skedsocial.com/blog/twitter-post-size-guide>
- Wondershare, *How to post GIFs on Instagram*: <https://filmora.wondershare.com/animated-gif/how-to-upload-gif-to-instagram.html>
