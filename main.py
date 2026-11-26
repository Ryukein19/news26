# THE WORLD — Thursday 26 November 2026 in one picture.
# Fresh build for news-image-20261126. Draws the whole front page with a
# stdlib-only rasteriser: an own PNG writer (zlib + struct) and an own
# bitmap font authored fresh for this entry. No Pillow, no third-party
# import, no external files, no network.
# Deterministic: no clock, no randomness, no network, no external files.
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (255, 253, 245)
INK = (20, 33, 61)
NAVY = (18, 38, 84)
RED = (193, 39, 45)
BLUE = (29, 78, 158)
SKY = (186, 220, 244)
GOLD = (232, 163, 23)
TEAL = (14, 124, 107)
GREY = (90, 98, 112)
LIGHT = (238, 240, 244)
LIGHTBLUE = (219, 233, 248)
CREAM2 = (250, 240, 214)
GREEN = (27, 140, 60)

# ---- single source of truth: every number below is used verbatim everywhere
GUSTS = "65 mph"
BOK_RATE = "3.25%"
BOK_FROM = "3.00%"
BOK_GROWTH = "3.9%"
BOK_GROWTH27 = "4.1%"
BOK_INFL = "2.8%"
KOSPI = "+2%"
EU_BUDGET = "€1.582T"
EU_UKR = "€100B"
EU_LOAN = "€45B"
EBOLA_CASES = "12,021"
EBOLA_DEATHS = "5,904"
KYIV_WOUNDED = "7 wounded"
KYIV_SERIOUS = "2 serious"
KHARKIV_KILLED = "2 killed"
KHARKIV_HURT = "3 hurt"
STOXX = "+1.7%"
TAIPO_DEAD = "168 dead"
GUKESH_TIME = "15:00 CET"
GUKESH_UTC = "14:00 UTC"
GUKESH_SCORE = "1–1"
GUKESH_TARGET = "7.5"
GUKESH_PRIZE = "$2.5M"
MACYS_NEW = "Sat 28 Nov"
MACYS_KICKOFF = "8:30 a.m. ET"
BALLOON_SUST = "23 mph"
BALLOON_GUST = "34 mph"
N_STORIES = 44
N_REGIONS = 10

# ---------------------------------------------------------------------------
# Bitmap font, authored fresh for this entry.
# Each glyph is 7 rows of 5 columns ("1" = ink). ADV is the advance width
# in pixels at scale 1 (ink width + 1px gap); narrow glyphs advance less,
# which keeps body text close to the proportions of the layout it replaces.
# ---------------------------------------------------------------------------
GLYPHS = {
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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "00000", "01110", "10001", "10001", "01110", "00001"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "00100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "00010"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10001", "01111"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "10001", "01111", "00010"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "-": ("00000", "00000", "00000", "00110", "00000", "00000", "00000"),
    "–": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "•": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    "€": ("00110", "01000", "10000", "11110", "10000", "01000", "00110"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ">": ("00000", "10000", "01000", "00100", "01000", "10000", "00000"),
    "~": ("00000", "00000", "00000", "01101", "10010", "00000", "00000"),
    "→": ("00000", "00010", "00001", "11111", "00001", "00010", "00000"),
    "≥": ("01000", "00100", "00010", "00100", "01000", "00000", "11111"),
    "✕": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "₹": ("11111", "10001", "11110", "01000", "01000", "01000", "01000"),
}
# Precompute set-pixel lists per glyph for speed.
GLYPH_PX = {ch: [(rx, ry) for ry, row in enumerate(rows)
                 for rx, bit in enumerate(row) if bit == "1"]
            for ch, rows in GLYPHS.items()}
ADV = {}
for _ch in GLYPHS:
    ADV[_ch] = 6
for _ch in (" ", "i", "l", "j", "f", "t", "I", "J", "1", "(", ")", "-", "–", ">"):
    ADV[_ch] = 4
for _ch in (".", ",", ":", ";", "'", "!", "•"):
    ADV[_ch] = 3
ADV["r"] = 5
ADV["~"] = 5
del _ch


# ---------------------------------------------------------------------------
# Raster canvas: an RGB bytearray plus drawing primitives, and a PNG writer.
# Only stdlib: zlib for compression, struct for chunk headers.
# ---------------------------------------------------------------------------
def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set_px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.buf[o] = c[0]
            self.buf[o + 1] = c[1]
            self.buf[o + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = _clamp(x, 0, self.w)
        y0 = _clamp(y, 0, self.h)
        x1 = _clamp(x + w, 0, self.w)
        y1 = _clamp(y + h, 0, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.buf[o:o + len(row)] = row

    def outline_rect(self, x, y, w, h, c, width=1):
        self.fill_rect(x, y, w, width, c)
        self.fill_rect(x, y + h - width, w, width, c)
        self.fill_rect(x, y, width, h, c)
        self.fill_rect(x + w - width, y, width, h, c)

    def _h_run(self, x0, x1, y, c):
        if 0 <= y < self.h:
            self.fill_rect(x0, y, x1 - x0 + 1, 1, c)

    def _quarter(self, cx, cy, r, sx, sy, c):
        # Filled quarter disc of radius r centred at (cx, cy), signs sx/sy.
        for dy in range(r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx if sx > 0 else cx - dx, cy + sy * dy, dx + 1, 1, c)

    def rounded_rect(self, x, y, w, h, r, fill, outline=None, ow=2):
        # Outer rounded shape in the outline colour, inner one inset by ow.
        def _rr(xx, yy, ww, hh, rr, col):
            self.fill_rect(xx + rr, yy, ww - 2 * rr, hh, col)
            self.fill_rect(xx, yy + rr, ww, hh - 2 * rr, col)
            self._quarter(xx + rr, yy + rr, rr, -1, -1, col)
            self._quarter(xx + ww - rr - 1, yy + rr, rr, 1, -1, col)
            self._quarter(xx + rr, yy + hh - rr - 1, rr, -1, 1, col)
            self._quarter(xx + ww - rr - 1, yy + hh - rr - 1, rr, 1, 1, col)
        if outline is not None:
            _rr(x, y, w, h, r, outline)
            _rr(x + ow, y + ow, w - 2 * ow, h - 2 * ow, max(0, r - ow), fill)
        else:
            _rr(x, y, w, h, r, fill)

    def line(self, x0, y0, x1, y1, c, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        rad = width // 2
        while True:
            if width <= 1:
                self.set_px(x, y, c)
            else:
                self.ellipse(x - rad, y - rad, x + rad, y + rad, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, x0, y0, x1, y1, fill, outline=None, ow=1):
        # Filled ellipse in the bounding box, optional outline via a
        # slightly larger ellipse underneath in the outline colour.
        if outline is not None:
            self._ellipse_fill(x0 - ow, y0 - ow, x1 + ow, y1 + ow, outline)
            self._ellipse_fill(x0, y0, x1, y1, fill)
        else:
            self._ellipse_fill(x0, y0, x1, y1, fill)

    def _ellipse_fill(self, x0, y0, x1, y1, c):
        if x1 < x0 or y1 < y0:
            return
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return
        for yy in range(max(0, y0), min(self.h, y1 + 1)):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._h_run(int(math.ceil(cx - dx)), int(math.floor(cx + dx)), yy, c)

    def polygon(self, pts, fill, outline=None):
        if outline is not None:
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                self.line(x0, y0, x1, y1, outline, 1)
        if len(pts) < 3:
            return
        ymin = max(0, min(p[1] for p in pts))
        ymax = min(self.h - 1, max(p[1] for p in pts))
        n = len(pts)
        for yy in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._h_run(int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), yy, fill)

    def arc(self, x0, y0, x1, y1, a0, a1, c, width=2):
        # Angles in degrees, 0 = 3 o'clock, increasing clockwise (y down),
        # matching the convention of the layout this replaces.
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        prev = None
        a = a0
        while a <= a1:
            px = int(cx + rx * math.cos(math.radians(a)))
            py = int(cy + ry * math.sin(math.radians(a)))
            if prev is not None:
                self.line(prev[0], prev[1], px, py, c, width)
            prev = (px, py)
            a += 3
        px = int(cx + rx * math.cos(math.radians(a1)))
        py = int(cy + ry * math.sin(math.radians(a1)))
        if prev is not None:
            self.line(prev[0], prev[1], px, py, c, width)

    def star(self, cx, cy, r, fill):
        # Five-point star, outer radius r, inner radius ~0.45r.
        pts = []
        for i in range(10):
            rr = r if i % 2 == 0 else r * 0.45
            a = math.radians(i * 36 - 90)
            pts.append((int(cx + rr * math.cos(a)), int(cy + rr * math.sin(a))))
        self.polygon(pts, fill)

    # ---- text ----
    def text_w(self, s, scale):
        if not s:
            return 0
        return (sum(ADV.get(ch, 6) for ch in s) - 1) * scale

    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        bdx = max(1, scale // 2)
        for ch in s:
            pxs = GLYPH_PX.get(ch, GLYPH_PX["?"])
            if scale == 1:
                for rx, ry in pxs:
                    self.set_px(cx + rx, y + ry, color)
                    if bold:
                        self.set_px(cx + rx + bdx, y + ry, color)
            else:
                for rx, ry in pxs:
                    self.fill_rect(cx + rx * scale, y + ry * scale,
                                   scale, scale, color)
                    if bold:
                        self.fill_rect(cx + rx * scale + bdx, y + ry * scale,
                                       scale, scale, color)
            cx += ADV.get(ch, 6) * scale
        return cx - x

    def text_center(self, cx, y, s, scale, color, bold=False):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color, bold)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# A "font" is a (scale, bold) pair; sizes mirror the previous layout.
F_TITLE = (5, True)
F_DATE = (3, True)
F_SUB = (2, True)
F_STAT_N = (3, True)
F_STAT_L = (1, True)
F_TL_T = (1, True)
F_TL_L = (1, False)
F_H1 = (2, True)
F_H2 = (2, True)
F_BODY = (1, False)
F_BODYB = (1, True)
F_GRID = (1, False)
F_GRIDB = (1, True)
F_SEC = (2, True)
F_SMALL = (1, False)
F_DC = (1, False)
F_DCB = (1, True)


def wrap(cv, text, f, width):
    scale, bold = f
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cv.text_w(t, scale) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, text, f, color, width, leading=None):
    scale, bold = f
    lh = leading or int(scale * 7 * 1.28)
    for ln in wrap(cv, text, f, width):
        cv.text(x, y, ln, scale, color, bold)
        y += lh
    return y


def card(cv, x, y, w, h, fill=(255, 255, 255), outline=INK, width=2):
    cv.rounded_rect(x, y, w, h, 6, fill, outline, width)


def tag(cv, x, y, text, f, fg, bg):
    scale, bold = f
    tw = cv.text_w(text, scale) + 12
    cv.rounded_rect(x, y, tw, scale * 7 + 8, 4, bg)
    cv.text(x + 6, y + 4, text, scale, fg, bold)
    return tw


def headline(cv, x, y, text, f, color, width):
    return para(cv, x, y, text, f, color, width)


# ---------------- drawn scenes (all own shapes, no external images) ----------------

def scene_macys(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SKY)
    for cx, cy, cw in [(x + 14, y + 4, 64), (x + w - 82, y + 2, 72),
                       (x + w // 2 - 16, y + 8, 54)]:
        cv.ellipse(cx, cy, cx + cw, cy + 14, (255, 255, 255))
    for i, yy in enumerate([y + 30, y + 40]):
        cv.line(x + 8 + i * 40, yy, x + 70 + i * 40, yy, (255, 255, 255), 3)
    cols = [(193, 39, 45), (29, 78, 158), (232, 163, 23)]
    for i, c in enumerate(cols):
        bx = x + 22 + i * (w // 3) + 6
        by = y + 8 + (i % 2) * 4
        cv.ellipse(bx, by, bx + 54, by + 34, c, INK, 2)
        cv.line(bx + 8, by + 34, bx + 27, by + 44, INK, 2)
        cv.line(bx + 46, by + 34, bx + 27, by + 44, INK, 2)
        cv.fill_rect(bx + 19, by + 44, 16, 7, (120, 72, 20))
        cv.outline_rect(bx + 19, by + 44, 16, 7, INK, 1)
    cv.fill_rect(x, y + h - 10, w, 10, (70, 76, 90))
    for bx, bh in [(x + 6, 16), (x + w - 40, 20), (x + w // 2 + 52, 14)]:
        cv.fill_rect(bx, y + h - 10 - bh, 30, bh, (120, 128, 148))
        cv.outline_rect(bx, y + h - 10 - bh, 30, bh, INK, 1)


def scene_riyadh(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (24, 42, 74))
    cv.ellipse(x + w - 46, y + 6, x + w - 20, y + 32, (250, 240, 200))
    # skyline, heights as fractions of h
    fracs = [0.45, 0.65, 0.35, 0.55, 0.75, 0.5, 0.4, 0.6]
    bw = w // 8
    for i, fr in enumerate(fracs):
        bh = int(h * fr)
        bx = x + 4 + i * bw
        cv.fill_rect(bx, y + h - bh, bw - 4, bh, (52, 66, 96))
        cv.outline_rect(bx, y + h - bh, bw - 4, bh, (120, 140, 180), 1)
    # interceptor burst + trails
    cx, cy = x + w // 2, y + 18
    for ang in range(0, 360, 45):
        dx = int(11 * math.cos(math.radians(ang)))
        dy = int(11 * math.sin(math.radians(ang)))
        cv.line(cx, cy, cx + dx, cy + dy, GOLD, 3)
    cv.ellipse(cx - 5, cy - 5, cx + 5, cy + 5, (255, 255, 255))
    cv.arc(x + 14, y + 22, x + 110, y + h - 4, 200, 340, (255, 255, 255), 2)
    cv.arc(x + w - 120, y + 24, x + w - 24, y + h - 4, 200, 340,
           (255, 255, 255), 2)


def scene_eu(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (28, 58, 140))
    cx, cy, r = x + 46, y + h // 2, min(24, h // 2 - 3)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + int(r * math.cos(a)), cy + int(r * math.sin(a))
        cv.star(sx, sy, 5, GOLD)
    # document + columns
    cv.fill_rect(x + 104, y + 6, w - 114, h - 12, (255, 255, 255))
    cv.outline_rect(x + 104, y + 6, w - 114, h - 12, INK, 2)
    cv.fill_rect(x + 114, y + 14, w - 134, 16, BLUE)
    for i in range(2):
        yy = y + 38 + i * 10
        cv.line(x + 114, yy, x + w - 20, yy, (150, 160, 175), 3)
    cv.text(x + 118, y + 16, "EU 2028–34", 1, (255, 255, 255), True)


def scene_chess(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (222, 196, 150))
    s = 13
    ox, oy = x + 6, y + 4
    for r in range(8):
        for c in range(8):
            col = (250, 240, 214) if (r + c) % 2 == 0 else (120, 84, 52)
            cv.fill_rect(ox + c * s, oy + r * s, s, s, col)
    # pieces: white king, black queen, white knight
    for (cc, rr, col, lab) in [(4, 7, (255, 255, 255), "K"),
                               (3, 0, (30, 30, 30), "Q"),
                               (1, 5, (255, 255, 255), "N")]:
        px, py = ox + cc * s + 2, oy + rr * s + 2
        cv.ellipse(px, py, px + 11, py + 11, col, INK, 1)
        cv.text(px + 3, py + 2, lab, 1,
                INK if col == (255, 255, 255) else (255, 255, 255), True)
    tx = ox + 112
    cv.text(tx, y + 8, "GAME 3", 2, INK, True)
    cv.text(tx, y + 34, "White: Sindarov", 1, INK, True)
    cv.text(tx, y + 52, "Tied " + GUKESH_SCORE, 1, RED, True)
    cv.text(tx, y + 70, "First to " + GUKESH_TARGET, 1, INK, True)
    cv.text(tx, y + 88, GUKESH_PRIZE + " prize", 1, INK, True)


def scene_bok(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 240, 222))
    # bank building
    bx, by = x + 12, y + 20
    cv.polygon([(bx, by), (bx + 72, by), (bx + 36, by - 14)], NAVY)
    for i in range(4):
        cv.fill_rect(bx + 5 + i * 18, by + 3, 9, y + h - 6 - (by + 3),
                     (255, 255, 255))
        cv.outline_rect(bx + 5 + i * 18, by + 3, 9, y + h - 6 - (by + 3), INK, 2)
    cv.fill_rect(bx - 3, y + h - 6, 78, 5, NAVY)
    # rising arrow
    cv.line(x + 118, y + h - 12, x + 152, y + 26, GREEN, 5)
    cv.line(x + 152, y + 26, x + 176, y + 36, GREEN, 5)
    cv.line(x + 176, y + 36, x + 212, y + 10, GREEN, 5)
    cv.polygon([(x + 212, y + 10), (x + 198, y + 10), (x + 212, y + 24)], GREEN)


def scene_kyiv(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (226, 228, 232))
    # buildings, heights as fractions of h; one hit with smoke + fire
    specs = [(0.05, 0.20, 0.72), (0.27, 0.18, 0.88), (0.47, 0.20, 0.60),
             (0.69, 0.18, 0.80), (0.88, 0.10, 0.64)]
    for fx, fw, fh in specs:
        bx, bw, bh = x + int(w * fx), int(w * fw), int(h * fh)
        cv.fill_rect(bx, y + h - bh, bw, bh, (130, 138, 152))
        cv.outline_rect(bx, y + h - bh, bw, bh, INK, 1)
        for wy in range(y + h - bh + 6, y + h - 6, 12):
            cv.fill_rect(bx + 4, wy, bw - 9, 5, (255, 220, 120))
    hx = x + int(w * 0.27) + 8
    cv.ellipse(hx - 4, y + 2, hx + 18, y + 18, (120, 120, 120))
    cv.ellipse(hx + 6, y - 2, hx + 26, y + 12, (170, 170, 170))
    fy = y + h - int(h * 0.88)
    cv.polygon([(hx, fy + 14), (hx + 9, fy), (hx + 18, fy + 14)], (255, 120, 30))
    cv.polygon([(hx + 5, fy + 14), (hx + 9, fy + 6), (hx + 13, fy + 14)], GOLD)


def scene_ebola(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (252, 228, 228))
    # clinic cross
    cv.fill_rect(x + 12, y + 10, 32, 32, (255, 255, 255))
    cv.outline_rect(x + 12, y + 10, 32, 32, INK, 2)
    cv.fill_rect(x + 23, y + 16, 10, 20, RED)
    cv.fill_rect(x + 18, y + 21, 20, 10, RED)
    # virus circles with spikes
    for (cx, cy, r) in [(x + 96, y + 26, 13), (x + 140, y + 40, 10),
                        (x + 182, y + 24, 11), (x + 216, y + 42, 9)]:
        for i in range(8):
            a = math.radians(i * 45)
            cv.line(cx, cy, cx + int((r + 6) * math.cos(a)),
                    cy + int((r + 6) * math.sin(a)), RED, 2)
        cv.ellipse(cx - r, cy - r, cx + r, cy + r, (200, 60, 60), INK, 1)


# small spot icons for grid items (24x24 drawn glyphs)
def icon(cv, x, y, kind):
    if kind == "turkey":  # Thanksgiving
        cv.ellipse(x + 4, y + 8, x + 20, y + 20, (150, 90, 40), INK, 1)
        cv.ellipse(x + 9, y + 3, x + 15, y + 9, (150, 90, 40), INK, 1)
    elif kind == "ball":  # NFL
        cv.ellipse(x + 2, y + 7, x + 22, y + 17, (120, 72, 20), INK, 1)
        cv.line(x + 8, y + 12, x + 16, y + 12, (255, 255, 255), 2)
    elif kind == "flame":  # Tai Po anniversary
        cv.polygon([(x + 12, y + 2), (x + 20, y + 12), (x + 16, y + 20),
                    (x + 8, y + 20), (x + 4, y + 12)], (255, 120, 30), INK)
    elif kind == "plane":  # Virgin Australia strike
        cv.polygon([(x + 2, y + 12), (x + 20, y + 8), (x + 22, y + 11),
                    (x + 10, y + 16), (x + 4, y + 16)], BLUE, INK)
    elif kind == "march":  # Paris student march
        for cx in (x + 5, x + 12, x + 19):
            cv.ellipse(cx - 2, y + 4, cx + 2, y + 8, INK)
            cv.fill_rect(cx - 2, y + 9, 4, 11, INK)
    elif kind == "mountain":  # Nepal aid
        cv.polygon([(x + 2, y + 20), (x + 10, y + 4), (x + 18, y + 20)],
                   (120, 140, 170), INK)
        cv.polygon([(x + 8, y + 8), (x + 10, y + 4), (x + 12, y + 8),
                    (x + 10, y + 10)], (255, 255, 255))
    elif kind == "flag":  # India / Constitution
        cv.fill_rect(x + 4, y + 4, 1, 17, INK)
        cv.fill_rect(x + 5, y + 4, 16, 4, (255, 153, 51))
        cv.fill_rect(x + 5, y + 8, 16, 4, (255, 255, 255))
        cv.fill_rect(x + 5, y + 12, 16, 4, (19, 136, 8))
    elif kind == "building":  # Kharkiv high-rise
        cv.fill_rect(x + 6, y + 3, 12, 18, (120, 128, 142))
        cv.outline_rect(x + 6, y + 3, 12, 18, INK, 1)
        for wy in range(y + 6, y + 20, 5):
            cv.fill_rect(x + 9, wy, 6, 3, (255, 220, 120))

# ---------------- world map (schematic, lon/lat -> panel) ----------------
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 45), (-80, 32), (-90, 21), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-158, 58)],
    # South America
    [(-80, 9), (-70, 11), (-60, 8), (-52, 5), (-44, -3), (-38, -15),
     (-40, -28), (-52, -33), (-65, -41), (-70, -52), (-73, -37),
     (-70, -20), (-78, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 58), (10, 62), (18, 69),
     (30, 70), (40, 68), (40, 60), (28, 45), (20, 40), (12, 44), (3, 38)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (36, -20), (32, -29), (20, -35),
     (15, -27), (12, -18), (9, -1), (-8, 4)],
    # Asia
    [(40, 68), (55, 72), (75, 73), (100, 76), (130, 72), (160, 70),
     (178, 65), (162, 56), (142, 50), (135, 43), (127, 40), (122, 31),
     (110, 20), (105, 9), (100, 7), (92, 16), (88, 22), (80, 13),
     (72, 20), (62, 25), (52, 26), (48, 30), (42, 40), (38, 55)],
    # Oceania
    [(113, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -23),
     (153, -32), (146, -39), (140, -38), (132, -32), (124, -33), (115, -35)],
]


def draw_map(cv, x, y, w, h, pins):
    cv.fill_rect(x, y, w, h, (214, 233, 248))

    def px(lon, lat):
        return (x + int((lon + 180) / 360 * w),
                y + int((83 - lat) / 138 * h))
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        cv.polygon(pts, (168, 200, 148), (90, 120, 80))
    for (lon, lat, num, label, dx, dy, col) in pins:
        cx, cy = px(lon, lat)
        cv.ellipse(cx - 9, cy - 9, cx + 9, cy + 9, col, (255, 255, 255), 2)
        cv.text_center(cx, cy - 4, str(num), 1, (255, 255, 255), True)
        if label:
            cv.text(cx + dx, cy + dy, label, 1, INK, True)


# ---------------- page build ----------------
def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead (the one dark panel) ----
    cv.fill_rect(0, 0, W, 64, NAVY)
    cv.text(16, 10, "THE WORLD", 5, (255, 255, 255), True)
    cv.text(300, 16, "THURSDAY 26 NOVEMBER 2026", 3, GOLD, True)
    cv.text(300, 40, "44 STORIES  •  10 REGIONS  •  ALL VERIFIED 26 NOV 2026",
            2, (255, 255, 255), True)
    cv.text(W - 16 - cv.text_w("ONE DAY,", 2), 14, "ONE DAY,", 2,
            (255, 255, 255), True)
    cv.text(W - 16 - cv.text_w("ONE PICTURE", 2), 30, "ONE PICTURE", 2,
            GOLD, True)

    # ---- stat strip: 6 numbers, each used identically elsewhere ----
    stats = [
        (GUSTS, "NOR'EASTER GUSTS\nMACY'S PARADE"),
        (EU_BUDGET, "EU BUDGET\n2028–34"),
        (EBOLA_CASES, "EBOLA CASES, DRC\n5,904 DEATHS"),
        (BOK_RATE, "BANK OF KOREA\nFROM " + BOK_FROM),
        ("2", "MISSILES AT RIYADH\nINTERCEPTED"),
        (KYIV_WOUNDED.upper(), "KYIV MALL HIT\n2 SERIOUS"),
    ]
    sw = W // 6
    for i, (num, lab) in enumerate(stats):
        x0 = i * sw
        cv.fill_rect(x0, 64, sw, 48, (255, 255, 255))
        cv.outline_rect(x0, 64, sw, 48, INK, 1)
        sc = 3
        if cv.text_w(num, sc) > sw - 20:
            sc = 2
        cv.text(x0 + 10, 68, num, sc, RED, True)
        for j, ln in enumerate(lab.split("\n")):
            cv.text(x0 + 10, 90 + j * 11, ln, 1, INK, True)
    cv.fill_rect(0, 112, W, 1, INK)

    # ---- UTC timeline, full day, verified times or dated part-of-day labels ----
    cv.fill_rect(0, 113, W, 45, LIGHTBLUE)
    cv.text(16, 117, "THURSDAY IN UTC —", 2, NAVY, True)
    tl = [
        ("~00:00", "BOK hikes to " + BOK_RATE),
        ("03:47", "Riyadh intercepts out"),
        ("THU MORNING", "Kyiv mall hit"),
        ("~08:00", "EU summit opens"),
        (GUKESH_UTC, "Gukesh Game 3"),
        ("THU DAY", "Stoxx " + STOXX),
        ("8:20 PM ET", "NFL night game"),
    ]
    x0 = 200
    cv.line(x0, 140, W - 16, 140, NAVY, 2)
    tw = (W - 16 - x0) // len(tl)
    for i, (t, lab) in enumerate(tl):
        cx = x0 + i * tw + tw // 2
        cv.ellipse(cx - 5, 135, cx + 5, 145, RED, (255, 255, 255), 1)
        cv.text_center(cx, 122, t, 1, NAVY, True)
        cv.text_center(cx, 146, lab, 1, INK, False)

    # ---- feature row A: Macy's (lead), Riyadh, EU summit ----
    y0 = 164
    fh = 178
    # 1 MACY'S
    card(cv, 8, y0, 400, fh)
    cv.fill_rect(8, y0, 400, 26, RED)
    cv.text(16, y0 + 4, "1  •  LEAD — NEW YORK", 2, (255, 255, 255), True)
    scene_macys(cv, 16, y0 + 30, 384, 56)
    yh = headline(cv, 16, y0 + 90, "Macy's 100th parade postponed by nor'easter",
                  F_H1, INK, 384)
    para(cv, 16, yh + 2, "First weather postponement in 100 years. Gusts up to "
         + GUSTS + "; new date " + MACYS_NEW + ", kickoff " + MACYS_KICKOFF
         + ". Mayor Mamdani; balloon limits " + BALLOON_SUST + " / " + BALLOON_GUST
         + ". NBC reruns the 2025 parade today.", F_BODY, INK, 384, leading=12)
    # 2 RIYADH
    card(cv, 416, y0, 300, fh)
    cv.fill_rect(416, y0, 300, 26, NAVY)
    cv.text(424, y0 + 4, "2  •  RIYADH", 2, (255, 255, 255), True)
    scene_riyadh(cv, 424, y0 + 30, 284, 56)
    yh = headline(cv, 424, y0 + 90, "2 missiles at Riyadh intercepted",
                  F_H1, INK, 284)
    para(cv, 424, yh + 2, "Coalition intercepts 2 ballistic missiles toward "
         "Riyadh + 2 drones over Eastern Province, early Thu. Projectile fell "
         "at Jazan port: minor damage, no casualties.", F_BODY, INK, 284, leading=12)
    # 3 EU SUMMIT
    card(cv, 724, y0, 292, fh)
    cv.fill_rect(724, y0, 292, 26, BLUE)
    cv.text(732, y0 + 4, "3  •  BRUSSELS", 2, (255, 255, 255), True)
    scene_eu(cv, 732, y0 + 30, 276, 56)
    yh = headline(cv, 732, y0 + 90, "EU summit: " + EU_BUDGET + " budget",
                  F_H1, INK, 276)
    para(cv, 732, yh + 2, "Special summit Thu: budget " + EU_BUDGET
         + " for 2028–34, up to " + EU_UKR + " for Ukraine over 7 years, "
         + EU_LOAN + " loan in 2027. Deal sought Dec 17–18. Chair: Costa.",
         F_BODY, INK, 276, leading=12)

    # ---- feature row B: Gukesh, BOK, Kyiv, Ebola ----
    y1 = 350
    fh2 = 148
    panels = [
        (8, 240, "4  •  GENEVA", TEAL, scene_chess,
         "Gukesh–Sindarov, Game 3 at " + GUKESH_TIME,
         "Sindarov White, " + GUKESH_TIME + " (" + GUKESH_UTC + "). Series tied "
         + GUKESH_SCORE + " after two draws. Max 14 games."),
        (256, 240, "5  •  SEOUL", GREEN, scene_bok,
         "BOK hikes to " + BOK_RATE,
         "Bank of Korea up 0.25pp from " + BOK_FROM + ", highest since Nov 2024. "
         "Growth " + BOK_GROWTH + " in 2026, " + BOK_GROWTH27 + " in 2027; "
         "inflation " + BOK_INFL + "; Kospi " + KOSPI + "."),
        (504, 240, "6  •  KYIV", RED, scene_kyiv,
         "Kyiv mall hit: " + KYIV_WOUNDED,
         "Ballistic missiles hit a shopping centre + 2 buildings east of the "
         "Dnipro. " + KYIV_WOUNDED + ", " + KYIV_SERIOUS + "."),
        (752, 264, "7  •  DRC", (140, 40, 40), scene_ebola,
         "DRC Ebola tops 12,000 cases",
         "Government figures Thu: " + EBOLA_CASES + " confirmed cases, "
         + EBOLA_DEATHS + " deaths. Bundibugyo strain; 8 of 26 provinces."),
    ]
    for (px, pw, label, col, scene, head, body) in panels:
        card(cv, px, y1, pw, fh2)
        cv.fill_rect(px, y1, pw, 24, col)
        cv.text(px + 8, y1 + 3, label, 2, (255, 255, 255), True)
        if scene is scene_chess:
            scene(cv, px + 8, y1 + 28, pw - 16, 112)
        else:
            scene(cv, px + 8, y1 + 28, pw - 16, 48)
            yh = headline(cv, px + 8, y1 + 80, head, F_H2, INK, pw - 16)
            para(cv, px + 8, yh + 2, body, F_BODY, INK, pw - 16, leading=11)
    return cv


def build_rest(cv):
    # ---- grid: stories 8–44, 3 columns x 13 rows ----
    cv.fill_rect(0, 500, W, 22, NAVY)
    cv.text(16, 504, "MORE FROM THURSDAY — STORIES 8–44", 2,
            (255, 255, 255), True)
    cv.text(W - 16 - cv.text_w("EACH ONE REPORTED 26 NOV 2026", 2), 504,
            "EACH ONE REPORTED 26 NOV 2026", 2, GOLD, True)
    # (num, lead, rest, icon-kind or None)
    grid = [
        (8, "KHARKIV", "2 killed, 3 hurt — Shahed hits high-rise", "building"),
        (9, "TARIFFS: EU", "rejects the case against it", None),
        (10, "TARIFFS: TAIWAN", "answers; cap stays 15%", None),
        (11, "TARIFFS: INDIA", "rejects the 25% case", None),
        (12, "MARKETS", "rally Thu; Stoxx " + STOXX, None),
        (13, "THANKSGIVING", "Thu 26 Nov; US markets closed", "turkey"),
        (14, "NFL", "Packers at Lions", "ball"),
        (15, "NFL", "Chiefs at Cowboys", "ball"),
        (16, "NFL NIGHT", "Bengals at Ravens, 8:20 p.m. ET", "ball"),
        (17, "MUMBAI 26/11", "18th anniversary of 2008 attacks", "flag"),
        (18, "INDIA", "Constitution Day — 77 years", "flag"),
        (19, "TAI PO FIRE", "1 year on; " + TAIPO_DEAD, "flame"),
        (20, "VIRGIN AUSTRALIA", "strike grounds flights", "plane"),
        (21, "PARIS", "student march in the capital", "march"),
        (22, "NEPAL AID", "₹15,000 crore package", "mountain"),
        (23, "KENYA–SAUDI", "jobs deal: 293,600 places", None),
        (24, "NBC", "reruns the 2025 parade today", None),
        (25, "KYIV NIGHT", "113 Shahed drones; 87 neutralised", None),
        (26, "MOSCOW SAYS", "it hit drone sites — unverified", None),
        (27, "EU: UKRAINE", "up to " + EU_UKR + " over 7 years", None),
        (28, "EU: UKRAINE", EU_LOAN + " loan in 2027", None),
        (29, "JAZAN PORT", "projectile fell; minor damage", None),
        (30, "EU NEXT", "deal sought Dec 17–18", None),
        (31, "CHESS", "series tied " + GUKESH_SCORE + " after two draws", None),
        (32, "CHESS", "first to " + GUKESH_TARGET + "; " + GUKESH_PRIZE + " prize", None),
        (33, "BOK GROWTH", BOK_GROWTH + " in 2026, " + BOK_GROWTH27 + " in 2027", None),
        (34, "BOK", "inflation " + BOK_INFL + "; Kospi " + KOSPI, None),
        (35, "MACY'S SAT", "kickoff " + MACYS_KICKOFF, None),
        (36, "MACY'S", "first weather delay in 100 years", None),
        (37, "RIYADH", "coalition: intercepts confirmed", None),
        (38, "EU CHAIR", "summit chaired by Costa", None),
        (39, "CHESS VENUE", "Bodmer Foundation, Cologny", None),
        (40, "CHESS", "rest day Fri 27 Nov", None),
        (41, "TARIFFS", "Section 301; 14 partners", None),
        (42, "TARIFF RATES", "China 20%, Vietnam 20%", None),
        (43, "TARIFF RATES", "Singapore 10%, others 18%", None),
        (44, "DRC", "Bundibugyo; 8 of 26 provinces", None),
    ]
    cols = [grid[0:13], grid[13:26], grid[26:37]]
    colx = [8, 348, 688]
    colw = [330, 330, 328]
    for ci, items in enumerate(cols):
        for ri, (num, lead, rest, ic) in enumerate(items):
            y = 526 + ri * 17
            x = colx[ci]
            if ri % 2 == 0:
                cv.fill_rect(x - 2, y - 1, colw[ci] - 2, 16, (246, 244, 238))
            tx = x
            if ic:
                icon(cv, x, y - 2, ic)
                tx = x + 26
            cv.text(tx, y, str(num), 1, RED, True)
            nw = cv.text_w(str(num) + " ", 1)
            cv.text(tx + nw, y, lead + " — ", 1, INK, True)
            lw = cv.text_w(lead + " — ", 1)
            cv.text(tx + nw + lw, y, rest, 1, INK, False)

    # ---- map band ----
    cv.fill_rect(0, 752, W, 22, NAVY)
    cv.text(16, 756, "WHERE IT HAPPENED — 10 REGIONS", 2,
            (255, 255, 255), True)
    cv.text(400, 757, "N AMERICA 8 • EUROPE 16 • E ASIA 6 • S ASIA 4 • "
           "M EAST 3 • AFRICA 3 • SE ASIA 1 • OCEANIA 1 • "
           "C ASIA 1 • GLOBAL 1", 1, GOLD, True)
    # Pin fill = region, reusing palette colours (feature-header colours):
    # N America RED, Middle East TEAL, Europe BLUE, E Asia GREEN,
    # S Asia GOLD, Africa NAVY, Oceania GREY.
    pins = [(-74, 40.7, 1, "New York", 12, -7, RED),
            (46.7, 24.6, 2, "Riyadh", 12, -7, TEAL),
            (4.35, 50.85, 3, "Brussels", -58, -16, BLUE),
            (6.14, 46.2, 4, "Geneva", 12, 8, BLUE),
            (127, 37.5, 5, "Seoul", 12, -7, GREEN),
            (30.5, 50.45, 6, "Kyiv", 12, -16, BLUE),
            (15.3, -4.3, 7, "Kinshasa", -62, 8, NAVY),
            (72.8, 19.0, 17, "Mumbai", -12, 12, GOLD),
            (114.16, 22.3, 19, "Hong Kong", 12, 10, GREEN),
            (151.2, -33.86, 20, "Sydney", -52, 8, GREY),
            (85.3, 27.7, 22, "", 0, 0, GOLD),
            (36.8, -1.3, 23, "Nairobi", 12, 8, NAVY)]
    draw_map(cv, 8, 778, 1008, 94, pins)

    # ---- DATE CHECK: 10 items others list as 26 Nov — all dated earlier ----
    cv.rounded_rect(8, 876, 1008, 108, 6, (253, 238, 238), RED, 2)
    cv.fill_rect(10, 878, 1004, 20, RED)
    cv.text(16, 880, "DATE CHECK — NOT TODAY: big stories dated earlier that "
           "others list as 26 Nov", 1, (255, 255, 255), True)
    dc = [
        ("SHENZHOU-24 DOCKING — 25 NOV.", "Launch 00:18:52 UTC; first Pakistani in orbit."),
        ("CAIRO TANKER FIRE — 25 NOV. EVE.", "31 killed, 21 injured; 27 vehicles burnt."),
        ("US TARIFF PLAN — 25 NOV.", "Announced Wed; Thu brought the reactions."),
        ("BANGLADESH WAGE — 25 NOV.", "+36% to Tk17,000; from Tk12,500; eff. Dec 1."),
        ("HOUTHI RAS TANURA CLAIM — 25 NOV.", "4 drones intercepted Wed, coalition says."),
        ("US GROWTH 4.3% — 25 NOV.", "Q3 GDP revised up from 3.4%."),
        ("RUSSIAN WAR DEAD — 23 NOV.", "≥490,000 in leaked data; >700,000 incl. missing."),
        ("SOLOMONS–AUSTRALIA PACT — 25 NOV.", "$740M over 10 years; China deal lapses 2027."),
        ("GAZA CHIEFS KILLED — 24/25 NOV.", "Naim Abu Nahal 24 Nov; Abu al-Aouf 25 Nov."),
        ("NORWAY OIL LICENCES — 13 NOV.", "Supreme Court 6–5; output unaffected."),
    ]
    for i, (lead, rest) in enumerate(dc):
        cx = 16 if i < 5 else 516
        cy = 904 + (i % 5) * 16
        cv.text(cx, cy, "✕ " + lead + " ", 1, RED, True)
        lw = cv.text_w("✕ " + lead + " ", 1)
        cv.text(cx + lw, cy, rest, 1, INK, False)

    # ---- footer ----
    cv.text(16, 990, "SOURCES: Reuters, AP, WSJ, Chess.com, ChessBase, Le Monde, "
           "AsiaToday, NorthJersey, The Times, USA Today, KION, Kenya MoH.",
           1, INK, False)
    cv.text(16, 1004, "All stories verified 26 Nov 2026  •  44 STORIES  •  "
           "10 REGIONS  •  Claims attributed in the headline; no result invented.",
           1, GREY, False)


def main():
    cv = build()
    build_rest(cv)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as fh:
        fh.write(cv.png_bytes())


if __name__ == "__main__":
    main()
