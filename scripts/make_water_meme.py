#!/usr/bin/env python
"""Build the 'Inuubos niyo tubig namin' meme from the woman-yelling-at-cat plate.

Caption is composited, never generated: exact spelling, exact placement.
The joke is one line. The cat is the AI the commenter actually uses, and it is
not hosted in the Philippines.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "assets" / "templates" / "woman-yelling-at-cat.jpg"
OUT = ROOT / "editions" / "2026-12-01-water-meme" / "meme.png"
LOGO = ROOT / "assets" / "vibecodersph_logo.png"

W = 1080
IMPACT = "C:/Windows/Fonts/impact.ttf"


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(IMPACT, size)


def draw_stroked(draw, xy, text, size, fill, stroke=8, anchor="ma"):
    draw.text(xy, text, font=font(size), fill=fill, stroke_width=stroke,
              stroke_fill=(0, 0, 0), anchor=anchor)


def main() -> None:
    plate = Image.open(TEMPLATE).convert("RGB")
    plate = plate.resize((W, int(W * plate.height / plate.width)), Image.LANCZOS)
    canvas = plate.copy()
    draw = ImageDraw.Draw(canvas)

    # The shout, in the template's white band, allowed to overlap the scene.
    draw_stroked(draw, (W // 2, 16), "INUUBOS NIYO", 82, "white", 9, "ma")
    draw_stroked(draw, (W // 2, 102), "TUBIG NAMIN", 82, "white", 9, "ma")

    # Bottom caption bar carries the punchline at a size that survives the feed.
    bar_top = canvas.height - 82
    draw.rectangle([0, bar_top, W, canvas.height], fill=(8, 8, 8))
    draw.text((W // 2 - 60, bar_top + 20), "ChatGPT, sa ibang bansa po ako",
              font=font(42), fill="white", anchor="ma")

    # Small brand mark inside the bar, right side, light on the black.
    logo = Image.open(LOGO).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    target_w = 132
    logo = logo.resize((target_w, int(logo.height * target_w / logo.width)), Image.LANCZOS)
    canvas.paste(logo, (W - logo.width - 22, bar_top + (82 - logo.height) // 2), logo)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"wrote {OUT} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()




