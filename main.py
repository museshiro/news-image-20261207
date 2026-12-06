#!/usr/bin/env python3
"""THE MONDAY WORLD — front page for Monday 7 December 2026.

Draws ONE newspaper-style image (1024x1024 PNG) summing up the world news
of Monday 7 December 2026: 13 hand-drawn scenes, ~16 briefs, a numbers strip,
a pin map and a UTC timeline. Pure Pillow, no network, no external assets.

Run:  python3 main.py        -> writes /output/entry.png
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (247, 242, 231)
INK = (26, 26, 26)
INK_SOFT = (58, 58, 58)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
TEAL = (15, 92, 96)
GOLD = (176, 124, 24)
RULE = (26, 26, 26)
FAINT = (120, 112, 96)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
]
SANS_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def _load(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def serif(size, bold=True):
    return _load(FONT_PATHS if bold else FONT_PATHS[1:], size)


def sans(size, bold=False):
    return _load(SANS_PATHS[0:1] if bold else SANS_PATHS[1:2], size)


def wrap(text, font, max_w):
    """Greedy word wrap using real font metrics."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, leading=None):
    if leading is None:
        leading = int(font.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def sky(d, w, h, top, bottom):
    """Vertical gradient sky."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.line([(0, i), (w, i)], fill=c)


def sun(d, cx, cy, r, color=(250, 204, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=color, width=2)


def cloud(d, x, y, s, color=(255, 255, 255)):
    d.ellipse([x, y, x + 22 * s, y + 10 * s], fill=color)
    d.ellipse([x + 8 * s, y - 6 * s, x + 30 * s, y + 8 * s], fill=color)
    d.ellipse([x + 18 * s, y, x + 40 * s, y + 10 * s], fill=color)


def buildings(d, w, base, heights, color, win=(250, 220, 130)):
    """Row of blocky buildings with lit windows; heights = list of (x, w, h)."""
    for (x, bw, bh) in heights:
        d.rectangle([x, base - bh, x + bw, base], fill=color)
        for wy in range(base - bh + 5, base - 6, 9):
            for wx in range(x + 4, x + bw - 4, 8):
                if (wx * 7 + wy * 3) % 11 < 4:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=win)


def smoke(d, x, y, s, color=(90, 86, 84)):
    d.ellipse([x, y, x + 16 * s, y + 16 * s], fill=color)
    d.ellipse([x + 8 * s, y - 12 * s, x + 26 * s, y + 6 * s], fill=color)
    d.ellipse([x + 16 * s, y - 24 * s, x + 34 * s, y - 6 * s], fill=color)


def sea(d, w, y0, h, color=(28, 96, 128)):
    d.rectangle([0, y0, w, y0 + h], fill=color)
    for i in range(5):
        yy = y0 + 4 + i * (h // 5)
        for x in range(0, w, 26):
            d.arc([x, yy, x + 18, yy + 6], 180, 360, fill=(255, 255, 255), width=1)


def person(d, x, y, s, shirt, skin=(214, 164, 120)):
    """Tiny standing figure."""
    d.ellipse([x - 4 * s, y - 14 * s, x + 4 * s, y - 6 * s], fill=skin)
    d.rectangle([x - 5 * s, y - 6 * s, x + 5 * s, y + 6 * s], fill=shirt)
    d.rectangle([x - 5 * s, y + 6 * s, x - 1 * s, y + 16 * s], fill=(40, 40, 48))
    d.rectangle([x + 1 * s, y + 6 * s, x + 5 * s, y + 16 * s], fill=(40, 40, 48))


def flag(d, x, y, w, h, stripes):
    for i, c in enumerate(stripes):
        d.rectangle([x, y + i * h // len(stripes), x + w, y + (i + 1) * h // len(stripes)], fill=c)


# ---------------------------------------------------------------- scenes
def scene_gaza(w, h):
    """Dusk skyline, one building struck, fire on its roof, smoke rising."""
    im = Image.new("RGB", (w, h), (58, 40, 60))
    d = ImageDraw.Draw(im)
    sky(d, w, h, (96, 62, 78), (214, 140, 96))
    d.ellipse([w - 40, 10, w - 22, 28], fill=(245, 238, 210))
    cloud(d, 20, 14, 1, (230, 200, 190))
    cloud(d, int(w * 0.6), 8, 1, (230, 200, 190))
    buildings(d, w, h, [(4, 30, 78), (40, 26, 102), (72, 34, 66), (112, 28, 92),
                        (146, 32, 74), (184, 28, 104), (218, 32, 70), (256, 28, 96),
                        (290, 30, 76), (326, 26, 88), (358, 32, 72), (396, 28, 94),
                        (430, 30, 68)], (26, 26, 40))
    # struck building: fire on the roof of the 184-wide block
    d.polygon([(188, 72), (206, 40), (224, 72)], fill=(255, 176, 66))
    d.polygon([(196, 72), (206, 52), (216, 72)], fill=(255, 120, 40))
    smoke(d, 184, 8, 1, (70, 66, 66))
    smoke(d, 192, -12, 1, (96, 92, 90))
    d.rectangle([0, h - 6, w, h], fill=(20, 18, 28))
    return im


def scene_ukraine(w, h):
    """Dawn sky, drone dots and a power pylon, city lights below."""
    im = Image.new("RGB", (w, h), (40, 48, 70))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.7), (52, 66, 96), (214, 150, 96))
    sun(d, int(w * 0.78), int(h * 0.42), 9)
    for (x, y) in [(20, 10), (60, 18), (120, 8), (180, 16), (240, 10), (280, 20)]:
        d.ellipse([x, y, x + 3, y + 3], fill=(30, 30, 30))
        d.line([(x - 4, y + 1), (x + 7, y + 1)], fill=(30, 30, 30), width=1)
    d.line([(30, h - 8), (52, 18), (74, h - 8)], fill=(20, 20, 26), width=3)
    d.line([(52, 18), (52, h - 8)], fill=(20, 20, 26), width=3)
    d.line([(38, 34), (66, 34)], fill=(20, 20, 26), width=2)
    d.line([(44, 48), (60, 48)], fill=(20, 20, 26), width=2)
    buildings(d, w, h, [(90, 24, 22), (120, 20, 30), (146, 26, 18), (178, 22, 26),
                        (206, 24, 20), (236, 20, 28), (262, 26, 22), (292, 22, 26)],
            (24, 24, 34))
    d.line([(0, 6), (w, 2)], fill=(255, 220, 120), width=1)
    return im


def scene_gambia(w, h):
    """Ballot box, raised hand, green-gold-red sun."""
    im = Image.new("RGB", (w, h), (250, 240, 214))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.55), (252, 222, 130), (250, 240, 214))
    sun(d, int(w * 0.82), 14, 10, (226, 122, 40))
    d.rectangle([int(w * 0.18), int(h * 0.52), int(w * 0.62), int(h * 0.92)],
                fill=(200, 60, 50))
    d.rectangle([int(w * 0.12), int(h * 0.42), int(w * 0.68), int(h * 0.54)],
                fill=(150, 40, 34))
    d.rectangle([int(w * 0.34), int(h * 0.46), int(w * 0.46), int(h * 0.50)],
                fill=(26, 26, 26))
    d.text((int(w * 0.24), int(h * 0.64)), "VOTE", font=sans(13, True), fill=(255, 255, 255))
    person(d, int(w * 0.80), int(h * 0.86), 1, (31, 78, 121))
    d.line([(int(w * 0.80), int(h * 0.62)), (int(w * 0.80), int(h * 0.48))],
           fill=(214, 164, 120), width=3)
    d.ellipse([int(w * 0.76), int(h * 0.42), int(w * 0.84), int(h * 0.50)], fill=(214, 164, 120))
    flag(d, 6, 6, 26, 14, [(206, 32, 40), (255, 255, 255), (0, 110, 60)])
    return im


def scene_f1(w, h):
    """Race car speeding past, chequered flag, grandstand."""
    im = Image.new("RGB", (w, h), (16, 24, 44))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.55), (20, 30, 60), (90, 110, 150))
    d.rectangle([0, int(h * 0.55), w, h], fill=(60, 64, 70))
    for x in range(0, w, 14):
        d.rectangle([x, int(h * 0.42), x + 7, int(h * 0.55)], fill=(200, 200, 200))
    # car body
    cx, cy = int(w * 0.5), int(h * 0.72)
    d.polygon([(cx - 52, cy + 8), (cx - 38, cy - 8), (cx + 30, cy - 10),
               (cx + 52, cy + 2), (cx + 52, cy + 8)], fill=(200, 30, 40))
    d.polygon([(cx - 20, cy - 8), (cx - 6, cy - 18), (cx + 14, cy - 18), (cx + 22, cy - 8)],
              fill=(20, 20, 26))
    d.ellipse([cx - 40, cy + 2, cx - 22, cy + 18], fill=(12, 12, 12))
    d.ellipse([cx + 24, cy + 2, cx + 42, cy + 18], fill=(12, 12, 12))
    d.ellipse([cx - 35, cy + 6, cx - 27, cy + 14], fill=(180, 180, 180))
    d.ellipse([cx + 29, cy + 6, cx + 37, cy + 14], fill=(180, 180, 180))
    for i in range(3):
        d.line([(cx - 58 - i * 8, cy + 4), (cx - 66 - i * 8, cy + 4)], fill=(255, 255, 255), width=2)
    # chequered flag
    for r in range(2):
        for c in range(3):
            col = (26, 26, 26) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([w - 34 + c * 8, 6 + r * 8, w - 26 + c * 8, 14 + r * 8], fill=col)
    d.line([(w - 34, 6), (w - 34, 34)], fill=(120, 90, 40), width=2)
    return im


def scene_reko(w, h):
    """Desert mine: ochre hills, digger, dust."""
    im = Image.new("RGB", (w, h), (232, 200, 140))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.55), (250, 214, 150), (238, 196, 128))
    sun(d, int(w * 0.85), 12, 10, (240, 180, 70))
    d.polygon([(0, int(h * 0.55)), (int(w * 0.3), int(h * 0.30)), (int(w * 0.62), int(h * 0.55))],
              fill=(176, 128, 74))
    d.polygon([(int(w * 0.45), int(h * 0.55)), (int(w * 0.75), int(h * 0.34)),
               (w, int(h * 0.55))], fill=(150, 104, 58))
    d.rectangle([0, int(h * 0.55), w, h], fill=(214, 170, 100))
    # digger
    dx, dy = int(w * 0.30), int(h * 0.72)
    d.rectangle([dx, dy - 12, dx + 34, dy + 6], fill=(226, 150, 40))
    d.rectangle([dx + 8, dy - 24, dx + 26, dy - 12], fill=(226, 150, 40))
    d.line([(dx + 30, dy - 18), (dx + 52, dy - 2)], fill=(60, 50, 40), width=4)
    d.polygon([(dx + 48, dy - 4), (dx + 62, dy + 2), (dx + 52, dy + 10), (dx + 44, dy + 6)],
              fill=(90, 78, 66))
    d.ellipse([dx + 4, dy + 2, dx + 14, dy + 12], fill=(30, 30, 30))
    d.ellipse([dx + 20, dy + 2, dx + 30, dy + 12], fill=(30, 30, 30))
    smoke(d, int(w * 0.68), int(h * 0.30), 1, (200, 170, 120))
    return im


def scene_riyadh(w, h):
    """Skyscraper with pointed top, fireball, city lights."""
    im = Image.new("RGB", (w, h), (28, 28, 52))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.7), (36, 36, 66), (120, 84, 96))
    d.ellipse([w - 30, 6, w - 16, 20], fill=(235, 230, 200))
    buildings(d, w, h, [(4, 22, 26), (30, 20, 34), (210, 24, 30), (240, 22, 38),
                        (268, 24, 26), (296, 20, 32)], (20, 20, 34))
    # tower
    tx = int(w * 0.44)
    d.polygon([(tx, 4), (tx + 22, 4), (tx + 22, h - 6), (tx, h - 6)], fill=(70, 80, 100))
    d.polygon([(tx, 4), (tx + 11, -2), (tx + 22, 4)], fill=(90, 100, 120))
    for wy in range(14, h - 10, 10):
        d.rectangle([tx + 4, wy, tx + 18, wy + 4], fill=(250, 220, 130))
    d.polygon([(tx + 2, 26), (tx + 12, 12), (tx + 22, 26)], fill=(255, 176, 66))
    d.polygon([(tx + 6, 26), (tx + 12, 18), (tx + 18, 26)], fill=(255, 120, 40))
    smoke(d, tx - 6, 0, 1, (80, 76, 76))
    return im


def scene_schumer(w, h):
    """Capitol dome at dusk, columns and flag."""
    im = Image.new("RGB", (w, h), (214, 196, 168))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.6), (250, 226, 180), (226, 200, 160))
    sun(d, int(w * 0.8), 12, 9, (240, 190, 90))
    d.rectangle([0, int(h * 0.62), w, h], fill=(240, 232, 210))
    # dome
    cx = int(w * 0.5)
    d.rectangle([cx - 46, int(h * 0.62), cx + 46, int(h * 0.86)], fill=(250, 246, 236))
    d.pieslice([cx - 40, int(h * 0.30), cx + 40, int(h * 0.66)], 180, 360, fill=(250, 246, 236))
    d.rectangle([cx - 2, int(h * 0.22), cx + 2, int(h * 0.32)], fill=(120, 100, 70))
    for i, x in enumerate(range(cx - 40, cx + 40, 13)):
        d.rectangle([x, int(h * 0.66), x + 7, int(h * 0.86)], fill=(210, 198, 170))
    d.rectangle([cx - 52, int(h * 0.86), cx + 52, int(h * 0.92)], fill=(190, 176, 148))
    flag(d, 8, 8, 26, 14, [(178, 34, 52), (255, 255, 255), (178, 34, 52)])
    d.line([(8, 8), (8, 30)], fill=(90, 80, 60), width=2)
    return im


def scene_hasan(w, h):
    """Courthouse steps, scales of justice, dawn light."""
    im = Image.new("RGB", (w, h), (200, 200, 196))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.5), (120, 130, 150), (200, 200, 196))
    d.rectangle([0, int(h * 0.5), w, h], fill=(150, 146, 138))
    d.rectangle([int(w * 0.14), int(h * 0.28), int(w * 0.86), int(h * 0.52)], fill=(220, 216, 206))
    for i, x in enumerate(range(int(w * 0.18), int(w * 0.82), 26)):
        d.rectangle([x, int(h * 0.32), x + 12, int(h * 0.52)], fill=(190, 184, 172))
    d.polygon([(int(w * 0.10), int(h * 0.28)), (int(w * 0.5), int(h * 0.08)),
               (int(w * 0.90), int(h * 0.28))], fill=(200, 194, 182))
    for i in range(3):
        d.rectangle([int(w * 0.10), int(h * 0.56) + i * 8, int(w * 0.90), int(h * 0.62) + i * 8],
                    fill=(170, 164, 152))
    # scales
    cx, cy = int(w * 0.5), int(h * 0.40)
    d.line([(cx, cy - 10), (cx, cy + 8)], fill=(90, 80, 60), width=2)
    d.line([(cx - 14, cy - 8), (cx + 14, cy - 8)], fill=(90, 80, 60), width=2)
    d.line([(cx - 14, cy - 8), (cx - 14, cy + 2)], fill=(90, 80, 60), width=1)
    d.line([(cx + 14, cy - 8), (cx + 14, cy + 2)], fill=(90, 80, 60), width=1)
    d.ellipse([cx - 19, cy + 1, cx - 9, cy + 6], fill=(150, 130, 70))
    d.ellipse([cx + 9, cy + 1, cx + 19, cy + 6], fill=(150, 130, 70))
    return im


def scene_mi6(w, h):
    """Big Ben / London skyline in fog, radar sweep."""
    im = Image.new("RGB", (w, h), (168, 176, 182))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.65), (150, 160, 168), (196, 200, 202))
    cloud(d, 10, 8, 1)
    cloud(d, int(w * 0.55), 14, 1)
    # Big Ben
    bx = int(w * 0.16)
    d.rectangle([bx, int(h * 0.18), bx + 22, h], fill=(120, 104, 78))
    d.polygon([(bx, int(h * 0.18)), (bx + 11, int(h * 0.06)), (bx + 22, int(h * 0.18))],
              fill=(90, 76, 56))
    d.ellipse([bx + 4, int(h * 0.24), bx + 18, int(h * 0.38)], fill=(240, 238, 226))
    d.line([(bx + 11, int(h * 0.26)), (bx + 11, int(h * 0.31))], fill=(26, 26, 26), width=1)
    d.line([(bx + 11, int(h * 0.31)), (bx + 15, int(h * 0.31))], fill=(26, 26, 26), width=1)
    buildings(d, w, h, [(int(w * 0.32), 24, 26), (int(w * 0.44), 20, 34), (int(w * 0.56), 26, 22),
                        (int(w * 0.68), 22, 30), (int(w * 0.80), 24, 26)], (96, 92, 88))
    # radar arcs
    for r in (10, 18, 26):
        d.arc([int(w * 0.86) - r, 8, int(w * 0.86) + r, 8 + 2 * r], 270, 30,
              fill=(163, 22, 33), width=2)
    d.ellipse([int(w * 0.86) - 3, 14, int(w * 0.86) + 3, 20], fill=(163, 22, 33))
    return im


def scene_hormuz(w, h):
    """Tankers on a strait, smoke columns, sun low over water."""
    im = Image.new("RGB", (w, h), (240, 200, 120))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.5), (250, 200, 110), (250, 220, 160))
    sun(d, int(w * 0.5), int(h * 0.30), 11, (240, 140, 50))
    sea(d, w, int(h * 0.5), int(h * 0.5), (24, 84, 110))
    # tanker 1
    d.rectangle([int(w * 0.08), int(h * 0.58), int(w * 0.46), int(h * 0.72)], fill=(120, 40, 36))
    d.rectangle([int(w * 0.36), int(h * 0.48), int(w * 0.46), int(h * 0.58)], fill=(220, 220, 210))
    smoke(d, int(w * 0.16), int(h * 0.28), 1, (70, 66, 66))
    d.polygon([(int(w * 0.20), int(h * 0.56)), (int(w * 0.26), int(h * 0.44)), (int(w * 0.32), int(h * 0.56))],
              fill=(255, 160, 60))
    # tanker 2
    d.rectangle([int(w * 0.56), int(h * 0.64), int(w * 0.94), int(h * 0.76)], fill=(60, 60, 70))
    d.rectangle([int(w * 0.82), int(h * 0.56), int(w * 0.92), int(h * 0.64)], fill=(220, 220, 210))
    smoke(d, int(w * 0.66), int(h * 0.36), 1, (90, 86, 84))
    return im


def scene_london(w, h):
    """Downing Street door, lamp, plane trees, grey London sky."""
    im = Image.new("RGB", (w, h), (190, 190, 186))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.5), (160, 168, 176), (200, 200, 198))
    d.rectangle([0, int(h * 0.5), w, h], fill=(120, 112, 100))
    # door
    d.rectangle([int(w * 0.38), int(h * 0.22), int(w * 0.62), int(h * 0.92)], fill=(26, 26, 28))
    d.rectangle([int(w * 0.42), int(h * 0.28), int(w * 0.58), int(h * 0.86)], fill=(40, 40, 44))
    d.ellipse([int(w * 0.47), int(h * 0.30), int(w * 0.53), int(h * 0.38)], fill=(250, 220, 130))
    for yy in (0.44, 0.58, 0.72):
        d.line([(int(w * 0.42), int(h * yy)), (int(w * 0.58), int(h * yy))],
               fill=(20, 20, 22), width=2)
    d.ellipse([int(w * 0.55), int(h * 0.56), int(w * 0.57), int(h * 0.58)], fill=(220, 200, 90))
    d.text((int(w * 0.44), int(h * 0.92) - 2), "10", font=sans(11, True), fill=(250, 240, 200))
    # lamp
    d.line([(int(w * 0.14), int(h * 0.42)), (int(w * 0.14), int(h * 0.92))], fill=(26, 26, 26), width=3)
    d.ellipse([int(w * 0.10), int(h * 0.34), int(w * 0.18), int(h * 0.44)], fill=(250, 220, 130))
    # tree
    d.line([(int(w * 0.86), int(h * 0.5)), (int(w * 0.86), int(h * 0.92))], fill=(70, 56, 40), width=4)
    d.ellipse([int(w * 0.78), int(h * 0.28), int(w * 0.94), int(h * 0.52)], fill=(60, 110, 60))
    return im


def scene_rome(w, h):
    """Colosseum arches, cypress, warm Roman sun."""
    im = Image.new("RGB", (w, h), (250, 226, 180))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.55), (252, 214, 140), (250, 232, 190))
    sun(d, int(w * 0.82), 12, 10, (240, 170, 60))
    d.rectangle([0, int(h * 0.55), w, h], fill=(214, 186, 140))
    # colosseum
    cx0, cy0 = int(w * 0.10), int(h * 0.42)
    d.rectangle([cx0, cy0, int(w * 0.78), int(h * 0.86)], fill=(196, 150, 100))
    d.rectangle([cx0, cy0 - 8, int(w * 0.78), cy0], fill=(176, 132, 88))
    for row in range(2):
        yy = cy0 + 12 + row * 22
        for i in range(6):
            x = cx0 + 8 + i * 34
            d.pieslice([x, yy, x + 20, yy + 20], 180, 360, fill=(120, 90, 60))
            d.rectangle([x, yy + 10, x + 20, yy + 18], fill=(120, 90, 60))
    # cypress
    for tx in (int(w * 0.84), int(w * 0.90)):
        d.polygon([(tx - 5, int(h * 0.86)), (tx, int(h * 0.42)), (tx + 5, int(h * 0.86))],
                  fill=(40, 90, 50))
    return im


def scene_australia(w, h):
    """Phone with a lock, beach and surf behind it."""
    im = Image.new("RGB", (w, h), (150, 200, 220))
    d = ImageDraw.Draw(im)
    sky(d, w, int(h * 0.45), (140, 200, 230), (200, 230, 240))
    sun(d, int(w * 0.82), 12, 9)
    sea(d, w, int(h * 0.45), int(h * 0.25), (30, 120, 150))
    d.rectangle([0, int(h * 0.70), w, h], fill=(240, 220, 170))
    # phone
    px0, py0 = int(w * 0.34), int(h * 0.16)
    d.rounded_rectangle([px0, py0, px0 + 76, py0 + 62], radius=6, fill=(26, 28, 34))
    d.rectangle([px0 + 5, py0 + 5, px0 + 71, py0 + 57], fill=(200, 225, 240))
    d.arc([px0 + 28, py0 + 16, px0 + 48, py0 + 36], 180, 360, fill=(163, 22, 33), width=4)
    d.rectangle([px0 + 24, py0 + 30, px0 + 52, py0 + 50], fill=(163, 22, 33))
    d.ellipse([px0 + 34, py0 + 36, px0 + 42, py0 + 44], fill=(255, 255, 255))
    # small figure with surfboard
    person(d, int(w * 0.12), int(h * 0.86), 1, (220, 80, 60))
    d.ellipse([int(w * 0.04), int(h * 0.90), int(w * 0.22), int(h * 0.94)], fill=(240, 240, 230))
    return im


SCENES = {
    "gaza": scene_gaza, "ukraine": scene_ukraine, "gambia": scene_gambia,
    "f1": scene_f1, "reko": scene_reko, "riyadh": scene_riyadh,
    "schumer": scene_schumer, "hasan": scene_hasan, "mi6": scene_mi6,
    "hormuz": scene_hormuz, "london": scene_london, "rome": scene_rome,
    "australia": scene_australia,
}

# ---------------------------------------------------------------- data
LEAD = {
    "kicker": "MIDDLE EAST  •  LEAD STORY",
    "headline": "HAMAS MILITARY CHIEF KILLED IN OVERNIGHT GAZA STRIKE",
    "body": ("Israel says it killed Nafiz Sabih, head of Hamas's military wing, "
             "in a strike on a Gaza City apartment block before dawn. "
             "Medics say six died, including two children."),
    "why": "WHY IT MATTERS: the fifth Hamas military chief killed since the war began — "
           "the ceasefire's survival now hangs on who takes his place.",
    "source": "Reuters / BBC News  •  7 DEC 2026  •  first reported ~02:15 UTC, 6 Dec",
}

GRID = [
    {"key": "ukraine", "num": 2, "kicker": "EUROPE • WAR",
     "headline": "653 DRONES, 51 MISSILES HIT UKRAINE",
     "body": "Power plants hit in Chernihiv, Zaporizhzhia, Lviv and Dnipropetrovsk; nuclear plants cut output.",
     "why": "WHY: winter is the weapon now.",
     "source": "Kyiv Independent / IAEA  •  7 DEC  •  01:00 UTC"},
    {"key": "gambia", "num": 3, "kicker": "AFRICA • VOTE",
     "headline": "BARROW WINS THIRD TERM IN THE GAMBIA",
     "body": "Adama Barrow takes 309,774 votes (39.25%) to Ousainou Darboe's 34.50%. All 53 constituencies counted.",
     "why": "WHY: no run-off — a split field decides it.",
     "source": "Reuters / IEC  •  7 DEC  •  17:08 UTC, 6 Dec"},
    {"key": "f1", "num": 4, "kicker": "SPORT • FORMULA 1",
     "headline": "VERSTAPPEN STEALS ABU DHABI",
     "body": "Max Verstappen passes Oscar Piastri at Turn 9 on lap 57 of 58 to win the season finale. Antonelli third.",
     "why": "WHY: a farewell win with Lambiase.",
     "source": "Reuters / Formula 1  •  7 DEC  •  14:37 UTC, 6 Dec"},
    {"key": "reko", "num": 5, "kicker": "ASIA • PAKISTAN",
     "headline": "EIGHT HOSTAGES KILLED AT REKO DIQ",
     "body": "Gunmen storm the copper-gold camp in Balochistan; eight hostages dead, including an Australian and two South Africans.",
     "why": "WHY: a giant copper project in a war zone.",
     "source": "Reuters / Govt of Pakistan  •  7 DEC  •  05:30 UTC, 6 Dec"},
    {"key": "riyadh", "num": 6, "kicker": "MIDDLE EAST • GULF",
     "headline": "DRONE HITS RIYADH TOWER",
     "body": "A Reuters reporter watched a drone fly low over Riyadh before it struck the 267-metre tower. No claim yet.",
     "why": "WHY: the Houthis named this tower.",
     "source": "Reuters  •  7 DEC  •  ~09:30 UTC, 6 Dec"},
    {"key": "schumer", "num": 7, "kicker": "AMERICAS • USA",
     "headline": "SCHUMER TO RETIRE IN 2028",
     "body": "The Senate's top Democrat will not seek another term, closing a career in Congress that began in 1981.",
     "why": "WHY: the top Democrat walks away.",
     "source": "The New York Times  •  7 DEC  •  11:00 UTC, 6 Dec"},
    {"key": "hasan", "num": 8, "kicker": "AMERICAS • JUSTICE",
     "headline": "FORT HOOD SHOOTER EXECUTED",
     "body": "Former Major Nidal Hasan, who killed 13 in the 2009 Fort Hood massacre, was executed by a US military firing squad.",
     "why": "WHY: first military execution in 65 years.",
     "source": "NYT / AP  •  7 DEC  •  12:00 UTC, 5 Dec"},
    {"key": "mi6", "num": 9, "kicker": "EUROPE • SECURITY",
     "headline": "MI6: 600,000 RUSSIAN DEAD",
     "body": "Spy chief Blaise Metreweli warns conflicts involving Russia, Iran and others are entangling into one crisis.",
     "why": "WHY: no war can be settled alone.",
     "source": "The Guardian / Reuters  •  7 DEC  •  10:00 UTC, 6 Dec"},
    {"key": "hormuz", "num": 10, "kicker": "MIDDLE EAST • ENERGY",
     "headline": "FIVE TANKERS ABLAZE IN HORMUZ",
     "body": "Three tankers struck mines leaving the strait, Iran reports, as the US–Iran war chokes the oil artery.",
     "why": "WHY: a fifth of the world's oil passes here.",
     "source": "Al Jazeera / Reuters  •  7 DEC  •  08:00 UTC, 6 Dec"},
    {"key": "london", "num": 11, "kicker": "EUROPE • DIPLOMACY",
     "headline": "ZELENSKYY IN LONDON FOR CRIMEA",
     "body": "Parliamentary leaders from 70-plus nations gather in London on Monday over Russia's occupation of Crimea.",
     "why": "WHY: Kyiv keeps Crimea on the agenda.",
     "source": "Sky News / UK Parliament  •  7 DEC  •  scheduled 09:00 UTC"},
    {"key": "rome", "num": 12, "kicker": "EUROPE • POLITICS",
     "headline": "LE PEN MEETS MELONI IN ROME",
     "body": "France's Marine Le Pen and Italian PM Giorgia Meloni meet in Rome to talk political cooperation ahead of elections.",
     "why": "WHY: Europe's right coordinates.",
     "source": "Jagran Josh / agencies  •  7 DEC  •  scheduled 11:00 UTC"},
    {"key": "australia", "num": 13, "kicker": "ASIA-PACIFIC • TECH",
     "headline": "AUSTRALIA'S UNDER-16 BAN HITS 1.5M",
     "body": "Meta says the world's first under-16 social media ban affected 1.5 million teen accounts in its first year.",
     "why": "WHY: the ban all governments watch.",
     "source": "Reuters / Meta  •  7 DEC  •  13:00 UTC, 6 Dec"},
]

BRIEFS = [
    ("ESTONIA", "Closes every road crossing with Russia for at least six months after a sabotage row."),
    ("INDIA", "Reserve Bank lifts the repo rate to 6% and raises FY27 growth forecast to 7.5%."),
    ("ECONOMY", "OECD: world growth 3.2% in 2026, 3.3% in 2027–28, on US resilience and AI investment."),
    ("USA", "Washington launches an audit of H-1B visas and PERM labour permits to weed out fraud."),
    ("SRI LANKA", "Police arrest 120 people in a crackdown on a Chinese-backed scam network."),
    ("ISRAEL", "Eisenkot's deadline to form a government expires; coalition talks run to the wire."),
    ("SPORT", "New Zealand women win the Cape Town sevens 41–10 over Australia; Canada take the CONCACAF crown 3–1."),
    ("AUSTRALIA", "Man arrested at Bondi Beach ahead of an event marking the shooting anniversary."),
    ("CLIMATE", "WMO: record El Niño — Pacific seas +3.6°C — will persist at least until March 2027."),
    ("ASIA", "Kim Jong Un's Beijing state visit caps 'the most significant year' in North Korea–China ties."),
    ("BALTIC", "Poland scrambles jets to intercept a Russian Il-20 spy plane — the fourth in a week."),
    ("CRICKET", "India Under-19 women whitewash England 5–0 in the T20 series in Surat."),
    ("GAZA", "A winter storm floods tent camps across Gaza; snow falls on Mount Hermon."),
    ("USA", "Trump issues a posthumous pardon for jazz icon Billie Holiday."),
    ("MARKETS", "The Fed holds its final 2026 policy meeting this week; new projections land Wednesday."),
    ("POLAND", "Warsaw asks NATO to shoot down Russian missiles over Ukraine; Trump says it is Poland's call."),
]

NUMBERS = [
    ("653", "drones fired at Ukraine in one night"),
    ("600,000+", "Russian troops killed, MI6 says"),
    ("39.3%", "Barrow's winning share in The Gambia"),
    ("1.5M", "teen accounts hit by Australia's ban"),
    ("41–10", "NZ sevens rout Australia in Cape Town"),
]

UTC_EVENTS = [
    (1.0, "01:00", "Blitz"),
    (2.25, "02:15", "Gaza"),
    (5.5, "05:30", "Reko Diq"),
    (8.0, "08:00", "Hormuz"),
    (10.0, "10:00", "MI6"),
    (14.6, "14:37", "F1 win"),
    (17.1, "17:08", "Gambia"),
    (21.0, "21:00", "London"),
]

# schematic world-map pins (lon, lat, label)
PINS = [
    (-3, 51, "LONDON"), (12, 42, "ROME"), (30, 50, "KYIV"),
    (35, 32, "GAZA"), (47, 25, "RIYADH"), (56, 26, "HORMUZ"),
    (66, 29, "REKO DIQ"), (77, 28, "DELHI"), (151, -34, "SYDNEY"),
    (-16, 13, "BANJUL"), (-74, 41, "NEW YORK"), (-99, 19, "MEXICO*"),
]
LAND = [  # coarse continent polygons (lon, lat)
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-70, 58), (-60, 52), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10), (-35, -20),
     (-45, -28), (-55, -35), (-65, -40), (-70, -50), (-73, -40), (-75, -25),
     (-80, -15), (-82, -5), (-80, 5)],
    [(-10, 36), (-5, 44), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 56), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 62), (28, 70), (20, 70), (15, 65), (10, 60),
     (5, 58), (0, 55), (-5, 50), (-8, 43), (-9, 38)],
    [(-17, 15), (-10, 5), (0, 5), (9, 4), (13, -5), (12, -15), (16, -25), (20, -35),
     (26, -33), (32, -28), (35, -20), (40, -12), (42, -5), (48, 0), (51, 11),
     (43, 12), (38, 18), (35, 22), (32, 28), (30, 31), (22, 33), (10, 37),
     (0, 36), (-8, 30), (-15, 25)],
    [(30, 36), (36, 36), (44, 39), (48, 42), (50, 46), (55, 50), (60, 55), (65, 60),
     (70, 68), (80, 72), (100, 76), (120, 73), (140, 72), (160, 70), (178, 66),
     (170, 60), (160, 55), (150, 45), (140, 40), (130, 35), (122, 30), (115, 22),
     (108, 18), (103, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (76, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 29), (44, 30), (38, 32)],
    [(113, -22), (120, -20), (125, -14), (130, -12), (135, -12), (140, -15),
     (145, -20), (150, -25), (153, -30), (150, -37), (145, -38), (140, -38),
     (135, -35), (130, -32), (125, -32), (120, -34), (115, -32), (113, -28)],
]


# ---------------------------------------------------------------- layout
M = 16
CW = W - 2 * M


def rule(d, x, y, w, weight=2, fill=RULE):
    d.line([(x, y), (x + w, y)], fill=fill, width=weight)


def text_block(d, x, y, text, font, max_w, max_lines, fill=INK):
    lines = wrap(text, font, max_w)[:max_lines]
    if len(wrap(text, font, max_w)) > max_lines and lines:
        lines[-1] = lines[-1].rstrip(".") + "…"
    return draw_lines(d, x, y, lines, font, fill)


def build():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- masthead ----
    y = 8
    d.text((M, y), "ONE PAGE  •  ONE DAY  •  THE WORLD",
           font=sans(10, True), fill=INK_SOFT)
    d.text((W - M - sans(10, True).getlength("No. 341 — PRICE: ONE READ"), y),
           "No. 341 — PRICE: ONE READ", font=sans(10, True), fill=INK_SOFT)
    y = 22
    title = "THE MONDAY WORLD"
    tf = serif(56)
    d.text(((W - tf.getlength(title)) / 2, y), title, font=tf, fill=INK)
    y = 80
    tag = "Thirteen drawings, sixteen briefs, one Monday — and not one of them yesterday's."
    tg = serif(13)
    d.text(((W - tg.getlength(tag)) / 2, y), tag, font=tg, fill=INK_SOFT)
    y = 98
    rule(d, M, y, CW, 2)
    y = 104
    d.text((M, y), "MONDAY 7 DECEMBER 2026", font=sans(12, True), fill=RED)
    mid = "THE DAY'S NEWS, DRAWN NOT PHOTOGRAPHED"
    d.text(((W - sans(11, True).getlength(mid)) / 2, y + 1), mid,
           font=sans(11, True), fill=INK_SOFT)
    d.text((W - M - sans(12, True).getlength("EVENT DATE, NOT DATELINE"), y),
           "EVENT DATE, NOT DATELINE", font=sans(12, True), fill=RED)

    # ---- numbers strip ----
    y = 122
    bw = (CW - 4 * 8) // 5
    for i, (num, label) in enumerate(NUMBERS):
        x = M + i * (bw + 8)
        d.rectangle([x, y, x + bw, y + 36], outline=RULE, width=1)
        nf = serif(22)
        d.text((x + (bw - nf.getlength(num)) / 2, y + 1), num, font=nf, fill=RED)
        lf = sans(9)
        d.text((x + (bw - lf.getlength(label)) / 2, y + 24), label, font=lf, fill=INK_SOFT)

    # ---- lead story ----
    y = 164
    rule(d, M, y, CW, 3)
    y += 8
    lead_img = SCENES["gaza"](470, 180)
    page.paste(lead_img, (M, y))
    d.rectangle([M, y, M + 470, y + 180], outline=RULE, width=1)
    d.rectangle([M + 4, y + 4, M + 34, y + 22], fill=RED)
    d.text((M + 8, y + 7), "1", font=sans(12, True), fill=(255, 255, 255))
    tx = M + 486
    tw = W - M - tx
    d.text((tx, y), LEAD["kicker"], font=sans(11, True), fill=RED)
    y2 = text_block(d, tx, y + 18, LEAD["headline"], serif(24), tw, 2)
    y2 = text_block(d, tx, y2 + 4, LEAD["body"], sans(12), tw, 3, INK_SOFT)
    y2 += 6
    why_lines = wrap(LEAD["why"], serif(11), tw - 12)
    box_h = len(why_lines) * 14 + 10
    d.rectangle([tx, y2, tx + tw, y2 + box_h], fill=(243, 228, 222), outline=RED, width=1)
    draw_lines(d, tx + 6, y2 + 5, why_lines, serif(11), RED)
    d.text((tx, y + 180 - 11), LEAD["source"], font=sans(9), fill=FAINT)

    # ---- grid of 12 scenes ----
    gy = 358
    row_h, col_w, gap = 108, 322, 14
    for idx, s in enumerate(GRID):
        r, c = divmod(idx, 3)
        x = M + c * (col_w + gap)
        yy = gy + r * (row_h + 4)
        img = SCENES[s["key"]](96, row_h - 2)
        page.paste(img, (x, yy))
        d.rectangle([x, yy, x + 96, yy + row_h - 2], outline=RULE, width=1)
        d.rectangle([x + 3, yy + 3, x + 21, yy + 19], fill=RED)
        d.text((x + 8, yy + 5), str(s["num"]), font=sans(11, True), fill=(255, 255, 255))
        tx2 = x + 104
        tw2 = col_w - 104
        d.text((tx2, yy), s["kicker"], font=sans(8, True), fill=RED)
        y3 = text_block(d, tx2, yy + 11, s["headline"], serif(12), tw2, 2)
        y3 = text_block(d, tx2, y3 + 1, s["body"], sans(10), tw2, 3, INK_SOFT)
        y3 = text_block(d, tx2, y3 + 1, s["why"], serif(9), tw2, 1, RED)
        d.text((tx2, yy + row_h - 12), s["source"], font=sans(8), fill=FAINT)

    # ---- map + UTC strip ----
    my = gy + 4 * (row_h + 4) + 2
    rule(d, M, my, CW, 2)
    my += 6
    d.text((M, my), "WHERE IT HAPPENED — 13 SCENES, ONE MAP (SCHEMATIC)",
           font=sans(10, True), fill=INK)
    d.text((M + 500, my), "THE DAY IN UTC — FIRST REPORTS, 6–7 DEC 2026",
           font=sans(10, True), fill=INK)
    my += 16
    map_h = 54
    d.rectangle([M, my, M + 480, my + map_h], outline=RULE, width=1)
    # land
    mx, mw = M, 480
    def lonlat(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (75 - lat) / 115 * map_h)
    for poly in LAND:
        pts = [lonlat(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(196, 206, 196), outline=(150, 160, 150))
    scene_pins = {"gaza": (35, 32), "ukraine": (31, 49), "gambia": (-16, 13),
                  "f1": (54, 24), "reko": (62, 29), "riyadh": (47, 25),
                  "schumer": (-77, 39), "hasan": (-98, 31), "mi6": (0, 51),
                  "hormuz": (56, 26), "london": (0, 51), "rome": (12, 42),
                  "australia": (151, -34)}
    nums = {"gaza": 1}
    for s in GRID:
        nums[s["key"]] = s["num"]
    for key, (lon, lat) in scene_pins.items():
        px, py = lonlat(lon, lat)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px - 2, py - 4), str(nums[key]), font=sans(7, True), fill=(255, 255, 255))
    # UTC timeline
    ux, uw = M + 500, CW - 500
    d.rectangle([ux, my, ux + uw, my + map_h], outline=RULE, width=1)
    tl_y = my + 30
    d.line([(ux + 8, tl_y), (ux + uw - 8, tl_y)], fill=RULE, width=2)
    for hh in (0, 12, 24):
        txp = ux + 8 + (uw - 16) * hh / 24
        d.line([(txp, tl_y - 3), (txp, tl_y + 3)], fill=RULE, width=1)
    d.text((ux + 8, my + map_h - 9), "00 UTC", font=sans(7), fill=FAINT)
    d.text((ux + uw - 22, my + map_h - 9), "24 UTC", font=sans(7), fill=FAINT)
    for i, (hr, label, desc) in enumerate(UTC_EVENTS):
        txp = ux + 8 + (uw - 16) * hr / 24
        d.ellipse([txp - 3, tl_y - 3, txp + 3, tl_y + 3], fill=RED)
        ty = tl_y - 11 if i % 2 == 0 else tl_y - 21
        d.text((min(max(txp - 13, ux + 2), ux + uw - 32), ty), label,
               font=sans(8, True), fill=RED)
        gy2 = tl_y + 5 if i % 2 == 0 else tl_y + 14
        d.text((min(max(txp - 14, ux + 2), ux + uw - 34), gy2), desc,
               font=sans(7), fill=INK_SOFT)

    # ---- in brief ----
    by = my + map_h + 6
    rule(d, M, by, CW, 2)
    by += 5
    d.text((M, by), "IN BRIEF — SIXTEEN MORE STORIES FROM THE DAY",
           font=sans(10, True), fill=INK)
    by += 14
    col_w2 = (CW - 16) // 2
    for i, (tag, txt) in enumerate(BRIEFS):
        col, row = divmod(i, 8)
        x = M + col * (col_w2 + 16)
        yy = by + row * 11
        line = f"{tag} — {txt}"
        f = sans(10)
        while f.getlength(line) > col_w2 and len(line) > 10:
            line = line[:-2]
        if line != f"{tag} — {txt}":
            line = line.rstrip() + "…"
        d.text((x, yy), line, font=f, fill=INK_SOFT)

    # ---- footer ----
    fy = H - 20
    rule(d, M, fy - 4, CW, 1)
    foot = ("Sources: Reuters • BBC • NYT • The Guardian • Al Jazeera • Formula 1 • IEC Gambia • "
            "IAEA • Sky News • Meta  •  Compiled 20:00 UTC Sun 6 Dec for readers waking Mon 7 Dec 2026  •  "
            "EVENT DATE, NOT DATELINE")
    d.text((M, fy), foot, font=sans(8), fill=FAINT)
    return page


def main():
    try:
        os.makedirs("/output", exist_ok=True)
    except Exception:
        pass
    page = build()
    page.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {page.size[0]}x{page.size[1]}, {size} bytes")
    if size > 1048576:
        print("WARNING: over 1 MiB — quantizing")
        page.convert("P", palette=Image.ADAPTIVE, colors=256).convert("RGB").save(
            OUT, format="PNG", optimize=True)
        print(f"quantized: {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
