# ARCHIVED 2026-11-26. Viron rejected the typographic arcade screen.
# The GIF lane is the native sprite strip: docs/format-mascot-strip.md.
#!/usr/bin/env python
"""ATTRACT MODE: a code-drawn arcade-screen GIF for the Vibe Coders PH drop.

No image model, no sprite sheet, no drift. Every pixel of motion is drawn here:
the diagonal stripe field, the marquee that the stripes sweep across, the
striped credits bar, the flipping coin, the blink, the CRT scanlines, and the
VCPH diamond and wordmark, composited last.

The look is an arcade attract screen: bone marquee, graphite cabinet, magenta
as the only loud colour, one brass accent. The idea is a single opinion that a
game screen can carry: every prompt costs a credit.

Render one still to check the layout:
    python attract_mode.py --still out.png
Render the loop:
    python attract_mode.py --gif out.gif --mp4 out.mp4
"""

from __future__ import annotations

import argparse
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
FPS = 15
DURATION_MS = 66
N_FRAMES = 48

INK = (11, 10, 13, 255)
CABINET = (11, 10, 13, 255)
CABINET_2 = (19, 16, 22, 255)
BONE = (241, 236, 226, 255)
MAGENTA = (230, 0, 126, 255)
MAGENTA_DARK = (150, 0, 82, 255)
BRASS = (201, 164, 90, 255)
GREY = (150, 145, 155, 255)
HAIR = (255, 255, 255, 38)

FONT_DIR = Path("C:/Windows/Fonts")
HEAD_FONT = FONT_DIR / "bahnschrift.ttf"
MONO_FONT = FONT_DIR / "CascadiaMono.ttf"

PANEL = (72, 200, 1008, 860)
PAD = 56


def head(size: int, variation: str = "Bold Condensed") -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(HEAD_FONT), size)
    try:
        font.set_variation_by_name(variation)
    except Exception:
        pass
    return font


def mono(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(MONO_FONT), size)
    if bold:
        try:
            font.set_variation_by_name("Bold")
        except Exception:
            pass
    else:
        try:
            font.set_variation_by_name("Regular")
        except Exception:
            pass
    return font


def tracked_width(s: str, font: ImageFont.FreeTypeFont, tracking: int) -> float:
    return sum(font.getlength(ch) for ch in s) + tracking * max(0, len(s) - 1)


def draw_tracked(draw: ImageDraw.ImageDraw, xy, s, font, fill, tracking=0) -> None:
    x, y = xy
    for ch in s:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking


def draw_tracked_right(draw: ImageDraw.ImageDraw, xy, s, font, fill, tracking=0) -> None:
    x, y = xy
    draw_tracked(draw, (x - tracked_width(s, font, tracking), y), s, font, fill, tracking)


def fit_head(text: str, max_width: int, start: int, variation="Bold Condensed") -> ImageFont.FreeTypeFont:
    size = start
    while size > 20:
        font = head(size, variation)
        if tracked_width(text, font, 0) <= max_width:
            return font
        size -= 2
    return head(20, variation)


def stripe_field(width: int, height: int, pitch: int, color_a, color_b, offset: int = 0) -> Image.Image:
    """45 degree stripes, period `pitch` horizontally, shifted by `offset`."""
    img = Image.new("RGBA", (width, height), color_a)
    draw = ImageDraw.Draw(img)
    step = pitch
    span = width + height
    start = -(height) - step + (offset % step)
    for x in range(start, span + step, step):
        draw.polygon(
            [(x, height), (x + step // 2, height), (x + step // 2 + height, 0), (x + height, 0)],
            fill=color_b,
        )
    return img


def panel_stripes(width: int, height: int, offset: int) -> Image.Image:
    """The marquee's own stripe band, tighter and louder."""
    pitch = 18
    img = Image.new("RGBA", (width, height), MAGENTA)
    draw = ImageDraw.Draw(img)
    for x in range(-height - pitch + (offset % pitch), width + height + pitch, pitch):
        draw.polygon(
            [(x, height), (x + 7, height), (x + 7 + height, 0), (x + height, 0)],
            fill=INK,
        )
    return img


def load_stripes(width: int, height: int, offset: int) -> Image.Image:
    pitch = 16
    img = Image.new("RGBA", (width, height), MAGENTA)
    draw = ImageDraw.Draw(img)
    for x in range(-height - pitch + (offset % pitch), width + height + pitch, pitch):
        draw.polygon(
            [(x, height), (x + 9, height), (x + 9 + height, 0), (x + height, 0)],
            fill=MAGENTA_DARK,
        )
    return img


DEFAULT_COPY = {
    "kicker": "COIN-OP NA ANG AI",
    "lines": ["BAWAT", "PROMPT", "MAY BAYAD"],
    "accent_line": 2,
    "sub": "Hindi na unlimited ang AI.",
    "issue": "201",
    "note": "1 CREDIT PER PROMPT",
    "bar_label": "LOADING",
}


def load_copy(path: Path | None) -> dict:
    copy = dict(DEFAULT_COPY)
    if path:
        import json

        copy.update(json.loads(path.read_text(encoding="utf-8")))
    lines = copy.get("lines") or []
    if len(lines) != 3:
        raise SystemExit("copy.lines must hold exactly three lines; the marquee is built for three")
    return copy


def build_panel(copy: dict) -> Image.Image:
    """Bone marquee with the kicker, three headline lines and the stripe band."""
    x0, y0, x1, y1 = PANEL
    pw, ph = x1 - x0, y1 - y0
    panel = Image.new("RGBA", (pw, ph), BONE)
    draw = ImageDraw.Draw(panel)

    inner = pw - PAD * 2
    kick_font = mono(24, bold=True)
    draw.rectangle([PAD, 40, PAD + 12, 54], fill=MAGENTA)
    draw_tracked(draw, (PAD + 28, 44), copy["kicker"].upper(), kick_font, INK, 4)

    accent = int(copy.get("accent_line", 2))
    y = 96
    for index, text in enumerate(copy["lines"]):
        font = fit_head(text.upper(), inner, 150)
        draw.text((PAD - 5, y), text.upper(), font=font, fill=MAGENTA if index == accent else INK)
        y += 146

    band_y = 566
    # the band itself is drawn per frame in render(), so it can move

    note_font = mono(18, bold=False)
    draw_tracked_right(draw, (pw - PAD, band_y + 48), copy["note"].upper(), note_font, (60, 55, 62, 255), 1)
    return panel


def build_overlays() -> tuple[Image.Image, Image.Image]:
    """Scanlines and vignette, composited on every frame for the CRT feel."""
    scan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(scan)
    for y in range(0, H, 4):
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, 12))
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    vdraw.rectangle([0, 0, W, H], fill=(0, 0, 0, 0))
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    edraw = ImageDraw.Draw(edge)
    edraw.rectangle([0, 0, W - 1, H - 1], outline=(0, 0, 0, 170), width=70)
    edge = edge.filter(ImageFilter.GaussianBlur(60))
    return scan, edge


def draw_coin(frame: Image.Image, cx: int, cy: int, radius: int, phase: float) -> None:
    """A token spinning on its vertical axis: width collapses to an edge."""
    draw = ImageDraw.Draw(frame)
    w = abs(math.cos(phase))
    rx = max(4, int(radius * (0.12 + 0.88 * w)))
    ry = radius
    if w < 0.16:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=BRASS)
        return
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=BRASS)
    draw.ellipse([cx - rx + 7, cy - ry + 7, cx + rx - 7, cy + ry - 7], fill=MAGENTA)
    if w > 0.32:
        draw.text((cx, cy), "1", font=mono(int(radius * 1.05), True), fill=BONE, anchor="mm")


def draw_corner_brackets(frame: Image.Image) -> None:
    draw = ImageDraw.Draw(frame)
    m, ln = 40, 54
    for x, y, dx, dy in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        draw.line([(x, y), (x + ln * dx, y)], fill=(255, 255, 255, 60), width=3)
        draw.line([(x, y), (x, y + ln * dy)], fill=(255, 255, 255, 60), width=3)


def render(frames: int = N_FRAMES, scanlines: bool = True, bg_drift: bool = False, sweep_on: bool = False, copy: dict | None = None) -> list[Image.Image]:
    logo = Image.open(Path(__file__).resolve().parent.parent / "assets" / "vibecodersph_logo.png").convert("RGBA")
    diamond = logo.crop((0, 120, 420, 960))
    diamond = diamond.crop(diamond.getbbox())
    diamond.thumbnail((60, 60), Image.LANCZOS)

    copy = copy or dict(DEFAULT_COPY)
    panel = build_panel(copy)
    scan, vignette = build_overlays()

    bg_width = W + 28
    bg_pitch = 24
    background = stripe_field(bg_width, H, bg_pitch, CABINET, CABINET_2, offset=0)

    hud_font = mono(22, True)
    hud_font_s = mono(18, False)
    strip_h = 34
    inner = (PANEL[2] - PANEL[0]) - PAD * 2

    out: list[Image.Image] = []
    for f in range(frames):
        t = f / frames
        frame = Image.new("RGBA", (W, H), CABINET)
        frame.paste(background, (-((f * 2) % 24) if bg_drift else 0, 0))

        # Top HUD
        draw = ImageDraw.Draw(frame)
        frame.paste(diamond, (72, 58), diamond)
        draw_tracked(draw, (146, 62), "VIBE CODERS PH", mono(26, True), BONE, 4)
        draw_tracked_right(draw, (W - 72, 58), "AI NEWS DROP", hud_font, BONE[:3] + (190,), 3)
        draw_tracked_right(draw, (W - 72, 92), "NO. " + copy["issue"], hud_font_s, GREY, 2)
        draw.line([(72, 152), (W - 72, 152)], fill=HAIR, width=2)

        # Panel with its magenta offset shadow
        px0, py0, px1, py1 = PANEL
        frame.paste(Image.new("RGBA", (px1 - px0, py1 - py0), MAGENTA), (px0 + 16, py0 + 16))
        jitter = 3 if 22 <= f <= 23 else 0
        live_panel = panel.copy()
        live_panel.paste(panel_stripes(inner, strip_h, f * 3), (PAD, 566))

        # A thin magenta scan bar tracks down the marquee once per loop.
        scan_h = py1 - py0
        sy = int(-40 + t * (scan_h + 80))
        layer = Image.new("RGBA", live_panel.size, (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(layer)
        ldraw.rectangle([0, sy, px1 - px0, sy + 1], fill=(230, 0, 126, 80))
        live_panel = Image.alpha_composite(live_panel, layer)

        frame.paste(live_panel, (px0 + jitter, py0))

        # Load bar
        bar_x0, bar_y0, bar_x1, bar_y1 = 72, 936, 1008, 992
        draw_tracked(draw, (bar_x0, 902), copy["bar_label"].upper(), mono(18, True), GREY, 3)
        draw_tracked_right(draw, (bar_x1, 902), f"{int(min(1, max(0, (t - 0.08) / 0.86)) * 100):03d}%", mono(18, True), GREY, 1)
        draw.rectangle([bar_x0, bar_y0, bar_x1, bar_y1], fill=(30, 26, 34, 255), outline=(255, 255, 255, 46), width=2)
        progress = min(1.0, max(0.0, (t - 0.08) / 0.86))
        fill_w = int((bar_x1 - bar_x0 - 8) * progress)
        if fill_w > 4:
            strip = load_stripes(fill_w, bar_y1 - bar_y0 - 8, f * 4)
            frame.paste(strip, (bar_x0 + 4, bar_y0 + 4))

        # Subline and PRESS START
        draw.text((72, 1026), copy["sub"], font=mono(32, True), fill=BONE)
        if (f // 3) % 2 == 0:
            draw_tracked_right(draw, (W - 72, 1030), "PRESS START", mono(26, True), MAGENTA, 3)

        draw.line([(72, 1100), (W - 72, 1100)], fill=HAIR, width=2)

        # Credits: 00 until the bar is half full, then 01 with a flash
        credit = "01" if progress >= 0.5 else "00"
        draw_tracked(draw, (72, 1124), "CREDITS", mono(18, True), GREY, 4)
        credit_color = MAGENTA if credit == "01" and progress < 0.62 else BONE
        draw.text((68, 1150), credit, font=mono(86, True), fill=credit_color)

        # Cabinet trim: a thin animated stripe rule above the bottom edge
        frame.paste(panel_stripes(936, 8, f * 3), (72, 1248))

        # Coin and the insert line
        draw_coin(frame, 900, 1178, 44, 2 * math.tau * t)
        draw_tracked_right(draw, (838, 1162), "INSERT TOKEN", mono(22, True), GREY, 2)

        # CRT finish and the reset flash
        if scanlines:
            frame = Image.alpha_composite(frame, scan)
        frame = Image.alpha_composite(frame, vignette)
        draw_corner_brackets(frame)
        if f == 0:
            # a single bright scanline across the bar marks the reset, not a full white frame
            pass

        out.append(frame.convert("RGB"))
    return out


def write_gif(frames: list[Image.Image], path: Path, width: int = 900, colors: int = 128) -> None:
    """ffmpeg knows how to write a GIF with transparent frame diffs; Pillow does not."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for i, frame in enumerate(frames):
            frame.save(tmp_dir / f"f{i:04d}.png")
        vf = (
            f"scale={width}:-1:flags=lanczos,split[s0][s1];"
            f"[s0]palettegen=stats_mode=diff:max_colors={colors}[p];"
            "[s1][p]paletteuse=dither=none:diff_mode=rectangle"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
             "-i", str(tmp_dir / "f%04d.png"), "-vf", vf, "-loop", "0", str(path)],
            check=True,
        )


def write_mp4(frames: list[Image.Image], path: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for i, frame in enumerate(frames):
            frame.save(tmp_dir / f"f{i:04d}.png")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
             "-i", str(tmp_dir / "f%04d.png"), "-vf", "format=yuv420p",
             "-c:v", "libx264", "-crf", "18", "-movflags", "+faststart", str(path)],
            check=True,
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--still", type=Path, help="render one frame to this PNG")
    parser.add_argument("--gif", type=Path)
    parser.add_argument("--mp4", type=Path)
    parser.add_argument("--contact", type=Path, help="write a contact sheet")
    parser.add_argument("--poster", type=Path, help="save one frame as a 1080x1350 still")
    parser.add_argument("--copy", type=Path, help="JSON copy file: kicker, lines, accent_line, sub, issue, note")
    args = parser.parse_args()

    frames = render(copy=load_copy(args.copy))
    if args.still:
        frames[10].save(args.still)
        print(f"wrote {args.still}")
    if args.gif:
        write_gif(frames, args.gif)
        print(f"wrote {args.gif} ({args.gif.stat().st_size / 1024:.0f} KB)")
    if args.mp4:
        write_mp4(frames, args.mp4)
        print(f"wrote {args.mp4} ({args.mp4.stat().st_size / 1024:.0f} KB)")
    if args.poster:
        frames[36].save(args.poster)
        print(f"wrote {args.poster}")
    if args.contact:
        pick = [frames[i] for i in (0, 6, 12, 18, 24, 30, 36, 42)]
        tw = 270
        th = int(tw * H / W)
        sheet = Image.new("RGB", (tw * len(pick), th), (255, 255, 255))
        for i, fr in enumerate(pick):
            sheet.paste(fr.resize((tw, th), Image.LANCZOS), (i * tw, 0))
        sheet.save(args.contact)
        print(f"wrote {args.contact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())













