#!/usr/bin/env python3
"""news-image-20261125: one front-page image summing up the world news
of Wednesday 25 November 2026.

Pure Python 3 standard library only. No network, no third-party
packages, no external fonts. The picture is drawn with code -- flat
vector shapes and a hand-built 5x7 bitmap capital font -- and written
as a deterministic PNG (zlib level 9, no ancillary chunks), so every
run writes identical bytes.

Run:  python3 main.py            # writes out/entry.png
       MAKEFUN_OUTPUT_DIR=/output python3 main.py   # grader mode

Front page for Wednesday 25 November 2026:
  Hero:  US data day -- Q3 GDP revised up to 4.3% (fastest in 3 years),
         October PCE inflation 3.8%, core PCE 3.3% (highest since
         Nov 2023); Fed rate-hike talk grows before the 8-9 Dec meeting.
  Minis: Trump and NATO chief Rutte meet at Mar-a-Lago -- joint call
         for Russia not to widen the Ukraine war / Champions League in
         Lisbon -- Sporting 2-2 Man Utd, Fernandes 2, Suarez 2,
         Pochettino still winless / UN International Day for the
         Elimination of Violence against Women.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

CREAM = (246, 239, 221)    # newsprint
INK = (17, 17, 17)
RED = (176, 30, 30)        # lead story only
BLUE = (0, 47, 108)        # NATO blue / US canton
GOLD = (212, 175, 55)      # NATO compass
ORANGE = (232, 110, 20)    # UN campaign colour
GREEN = (20, 110, 60)      # pitch


# ------------------------------------------------------------------ font
# Bitmap capitals on a 5-wide by 7-tall grid. "#" is ink, "." is blank.
# One blank column follows each glyph, so the advance is 6 cells.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
}


def glyph_rows(ch):
    """Bitmap rows for a character."""
    return GLYPHS.get(ch)


# ---------------------------------------------------------------- canvas
class Page:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def px(self, x, y, color):
        x = int(round(x))
        y = int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill(self, x0, y0, x1, y1, color):
        x0 = max(0, int(x0))
        y0 = max(0, int(y0))
        x1 = min(self.w, int(x1))
        y1 = min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def outline(self, x0, y0, x1, y1, color, t):
        self.fill(x0, y0, x1, y0 + t, color)
        self.fill(x0, y1 - t, x1, y1, color)
        self.fill(x0, y0, x0 + t, y1, color)
        self.fill(x1 - t, y0, x1, y1, color)

    def disc(self, cx, cy, r, color):
        cx = int(round(cx))
        cy = int(round(cy))
        r = int(max(1, round(r)))
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for x in range(cx - dx, cx + dx + 1):
                self.px(x, cy + dy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx = int(round(cx))
        cy = int(round(cy))
        rx = int(max(1, round(rx)))
        ry = int(max(1, round(ry)))
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1.0 - (dy * dy) / float(ry * ry)) ** 0.5)
            for x in range(cx - dx, cx + dx + 1):
                self.px(x, cy + dy, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        rad = max(1.0, width / 2.0)
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, rad, color)

    def poly(self, points, color):
        """Fill a polygon with a scanline fill."""
        pts = [(int(round(x)), int(round(y))) for x, y in points]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.px(x, y, color)

    def star(self, cx, cy, r_out, r_in, color):
        pts = []
        for k in range(10):
            r = r_out if k % 2 == 0 else r_in
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, color)

    # ------------------------------------------------------------ text
    def text_w(self, s, size):
        return len(s) * 6.0 * size / 7.0

    def text(self, x, y, s, size, color):
        cell = size / 7.0
        pix = max(1, int(round(cell)))
        cx = float(x)
        for ch in s:
            if ch == " ":
                cx += 6 * cell
                continue
            rows = glyph_rows(ch)
            if rows is None:
                cx += 6 * cell
                continue
            for gy, row in enumerate(rows):
                for gx, mark in enumerate(row):
                    if mark == "#":
                        self.fill(cx + gx * cell, y + gy * cell,
                                  cx + gx * cell + pix, y + gy * cell + pix,
                                  color)
            cx += 6 * cell

    def centred(self, cx, y, s, size, color):
        self.text(cx - self.text_w(s, size) / 2.0, y, s, size, color)


# --------------------------------------------------------------------- png
def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path, page):
    raw = bytearray()
    for y in range(page.h):
        raw.append(0)  # filter: none
        start = y * page.w * 3
        raw += page.buf[start:start + page.w * 3]
    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# -------------------------------------------------------------------- draw
def draw():
    p = Page(W, H, CREAM)
    p.outline(0, 0, W, H, INK, 6)

    # ---- Masthead ----------------------------------------------------
    p.centred(512, 22, "WEDNESDAY 25 NOVEMBER 2026", 40, INK)
    p.fill(48, 96, 976, 102, RED)       # red rule
    p.fill(48, 108, 976, 110, INK)     # hairline

    # ---- Hero panel: the US data day ---------------------------------
    p.outline(40, 118, 984, 640, INK, 3)
    p.centred(512, 134, "WASHINGTON - THE ECONOMY", 17, INK)
    p.centred(512, 162, "GROWTH JUMPS,", 60, INK)
    p.centred(512, 234, "PRICES STAY HOT", 60, RED)

    # Bar chart, left: Q2 2.2% vs Q3 4.3% (baseline y 540, 45 px per point).
    base = 540
    p.fill(120, base, 430, base + 3, INK)          # baseline
    p.fill(150, base - 99, 230, base, INK)         # Q2 bar, 2.2%
    p.fill(290, base - 194, 370, base, RED)        # Q3 bar, 4.3%
    p.centred(190, base - 122, "2.2%", 16, INK)
    p.centred(330, base - 217, "4.3%", 16, RED)
    p.centred(190, base + 12, "Q2", 16, INK)
    p.centred(330, base + 12, "Q3", 16, INK)

    # Big figure, right: the revised growth number.
    p.centred(740, 380, "4.3%", 110, RED)
    p.centred(740, 500, "GDP GROWTH, Q3", 20, INK)
    p.centred(740, 530, "FASTEST IN 3 YEARS", 20, INK)

    # Sub-lines: the inflation prints and the Fed.
    p.centred(512, 578, "OCT PCE 3.8% - CORE 3.3%, HIGHEST SINCE NOV 2023",
              18, INK)
    p.centred(512, 606, "FED HIKE TALK GROWS BEFORE 8-9 DEC MEETING",
              18, INK)

    # ---- Divider -----------------------------------------------------
    p.fill(40, 652, 984, 656, INK)
    p.fill(361, 668, 363, 1000, INK)
    p.fill(682, 668, 684, 1000, INK)

    # ---- Mini 1: Mar-a-Lago ------------------------------------------
    p.centred(200, 676, "MAR-A-LAGO", 17, INK)
    # US flag: stripes over the top half, blue canton, NATO disc below.
    for i in range(7):
        p.fill(70, 706 + i * 8, 330, 706 + (i + 1) * 8,
               RED if i % 2 == 0 else CREAM)
    p.fill(70, 706, 170, 748, BLUE)
    for r in range(3):
        for c in range(4):
            p.disc(86 + c * 22, 716 + r * 12, 2, CREAM)
    p.disc(200, 798, 36, BLUE)          # NATO compass disc
    p.star(200, 798, 30, 12, CREAM)
    p.disc(200, 798, 4, GOLD)
    p.centred(200, 852, "NO WIDER WAR", 28, INK)
    p.centred(200, 888, "TRUMP-RUTTE", 28, INK)
    p.centred(200, 940, "TO RUSSIA ON UKRAINE", 15, INK)
    p.centred(200, 966, "IRAN AND DEFENCE TOO", 15, INK)

    # ---- Mini 2: Lisbon ----------------------------------------------
    p.centred(522, 676, "LISBON", 17, INK)
    p.outline(392, 706, 652, 836, INK, 3)
    p.fill(392, 706, 652, 836, GREEN)
    p.fill(392, 706, 652, 712, CREAM)   # pitch lines
    p.fill(392, 830, 652, 836, CREAM)
    p.centred(522, 724, "2 - 2", 56, CREAM)
    p.centred(522, 800, "SPORTING - MAN UTD", 13, CREAM)
    p.centred(522, 852, "FERNANDES 2,", 26, INK)
    p.centred(522, 888, "SUAREZ 2", 26, INK)
    p.centred(522, 940, "POCHETTINO STILL", 15, INK)
    p.centred(522, 966, "WINLESS - VAR DRAMA", 15, INK)

    # ---- Mini 3: UN day ----------------------------------------------
    p.centred(834, 676, "UNITED NATIONS", 17, INK)
    p.disc(834, 771, 58, ORANGE)        # campaign orange
    p.disc(834, 771, 44, CREAM)
    p.centred(834, 748, "25", 48, ORANGE)
    p.centred(834, 852, "END VIOLENCE", 26, INK)
    p.centred(834, 888, "AGAINST WOMEN", 26, INK)
    p.centred(834, 940, "UN DAY - 25 NOV", 15, INK)
    p.centred(834, 966, "ORANGE THE WORLD", 15, INK)

    return p


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(outdir, exist_ok=True)
    page = draw()
    path = os.path.join(outdir, "entry.png")
    write_png(path, page)
    print("wrote", path)


if __name__ == "__main__":
    main()
