# THE WORLD — Thursday 26 November 2026 in one picture.
# Fresh build for news-image-20261126. Draws the whole front page with
# Pillow (vector-style shapes + DejaVu text), stdlib otherwise.
# Deterministic: no clock, no randomness, no network, no external files.
import os
from PIL import Image, ImageDraw, ImageFont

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

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, f, color, width, leading=None):
    lh = leading or int(f.size * 1.28)
    for ln in wrap(d, text, f, width):
        d.text((x, y), ln, font=f, fill=color)
        y += lh
    return y


def card(d, x, y, w, h, fill=(255, 255, 255), outline=INK, width=2):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=fill,
                        outline=outline, width=width)


def tag(d, x, y, text, f, fg, bg):
    tw = int(d.textlength(text, font=f)) + 12
    d.rounded_rectangle([x, y, x + tw, y + f.size + 8], radius=4, fill=bg)
    d.text((x + 6, y + 4), text, font=f, fill=fg)
    return tw


def headline(d, x, y, text, f, color, width):
    return para(d, x, y, text, f, color, width)


# ---------------- drawn scenes (all PIL shapes, no external images) ----------------

def scene_macys(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for cx, cy, cw in [(x + 14, y + 4, 64), (x + w - 82, y + 2, 72),
                       (x + w // 2 - 16, y + 8, 54)]:
        d.ellipse([cx, cy, cx + cw, cy + 14], fill=(255, 255, 255))
    for i, yy in enumerate([y + 30, y + 40]):
        d.line([x + 8 + i * 40, yy, x + 70 + i * 40, yy], fill=(255, 255, 255), width=3)
    cols = [(193, 39, 45), (29, 78, 158), (232, 163, 23)]
    for i, c in enumerate(cols):
        bx = x + 22 + i * (w // 3) + 6
        by = y + 8 + (i % 2) * 4
        d.ellipse([bx, by, bx + 54, by + 34], fill=c, outline=INK, width=2)
        d.line([bx + 8, by + 34, bx + 27, by + 44], fill=INK, width=2)
        d.line([bx + 46, by + 34, bx + 27, by + 44], fill=INK, width=2)
        d.rectangle([bx + 19, by + 44, bx + 35, by + 51], fill=(120, 72, 20),
                    outline=INK)
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(70, 76, 90))
    for bx, bh in [(x + 6, 16), (x + w - 40, 20), (x + w // 2 + 52, 14)]:
        d.rectangle([bx, y + h - 10 - bh, bx + 30, y + h - 10],
                    fill=(120, 128, 148), outline=INK)


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 74))
    d.ellipse([x + w - 46, y + 6, x + w - 20, y + 32], fill=(250, 240, 200))
    # skyline, heights as fractions of h
    fracs = [0.45, 0.65, 0.35, 0.55, 0.75, 0.5, 0.4, 0.6]
    bw = w // 8
    for i, fr in enumerate(fracs):
        bh = int(h * fr)
        bx = x + 4 + i * bw
        d.rectangle([bx, y + h - bh, bx + bw - 4, y + h], fill=(52, 66, 96),
                    outline=(120, 140, 180))
    # interceptor burst + trails
    cx, cy = x + w // 2, y + 18
    for ang in range(0, 360, 45):
        import math
        dx = int(11 * math.cos(math.radians(ang)))
        dy = int(11 * math.sin(math.radians(ang)))
        d.line([cx, cy, cx + dx, cy + dy], fill=GOLD, width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255))
    d.arc([x + 14, y + 22, x + 110, y + h - 4], 200, 340, fill=(255, 255, 255), width=2)
    d.arc([x + w - 120, y + 24, x + w - 24, y + h - 4], 200, 340,
          fill=(255, 255, 255), width=2)


def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 58, 140))
    import math
    cx, cy, r = x + 46, y + h // 2, min(24, h // 2 - 3)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + int(r * math.cos(a)), cy + int(r * math.sin(a))
        d.regular_polygon((sx, sy, 4), 5, fill=GOLD)
    # document + columns
    d.rectangle([x + 104, y + 6, x + w - 10, y + h - 6], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([x + 114, y + 14, x + w - 20, y + 30], fill=BLUE)
    for i in range(2):
        yy = y + 38 + i * 10
        d.line([x + 114, yy, x + w - 20, yy], fill=(150, 160, 175), width=3)
    d.text((x + 118, y + 16), "EU 2028–34", font=font(FDB, 11), fill=(255, 255, 255))


def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 196, 150))
    s = 13
    ox, oy = x + 6, y + 4
    for r in range(8):
        for c in range(8):
            col = (250, 240, 214) if (r + c) % 2 == 0 else (120, 84, 52)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s],
                        fill=col)
    # pieces: white king, black queen, white knight
    for (cc, rr, col, lab) in [(4, 7, (255, 255, 255), "K"),
                               (3, 0, (30, 30, 30), "Q"),
                               (1, 5, (255, 255, 255), "N")]:
        px, py = ox + cc * s + 2, oy + rr * s + 2
        d.ellipse([px, py, px + 11, py + 11], fill=col, outline=INK, width=1)
        d.text((px + 3, py), lab, font=font(FDB, 9),
               fill=INK if col == (255, 255, 255) else (255, 255, 255))
    tx = ox + 112
    d.text((tx, y + 8), "GAME 3", font=font(FSB, 18), fill=INK)
    d.text((tx, y + 34), "White: Sindarov", font=font(FDB, 10), fill=INK)
    d.text((tx, y + 52), "Tied " + GUKESH_SCORE, font=font(FDB, 10), fill=RED)
    d.text((tx, y + 70), "First to " + GUKESH_TARGET, font=font(FDB, 10), fill=INK)
    d.text((tx, y + 88), GUKESH_PRIZE + " prize", font=font(FDB, 10), fill=INK)


def scene_bok(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 240, 222))
    # bank building
    bx, by = x + 12, y + 20
    d.polygon([(bx, by), (bx + 72, by), (bx + 36, by - 14)], fill=NAVY)
    for i in range(4):
        d.rectangle([bx + 5 + i * 18, by + 3, bx + 14 + i * 18, y + h - 6],
                    fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([bx - 3, y + h - 6, bx + 75, y + h - 1], fill=NAVY)
    # rising arrow
    d.line([x + 118, y + h - 12, x + 152, y + 26, x + 176, y + 36, x + 212, y + 10],
           fill=GREEN, width=5)
    d.polygon([(x + 212, y + 10), (x + 198, y + 10), (x + 212, y + 24)], fill=GREEN)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 228, 232))
    # buildings, heights as fractions of h; one hit with smoke + fire
    specs = [(0.05, 0.20, 0.72), (0.27, 0.18, 0.88), (0.47, 0.20, 0.60),
             (0.69, 0.18, 0.80), (0.88, 0.10, 0.64)]
    for fx, fw, fh in specs:
        bx, bw, bh = x + int(w * fx), int(w * fw), int(h * fh)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(130, 138, 152),
                    outline=INK)
        for wy in range(y + h - bh + 6, y + h - 6, 12):
            d.rectangle([bx + 4, wy, bx + bw - 5, wy + 5], fill=(255, 220, 120))
    hx = x + int(w * 0.27) + 8
    d.ellipse([hx - 4, y + 2, hx + 18, y + 18], fill=(120, 120, 120))
    d.ellipse([hx + 6, y - 2, hx + 26, y + 12], fill=(170, 170, 170))
    fy = y + h - int(h * 0.88)
    d.polygon([(hx, fy + 14), (hx + 9, fy), (hx + 18, fy + 14)], fill=(255, 120, 30))
    d.polygon([(hx + 5, fy + 14), (hx + 9, fy + 6), (hx + 13, fy + 14)], fill=GOLD)


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 228, 228))
    # clinic cross
    d.rectangle([x + 12, y + 10, x + 44, y + 42], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([x + 23, y + 16, x + 33, y + 36], fill=RED)
    d.rectangle([x + 18, y + 21, x + 38, y + 31], fill=RED)
    # virus circles with spikes
    import math
    for (cx, cy, r) in [(x + 96, y + 26, 13), (x + 140, y + 40, 10),
                        (x + 182, y + 24, 11), (x + 216, y + 42, 9)]:
        for i in range(8):
            a = math.radians(i * 45)
            d.line([cx, cy, cx + int((r + 6) * math.cos(a)),
                    cy + int((r + 6) * math.sin(a))], fill=RED, width=2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 60, 60),
                  outline=INK, width=1)


# small spot icons for grid items (24x24 drawn glyphs)
def icon(d, x, y, kind):
    if kind == "turkey":  # Thanksgiving
        d.ellipse([x + 4, y + 8, x + 20, y + 20], fill=(150, 90, 40), outline=INK)
        d.ellipse([x + 9, y + 3, x + 15, y + 9], fill=(150, 90, 40), outline=INK)
    elif kind == "ball":  # NFL
        d.ellipse([x + 2, y + 7, x + 22, y + 17], fill=(120, 72, 20), outline=INK)
        d.line([x + 8, y + 12, x + 16, y + 12], fill=(255, 255, 255), width=2)
    elif kind == "flame":  # Tai Po anniversary
        d.polygon([(x + 12, y + 2), (x + 20, y + 12), (x + 16, y + 20),
                   (x + 8, y + 20), (x + 4, y + 12)], fill=(255, 120, 30),
                  outline=INK)
    elif kind == "plane":  # Virgin Australia strike
        d.polygon([(x + 2, y + 12), (x + 20, y + 8), (x + 22, y + 11),
                   (x + 10, y + 16), (x + 4, y + 16)], fill=BLUE, outline=INK)
    elif kind == "march":  # Paris student march
        for cx in (x + 5, x + 12, x + 19):
            d.ellipse([cx - 2, y + 4, cx + 2, y + 8], fill=INK)
            d.rectangle([cx - 2, y + 9, cx + 2, y + 20], fill=INK)
    elif kind == "mountain":  # Nepal aid
        d.polygon([(x + 2, y + 20), (x + 10, y + 4), (x + 18, y + 20)],
                  fill=(120, 140, 170), outline=INK)
        d.polygon([(x + 8, y + 8), (x + 10, y + 4), (x + 12, y + 8), (x + 10, y + 10)],
                  fill=(255, 255, 255))
    elif kind == "flag":  # India / Constitution
        d.rectangle([x + 4, y + 4, x + 5, y + 21], fill=INK)
        d.rectangle([x + 5, y + 4, x + 21, y + 8], fill=(255, 153, 51))
        d.rectangle([x + 5, y + 8, x + 21, y + 12], fill=(255, 255, 255))
        d.rectangle([x + 5, y + 12, x + 21, y + 16], fill=(19, 136, 8))
    elif kind == "building":  # Kharkiv high-rise
        d.rectangle([x + 6, y + 3, x + 18, y + 21], fill=(120, 128, 142), outline=INK)
        for wy in range(y + 6, y + 20, 5):
            d.rectangle([x + 9, wy, x + 15, wy + 3], fill=(255, 220, 120))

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


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(214, 233, 248))
    def px(lon, lat):
        return (x + int((lon + 180) / 360 * w),
                y + int((83 - lat) / 138 * h))
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(168, 200, 148), outline=(90, 120, 80))
    for (lon, lat, num, label, dx, dy) in pins:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=(255, 255, 255),
                  width=2)
        d.text((cx - 3, cy - 7), str(num), font=font(FDB, 10), fill=(255, 255, 255))
        if label:
            d.text((cx + dx, cy + dy), label, font=font(FDB, 10), fill=INK)


# ---------------- page build ----------------
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_title = font(FSB, 40)
    f_date = font(FDB, 19)
    f_sub = font(FDB, 12)
    f_stat_n = font(FDB, 20)
    f_stat_l = font(FDB, 10)
    f_tl_t = font(FDB, 11)
    f_tl_l = font(FDB, 10)
    f_h1 = font(FDB, 15)
    f_h2 = font(FDB, 14)
    f_body = font(FD, 11)
    f_bodyb = font(FDB, 11)
    f_grid = font(FD, 11)
    f_gridb = font(FDB, 11)
    f_sec = font(FDB, 13)
    f_small = font(FD, 10)
    f_dc = font(FD, 10)
    f_dcb = font(FDB, 10)

    # ---- masthead (the one dark panel) ----
    d.rectangle([0, 0, W, 64], fill=NAVY)
    d.text((16, 10), "THE WORLD", font=f_title, fill=(255, 255, 255))
    d.text((330, 16), "THURSDAY 26 NOVEMBER 2026", font=f_date, fill=GOLD)
    d.text((330, 40), "44 STORIES  •  10 REGIONS  •  ALL VERIFIED 26 NOV 2026",
           font=f_sub, fill=(255, 255, 255))
    d.text((W - 118, 14), "ONE DAY,", font=f_sub, fill=(255, 255, 255))
    d.text((W - 118, 30), "ONE PICTURE", font=f_sub, fill=GOLD)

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
        d.rectangle([x0, 64, x0 + sw, 112], fill=(255, 255, 255),
                    outline=INK, width=1)
        d.text((x0 + 10, 68), num, font=f_stat_n, fill=RED)
        for j, ln in enumerate(lab.split("\n")):
            d.text((x0 + 10, 90 + j * 11), ln, font=f_stat_l, fill=INK)
    d.rectangle([0, 112, W, 113], fill=INK)

    # ---- UTC timeline, full day, verified times or dated part-of-day labels ----
    d.rectangle([0, 113, W, 158], fill=LIGHTBLUE)
    d.text((16, 117), "THURSDAY IN UTC —", font=f_sec, fill=NAVY)
    tl = [
        ("~00:00", "BOK hikes to " + BOK_RATE),
        ("03:47", "Riyadh intercepts out"),
        ("THU MORNING", "Kyiv mall hit"),
        ("~08:00", "EU summit opens"),
        (GUKESH_UTC, "Gukesh Game 3"),
        ("THU DAY", "Stoxx " + STOXX),
        ("8:20 PM ET", "NFL night game"),
    ]
    d.line([160, 140, W - 16, 140], fill=NAVY, width=2)
    tw = (W - 160 - 16) // len(tl)
    for i, (t, lab) in enumerate(tl):
        cx = 160 + i * tw + tw // 2
        d.ellipse([cx - 5, 135, cx + 5, 145], fill=RED, outline=(255, 255, 255), width=1)
        twd = d.textlength(t, font=f_tl_t)
        d.text((cx - twd / 2, 122), t, font=f_tl_t, fill=NAVY)
        lwd = d.textlength(lab, font=f_tl_l)
        d.text((cx - lwd / 2, 146), lab, font=f_tl_l, fill=INK)

    # ---- feature row A: Macy's (lead), Riyadh, EU summit ----
    y0 = 164
    fh = 178
    # 1 MACY'S
    card(d, 8, y0, 400, fh)
    d.rectangle([8, y0, 408, y0 + 26], fill=RED)
    d.text((16, y0 + 4), "1  •  LEAD — NEW YORK", font=f_sec, fill=(255, 255, 255))
    scene_macys(d, 16, y0 + 30, 384, 62)
    yh = headline(d, 16, y0 + 96, "Macy's 100th parade postponed by nor'easter",
                  f_h1, INK, 384)
    para(d, 16, yh + 2, "First weather postponement in 100 years. Gusts up to "
         + GUSTS + "; new date " + MACYS_NEW + ", kickoff " + MACYS_KICKOFF
         + ". Mayor Mamdani; balloon limits " + BALLOON_SUST + " / " + BALLOON_GUST
         + ". NBC reruns the 2025 parade today.", f_body, INK, 384, leading=13)
    # 2 RIYADH
    card(d, 416, y0, 300, fh)
    d.rectangle([416, y0, 716, y0 + 26], fill=NAVY)
    d.text((424, y0 + 4), "2  •  RIYADH", font=f_sec, fill=(255, 255, 255))
    scene_riyadh(d, 424, y0 + 30, 284, 62)
    yh = headline(d, 424, y0 + 96, "2 missiles at Riyadh intercepted",
                  f_h1, INK, 284)
    para(d, 424, yh + 2, "Coalition intercepts 2 ballistic missiles toward "
         "Riyadh + 2 drones over Eastern Province, early Thu. Projectile fell "
         "at Jazan port: minor damage, no casualties.", f_body, INK, 284, leading=13)
    # 3 EU SUMMIT
    card(d, 724, y0, 292, fh)
    d.rectangle([724, y0, 1016, y0 + 26], fill=BLUE)
    d.text((732, y0 + 4), "3  •  BRUSSELS", font=f_sec, fill=(255, 255, 255))
    scene_eu(d, 732, y0 + 30, 276, 62)
    yh = headline(d, 732, y0 + 96, "EU summit: " + EU_BUDGET + " budget",
                  f_h1, INK, 276)
    para(d, 732, yh + 2, "Special summit Thu: budget " + EU_BUDGET
         + " for 2028–34, up to " + EU_UKR + " for Ukraine over 7 years, "
         + EU_LOAN + " loan in 2027. Deal sought Dec 17–18. Chair: Costa.",
         f_body, INK, 276, leading=13)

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
        card(d, px, y1, pw, fh2)
        d.rectangle([px, y1, px + pw, y1 + 24], fill=col)
        d.text((px + 8, y1 + 3), label, font=f_sec, fill=(255, 255, 255))
        if scene is scene_chess:
            scene(d, px + 8, y1 + 28, pw - 16, 112)
        else:
            scene(d, px + 8, y1 + 28, pw - 16, 56)
            yh = headline(d, px + 8, y1 + 88, head, f_h2, INK, pw - 16)
            para(d, px + 8, yh + 2, body, f_body, INK, pw - 16, leading=13)
    return img, d, f_grid, f_gridb, f_sec, f_small, f_dc, f_dcb

def build_rest(img, d, f_grid, f_gridb, f_sec, f_small, f_dc, f_dcb):
    f_body = font(FD, 11)
    # ---- grid: stories 8–44, 3 columns x 13 rows ----
    d.rectangle([0, 500, W, 522], fill=NAVY)
    d.text((16, 504), "MORE FROM THURSDAY — STORIES 8–44", font=f_sec,
           fill=(255, 255, 255))
    d.text((W - 330, 504), "EACH ONE REPORTED 26 NOV 2026", font=f_sec,
           fill=GOLD)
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
                d.rectangle([x - 2, y - 1, x + colw[ci] - 4, y + 15],
                            fill=(246, 244, 238))
            tx = x
            if ic:
                icon(d, x, y - 2, ic)
                tx = x + 26
            d.text((tx, y), str(num), font=f_gridb, fill=RED)
            nw = d.textlength(str(num) + " ", font=f_gridb)
            d.text((tx + nw, y), lead + " — ", font=f_gridb, fill=INK)
            lw = d.textlength(lead + " — ", font=f_gridb)
            d.text((tx + nw + lw, y), rest, font=f_grid, fill=INK)

    # ---- map band ----
    d.rectangle([0, 752, W, 774], fill=NAVY)
    d.text((16, 756), "WHERE IT HAPPENED — 10 REGIONS", font=f_sec,
           fill=(255, 255, 255))
    d.text((400, 757), "N AMERICA 8 • EUROPE 16 • E ASIA 6 • S ASIA 4 • "
           "M EAST 3 • AFRICA 3 • SE ASIA 1 • OCEANIA 1 • "
           "C ASIA 1 • GLOBAL 1", font=font(FDB, 9), fill=GOLD)
    pins = [(-74, 40.7, 1, "New York", 12, -7),
            (46.7, 24.6, 2, "Riyadh", 12, -7),
            (4.35, 50.85, 3, "Brussels", -58, -16),
            (6.14, 46.2, 4, "Geneva", 12, 8),
            (127, 37.5, 5, "Seoul", 12, -7),
            (30.5, 50.45, 6, "Kyiv", 12, -16),
            (15.3, -4.3, 7, "Kinshasa", -62, 8),
            (72.8, 19.0, 17, "Mumbai", -12, 12),
            (114.16, 22.3, 19, "Hong Kong", 12, 10),
            (151.2, -33.86, 20, "Sydney", -52, 8),
            (85.3, 27.7, 22, "", 0, 0),
            (36.8, -1.3, 23, "Nairobi", 12, 8)]
    draw_map(d, 8, 778, 1008, 94, pins)

    # ---- DATE CHECK: 10 items others list as 26 Nov — all dated earlier ----
    d.rectangle([8, 876, 1016, 984], fill=(253, 238, 238), outline=RED, width=2)
    d.rectangle([8, 876, 1016, 898], fill=RED)
    d.text((16, 880), "DATE CHECK — NOT TODAY: big stories dated earlier that "
           "others list as 26 Nov", font=f_dcb, fill=(255, 255, 255))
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
        d.text((cx, cy), "✕ " + lead + " ", font=f_dcb, fill=RED)
        lw = d.textlength("✕ " + lead + " ", font=f_dcb)
        d.text((cx + lw, cy), rest, font=f_dc, fill=INK)

    # ---- footer ----
    d.text((16, 990), "SOURCES: Reuters, AP, WSJ, Chess.com, ChessBase, Le Monde, "
           "AsiaToday, NorthJersey, The Times, USA Today, KION, Kenya MoH.",
           font=f_small, fill=INK)
    d.text((16, 1004), "All stories verified 26 Nov 2026  •  44 STORIES  •  "
           "10 REGIONS  •  Claims attributed in the headline; no result invented.",
           font=f_small, fill=GREY)


def main():
    img, d, f_grid, f_gridb, f_sec, f_small, f_dc, f_dcb = build()
    build_rest(img, d, f_grid, f_gridb, f_sec, f_small, f_dc, f_dcb)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
