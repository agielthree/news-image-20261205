#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - a newspaper-style poster for 5 December 2026.

Pure Python standard library only. No Pillow, no system fonts, no network.
Text is drawn with a hand-built 5x7 stroke font; the PNG is encoded by hand
(zlib via stdlib). Output is fully deterministic: same bytes on every run.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- font -----
# 5x7 bitmap font. Each glyph is 7 strings of 5 characters ('#' = on).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

# ------------------------------------------------------------- stories -----
# Headlines + summaries established from news search results for 5 Dec 2026.
STORIES = [
    {
        "tag": "UKRAINE - EUROPE",
        "icon": "flags",
        "headline": "UKRAINE TALKS END IN ABU DHABI",
        "summary": "US envoys head to Moscow and Dublin after trilateral talks wrap up with no breakthrough.",
    },
    {
        "tag": "INDONESIA - ASIA PACIFIC",
        "icon": "pin",
        "headline": "PAPUA UNREST DEATH TOLL HITS 62",
        "summary": "Days of unrest across Indonesia's Papua region leave 62 dead, police say.",
    },
    {
        "tag": "RUSSIA",
        "icon": "atom",
        "headline": "BLAST KILLS FIVE AT NUCLEAR SITE",
        "summary": "Explosion at the Sarov nuclear research centre kills five; officials say no radiation risk.",
    },
    {
        "tag": "MIDDLE EAST - UNITED STATES",
        "icon": "talk",
        "headline": "IRAN SIGNALS READY FOR US DIALOGUE",
        "summary": "Iran's president says Tehran seeks a peaceful resolution as Washington weighs its next move.",
    },
    {
        "tag": "INDIA - ECONOMY",
        "icon": "chart",
        "headline": "INDIA HIKES KEY RATE TO 6 PERCENT",
        "summary": "Reserve Bank lifts the repo rate by 50 basis points to tame inflation.",
    },
    {
        "tag": "GLOBAL MARKETS",
        "icon": "coin",
        "headline": "BITCOIN SLIDES BELOW $50,000",
        "summary": "Crypto falls on mounting encryption-security concerns as fear hits a record low.",
    },
]

# -------------------------------------------------------------- canvas -----
PAPER = (250, 248, 240)
INK = (18, 18, 18)
RED = (178, 34, 34)
GREY = (110, 108, 100)
LIGHT = (200, 198, 188)

WIDTH, HEIGHT = 1024, 1024


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, t=1):
        import math
        steps = max(24, int(2 * math.pi * r))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            x = int(round(cx + r * math.cos(a)))
            y = int(round(cy + r * math.sin(a)))
            for a2 in range(t):
                for b2 in range(t):
                    self.set(x + a2, y + b2, color)

    def ellipse(self, cx, cy, rx, ry, color, t=1):
        import math
        steps = max(32, int(2 * math.pi * max(rx, ry)))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(a)))
            y = int(round(cy + ry * math.sin(a)))
            for a2 in range(t):
                for b2 in range(t):
                    self.set(x + a2, y + b2, color)


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * char_width(scale) - scale


def draw_text(cv, x, y, text, scale, color):
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += char_width(scale)
    return cx


def draw_text_centered(cv, y, text, scale, color):
    x = (WIDTH - text_width(text, scale)) // 2
    draw_text(cv, x, y, text, scale, color)


def wrap_text(text, scale, max_width):
    words = text.upper().split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------- icons ------
def draw_icon(cv, kind, x, y, s):
    """Draw a pictogram inside a box of side s at (x, y)."""
    cx, cy = x + s // 2, y + s // 2
    if kind == "flags":
        # Two crossed flagpoles with swallowtail flags flying outward.
        cv.line(x + 20, y + 62, x + 34, y + 14, INK, 3)
        cv.line(x + 56, y + 62, x + 42, y + 14, INK, 3)
        cv.fill_rect(x + 32, y + 12, 4, 4, INK)
        cv.fill_rect(x + 40, y + 12, 4, 4, INK)
        # Red flag on the left pole, flying left.
        for dy in range(16):
            cut = max(0, 8 - abs(dy - 8))
            cv.fill_rect(x + 10 + cut, y + 14 + dy, 24 - cut, 1, RED)
        # Ink flag on the right pole, flying right.
        for dy in range(16):
            cut = max(0, 8 - abs(dy - 8))
            cv.fill_rect(x + 42, y + 14 + dy, 24 - cut, 1, INK)
        cv.hline(x + 14, y + 62, 48, INK, 3)
    elif kind == "pin":
        cv.circle(cx, cy - 8, 16, RED, 3)
        cv.fill_rect(cx - 3, cy - 11, 6, 6, RED)
        cv.line(cx - 13, cy + 4, cx, cy + 24, RED, 3)
        cv.line(cx + 13, cy + 4, cx, cy + 24, RED, 3)
    elif kind == "atom":
        cv.ellipse(cx, cy, 24, 10, INK, 3)
        cv.ellipse(cx, cy, 10, 24, INK, 3)
        cv.circle(cx, cy, 22, INK, 2)
        cv.fill_rect(cx - 4, cy - 4, 8, 8, RED)
    elif kind == "talk":
        cv.rect(x + 12, y + 14, 44, 30, INK, 3)
        cv.line(x + 20, y + 44, x + 16, y + 58, INK, 3)
        cv.line(x + 16, y + 58, x + 30, y + 44, INK, 3)
        for dx in (-12, 0, 12):
            cv.fill_rect(cx + dx - 3, cy - 6, 6, 6, RED)
    elif kind == "chart":
        cv.line(x + 12, y + s - 14, x + s - 12, y + s - 14, INK, 3)
        cv.line(x + 12, y + s - 14, x + 12, y + 14, INK, 3)
        bars = [(18, 18), (30, 30), (42, 42)]
        for bx, bh in bars:
            cv.fill_rect(x + bx, y + s - 14 - bh, 8, bh, RED)
        cv.line(x + 16, y + 26, x + s - 14, y + 16, INK, 3)
        cv.line(x + s - 14, y + 16, x + s - 22, y + 16, INK, 3)
        cv.line(x + s - 14, y + 16, x + s - 14, y + 24, INK, 3)
    elif kind == "coin":
        cv.circle(cx, cy, 26, INK, 3)
        cv.circle(cx, cy, 21, RED, 2)
        draw_text(cv, cx - 9, cy - 11, "B", 3, INK)


# -------------------------------------------------------------- poster -----
def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead
    draw_text_centered(cv, 28, "THE WORLD IN ONE DAY", 5, INK)
    cv.hline(36, 78, WIDTH - 72, INK, 3)
    draw_text_centered(cv, 92, "SATURDAY, 5 DECEMBER 2026", 2, RED)
    draw_text_centered(cv, 118, "SIX STORIES THAT SHAPED THE DAY - ONE PAGE",
                       1, GREY)
    cv.hline(36, 146, WIDTH - 72, INK, 6)
    cv.hline(36, 156, WIDTH - 72, INK, 2)

    # Story rows
    row_y, row_h = 172, 128
    for i, st in enumerate(STORIES):
        y = row_y + i * row_h
        # icon box
        cv.rect(36, y + 12, 76, 76, INK, 2)
        draw_icon(cv, st["icon"], 36, y + 12, 76)
        tx = 128
        # region tag
        draw_text(cv, tx, y + 14, st["tag"], 1, RED)
        # headline (up to 2 lines)
        lines = wrap_text(st["headline"], 3, WIDTH - 36 - tx)
        hy = y + 32
        for ln in lines[:2]:
            draw_text(cv, tx, hy, ln, 3, INK)
            hy += 24
        # summary (up to 2 lines)
        slines = wrap_text(st["summary"], 2, WIDTH - 36 - tx)
        sy = hy + 6
        for ln in slines[:2]:
            draw_text(cv, tx, sy, ln, 2, GREY)
            sy += 17
        # divider between rows
        if i < len(STORIES) - 1:
            cv.hline(36, y + row_h - 6, WIDTH - 72, LIGHT, 1)

    # Footer
    fy = row_y + 6 * row_h + 8
    cv.hline(36, fy, WIDTH - 72, INK, 3)
    draw_text_centered(cv, fy + 12,
                       "COMPILED FROM WIRE REPORTS - 5 DECEMBER 2026", 1, GREY)
    draw_text_centered(cv, fy + 28, "NEWS-IMAGE-20261205", 1, GREY)
    return cv


# -------------------------------------------------------------- PNG --------
def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
