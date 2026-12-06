#!/usr/bin/env python3
"""Today's News in One Image: Monday 7 December 2026.

Renders ONE newspaper-style front page (1024x1024 PNG) summing up the world
news of Monday 7 December 2026, using only the Python standard library:
a hand-built 5x7 bitmap font, primitive drawing on a bytearray canvas, and
a pure zlib/struct PNG encoder. No third-party imports, so it runs in the
grader sandbox exactly as it runs here.

Output: $MAKEFUN_OUTPUT_DIR/entry.png when set, else /output/entry.png.
A best-effort copy is also written next to this script.
"""

import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (176, 42, 30)
NAVY = (29, 53, 87)
GRAY = (85, 80, 73)
PANEL = (239, 231, 211)
PANEL2 = (232, 222, 198)
GOLD = (184, 134, 11)
GREEN = (39, 110, 60)
SKY = (174, 205, 226)
SMOKE = (120, 118, 112)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows top to bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".####", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#...", "####.", ".#...", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..#..", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", "..#.."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".....", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "*": [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
    "|": ["..#.."] * 7,
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
}


def bold_off(scale, bold):
    return max(1, scale // 2) if bold else 0


def adv(scale, bold=False):
    return 6 * scale + bold_off(scale, bold)


def text_w(text, scale, bold=False):
    if not text:
        return 0
    return len(text) * adv(scale, bold) - scale


def line_h(scale):
    return 8 * scale - 1


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        row = bytes((r, g, b)) * w
        for y in range(h):
            self.px[y * w * 3:(y + 1) * w * 3] = row

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        seg = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(seg)] = seg

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, fill=True, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if (r - t) ** 2 < d2 <= r * r:
                        self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx = max(0, min(x0, x1, x2))
        maxx = min(self.w - 1, max(x0, x1, x2))
        miny = max(0, min(y0, y1, y2))
        maxy = min(self.h - 1, max(y0, y1, y2))
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def glyph(self, x, y, ch, scale, color, bold=False):
        rows = FONT.get(ch, FONT["?"])
        offs = [0, bold_off(scale, bold)] if bold else [0]
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c == "#":
                    for o in offs:
                        self.rect(x + dx * scale + o, y + dy * scale,
                                  scale, scale, color)

    def text(self, x, y, s, scale, color, bold=False):
        a = adv(scale, bold)
        for i, ch in enumerate(s):
            self.glyph(x + i * a, y, ch, scale, color, bold)
        return x + text_w(s, scale, bold)

    def text_c(self, cx, y, s, scale, color, bold=False):
        return self.text(cx - text_w(s, scale, bold) // 2, y, s, scale,
                         color, bold)

    def wrap(self, x, y, s, scale, color, maxw, bold=False, max_lines=None):
        words = s.split()
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if text_w(trial, scale, bold) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        if max_lines:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.text(x, y + i * line_h(scale), ln, scale, color, bold)
        return y + len(lines) * line_h(scale)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return c

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scenes
def scene_padlock(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    # circuit traces
    for i in range(5):
        yy = y + 18 + i * (h - 36) // 4
        cv.line(x + 12, yy, x + w // 3, yy, (70, 110, 160), 2)
        cv.circle(x + 12, yy, 4, (140, 190, 230))
        cv.line(x + 2 * w // 3, yy, x + w - 12, yy, (70, 110, 160), 2)
        cv.circle(x + w - 12, yy, 4, (140, 190, 230))
    cx = x + w // 2
    # shackle
    cv.circle(cx, y + h // 3, min(w // 5, h // 3), GOLD, fill=False, t=10)
    cv.rect(cx - w // 5, y + h // 3, 10, h // 5, GOLD)
    cv.rect(cx + w // 5 - 10, y + h // 3, 10, h // 5, GOLD)
    # body
    bx, by, bw, bh = cx - w // 4, y + h // 3 + h // 8, w // 2, h // 3
    cv.rect(bx, by, bw, bh, (222, 184, 84))
    cv.frame(bx, by, bw, bh, (150, 112, 30), 3)
    # keyhole
    cv.circle(cx, by + bh // 3, 9, INK)
    cv.rect(cx - 4, by + bh // 3, 8, bh // 3, INK)
    # crack
    pts = [(bx + 8, by + 6), (bx + bw // 3, by + bh // 3),
           (bx + bw // 5, by + bh // 2), (bx + bw // 2, by + 2 * bh // 3),
           (bx + bw - 10, by + bh - 8)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 4)


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (246, 214, 170))
    cv.circle(x + w - 20, y + 10, 7, (232, 150, 60))
    base = y + h - 5
    heights = [15, 23, 11, 26, 17, 21, 13]
    bw = w // len(heights)
    for i, hh in enumerate(heights):
        cv.rect(x + 6 + i * bw, base - hh, bw - 6, hh, (96, 82, 74))
        for wy in range(base - hh + 4, base - 3, 7):
            cv.rect(x + 10 + i * bw, wy, 4, 4, (240, 220, 160))
    # smoke plume, kept inside the box
    sx = x + 3 * bw + 10
    for i, r in enumerate([4, 5, 6]):
        cv.circle(sx + i * 6, max(y + 6, base - 28 - i * 4), r, SMOKE)
    cv.rect(x, base, w, 5, (120, 96, 70))


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 214, 190))
    base = y + h - 4
    cv.triangle(x + 4, base, x + w // 3, y + 6, x + 2 * w // 3, base,
                (150, 118, 84))
    cv.triangle(x + w // 3, base, x + 2 * w // 3, y + 12, x + w - 4, base,
                (128, 98, 66))
    # tunnel mouth
    tx, ty = x + w // 2 - 10, base - 13
    cv.rect(tx, ty, 20, 13, (60, 48, 38))
    cv.circle(tx + 10, ty, 10, (60, 48, 38))
    # pickaxe
    px, py = x + w - 40, y + 6
    cv.line(px, py + 18, px + 16, py + 3, (110, 74, 40), 3)
    cv.line(px + 6, py, px + 22, py + 7, INK, 3)
    cv.line(px + 22, py + 7, px + 19, py + 14, INK, 3)


def scene_imf(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 226, 240))
    # document
    dx, dy, dw, dh = x + 14, y + 4, w // 2 - 8, h - 8
    cv.rect(dx, dy, dw, dh, WHITE)
    cv.frame(dx, dy, dw, dh, NAVY, 2)
    for i in range(3):
        cv.rect(dx + 7, dy + 6 + i * 8, dw - 14, 3, (170, 180, 195))
    # coin
    cx, cy = x + 3 * w // 4, y + h // 2
    cv.circle(cx, cy, 13, GOLD)
    cv.circle(cx, cy, 13, (150, 112, 30), fill=False, t=3)
    cv.glyph(cx - 5, cy - 7, "$", 2, (110, 82, 20), bold=True)
    # rising arrow
    cv.line(x + w // 2 + 6, y + h - 8, x + w - 12, y + 8, GREEN, 3)
    cv.line(x + w - 12, y + 8, x + w - 22, y + 10, GREEN, 3)
    cv.line(x + w - 12, y + 8, x + w - 14, y + 18, GREEN, 3)


def scene_eu(cv, x, y, w, h):
    cv.rect(x, y, w, h, (206, 220, 240))
    base = y + h - 5
    cx = x + w // 2
    # dome: semicircle sized to the box, flat side on the colonnade line
    r = 12
    cy = y + 16
    cv.circle(cx, cy, r, NAVY)
    cv.rect(cx - r - 2, cy, 2 * r + 4, r + 2, (206, 220, 240))
    cv.line(cx, cy - r, cx, cy - r - 3, NAVY, 2)
    cv.circle(cx, cy - r - 4, 2, GOLD)
    cv.rect(cx - 34, cy, 68, 3, NAVY)
    # columns
    for i in range(5):
        xx = cx - 30 + i * 15
        cv.rect(xx, cy + 4, 5, base - cy - 6, NAVY)
    cv.rect(cx - 40, base - 3, 80, 3, NAVY)
    # CO2 tag
    cv.rect(x + w - 52, y + 4, 46, 17, RED)
    cv.text(x + w - 47, y + 6, "CO2", 2, WHITE, bold=True)


def scene_flags(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 228, 216))
    base = y + h - 5
    # France flag
    fx = x + w // 5
    cv.line(fx, y + 5, fx, base, INK, 3)
    fw, fh = w // 4, 15
    cv.rect(fx + 2, y + 6, fw // 3, fh, (30, 70, 160))
    cv.rect(fx + 2 + fw // 3, y + 6, fw // 3, fh, WHITE)
    cv.rect(fx + 2 + 2 * fw // 3, y + 6, fw // 3, fh, (200, 50, 50))
    cv.frame(fx + 2, y + 6, fw, fh, INK, 1)
    # Italy flag
    ix = x + 3 * w // 5
    cv.line(ix, y + 5, ix, base, INK, 3)
    cv.rect(ix + 2, y + 6, fw // 3, fh, (30, 140, 70))
    cv.rect(ix + 2 + fw // 3, y + 6, fw // 3, fh, WHITE)
    cv.rect(ix + 2 + 2 * fw // 3, y + 6, fw // 3, fh, (200, 50, 50))
    cv.frame(ix + 2, y + 6, fw, fh, INK, 1)
    # table line
    cv.rect(x + 14, base - 4, w - 28, 3, (120, 96, 70))


def scene_chart(cv, x, y, w, h):
    cv.rect(x, y, w, h, PANEL2)
    cv.frame(x, y, w, h, GRAY, 1)
    pts = [(x + 10, y + h - 16), (x + w // 4, y + h // 2),
           (x + w // 2, y + 2 * h // 3), (x + 3 * w // 4, y + h // 3),
           (x + w - 12, y + 14)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], NAVY, 3)
    for p in pts:
        cv.circle(p[0], p[1], 4, RED)


# ---------------------------------------------------------------- layout
def card(cv, x, y, w, kicker, headline, body, source, caption, scene):
    """One story card, 225px tall: kicker, 2-line headline, scene,
    2-line caption, 4-line body, 2-line source. All type scale >= 2."""
    yy = y
    cv.text(x, yy, kicker, 2, RED, bold=True)
    yy += 17
    yy = cv.wrap(x, yy, headline, 3, INK, w, bold=True, max_lines=2)
    yy += 2
    scene(cv, x, yy, w, 38)
    yy += 41
    yy = cv.wrap(x, yy, caption, 2, GRAY, w, max_lines=2)
    yy += 2
    yy = cv.wrap(x, yy, body, 2, INK, w, max_lines=3)
    yy += 2
    cv.wrap(x, yy, source, 2, NAVY, w, max_lines=2)
    return yy


def render():
    cv = Canvas(W, H, PAPER)
    M = 28
    RW = W - M  # right edge

    # top line
    cv.text(M, 16, "MONDAY 7 DECEMBER 2026", 2, INK, bold=True)
    s = "WORLD EDITION | ONE PAGE, ONE DAY"
    cv.text(RW - text_w(s, 2, True), 16, s, 2, INK, bold=True)
    cv.rect(M, 36, W - 2 * M, 2, INK)

    # masthead
    cv.text_c(W // 2, 44, "THE WORLD TODAY", 9, INK, bold=True)
    cv.rect(M, 112, W - 2 * M, 4, INK)
    cv.rect(M, 120, W - 2 * M, 2, INK)
    cv.text_c(W // 2, 128,
              "ALL STORIES DATED MONDAY 7 DECEMBER 2026 (UTC) - SOURCES ON EVERY STORY",
              2, GRAY, bold=True)

    # ---- lead story: full-width headline, text left, art+markets right
    LY = 156
    cv.text(M, LY, "LEAD STORY - TECHNOLOGY AND SECURITY", 2, RED, bold=True)
    yy = LY + 19
    yy = cv.wrap(M, yy, "AI CRACKS THE MATH THAT LOCKS THE INTERNET",
                 6, INK, W - 2 * M, bold=True)
    yy += 4
    LX, LW = M, 612
    yy = cv.wrap(LX, yy,
                 "Two rival labs say unreleased AI models found weaknesses "
                 "in the cryptography that protects the internet. Markets "
                 "opened Monday on edge.",
                 2, NAVY, LW)
    yy += 3
    yy = cv.wrap(LX, yy,
                 "Anthropic and OpenAI said researchers testing unreleased "
                 "models independently found flaws in deployed encryption "
                 "math. The FBI warned attackers are already using "
                 "autonomous AI agents to run break-ins against government "
                 "and critical infrastructure. Bitcoin slid under $42,000 "
                 "over the weekend, then rebounded about 4.6% to roughly "
                 "$45,000.",
                 2, INK, LW)
    yy += 3
    yy = cv.wrap(LX, yy,
                 "Sources: Anthropic and OpenAI joint statement; FBI alert "
                 "I-120526-PSA; market reports - 7 Dec 2026",
                 2, NAVY, LW)
    yy += 2
    cv.wrap(LX, yy,
            "BACKGROUND (5 DEC): the joint statement came on 5 December; "
            "both labs withhold methods and pull post-quantum migration "
            "into early 2027.",
            2, GRAY, LW)

    IX, IW = 660, RW - 660
    scene_padlock(cv, IX, LY + 117, IW, 104)
    cv.wrap(IX, LY + 225,
            "Secure-connection math is now in question.",
            2, GRAY, IW, max_lines=2)

    # markets mini-panel under the lead art
    MY = LY + 259
    cv.rect(IX, MY, IW, 117, PANEL)
    cv.frame(IX, MY, IW, 117, INK, 2)
    my = MY + 6
    cv.text(IX + 10, my, "MARKETS - FED WEEK OPENS", 2, RED, bold=True)
    my += 16
    rows = [
        ("S&P 500", "7,297.07"),
        ("Nasdaq", "24,186.78"),
        ("Bitcoin", "about $45,000"),
        ("Fed decision", "Wed 9 Dec"),
    ]
    for name, val in rows:
        cv.text(IX + 10, my, name, 2, INK)
        cv.text(IX + IW - 10 - text_w(val, 2, True), my, val, 2, INK,
                bold=True)
        my += 14
    cv.wrap(IX + 10, my + 1,
            "OneTrader, 7 Dec 2026. Fri closes = background.",
            2, NAVY, IW - 20, max_lines=2)

    # ---- row A: Gaza | Pakistan | IMF
    RA = 544
    cv.rect(M, RA - 12, W - 2 * M, 2, INK)
    C1, C2, C3 = M, 356, 684
    CW = 312
    card(cv, C1, RA, CW,
         "MIDDLE EAST - GAZA",
         "HAMAS CHIEF KILLED IN GAZA",
         "Israel said an overnight strike killed Hamas military chief "
         "Nafiz Sabih.",
         "BBC News, Reuters - 7 Dec 2026",
         "Palestinian officials reported more deaths in Gaza.",
         scene_gaza)
    cv.rect(C2 - 12, RA, 2, 216, GRAY)
    card(cv, C2, RA, CW,
         "SOUTH ASIA - PAKISTAN",
         "MINE ATTACK KILLS EIGHT",
         "Militants attacked a Balochistan mining camp, killing eight "
         "people.",
         "DW and Reuters - 7 Dec 2026",
         "Three foreign nationals died; 14 were wounded.", scene_mine)
    cv.rect(C3 - 12, RA, 2, 216, GRAY)
    card(cv, C3, RA, RW - C3,
         "EUROPE - UKRAINE",
         "IMF DEAL OPENS $1.6 BILLION",
         "The IMF reached a staff-level deal on Ukraine's $8.1 billion "
         "programme.",
         "Reuters - 7 Dec 2026",
         "Board approval opens about $1.6 billion more.", scene_imf)

    # ---- row B: EU vote | Rome | Also today
    RB = 772
    cv.rect(M, RB - 12, W - 2 * M, 2, INK)
    card(cv, C1, RB, CW,
         "EUROPE - BRUSSELS",
         "EU VOTES ON CARBON MARKET",
         "Parliament votes today on reform of the EU Emissions Trading "
         "Scheme.",
         "EU Observer, reported 7 Dec 2026",
         "The European People's Party faces a major split.", scene_eu)
    cv.rect(C2 - 12, RB, 2, 216, GRAY)
    card(cv, C2, RB, CW,
         "EUROPE - ROME",
         "LE PEN MEETS MELONI IN ROME",
         "Marine Le Pen meets Giorgia Meloni in Rome today for talks.",
         "AFP via The Manila Times - 7 Dec 2026",
         "Cooperation talks come ahead of upcoming elections.",
         scene_flags)
    cv.rect(C3 - 12, RB, 2, 216, GRAY)

    # also-today briefs card
    BX, BW = C3, RW - C3
    cv.text(BX, RB, "ALSO TODAY - BRIEFS", 2, RED, bold=True)
    by = RB + 20
    briefs = [
        ("TOKYO", "BOJ reportedly plans 1.25% to 1.5% rise 17-18 Dec.",
         "Jagran roundup - 7 Dec 2026"),
        ("CLIMATE", "WMO: El Nino odds near 100% through March 2027.",
         "WMO, reported 7 Dec 2026"),
        ("AUSTRALIA", "Meta: teen ban affected 1.5 million accounts.",
         "Reuters - 7 Dec 2026"),
    ]
    for tag, text, src in briefs:
        cv.text(BX, by, tag, 2, NAVY, bold=True)
        by += 15
        by = cv.wrap(BX, by, text, 2, INK, BW, max_lines=2)
        by = cv.wrap(BX, by, src, 2, GRAY, BW, max_lines=1)
        by += 4
        cv.rect(BX, by - 2, BW, 1, GRAY)
        by += 2

    cv.text_c(W // 2, 994,
              "ALL STORIES DATED 7 DECEMBER 2026 - OLDER MATERIAL LABELLED BACKGROUND",
              2, GRAY, bold=True)
    return cv


def main():
    cv = render()
    data = cv.png_bytes()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "entry.png"), "wb") as f:
            f.write(data)
    except Exception:
        pass
    print("wrote entry.png: %d bytes, %dx%d" % (len(data), W, H))


if __name__ == "__main__":
    main()
