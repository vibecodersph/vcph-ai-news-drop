# SPRITE STRIP

The GIF format. Native GPT Image 2.6, reference-conditioned, no animation code.

## What it is

An **original pixel-art game cast** for the drop, and a **sprite strip** of one character running through a striped platformer stage. The strip is drawn by GPT Image 2.6 as one sheet, sliced by the API, and returned as a GIF.

The cast lives in `editions/2026-11-26-coder-run/cast.png`:

1. Tarsier in a magenta hoodie with a phone.
2. Coder girl: backwards cap, headphones, bomber jacket, high-tops. **Protagonist.**
3. Masked arcade fighter with a glowing baton.
4. CRT-headed service robot.

## The pipeline that works

1. **Generate a concept sheet** at 1536x1536, 2x2, one panel per character, same palette and stage. This is where the character design is decided.
2. **Crop one character** out of the sheet.
3. **Edit endpoint, not generation.** `POST /v1/images/edits` with the cropped character as `image`, plus `frame_count` and `output_format=gif`. This is the unlock: a plain text prompt loses the face and clothes, the reference keeps them.
4. **Check the loop.** Compare frame six against frame one. If the difference is in the same range as the other transitions, the cycle is real. If it spikes, trim to the true cycle.
5. **Fix drifted colour only.** The model sometimes returns a stripe in the wrong hue. Remap that one hue; do not touch the art.
6. **Stamp the wordmark** with Pillow, bottom right, light on the dark floor. Nothing else is composited.
7. **Write the MP4 twin** at 1080x1350 for Instagram.

## Measured limits

- **Six frames at 768x960** is the working shape. That is the max frame size for a 4:5 GIF.
- **Nine frames at 768x960 is accepted and unusable.** 3x3 packing crops the character and washes the stripes.
- **Reference edits accept `frame_count` and `output_format=gif`.** Verified 2026-11-26.
- Without a reference, the strip drifts: different hair, different jacket, different face.
- Panels repeat. Always check before choosing the loop.

## Files

- `scripts/gif_loop.py`  logo, loop close if needed, MP4 twin.
- `editions/2026-11-26-coder-run/`  the cast, the strip, the GIF, the prompt, the outputs.

## Reuse

Crop a different character from `cast.png`, keep the same edit prompt, change only the action (run, jump, punch, carry, celebrate). The stage stays the same so the drop has one visual world.

Open decisions: the characters need names, and the coder girl needs a sign-off as the face of the drop.
