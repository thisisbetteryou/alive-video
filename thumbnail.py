"""
thumbnail.py - draws a 1280x720 "THIS VIDEO IS ALIVE" thumbnail with the live view count.
Test it alone:  python thumbnail.py 841924
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import config

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",        # macOS
    "/Library/Fonts/Arial Bold.ttf",                             # macOS (older)
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",      # Linux / GitHub Actions
    "C:/Windows/Fonts/arialbd.ttf",                              # Windows
]
MONO_CANDIDATES = [
    "/System/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "C:/Windows/Fonts/consolab.ttf",
]


def _font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)  # Pillow 10.1+


def _centered(draw, y, text, font, fill, width=1280):
    w = draw.textbbox((0, 0), text, font=font)[2]
    draw.text(((width - w) / 2, y), text, font=font, fill=fill)


def make_thumbnail(views: int, out_path: Path) -> Path:
    img = Image.new("RGB", (1280, 720), config.THUMB_BG)
    d = ImageDraw.Draw(img)

    _centered(d, 60, config.THUMB_TOP_TEXT, _font(FONT_CANDIDATES, 96), config.THUMB_WHITE)
    _centered(d, 165, config.THUMB_MAIN_TEXT, _font(FONT_CANDIDATES, 130), config.THUMB_YELLOW)

    label_font = _font(MONO_CANDIDATES, 40)
    label = config.THUMB_LABEL
    lw = d.textbbox((0, 0), label, font=label_font)[2]
    x = (1280 - lw) / 2 + 20
    d.ellipse((x - 44, 397, x - 16, 425), fill=config.THUMB_RED)  # red "live" dot
    d.text((x, 390), label, font=label_font, fill=config.THUMB_WHITE)

    number = f"{views:,}"
    size = 170 if len(number) <= 9 else 140
    num_font = _font(MONO_CANDIDATES, size)
    # cheap RGB-split glitch: red and cyan copies offset behind the main number
    w = d.textbbox((0, 0), number, font=num_font)[2]
    nx, ny = (1280 - w) / 2, 460
    d.text((nx - 6, ny), number, font=num_font, fill=(255, 0, 60))
    d.text((nx + 6, ny), number, font=num_font, fill=(0, 220, 255))
    d.text((nx, ny), number, font=num_font, fill=config.THUMB_YELLOW)

    img.save(out_path, "PNG", optimize=True)  # well under YouTube's 2 MB limit
    return out_path


if __name__ == "__main__":
    v = int(sys.argv[1]) if len(sys.argv) > 1 else 841924
    print(make_thumbnail(v, Path(__file__).parent / "thumbnail_preview.png"))
