# The coder run, 2026-11-26

Native GPT Image 2.6, reference-conditioned sprite strip. No Python animation.

## Step 1: the cast

`cast.png` is the concept sheet: four original 16-bit characters on the striped stage. Panel two, the coder, is the protagonist.

Prompt:

```
A single 2 by 2 character concept sheet for a 16-bit pixel art arcade game, four equal panels separated by thin black lines. Same style and palette in all four panels: crisp chunky pixels, no anti-aliasing, four colours only, magenta, black, bone white, gold. Each panel shows one original playable character, full body, three-quarter view, standing on a stage of wide diagonal magenta and black stripes with a dark tiled floor. Panel one top left: a tiny wide-eyed tarsier in an oversized magenta hoodie holding a small phone. Panel two top right: a young coder in a backwards cap and big headphones with a holographic keyboard floating at the waist. Panel three bottom left: a masked arcade fighter with a glowing baton and high-top sneakers. Panel four bottom right: a small service robot with a cracked CRT screen for a face and one antenna. No text, no letters, no numbers, no logos, no user interface. Everything invented and fictional.
```

## Step 2: the strip, conditioned on the character

A plain text prompt for the strip loses the face and the jacket. The fix is the **edits endpoint** with the cropped character as the reference:

```
POST /v1/images/edits
  model=gpt-image-2.6-sunburst
  image=@concept_coder.png
  size=768x960
  quality=high
  output_format=gif
  frame_count=6
  frame_duration_ms=130
```

Prompt:

```
Using the exact character from the reference image, create a six-frame sprite sheet for a 16-bit pixel art platformer, exactly 3 columns by 2 rows, six equal panels, read left to right then top to bottom. Keep the character design exactly: backwards magenta cap, big headphones, black bomber jacket with magenta sleeves, baggy black trousers, chunky high-top sneakers. The stage is spotless and flat: only wide magenta and black diagonal stripes, and a clean black floor crossed by one thin gold grid line. No pink blobs, no splatter, no texture, no extra colours. Two gold coins at the upper left, nothing else. The character is exactly centred in every panel, full body, feet on the floor, same size in every panel. The animation is a run cycle in place: contact right foot forward, dip, passing with one knee high, contact left foot forward, dip, back to the first pose. Only the legs and arms move. Crisp chunky pixels, no anti-aliasing. No text, no letters, no numbers, no logos, no user interface. Everything invented and fictional.
```

## Step 3: what came back

Six frames, 768x960, 130 ms. The loop is clean: frame six against frame one measures 6.3 mean difference, while the other transitions measure 25 to 29. That is a real cycle, so all six frames stay and nothing is appended.

The model drifted one colour: the black stripes came back coral (236, 78, 70). That single hue was remapped to near black before encoding. Nothing else was touched.

Pillow then stamped the wordmark, bottom right, light on the black floor.

## Outputs

- `poster.gif` 768x960, six frames, 130 ms, 794 KB
- `poster.mp4` 1080x1350 for Instagram
- `poster.png` first frame
- `sprite-strip.png` the six frames as the strip
- `cast.png` the four-character concept sheet
