# Mascot run, 2026-11-26

Model `gpt-image-2.6-sunburst`, 768x960, quality high, `output_format gif`, `frame_count 6`, `frame_duration_ms 150`.

## Prompt, verbatim

```
A six-frame animation sheet for a 2D platformer game, exactly 3 columns by 2 rows, six equal panels, read left to right then top to bottom. Same character in every panel: an original glossy mascot robot with a faceted magenta diamond for a head, two white eyes, a black body, white gloves and white boots. Same side-on camera, same scale, same position, same stage in every panel. The character stands in the exact centre of each panel with equal empty space on both sides. The stage is a game level: clean flat diagonal magenta and black stripes with no grain and no texture, a dark tiled floor along the bottom, two perfectly still gold coins at the upper left. The animation is a run cycle in place: panel 1 contact with the right foot forward, panel 2 body dips, panel 3 passing pose, panel 4 body rises with the left foot forward, panel 5 contact on the left foot, panel 6 returns exactly to panel 1. Only the legs and arms move. Crisp 3D game render, bold even lighting, four colours only: magenta, black, bone white, gold. No base, no pedestal, no text, no letters, no numbers, no logo, no user interface, no motion blur, no splatter, no noise. Everything invented and fictional.
```

## What came back

Six frames, but only four unique poses. Frames 5 and 6 repeat frames 1 and 2 almost exactly (mean pixel difference 4.4 and 4.2). The real cycle is frames 1 to 4.

| Pair | Mean difference |
|---|---|
| 1 to 2 | 13.4 |
| 2 to 3 | 14.4 |
| 3 to 4 | 14.1 |
| 4 to 1 | 12.1 |

That is a clean four-pose run: contact right, dip, passing, contact left. The GIF uses those four frames at 130 ms.

## Post

Pillow adds the wordmark only: `scripts/gif_loop.py --logo ... --logo-width 0.30 --logo-mode light --no-colour-match --no-close`. Nothing else is composited. The MP4 twin is 1080x1350 for Instagram.

## Output

- `poster.gif` 768x960, 4 frames, 130 ms, 394 KB
- `poster.mp4` 1080x1350, 609 KB
- `poster.png` first frame
- `sprite-strip.png` the six frames as the strip that came back
