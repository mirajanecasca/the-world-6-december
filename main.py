#!/usr/bin/env python3
"""THE WORLD - 6 December 2026 in one image.

A newspaper front page drawn at run time with the Python 3 standard
library only. No network, no dependencies. Two runs write byte-identical
PNGs (1024x1024) to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Stories (all reported on Sunday 6 December 2026):
  HERO   US F-16 fighter jet down near the Strait of Hormuz; pilot rescued
  STORY  First US military execution in 65 years (Fort Hood gunman)
  STORY  8 dead in the Reko Diq mine attack in Pakistan
  STORY  26 killed in the Jikeng tunnel fire in Fujian, China
  TICKER Gambia votes with marbles; US jobs fall 6,000; Bitcoin below
         $42,000; Nvidia delays filing; henna joins UNESCO list;
         Gukesh draws game 8 at the World Chess Championship.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, written for this entry. Each glyph is 7 rows of
# 5 cells; '#' is ink, '.' is paper. Uppercase, digits, punctuation.
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", "#...."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "#...."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}

# Lowercase glyphs (x-height 5 rows, descenders where needed) and the
# bullet used as the ticker separator.
FONT.update({
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "•": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
})

# ---------------------------------------------------------------- canvas
# A plain RGB framebuffer. All drawing is integer math, no randomness,
# no time, no dict-order dependence, so the output bytes are fixed.

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        row = bytes((r, g, b)) * self.w
        for y in range(self.h):
            base = y * self.w * 3
            self.px[base:base + self.w * 3] = row

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x0, y0, x1, y1, color):
        # Filled rectangle, inclusive coordinates, clipped.
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        if x1 < x0 or y1 < y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            base = (y * self.w + x0) * 3
            self.px[base:base + len(row)] = row

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1, y + t, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.rect(x + t, y0, x + t, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        # Bresenham line.
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0, y0, x0 + thick - 1, y0 + thick - 1, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        # Filled circle.
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, cx + half, cy + dy, color)

    def triangle(self, p0, p1, p2, color):
        # Filled triangle by scanline.
        pts = sorted([p0, p1, p2], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        def edge_x(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge_x(x0, y0, x1, y1, y)
                xb = edge_x(x0, y0, x2, y2, y)
            else:
                xa = edge_x(x1, y1, x2, y2, y)
                xb = edge_x(x0, y0, x2, y2, y)
            if xa > xb:
                xa, xb = xb, xa
            self.rect(int(round(xa)), y, int(round(xb)), y, color)

    def polygon(self, pts, color):
        # Filled polygon by scanline (convex or concave).
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 == y0:
                        continue
                    xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(round(xs[i])), y, int(round(xs[i + 1])), y, color)


# ---------------------------------------------------------------- text
def text_width(s, scale):
    # Width in pixels of s at the given scale (glyph 5 wide + 1 spacing).
    return len(s) * 6 * scale - scale if s else 0


def draw_text(cv, x, y, s, scale, color):
    # Draw s with its top-left at (x, y). Unknown chars become a space.
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.rect(cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale - 1,
                            y + (row + 1) * scale - 1, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, s, scale, color):
    x = cx - text_width(s, scale) // 2
    draw_text(cv, x, y, s, scale, color)
    return x


def wrap_text(s, max_chars):
    # Greedy word wrap into lines of at most max_chars characters.
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= max_chars:
                cur += " " + word
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_paragraph(cv, x, y, s, scale, color, max_chars, leading):
    lines = wrap_text(s, max_chars)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * leading, line, scale, color)
    return y + len(lines) * leading


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    # Truecolor PNG, filter 0 on every scanline. zlib output is
    # deterministic, so two runs produce identical bytes.
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        base = y * cv.w * 3
        raw += cv.px[base:base + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png

# ---------------------------------------------------------------- colors
PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (178, 34, 34)
NAVY = (24, 42, 72)
SKY = (135, 190, 220)
SEA = (38, 90, 140)
JET = (60, 60, 70)
SMOKE = (180, 180, 180)
ORANGE = (230, 120, 40)
SUN = (240, 220, 130)
GRAY = (140, 140, 140)
DARKGRAY = (100, 100, 100)
WHITE = (255, 255, 255)


def draw_hero_scene(cv, x0, y0, x1, y1):
    """F-16 over the sea with a rescue boat: sky, sun, clouds, sea,
    smoke trail, jet silhouette, boat and wake."""
    # Sky and sea.
    cv.rect(x0, y0, x1, y0 + 135, SKY)
    cv.rect(x0, y0 + 136, x1, y1, SEA)
    # Sun.
    cv.circle(x1 - 60, y0 + 40, 22, SUN)
    # Clouds: clusters of white circles.
    for cx, cy, r in [(x0 + 90, y0 + 30, 14), (x0 + 110, y0 + 24, 16),
                      (x0 + 132, y0 + 32, 13), (x0 + 360, y0 + 70, 12),
                      (x0 + 378, y0 + 64, 14), (x0 + 396, y0 + 72, 11)]:
        cv.circle(cx, cy, r, WHITE)
    # Waves.
    for wy in (y0 + 155, y0 + 175, y0 + 195, y0 + 212):
        for wx in range(x0 + 10, x1 - 40, 70):
            cv.hline(wx, wx + 34, wy, WHITE, 2)
    # Smoke trail growing back from the jet's tail.
    for cx, cy, r in [(x0 + 218, y0 + 66, 6), (x0 + 188, y0 + 60, 8),
                      (x0 + 158, y0 + 54, 10), (x0 + 128, y0 + 48, 12),
                      (x0 + 98, y0 + 42, 14)]:
        cv.circle(cx, cy, r, SMOKE)
    # Jet silhouette, nose right, slightly nose-down.
    cv.polygon([(x0 + 428, y0 + 88), (x0 + 318, y0 + 70),
                (x0 + 250, y0 + 63), (x0 + 246, y0 + 76),
                (x0 + 318, y0 + 84), (x0 + 406, y0 + 98)], JET)
    cv.triangle((x0 + 328, y0 + 78), (x0 + 283, y0 + 125),
                (x0 + 353, y0 + 86), JET)
    cv.triangle((x0 + 268, y0 + 66), (x0 + 253, y0 + 42),
                (x0 + 286, y0 + 64), JET)
    # Rescue boat and its wake.
    cv.polygon([(x0 + 398, y0 + 162), (x0 + 488, y0 + 162),
                (x0 + 473, y0 + 178), (x0 + 413, y0 + 178)], ORANGE)
    cv.rect(x0 + 428, y0 + 150, x0 + 458, y0 + 162, WHITE)
    cv.vline(x0 + 443, y0 + 138, y0 + 150, INK, 2)
    for wy in (y0 + 170, y0 + 176):
        cv.hline(x0 + 350, x0 + 398, wy, WHITE, 2)


def draw_flag(cv, x0, y0, x1, y1):
    """A small stars-and-stripes flag on a pole."""
    px = x0 + 138
    cv.vline(px, y0, y1, INK, 3)
    cv.rect(px + 3, y0, x1, y0 + 33, RED)
    for sy in (y0 + 6, y0 + 14, y0 + 22, y0 + 30):
        cv.hline(px + 3, x1, sy, WHITE, 3)
    cv.rect(px + 3, y0, px + 48, y0 + 17, NAVY)


def draw_mountains(cv, x0, y0, x1, y1):
    """Two peaks with a dark mine entrance at their foot."""
    cv.triangle((x0, y1), (x0 + 108, y0 + 5), (x0 + 218, y1), GRAY)
    cv.triangle((x0 + 148, y1), (x0 + 248, y0 + 10), (x1, y1), DARKGRAY)
    cx = x0 + 152
    cv.circle(cx, y0 + 40, 15, INK)
    cv.rect(cx - 15, y0 + 40, cx + 15, y1, INK)


def draw_tunnel(cv, x0, y0, x1, y1):
    """A dark tunnel mouth with a flame inside it."""
    cx = (x0 + x1) // 2
    cv.circle(cx, y0 + 35, 45, INK)
    cv.rect(cx - 45, y0 + 35, cx + 45, y1, INK)
    cv.triangle((cx, y0 + 10), (cx - 20, y0 + 45), (cx + 20, y0 + 45),
                ORANGE)
    cv.triangle((cx, y0 + 22), (cx - 10, y0 + 42), (cx + 10, y0 + 42),
                SUN)


def draw_page():
    cv = Canvas(W, H, PAPER)
    # Outer border.
    cv.rect(16, 16, 1007, 18, INK)
    cv.rect(16, 1005, 1007, 1007, INK)
    cv.rect(16, 16, 18, 1007, INK)
    cv.rect(1005, 16, 1007, 1007, INK)

    # Masthead.
    draw_text_centered(cv, W // 2, 34, "THE WORLD", 13, INK)
    cv.rect(32, 136, 992, 140, RED)
    cv.hline(32, 992, 144, INK, 1)
    draw_text_centered(cv, W // 2, 152, "SUNDAY, 6 DECEMBER 2026", 2, INK)
    cv.hline(32, 992, 178, INK, 1)

    # Kicker and hero headline.
    draw_text(cv, 32, 192, "U.S. JET CRASHES OFF OMAN - PILOT RESCUED",
              2, RED)
    draw_text(cv, 32, 214, "F-16 DOWN", 7, INK)
    draw_text(cv, 32, 268, "NEAR HORMUZ", 7, INK)

    # Hero row: illustration left, hero text right.
    draw_hero_scene(cv, 32, 330, 600, 560)
    cv.rect(32, 330, 600, 332, INK)
    cv.rect(32, 558, 600, 560, INK)
    cv.rect(32, 330, 34, 560, INK)
    cv.rect(598, 330, 600, 560, INK)
    hero = ("A U.S. Air Force F-16 went down near the Strait of "
            "Hormuz off Oman. The pilot was rescued by an "
            "uncrewed drone boat. Washington and Tehran trade "
            "warnings as the vital waterway stays tense.")
    draw_paragraph(cv, 620, 330, hero, 2, INK, 31, 17)

    # Divider and section label.
    cv.hline(32, 992, 575, INK, 1)
    draw_text(cv, 32, 588, "ALSO TODAY", 2, RED)

    # Three columns.
    cols = [
        (32, 336, draw_flag,
         "FORT HOOD", "GUNMAN", "EXECUTED",
         "Nidal Hasan was put to death by firing squad at Fort "
         "Hood, Texas - the first U.S. military execution in "
         "65 years."),
        (360, 664, draw_mountains,
         "MINE ATTACK", "KILLS 8 IN", "PAKISTAN",
         "Baloch gunmen stormed the Reko Diq copper-gold camp. "
         "Eight workers died, among them an Australian and two "
         "South Africans."),
        (688, 992, draw_tunnel,
         "TUNNEL FIRE", "KILLS 26 IN", "CHINA",
         "A truck tyre caught fire in the Jikeng tunnel in "
         "Fujian. Twenty-six people were trapped by smoke and "
         "died."),
    ]
    for x0, x1, icon, h1, h2, h3, body in cols:
        icon(cv, x0, 615, x1, 685)
        draw_text(cv, x0, 695, h1, 3, INK)
        draw_text(cv, x0, 719, h2, 3, INK)
        draw_text(cv, x0, 743, h3, 3, INK)
        draw_paragraph(cv, x0, 775, body, 2, INK, 25, 17)

    # Ticker.
    cv.rect(32, 895, 992, 950, NAVY)
    draw_text_centered(
        cv, W // 2, 903,
        "GAMBIA VOTES WITH MARBLES  \u2022  U.S. JOBS FALL 6,000  "
        "\u2022  BITCOIN BELOW $42,000", 2, WHITE)
    draw_text_centered(
        cv, W // 2, 925,
        "NVIDIA DELAYS FILING  \u2022  HENNA JOINS UNESCO LIST  "
        "\u2022  GUKESH DRAWS GAME 8", 2, WHITE)

    # Footer.
    draw_text_centered(cv, W // 2, 962,
                       "THE WORLD - 6 DECEMBER 2026 IN ONE IMAGE", 2, INK)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = encode_png(draw_page())
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
