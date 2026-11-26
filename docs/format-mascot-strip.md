# MASCOT STRIP

The GIF format. Native GPT Image 2.6, no renderer. First cut 2026-11-26.

## The idea

A recurring **game character** for the drop, drawn by GPT Image 2.6 as a sprite strip and returned by the API as an animated GIF. The character is a glossy mascot with the VCPH diamond for a head, white gloves, white boots. The stage is a platformer level: wide diagonal magenta and black stripes, a dark tiled floor, a pair of gold coins.

The strip is the point. The model draws six sequential poses of the same character on the same stage. The API slices the strip and assembles the GIF. No Python animation, no motion design, no sprite work by hand. Pillow only stamps the wordmark on the frames afterwards.

## The pipeline

1. **Write the strip prompt.** Name the grid (3 columns by 2 rows), the exact character, the exact stage, the camera, and one sentence per panel. Say "only the legs and arms move" and "the character stands in the exact centre of each panel". Name the four colours. Ban text, logos and UI.
2. **Call 2.6** with `768x960`, `quality high`, `output_format gif`, `frame_count 6`, `frame_duration_ms 150`.
3. **Read the frames, not the file.** Six panels rarely means six unique poses. Compare them pairwise. If two panels repeat, cut to the true cycle. The first cut returned four unique poses, so the GIF is four frames.
4. **Stamp the wordmark** with `scripts/gif_loop.py --no-colour-match --no-close --logo-mode light --logo-width 0.30`. Nothing else touches the art.
5. **Write the MP4 twin** for Instagram with the same script.
6. **Gate it.** Character readable at 320 px, the loop has no stutter, no cropped limbs, no text, no grain.

## Measured limits

- **Six frames at 768x960** is the working shape. That is the max frame size for a poster-shaped GIF.
- **Nine frames at 768x960 is accepted by the API but unusable.** The packing forces a 3x3 sheet, the model crops the character inside each cell, and the stripes come back washed pink with ragged edges. Do not use it.
- Panels repeat. Always check for duplicates before choosing the loop.
- The background drifts a little between panels. At this scale it reads as camera wobble, which is acceptable for a game loop. Do not colour-match it; that flattens the character's shading.

## Why no code animation

The code-drawn screen and the animated poster both failed Viron's eye on 2026-11-26. One had no character. The other drifted because the model repainted the whole scene every frame. A sprite strip fixes both: the character is the subject, and the frames are drawn by the same model in one pass, so they belong together.

## Reuse

The character and stage are the template. For a story, change the **action** (run, jump, punch, carry, celebrate) and optionally one prop in the scene. Keep the character, the camera and the stripe wall so the drop has a consistent face.

Open decisions: the character's name, whether it speaks in the caption, and whether the stage changes per story or stays the same arcade wall.
