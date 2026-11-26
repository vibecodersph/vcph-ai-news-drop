# ATTRACT MODE

The GIF format, built in code. First cut 2026-11-26, after Viron rejected the AI-animated poster as "weird".

## Why this exists

The first GIF attempt let GPT Image 2.6 animate the whole poster. It looked wrong for two reasons. The model redraws the entire scene for every frame, so the light drifts and the loop jumps. And the movement is soft and uncanny, because it is guessing at motion between keyframes.

This format does the opposite. **The picture is static and the motion is drawn.** Every moving pixel is a decision in Python: a scan line, a stripe band, a loading bar, a coin, a blink. Nothing drifts, nothing is guessed, and the type is real type.

## The screen

An arcade attract screen, 1080x1350, in four colours: graphite, bone, magenta, brass.

```
VIBE CODERS PH                    AI NEWS DROP
                                   NO. 201
─────────────────────────────────────────────
┌───────────────────────────────────────┐
│  ▪ COIN-OP NA ANG AI                  │  kicker
│                                       │
│  BAWAT                                │  headline line 1
│  PROMPT                               │  headline line 2
│  MAY BAYAD                            │  headline line 3, magenta
│                                       │
│  ▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨      │  animated caution band
│                    1 CREDIT PER PROMPT│
└───────────────────────────────────────┘
LOADING                                077%
▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨░░░░░░░░░░░       loading bar
Hindi na unlimited ang AI.   PRESS START
─────────────────────────────────────────────
CREDITS 01                      (1) INSERT TOKEN
▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨▨      cabinet trim
```

What moves, in one 3.4 s loop:

- a 1 px magenta **scan line** tracking down the marquee, like a phosphor beam,
- the **caution band** inside the marquee, scrolling,
- the **loading bar**, filling from 0 to 100 and resetting with the loop,
- **CREDITS 00 to 01** flipping at the halfway mark,
- the **token** spinning on its vertical axis,
- **PRESS START** blinking at 2.5 Hz,
- the **cabinet trim** at the bottom, scrolling.

Everything else is still. That is deliberate: it keeps the GIF at about **1.2 MB**, and it makes the motion read as a machine, not as a hallucination.

## When to use it

Use it when the story is a **verdict or a stance**, and can be said in three short lines. The arcade frame is a joke about machines wanting a coin, so it suits anything about cost, limits, credits, queues, access, or being played.

Do not use it for a story that needs one specific photograph or object. That is still the poster's job.

## Copy rules

Three headline lines. Short. Each line should survive at 10 characters or fewer, otherwise the auto-fit shrinks it and the three lines drop out of rhythm.

- `kicker`: the setup, one line, uppercase, 30 characters max.
- `lines`: exactly three, uppercase. The third is magenta by default (`accent_line: 2`).
- `sub`: one sentence under the bar. No em dash, no colon.
- `note`: the small line in the marquee. Default `1 CREDIT PER PROMPT`.
- `issue`: the number in the HUD.
- `bar_label`: default `LOADING`.

The text is not a caption. The caption still carries the sources, the take and the question.

## Run it

```powershell
$py = "C:\Users\viron\projects\carousel-app\.venv\Scripts\python.exe"
& $py scripts\attract_mode.py `
    --copy editions\2026-11-27-<slug>\copy.json `
    --gif editions\2026-11-27-<slug>\poster.gif `
    --mp4 editions\2026-11-27-<slug>\poster.mp4 `
    --poster editions\2026-11-27-<slug>\poster.png
```

Outputs: a 900x1125 GIF (about 1.2 MB), a 1080x1350 MP4 for Instagram, and a 1080 still.

## Technical rules

- **Static background.** Never animate the full-bleed stripe field or add a wide sweep. Both make every pixel change every frame, the GIF loses frame diffing, and the file goes from 1.2 MB to 10 MB. This was measured.
- **Encode with ffmpeg**, not Pillow. The writer uses `palettegen` + `paletteuse` with `diff_mode=rectangle`; Pillow writes every frame whole.
- **15 fps, 48 frames.** Smaller than it sounds, and it keeps the arcade stepping.
- **No image model.** The only raster asset is the VCPH diamond, composited in code. The wordmark is set in Cascadia Mono.
- **No em dash, no colon** in the copy.

## Files

- `scripts/attract_mode.py` — the renderer.
- `editions/2026-11-26-attract-mode/` — the first cut: `poster.gif`, `poster.mp4`, `poster.png`, `copy.json`, `contact-sheet.png`.
