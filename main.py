#!/usr/bin/env python3
"""Front page for Wednesday 25 November 2026.

Draws a 1024x1024 newspaper front page with PIL: a US-economy hero
(Q3 GDP revised to 4.3%, October PCE 3.8%, core PCE 3.3%, Fed hike
talk ahead of the 8-9 December meeting) and three minis below it:
Trump-Rutte at Mar-a-Lago, Sporting 2-2 Manchester United in Lisbon,
and the UN Day for the Elimination of Violence against Women.

Local drawing only, no network. The PNG is byte-identical on
every run.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
PAPER = (247, 241, 222)
INK = (18, 18, 18)
RED = (178, 34, 24)
GREEN = (30, 122, 70)
BLUE = (29, 78, 158)
ORANGE = (232, 106, 28)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD_PATH = FONT_DIR / "DejaVuSans-Bold.ttf"
PLAIN_PATH = FONT_DIR / "DejaVuSans.ttf"

_cache = {}


def face(path, size):
    """Load (and cache) a TrueType face at the requested size."""
    key = (str(path), size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(path), size)
    return _cache[key]


def text_width(text, font, tracking=0):
    """Width of text drawn with extra space between characters."""
    if not text:
        return 0
    total = sum(font.getlength(ch) for ch in text)
    return total + tracking * (len(text) - 1)


def shrink_to_fit(path, text, start, limit, tracking=0):
    """Largest font size (stepping down by 2) that fits `limit` px."""
    size = start
    while size > 10:
        font = face(path, size)
        if text_width(text, font, tracking) <= limit:
            return font
        size -= 2
    return face(path, 10)


def tracked(draw, cx, y, text, font, fill, tracking=0):
    """Draw text centred on cx with letter spacing."""
    x = cx - text_width(text, font, tracking) / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking


def centred(draw, cx, y, text, font, fill):
    """Draw text centred on cx, top edge at y."""
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def four_point_star(cx, cy, outer, inner):
    """Outline points of a compass star: N/E/S/W tips, notched sides."""
    points = []
    for i in range(8):
        radius = outer if i % 2 == 0 else inner
        angle = math.radians(-90 + i * 45)
        points.append((cx + radius * math.cos(angle),
                       cy + radius * math.sin(angle)))
    return points


def draw_flag(draw, x, y, w, h):
    """Small US flag: seven stripes and a blue canton with dot stars."""
    bands = 7
    for i in range(bands):
        y0 = y + i * h // bands
        y1 = y + (i + 1) * h // bands
        if i % 2 == 0:
            draw.rectangle([x, y0, x + w, y1], fill=RED)
    canton_w = int(w * 0.52)
    canton_h = 3 * h // bands
    draw.rectangle([x, y, x + canton_w, y + canton_h], fill=BLUE)
    for row in range(2):
        for col in range(5):
            sx = x + 10 + col * 16
            sy = y + 8 + row * 13
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=PAPER)


def draw_masthead(draw):
    font = shrink_to_fit(BOLD_PATH, "WEDNESDAY 25 NOVEMBER 2026", 58, 940,
                         tracking=3)
    tracked(draw, SIZE // 2, 28, "WEDNESDAY 25 NOVEMBER 2026", font, INK,
            tracking=3)
    draw.rectangle([40, 104, 984, 110], fill=RED)


def draw_hero(draw):
    draw.rectangle([40, 126, 984, 630], outline=INK, width=3)
    centred(draw, SIZE // 2, 146, "WASHINGTON \u2014 THE ECONOMY",
            face(PLAIN_PATH, 25), INK)

    head1 = shrink_to_fit(BOLD_PATH, "GROWTH JUMPS,", 80, 900)
    centred(draw, SIZE // 2, 166, "GROWTH JUMPS,", head1, INK)
    head2 = shrink_to_fit(BOLD_PATH, "PRICES STAY HOT", 80, 900)
    centred(draw, SIZE // 2, 246, "PRICES STAY HOT", head2, RED)

    # Bar chart: Q2 2.2% (black) against Q3 4.3% (red), same scale.
    base = 505
    scale = 135 / 4.3
    q2_h = round(2.2 * scale)
    q3_h = round(4.3 * scale)
    draw.rectangle([150, base - q2_h, 246, base], fill=INK)
    draw.rectangle([296, base - q3_h, 392, base], fill=RED)
    draw.line([120, base, 430, base], fill=INK, width=3)
    centred(draw, 198, base - q2_h - 34, "2.2%", face(BOLD_PATH, 26), INK)
    centred(draw, 344, base - q3_h - 34, "4.3%", face(BOLD_PATH, 26), RED)
    centred(draw, 198, base + 8, "Q2", face(PLAIN_PATH, 24), INK)
    centred(draw, 344, base + 8, "Q3", face(PLAIN_PATH, 24), INK)

    # Giant figure on the right of the chart.
    big = shrink_to_fit(BOLD_PATH, "4.3%", 116, 400)
    centred(draw, 720, 352, "4.3%", big, RED)
    centred(draw, 720, 476, "GDP GROWTH, Q3", face(BOLD_PATH, 30), INK)
    centred(draw, 720, 510, "FASTEST IN 3 YEARS", face(BOLD_PATH, 30), INK)

    centred(draw, SIZE // 2, 548,
            "OCT PCE 3.8% \u2014 CORE 3.3%, HIGHEST SINCE NOV 2023",
            face(BOLD_PATH, 27), INK)
    centred(draw, SIZE // 2, 584,
            "FED HIKE TALK GROWS BEFORE 8\u20139 DEC MEETING",
            face(BOLD_PATH, 27), INK)


def draw_minis(draw):
    draw.rectangle([28, 656, 996, 662], fill=INK)
    for x in (360, 664):
        draw.line([x, 690, x, 985], fill=INK, width=2)

    # --- Mar-a-Lago -------------------------------------------------
    centred(draw, 200, 682, "MAR-A-LAGO", face(PLAIN_PATH, 23), INK)
    draw_flag(draw, 58, 724, 170, 64)
    draw.ellipse([262, 722, 330, 790], fill=BLUE)
    draw.polygon(four_point_star(296, 756, 30, 9), fill=PAPER)
    draw.ellipse([291, 751, 301, 761], fill=RED)
    centred(draw, 200, 846, "NO WIDER WAR",
            shrink_to_fit(BOLD_PATH, "NO WIDER WAR", 36, 300), INK)
    centred(draw, 200, 884, "TRUMP\u2013RUTTE",
            shrink_to_fit(BOLD_PATH, "TRUMP\u2013RUTTE", 36, 300), INK)
    centred(draw, 200, 928, "TO RUSSIA ON UKRAINE:", face(PLAIN_PATH, 22),
            INK)
    centred(draw, 200, 954, "IRAN AND DEFENCE TOO", face(PLAIN_PATH, 22),
            INK)

    # --- Lisbon ------------------------------------------------------
    centred(draw, 512, 682, "LISBON", face(PLAIN_PATH, 23), INK)
    draw.rectangle([404, 716, 620, 824], fill=GREEN)
    centred(draw, 512, 724, "2 \u2013 2", face(BOLD_PATH, 64), PAPER)
    centred(draw, 512, 792, "SPORTING \u2013 MAN UTD", face(BOLD_PATH, 17),
            PAPER)
    centred(draw, 512, 846, "FERNANDES 2,",
            shrink_to_fit(BOLD_PATH, "FERNANDES 2,", 36, 300), INK)
    centred(draw, 512, 884, "SUAREZ 2",
            shrink_to_fit(BOLD_PATH, "SUAREZ 2", 36, 300), INK)
    centred(draw, 512, 928, "POCHETTINO STILL", face(PLAIN_PATH, 22), INK)
    centred(draw, 512, 954, "WINLESS \u2014 VAR DRAMA", face(PLAIN_PATH, 22),
            INK)

    # --- United Nations ----------------------------------------------
    centred(draw, 824, 682, "UNITED NATIONS", face(PLAIN_PATH, 23), INK)
    draw.ellipse([770, 716, 878, 824], outline=ORANGE, width=11)
    centred(draw, 824, 748, "25", face(BOLD_PATH, 56), ORANGE)
    centred(draw, 824, 846, "END VIOLENCE",
            shrink_to_fit(BOLD_PATH, "END VIOLENCE", 36, 300), INK)
    centred(draw, 824, 884, "AGAINST WOMEN",
            shrink_to_fit(BOLD_PATH, "AGAINST WOMEN", 36, 300), INK)
    centred(draw, 824, 928, "UN DAY \u2014 25 NOV", face(PLAIN_PATH, 22), INK)
    centred(draw, 824, 954, "ORANGE THE WORLD", face(PLAIN_PATH, 22), INK)


def output_path():
    """Harness output dir when present, else the repo's out/ folder."""
    hosted = Path("/output/entry.png")
    if hosted.parent.is_dir():
        return hosted
    local = Path(__file__).resolve().parent / "out" / "entry.png"
    local.parent.mkdir(parents=True, exist_ok=True)
    return local


def main():
    image = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle([12, 12, 1012, 1012], outline=INK, width=4)
    draw_masthead(draw)
    draw_hero(draw)
    draw_minis(draw)
    target = output_path()
    image.save(target, format="PNG")
    print(f"wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
