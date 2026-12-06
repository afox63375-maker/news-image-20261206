#!/usr/bin/env python3
"""main.py -- entrypoint for make.fun bounty news-image-20261206.

Draws one newspaper front page summing up Sunday 6 December 2026 and
writes it, deterministically, to $MAKEFUN_OUTPUT_DIR/entry.png.

Python 3.13 standard library only (zlib, struct, binascii, os, sys).
No network, no Pillow, no files read: every pixel is computed here.
The picture is 1024x1024, PNG, under 1 MiB, byte-identical on repeat
runs (fixed zlib level, no timestamps, no randomness).

Layout (1024x1024, cream newsprint):
  masthead | giant date | subhead | stat strip | regional bar |
  weather strip | 3 big panels (Nicosia / Abu Dhabi / Geneva) |
  10 mini cards | dotted world map with 13 numbered pins + 15 briefs |
  DATE CHECK box | sources footer.
"""
import binascii
import os
import struct
import sys
import zlib

W = 1024
H = 1024

CREAM = (247, 241, 222)
PAPER = (255, 252, 240)
NAVY = (26, 42, 82)
NAVY_LT = (52, 74, 128)
RED = (176, 30, 36)
INK = (32, 32, 30)
GREY = (112, 108, 96)
BLUE = (46, 92, 164)
SKY = (146, 184, 222)
GREEN = (48, 122, 62)
GREEN_LT = (120, 180, 110)
GOLD = (198, 148, 38)
BROWN = (122, 84, 52)
WHITE = (255, 255, 255)
BLACK = (16, 16, 16)
ORANGE = (214, 110, 40)
TEAL = (32, 128, 128)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, written by hand for this entry.  Only capitals,
# digits and the punctuation this page uses.  Each glyph is 7 rows of
# 5 cells; '#' is ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ';': ("00000", "00100", "00000", "00000", "00000", "00100", "01000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(px, s, x, y, scale, color, bold=False):
    """Draw uppercase text; returns x just past the last glyph."""
    s = s.upper()
    for ch in s:
        g = FONT.get(ch, BLANK)
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    px.fill_rect(x + c * scale, y + r * scale,
                                 x + c * scale + scale - 1,
                                 y + r * scale + scale - 1, color)
                    if bold:
                        px.fill_rect(x + c * scale + 1, y + r * scale,
                                     x + c * scale + scale,
                                     y + r * scale + scale - 1, color)
        x += 6 * scale
    return x


def wrap_text(s, maxw, scale):
    """Greedy word wrap; returns a list of lines fitting maxw pixels."""
    words = s.upper().split(' ')
    lines, cur = [], ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if text_width(trial, scale) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.clip = None
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def set_clip(self, x0, y0, x1, y1):
        self.clip = (x0, y0, x1, y1)

    def clear_clip(self):
        self.clip = None

    def px(self, x, y, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x <= cx1 and cy0 <= y <= cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0, y0 = max(x0, cx0), max(y0, cy0)
            x1, y1 = min(x1, cx1), min(y1, cy1)
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        if x1 < x0 or y1 < y0:
            return
        r, g, b = color
        for y in range(y0, y1 + 1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1 + 1):
                i = base + (x - x0) * 3
                self.buf[i] = r
                self.buf[i + 1] = g
                self.buf[i + 2] = b

    def rect(self, x0, y0, x1, y1, color, t=1):
        self.fill_rect(x0, y0, x1, y0 + t - 1, color)
        self.fill_rect(x0, y1 - t + 1, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t - 1, y1, color)
        self.fill_rect(x1 - t + 1, y0, x1, y1, color)

    def hline(self, x0, x1, y, color, t=1):
        self.fill_rect(x0, y, x1, y + t - 1, color)

    def vline(self, x, y0, y1, color, t=1):
        self.fill_rect(x, y0, x + t - 1, y1, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for y in range(cy - r, cy + r + 1):
                for x in range(cx - r, cx + r + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                        self.px(x, y, color)
        else:
            steps = max(24, r * 6)
            import math
            for k in range(steps):
                a = 2 * math.pi * k / steps
                self.px(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), color)

    def text(self, s, x, y, scale, color, bold=False):
        return draw_text(self, s, x, y, scale, color, bold)

    def center(self, s, y, scale, color, cx=None, bold=False):
        if cx is None:
            cx = self.w // 2
        x = cx - text_width(s, scale) // 2
        return self.text(s, x, y, scale, color, bold)


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        c += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", ihdr)
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return out


# ---------------------------------------------------------------- scenes
# Small literal scenes, drawn with the canvas primitives.  Each takes
# the scene rectangle (x0, y0, x1, y1) and fills it with sky first.

def scene_ballot(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y1 - 18, x1, y1, GREEN_LT)
    # ballot box
    bx0, bx1 = x0 + 66, x1 - 66
    by0, by1 = y0 + 52, y1 - 22
    cv.fill_rect(bx0, by0, bx1, by1, NAVY)
    cv.fill_rect(bx0, by0 - 8, bx1, by0, NAVY_LT)
    cv.fill_rect((bx0 + bx1) // 2 - 14, by0 - 8, (bx0 + bx1) // 2 + 14, by0 - 5, BLACK)
    # ballot paper going in, with a tick
    px0 = (bx0 + bx1) // 2 - 12
    cv.fill_rect(px0, by0 - 34, px0 + 24, by0 - 8, PAPER)
    cv.line(px0 + 4, by0 - 20, px0 + 10, by0 - 13, RED)
    cv.line(px0 + 10, by0 - 13, px0 + 20, by0 - 30, RED)
    cv.text("VOTE", (bx0 + bx1) // 2 - 12, by0 + 12, 1, WHITE, bold=True)
    # flag pole + flag
    cv.vline(x1 - 30, y0 + 12, y1 - 18, INK, 2)
    cv.fill_rect(x1 - 30, y0 + 12, x1 - 8, y0 + 30, RED)
    cv.fill_rect(x1 - 30, y0 + 12, x1 - 8, y0 + 18, WHITE)


def scene_f1(cv, x0, y0, x1, y1):
    # dusk sky, floodlights, grandstand
    cv.fill_rect(x0, y0, x1, y0 + 44, NAVY)
    cv.fill_rect(x0, y0 + 44, x1, y1, (232, 222, 196))
    cv.fill_rect(x0, y1 - 16, x1, y1, (90, 90, 90))
    # floodlight poles
    for fx in (x0 + 18, x1 - 22):
        cv.vline(fx, y0 + 8, y0 + 44, WHITE, 2)
        cv.fill_rect(fx - 8, y0 + 4, fx + 8, y0 + 10, WHITE)
    # grandstand
    cv.fill_rect(x0 + 8, y0 + 58, x0 + 58, y0 + 96, NAVY_LT)
    for r in range(4):
        cv.hline(x0 + 12, x0 + 54, y0 + 66 + r * 8, WHITE, 2)
    # F1 car, side profile
    cy = y1 - 34
    cv.fill_rect(x0 + 70, cy - 8, x1 - 16, cy + 2, RED)          # body
    cv.fill_rect(x0 + 66, cy - 16, x0 + 88, cy - 8, RED)         # nose
    cv.fill_rect(x1 - 34, cy - 22, x1 - 16, cy - 8, NAVY)        # wing
    cv.fill_rect(x0 + 118, cy - 18, x0 + 138, cy - 8, NAVY)      # cockpit
    cv.fill_rect(x0 + 96, cy - 24, x0 + 142, cy - 18, BLACK)     # halo
    for wx in (x0 + 92, x1 - 44):
        cv.circle(wx, cy + 4, 12, BLACK)
        cv.circle(wx, cy + 4, 5, (200, 200, 200))
    cv.fill_rect(x0, y1 - 16, x1, y1 - 12, GOLD)                # kerb


def scene_chess(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, (214, 196, 160))
    # board 4x4
    bx0, by0 = x0 + 22, y0 + 14
    s = 26
    for r in range(4):
        for c in range(4):
            col = PAPER if (r + c) % 2 == 0 else NAVY
            cv.fill_rect(bx0 + c * s, by0 + r * s, bx0 + c * s + s - 1, by0 + r * s + s - 1, col)
    # king (white) and queen (black) as crowned circles
    cv.circle(bx0 + 13, by0 + 13, 11, WHITE)
    cv.fill_rect(bx0 + 4, by0 + 2, bx0 + 22, by0 + 8, WHITE)
    cv.circle(bx0 + 91, by0 + 91, 11, BLACK)
    cv.fill_rect(bx0 + 82, by0 + 80, bx0 + 100, by0 + 86, BLACK)
    cv.circle(bx0 + 91, by0 + 39, 9, RED)
    # clock
    cv.fill_rect(x1 - 62, y0 + 16, x1 - 14, y0 + 52, PAPER)
    cv.rect(x1 - 62, y0 + 16, x1 - 14, y0 + 52, INK, 2)
    cv.fill_rect(x1 - 56, y0 + 22, x1 - 40, y0 + 32, NAVY)
    cv.fill_rect(x1 - 38, y0 + 36, x1 - 20, y0 + 46, RED)
    cv.text("15:00", x1 - 58, y0 + 62, 1, INK)


# Card scenes are drawn in a 46 px tall strip (y0..y0+47); every
# shape below stays inside that strip.
def scene_drum(cv, x0, y0, x1, y1):
    # Gambia: voting drum with marbles
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y1 - 6, x1, y1, GREEN_LT)
    cx = (x0 + x1) // 2
    for i, mx in enumerate((-52, -30, 30, 52)):
        cv.circle(cx + mx, y0 + 16 + (i % 2) * 6, 5, (WHITE if i % 2 else RED))
    cv.fill_rect(cx - 38, y0 + 28, cx + 38, y0 + 32, (90, 60, 36))
    cv.fill_rect(cx - 34, y0 + 32, cx + 34, y1, BROWN)
    cv.fill_rect(cx - 6, y0 + 28, cx + 6, y0 + 32, BLACK)
    cv.text("VOTE", cx - 12, y0 + 36, 1, WHITE, bold=True)


def scene_temple(cv, x0, y0, x1, y1):
    # Hanoi: pagoda roof tiers
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y1 - 6, x1, y1, GREEN_LT)
    cx = (x0 + x1) // 2
    for k, (w2, yy) in enumerate(((76, 12), (60, 22), (44, 32))):
        cv.fill_rect(cx - w2 // 2, y0 + yy, cx + w2 // 2, y0 + yy + 6, RED)
        cv.fill_rect(cx - w2 // 2 - 6, y0 + yy + 5, cx + w2 // 2 + 6, y0 + yy + 8, BROWN)
    cv.fill_rect(cx - 10, y0 + 40, cx + 10, y1, BROWN)
    cv.vline(x1 - 24, y0 + 6, y0 + 26, INK, 2)
    cv.fill_rect(x1 - 24, y0 + 6, x1 - 8, y0 + 16, RED)


def scene_shirts(cv, x0, y0, x1, y1):
    # London derby: red shirt vs white shirt, one ball
    cv.fill_rect(x0, y0, x1, y1, GREEN)
    cv.fill_rect(x0, y1 - 6, x1, y1, GREEN_LT)
    # red shirt
    cv.fill_rect(x0 + 16, y0 + 8, x0 + 44, y0 + 32, RED)
    cv.fill_rect(x0 + 10, y0 + 10, x0 + 18, y0 + 24, RED)
    cv.fill_rect(x0 + 42, y0 + 10, x0 + 50, y0 + 24, RED)
    # white shirt
    cv.fill_rect(x1 - 46, y0 + 8, x1 - 18, y0 + 32, WHITE)
    cv.fill_rect(x1 - 52, y0 + 10, x1 - 44, y0 + 24, WHITE)
    cv.fill_rect(x1 - 20, y0 + 10, x1 - 12, y0 + 24, WHITE)
    cv.circle((x0 + x1) // 2, y0 + 38, 6, WHITE)
    cv.circle((x0 + x1) // 2, y0 + 38, 6, INK, fill=False)


def scene_bridge(cv, x0, y0, x1, y1):
    # Newcastle: Tyne bridge arc + black-white shirt
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y1 - 8, x1, y1, BLUE)
    cx = (x0 + x1) // 2 + 20
    for r in (40, 32, 24):
        cv.circle(cx, y1 - 8, r, GREEN, fill=False)
    cv.fill_rect(x0 + 8, y0 + 26, x0 + 36, y1 - 8, WHITE)
    for k in range(2):
        cv.fill_rect(x0 + 8 + k * 14, y0 + 26, x0 + 15 + k * 14, y1 - 8, BLACK)
    cv.circle(x1 - 26, y0 + 16, 7, WHITE)


def scene_golf(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y0 + 30, x1, y1, GREEN)
    cv.fill_rect(x0, y0 + 30, x1, y0 + 34, GREEN_LT)
    cx = (x0 + x1) // 2
    cv.vline(cx + 18, y0 + 8, y0 + 32, WHITE, 2)
    cv.fill_rect(cx + 18, y0 + 8, cx + 42, y0 + 20, RED)
    cv.circle(cx - 10, y0 + 38, 5, WHITE)
    cv.fill_rect(cx - 26, y0 + 40, cx - 14, y0 + 42, BLACK)


def scene_cricket(cv, x0, y0, x1, y1):
    cv.fill_rect(x0, y0, x1, y1, SKY)
    cv.fill_rect(x0, y0 + 36, x1, y1, GREEN)
    cv.fill_rect(x0, y0 + 36, x1, y0 + 40, GREEN_LT)
    # stumps
    for k in range(3):
        cv.vline(x1 - 34 + k * 8, y0 + 22, y0 + 38, GOLD, 3)
    # bat
    cv.line(x0 + 18, y0 + 44, x0 + 44, y0 + 12, BROWN)
    cv.fill_rect(x0 + 40, y0 + 8, x0 + 48, y0 + 16, BROWN)
    # red ball
    cv.circle(x0 + 72, y0 + 18, 6, RED)


def scene_stage(cv, x0, y0, x1, y1):
    # Bangkok: concert stage, beams, mic
    cv.fill_rect(x0, y0, x1, y1, NAVY)
    cx = (x0 + x1) // 2
    for k, col in enumerate((GOLD, RED, SKY)):
        cv.line(x0 + 12 + k * 10, y0 + 4, cx - 16 + k * 16, y0 + 32, col)
        cv.line(x1 - 12 - k * 10, y0 + 4, cx + 16 - k * 16, y0 + 32, col)
    cv.fill_rect(x0 + 10, y0 + 38, x1 - 10, y0 + 44, (60, 60, 60))
    cv.circle(cx, y0 + 26, 7, GOLD)
    cv.fill_rect(cx - 2, y0 + 32, cx + 2, y0 + 38, GOLD)
    for k in range(5):
        cv.circle(x0 + 24 + k * 14, y0 + 42, 2, WHITE)


def scene_dome(cv, x0, y0, x1, y1):
    # Nagoya: dome + light sticks
    cv.fill_rect(x0, y0, x1, y1, NAVY)
    cx = (x0 + x1) // 2
    cv.circle(cx, y1, 40, (210, 210, 220))
    cv.fill_rect(x0, y1 - 4, x1, y1, (120, 120, 130))
    for k in range(5):
        cv.vline(cx - 32 + k * 16, y0 + 16, y0 + 34, NAVY_LT, 2)
    for k, col in enumerate((GOLD, RED, SKY, WHITE, GOLD)):
        cv.fill_rect(x0 + 18 + k * 13, y0 + 30, x0 + 24 + k * 13, y0 + 42, col)


def scene_trophy(cv, x0, y0, x1, y1):
    # Kaohsiung: awards trophy + spotlights
    cv.fill_rect(x0, y0, x1, y1, NAVY)
    cx = (x0 + x1) // 2
    cv.line(x0 + 8, y0 + 4, cx - 6, y0 + 26, GOLD)
    cv.line(x1 - 8, y0 + 4, cx + 6, y0 + 26, GOLD)
    cv.fill_rect(cx - 13, y0 + 12, cx + 13, y0 + 28, GOLD)
    cv.fill_rect(cx - 18, y0 + 15, cx - 13, y0 + 24, GOLD)
    cv.fill_rect(cx + 13, y0 + 15, cx + 18, y0 + 24, GOLD)
    cv.fill_rect(cx - 4, y0 + 28, cx + 4, y0 + 34, GOLD)
    cv.fill_rect(cx - 11, y0 + 34, cx + 11, y0 + 38, GOLD)


def scene_football(cv, x0, y0, x1, y1):
    # Pittsburgh: American football + goalpost
    cv.fill_rect(x0, y0, x1, y1, GREEN)
    cv.fill_rect(x0, y1 - 6, x1, y1, GREEN_LT)
    # goalpost
    cv.vline(x1 - 18, y0 + 8, y0 + 32, GOLD, 3)
    cv.hline(x1 - 32, x1 - 6, y0 + 8, GOLD, 3)
    # ball (oval)
    cx, cy = (x0 + x1) // 2 - 8, y0 + 32
    cv.fill_rect(cx - 18, cy - 7, cx + 18, cy + 7, BROWN)
    cv.circle(cx - 18, cy, 7, BROWN)
    cv.circle(cx + 18, cy, 7, BROWN)
    cv.hline(cx - 8, cx + 8, cy, WHITE, 2)
    for k in range(-2, 3):
        cv.vline(cx + k * 4, cy - 3, cy + 3, WHITE, 1)


# ---------------------------------------------------------------- data
PANELS = [
    ("NICOSIA", "CYPRUS VOTES TODAY",
     "North Cyprus elects a new parliament and mayors. Polls 08:00-18:00, "
     "227,642 voters, 50 seats. Polls put the CTP ahead.",
     scene_ballot),
    ("ABU DHABI", "F1 FINALE AT DUSK",
     "The season ends at Yas Marina, 17:00 local, 58 laps. Hadjar on "
     "maiden pole. Antonelli already champion.",
     scene_f1),
    ("GENEVA", "CHESS: GAME 10 TODAY",
     "Gukesh has White at 15:00 CET and must win. Sindarov leads "
     "5.5-3.5 with five games left.",
     scene_chess),
]

CARDS = [
    ("BANJUL", "Gambia counts on; results due tonight.", scene_drum),
    ("HANOI", "Czech PM Babis starts Vietnam visit.", scene_temple),
    ("LONDON", "Spurs v Arsenal derby, 16:30.", scene_shirts),
    ("NEWCASTLE", "Tyne-Wear derby, 14:00.", scene_bridge),
    ("MELBOURNE", "Aus Open golf: Niemann leads.", scene_golf),
    ("ADELAIDE", "Ashes 2nd Test, day 3 today.", scene_cricket),
    ("BANGKOK", "BTS ARIRANG finale, sold out.", scene_stage),
    ("NAGOYA", "BIGBANG XX:COSMOS, day 2.", scene_dome),
    ("KAOHSIUNG", "Asia Artist Awards, day 2.", scene_trophy),
    ("PITTSBURGH", "NFL Sunday: 12 games today.", scene_football),
]

BRIEFS_L = [
    "BILBAO - Athletic v Real Madrid, 15:15",
    "MADRID - Atletico v Real Betis, 20:00",
    "LIVERPOOL - Everton v Fulham, 14:00",
    "NAGPUR - SMAT final: Baroda v Andhra",
    "PAMPLONA - Osasuna v Elche, 13:00",
    "GETAFE - Getafe v Valencia, 17:30",
    "GELSENKIRCHEN - Schalke v Dortmund",
    "HELSINKI - Finland Independence Day",
]
BRIEFS_R = [
    "MILAN - AC Milan v Parma, 20:45",
    "ROME - Lazio v Atalanta, 15:00",
    "TURIN - Juventus v Udinese, 18:00",
    "GENOA - Genoa v Torino, 12:30",
    "SPAIN - Constitution Day today",
    "CANBERRA - Albanese to stay as leader",
    "CHURCHES - 2nd Sunday of Advent",
]

REGIONS = [("EUROPE", 16, NAVY), ("ASIA", 6, RED), ("OCEANIA", 3, GREEN),
           ("AFRICA", 1, GOLD), ("N. AMERICA", 1, BLUE), ("WORLD", 1, GREY)]

WEATHER = [("NICOSIA", "15C RAIN"), ("HANOI", "32C"),
           ("GENEVA", "4C"), ("ABU DHABI", "27C SUN"),
           ("LIVERPOOL", "9C RAIN")]

DATE_CHECK = ("NOT IN TODAY'S NEWS - FIRST REPORTED 5 DEC OR EARLIER: "
              "Fort Hood execution - Reko Diq mine attack - Fujian tunnel "
              "fire, 26 dead - King Charles Christmas card - Zaporizhzhia "
              "power restored - Greece tax site hack - Machado convoy "
              "stoned - Leningrad icebreaker - Hezbollah vows protests")

FOOTER = ("SOURCES: REUTERS - AP - FIDE - FORMULA 1 - PREMIER LEAGUE - "
          "LALIGA - LEGA SERIE A - BUNDESLIGA - IANS - BBC - WEATHER.COM - "
          "ALL EVENTS 6 DEC 2026 - DRAWN BY PROGRAM, NO PHOTOS")


# ---------------------------------------------------------------- map
# Rough equirectangular land mask: 64 columns (lon -180..180), 26 rows
# (lat 75..-55).  Intervals are inclusive column ranges of land.
LAND = [
    [(5, 14), (20, 23), (40, 58)],
    [(4, 16), (21, 23), (38, 60)],
    [(2, 6), (7, 17), (24, 24), (28, 31), (35, 62)],
    [(1, 5), (6, 18), (25, 25), (28, 32), (34, 63)],
    [(5, 19), (25, 25), (27, 33), (35, 63)],
    [(4, 20), (26, 34), (35, 62)],
    [(3, 16), (27, 33), (36, 58), (60, 61)],
    [(2, 17), (27, 33), (37, 57), (60, 60)],
    [(3, 16), (27, 33), (35, 40), (45, 56)],
    [(4, 15), (27, 34), (36, 40), (43, 46), (48, 57)],
    [(4, 8), (13, 14), (27, 33), (37, 40), (44, 46), (49, 53)],
    [(5, 8), (12, 14), (27, 30), (38, 40), (44, 46), (50, 54)],
    [(5, 8), (27, 31), (33, 36), (45, 45), (50, 54)],
    [(6, 8), (11, 14), (28, 31), (34, 37), (51, 55)],
    [(11, 16), (29, 35), (50, 56)],
    [(11, 17), (30, 35), (51, 57), (58, 60)],
    [(12, 17), (30, 34), (52, 58)],
    [(12, 16), (30, 34), (53, 58)],
    [(12, 16), (30, 33), (52, 58)],
    [(13, 16), (30, 33), (52, 58)],
    [(13, 15), (30, 32), (52, 57)],
    [(13, 15), (30, 31), (53, 56)],
    [(13, 14), (60, 61)],
    [(13, 14), (60, 60)],
    [(13, 13)],
    [(13, 13)],
]

# (number, lon, lat, nudge dx, nudge dy) for the 13 mapped stories
PINS = [
    (1, 33.4, 35.2, 10, 10),    # Nicosia
    (2, 54.4, 24.5, 12, -10),   # Abu Dhabi
    (3, 6.1, 46.2, 14, 4),      # Geneva
    (4, -16.6, 13.5, -14, -10),  # Banjul
    (5, 105.8, 21.0, -14, -10),  # Hanoi
    (6, -0.1, 51.5, -16, 10),    # London
    (7, -1.6, 55.0, -16, -12),   # Newcastle
    (8, 145.0, -37.8, 12, 10),   # Melbourne
    (9, 138.6, -34.9, -14, -8),  # Adelaide
    (10, 100.5, 13.8, -14, 12),  # Bangkok
    (11, 136.9, 35.2, 12, 6),    # Nagoya
    (12, 120.3, 22.6, 12, -10),  # Kaohsiung
    (13, -80.0, 40.4, -14, -8),  # Pittsburgh
]


def draw_map(cv, x0, y0, x1, y1):
    cv.set_clip(x0, y0, x1, y1)
    cv.fill_rect(x0, y0, x1, y1, (232, 240, 246))
    cw = (x1 - x0) / 64.0
    ch = (y1 - y0) / 26.0
    for r, intervals in enumerate(LAND):
        cy = int(y0 + (r + 0.5) * ch)
        for a, b in intervals:
            for c in range(a, b + 1):
                cx = int(x0 + (c + 0.5) * cw)
                cv.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, NAVY_LT)
    for num, lon, lat, dx, dy in PINS:
        px = int(x0 + (lon + 180.0) / 360.0 * (x1 - x0))
        py = int(y0 + (75.0 - lat) / 130.0 * (y1 - y0))
        nx, ny = px + dx, py + dy
        cv.line(px, py, nx, ny, RED)
        cv.circle(px, py, 2, RED)
        cv.circle(nx, ny, 9, RED)
        cv.circle(nx, ny, 9, WHITE, fill=False)
        label = str(num)
        lx = nx - text_width(label, 1) // 2
        cv.text(label, lx, ny - 3, 1, WHITE, bold=True)
    cv.clear_clip()


# ---------------------------------------------------------------- page
def draw_page():
    cv = Canvas(W, H, CREAM)
    # masthead
    cv.fill_rect(0, 0, W - 1, 56, NAVY)
    cv.center("THE WORLD IN ONE DAY", 14, 4, WHITE, bold=True)
    cv.fill_rect(0, 56, W - 1, 60, RED)
    # giant date
    cv.center("SUNDAY 6 DECEMBER 2026", 68, 6, NAVY, bold=True)
    # subhead
    cv.center("CYPRUS VOTES - GAMBIA COUNTS - F1 FINALE - CHESS TITLE FIGHT",
              118, 2, RED, bold=True)
    # stat strip
    cv.center("28 STORIES - 6 REGIONS - 15 CITIES - 13 PLACES ON THE MAP",
              140, 2, NAVY)
    # regional bar
    bx0, bx1, by = 16, 1008, 164
    total = sum(n for _, n, _ in REGIONS)
    x = bx0
    for name, n, col in REGIONS:
        wseg = int((bx1 - bx0) * n / total)
        cv.fill_rect(x, by, x + wseg - 1, by + 12, col)
        x += wseg
    lx = W // 2 - 238
    for name, n, col in REGIONS:
        cv.fill_rect(lx, 186, lx + 8, 194, col)
        lx = cv.text("%s %d" % (name, n), lx + 12, 186, 1, INK) + 14
    # weather strip
    cv.hline(16, 1008, 204, GREY, 1)
    cell_w = (1008 - 16) // 5
    for i, (city, temp) in enumerate(WEATHER):
        cx = 16 + i * cell_w + cell_w // 2
        cv.center(city, 210, 1, NAVY, cx=cx, bold=True)
        cv.center(temp, 220, 1, INK, cx=cx)
        if i:
            cv.vline(16 + i * cell_w, 208, 230, GREY, 1)
    cv.hline(16, 1008, 232, NAVY, 2)
    cv.text("TOP STORIES TODAY", 16, 238, 2, NAVY, bold=True)
    # three big panels
    pxs = [16, 351, 686]
    for i, (city, head, body, scene) in enumerate(PANELS):
        x0 = pxs[i]
        x1 = x0 + 321
        cv.rect(x0, 258, x1, 452, NAVY, 2)
        cv.set_clip(x0 + 2, 260, x1 - 2, 378)
        scene(cv, x0 + 2, 260, x1 - 2, 378)
        cv.clear_clip()
        cv.circle(x0 + 20, 278, 11, RED)
        cv.text(str(i + 1), x0 + 20 - 3, 275, 1, WHITE, bold=True)
        cv.text(head, x0 + 10, 386, 2, NAVY, bold=True)
        yy = 410
        for ln in wrap_text(body, 301, 1):
            cv.text(ln, x0 + 10, yy, 1, INK)
            yy += 10
        cv.text(city, x0 + 10, 438, 1, GREY, bold=True)
    # mini cards
    cv.hline(16, 1008, 460, NAVY, 2)
    cv.text("ALSO TODAY", 16, 466, 2, NAVY, bold=True)
    cxs = [16, 216, 416, 616, 816]
    for row in range(2):
        for col in range(5):
            k = row * 5 + col
            city, body, scene = CARDS[k]
            x0 = cxs[col]
            x1 = x0 + 189
            y0 = 488 + row * 100
            y1 = y0 + 96
            cv.rect(x0, y0, x1, y1, NAVY, 1)
            cv.set_clip(x0 + 1, y0 + 1, x1 - 1, y0 + 47)
            scene(cv, x0 + 1, y0 + 1, x1 - 1, y0 + 47)
            cv.clear_clip()
            cv.circle(x0 + 13, y0 + 12, 9, RED)
            cv.text(str(k + 4), x0 + 13 - (6 if k + 4 >= 10 else 3), y0 + 9, 1,
                    WHITE, bold=True)
            cv.text(city, x0 + 6, y0 + 52, 1, NAVY, bold=True)
            yy = y0 + 64
            for ln in wrap_text(body, 177, 1):
                cv.text(ln, x0 + 6, yy, 1, INK)
                yy += 9
    # map + briefs
    cv.hline(16, 1008, 692, NAVY, 2)
    cv.text("WHERE IT HAPPENED", 16, 698, 1, NAVY, bold=True)
    cv.text("IN BRIEF", 516, 698, 1, NAVY, bold=True)
    draw_map(cv, 16, 712, 500, 886)
    for ci, briefs in enumerate((BRIEFS_L, BRIEFS_R)):
        bx = 516 + ci * 252
        yy = 712
        for b in briefs:
            for ln in wrap_text(b, 240, 1):
                cv.text(ln, bx, yy, 1, INK)
                yy += 9
            yy += 5
    # date check
    cv.rect(16, 896, 1008, 962, RED, 2)
    cv.text("DATE CHECK", 26, 902, 1, RED, bold=True)
    yy = 916
    for ln in wrap_text(DATE_CHECK, 960, 1):
        cv.text(ln, 26, yy, 1, INK)
        yy += 10
    # footer
    yy = 970
    for ln in wrap_text(FOOTER, 992, 1):
        cv.text(ln, 16, yy, 1, GREY)
        yy += 10
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = draw_page()
    data = png_bytes(cv)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("WROTE %s %d bytes %dx%d" % (path, len(data), W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
