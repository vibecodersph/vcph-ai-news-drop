#!/usr/bin/env python
"""Turn a GPT Image 2.6 sprite-sheet GIF into a clean, seamless VCPH loop.

GPT Image 2.6 draws a six-frame animation as ONE sheet, slices it, and hands
back a GIF. Two things are always wrong with the raw file:

1. Global drift. Every frame is redrawn, so the light, tint and framing move a
   little. Played back, the poster flickers.
2. Open loop. Frame six is not frame one, so the loop visibly jumps.

This script fixes both without touching the artwork inside the frame:

- colour-matches every frame to frame one (mean/std per channel),
- appends frame one as the closing frame so the loop closes,
- optionally overlays the VCPH wordmark with a soft dark glow, in code, on
  every frame (baked lettering stays exactly as the model drew it),
- writes an optimised GIF and, with --mp4, a 1080x1350 H.264 clip for the
  platforms that will not take a GIF (Instagram).

Usage (native Windows paths, the venv that has Pillow):
    python gif_loop.py --gif raw.gif --out loop.gif --logo assets/vibecodersph_logo.png
    python gif_loop.py --gif raw.gif --out loop.gif --mp4 loop.mp4

Run with: C:/Users/viron/projects/carousel-app/.venv/Scripts/python.exe
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter


def load_frames(path: Path) -> tuple[list[Image.Image], int]:
    im = Image.open(path)
    duration = int(im.info.get("duration") or 200)
    frames: list[Image.Image] = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        frames.append(im.convert("RGB"))
    return frames, duration


def match_colour(frame: Image.Image, reference: Image.Image) -> Image.Image:
    """Reinhard-style per-channel mean/std match against the reference frame."""
    channels = []
    for band in range(3):
        src = frame.getchannel(band)
        ref = reference.getchannel(band)
        src_mean, src_std = _mean_std(src)
        ref_mean, ref_std = _mean_std(ref)
        scale = ref_std / src_std if src_std > 1e-6 else 1.0
        lut = [
            max(0, min(255, int(round((value - src_mean) * scale + ref_mean))))
            for value in range(256)
        ]
        channels.append(src.point(lut))
    return Image.merge("RGB", channels)


def _mean_std(band: Image.Image) -> tuple[float, float]:
    hist = band.histogram()
    total = sum(hist)
    if total == 0:
        return 0.0, 1.0
    mean = sum(i * count for i, count in enumerate(hist)) / total
    variance = sum(count * (i - mean) ** 2 for i, count in enumerate(hist)) / total
    return mean, max(variance**0.5, 1e-6)


def overlay_logo(
    frame: Image.Image,
    logo: Image.Image,
    width_ratio: float,
    margin_ratio: float,
    mode: str = "auto",
) -> Image.Image:
    """Wordmark bottom-right, in the ink that reads on whatever sits behind it."""
    base = frame.convert("RGBA")
    w, h = base.size
    # The source PNG is a wide canvas with empty margins; crop to the visible mark.
    logo = logo.crop(logo.getbbox()) if logo.getbbox() else logo
    target_w = max(1, int(w * width_ratio))
    scale = target_w / logo.width
    mark = logo.resize((target_w, max(1, int(logo.height * scale))), Image.LANCZOS)
    margin = int(w * margin_ratio)
    x = w - mark.width - margin
    y = h - mark.height - margin

    # What is actually behind the wordmark decides the ink, the way the poster
    # skill picks a dark logo on a pale card.
    behind = base.crop((x, y, x + mark.width, y + mark.height)).convert("L")
    histogram = behind.histogram()
    luminance = sum(i * n for i, n in enumerate(histogram)) / max(1, behind.width * behind.height)
    total = max(1, behind.width * behind.height)
    running, median = 0, 0
    for value, count in enumerate(histogram):
        running += count
        if running >= total / 2:
            median = value
            break
    ink = "dark" if mode == "auto" and median > 125 else ("light" if mode == "auto" else mode)

    if ink == "dark":
        mark = _darken_neutral(mark)
    elif luminance < 110:
        # Light ink on a dark corner gets the faint glow the brand asks for.
        from PIL import ImageDraw

        glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
        pad_x, pad_y = int(mark.width * 0.45), int(mark.height * 0.9)
        box = (
            max(0, x - pad_x),
            max(0, y - pad_y),
            min(w, x + mark.width + pad_x),
            min(h, y + mark.height + pad_y),
        )
        draw = ImageDraw.Draw(glow)
        draw.ellipse(box, fill=(0, 0, 0, 90))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=int(w * 0.035)))
        base = Image.alpha_composite(base, glow)

    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(mark, (x, y), mark)
    return Image.alpha_composite(base, layer)


def _darken_neutral(mark: Image.Image, threshold: int = 40) -> Image.Image:
    """Turn the pale wordmark graphite but keep the brand's coloured diamond."""
    out = mark.copy()
    pixels = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = pixels[x, y]
            if a > 140 and max(r, g, b) - min(r, g, b) < threshold:
                pixels[x, y] = (38, 38, 38, 255)
    return out


def to_gif(frames: list[Image.Image], duration: int, out: Path) -> None:
    paletted = [f.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    paletted[0].save(
        out,
        save_all=True,
        append_images=paletted[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )


def to_mp4(frames: list[Image.Image], duration: int, out: Path, repeats: int = 3) -> None:
    """Instagram will not take a GIF; give it a silent looping H.264 clip."""
    import tempfile

    w, h = 1080, 1350
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        sequence = frames * max(1, repeats)
        for i, frame in enumerate(sequence):
            frame.resize((w, h), Image.LANCZOS).save(tmp_dir / f"f{i:04d}.png")
        fps = max(1, round(1000 / duration))
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-framerate", str(fps),
                "-i", str(tmp_dir / "f%04d.png"),
                "-vf", "format=yuv420p",
                "-c:v", "libx264", "-crf", "18", "-movflags", "+faststart",
                str(out),
            ],
            check=True,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Close and clean a GPT Image 2.6 GIF loop.")
    parser.add_argument("--gif", required=True, type=Path, help="raw GIF from GPT Image 2.6")
    parser.add_argument("--out", required=True, type=Path, help="finished GIF")
    parser.add_argument("--logo", type=Path, help="transparent VCPH wordmark")
    parser.add_argument("--logo-mode", choices=["auto", "light", "dark"], default="auto",
                        help="auto picks dark ink on a pale corner, light ink on a dark one")
    parser.add_argument("--logo-width", type=float, default=0.22, help="wordmark width as a share of frame width")
    parser.add_argument("--logo-margin", type=float, default=0.035, help="margin as a share of frame width")
    parser.add_argument("--mp4", type=Path, help="also write a 1080x1350 H.264 clip")
    parser.add_argument("--repeat", type=int, default=3, help="loops inside the MP4")
    parser.add_argument("--no-colour-match", action="store_true", help="skip frame colour normalisation")
    parser.add_argument("--no-close", action="store_true", help="do not append frame one (the sequence already loops)")
    args = parser.parse_args()

    frames, duration = load_frames(args.gif)
    if len(frames) < 2:
        print(f"error: {args.gif} has fewer than two frames", file=sys.stderr)
        return 1

    reference = frames[0]
    if not args.no_colour_match:
        frames = [reference] + [match_colour(f, reference) for f in frames[1:]]

    logo = None
    if args.logo:
        logo = Image.open(args.logo).convert("RGBA")
        frames = [overlay_logo(f, logo, args.logo_width, args.logo_margin, args.logo_mode) for f in frames]

    # Close the loop by returning to the opening frame.
    if not args.no_close:
        frames.append(frames[0])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if logo:
        to_gif([f.convert("RGB") for f in frames], duration, args.out)
    else:
        to_gif(frames, duration, args.out)
    print(f"wrote {args.out} ({len(frames)} frames, {duration}ms, {args.out.stat().st_size / 1024:.0f} KB)")

    if args.mp4:
        to_mp4(frames, duration, args.mp4, args.repeat)
        print(f"wrote {args.mp4} ({args.mp4.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



