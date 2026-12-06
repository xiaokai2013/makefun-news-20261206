#!/usr/bin/env python3
"""Wire Bulletin — renders the Dec 6, 2026 world-news front page.

Design: masthead band + red rule, one full-width headline panel with a
hand-drawn tanker pictogram, then six story cards in a 2 x 3 grid, source
footer. All pictograms are hand-drawn line art (no clip art, no photos).
Reads news.json next to this file and writes entry.png (1024x1024).
Deterministic: fixed fonts, fixed layout, no timestamps, no randomness.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (176, 42, 30)
GREY = (110, 105, 95)
CARD = (255, 255, 255)
BLACK = (16, 16, 16)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def wave(d, x0, y0, x1, amp, step, ink, width):
    """A small hand-drawn style wavy horizontal line."""
    pts = []
    x = x0
    n = 0
    while x <= x1:
        pts.append((x, y0 + amp * math.sin(n * 1.1)))
        x += step
        n += 1
    d.line(pts, fill=ink, width=width)


def flame(d, cx, top, w, h, red):
    """Zigzag flame polygon centred on cx, spanning [top, top+h]."""
    pts = [
        (cx - w * 0.28, top + h),
        (cx - w * 0.42, top + h * 0.55),
        (cx - w * 0.12, top + h * 0.68),
        (cx, top),
        (cx + w * 0.14, top + h * 0.62),
        (cx + w * 0.42, top + h * 0.5),
        (cx + w * 0.28, top + h),
    ]
    d.polygon(pts, fill=red)


def draw_tanker(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    # hull
    hull = [(x + w * 0.04, y + h * 0.60), (x + w * 0.96, y + h * 0.60),
            (x + w * 0.88, y + h * 0.80), (x + w * 0.12, y + h * 0.80)]
    d.polygon(hull, outline=ink, width=sw)
    d.line([(x + w * 0.04, y + h * 0.60), (x + w * 0.96, y + h * 0.60)],
           fill=ink, width=sw)
    # bridge tower + stack
    d.rectangle([x + w * 0.70, y + h * 0.34, x + w * 0.84, y + h * 0.60],
                outline=ink, width=sw)
    d.rectangle([x + w * 0.56, y + h * 0.44, x + w * 0.63, y + h * 0.60],
                outline=ink, width=sw)
    # flame above the deck, base touching the deck line
    flame(d, x + w * 0.46, y + h * 0.24, w * 0.20, h * 0.36, red)
    # waves under the hull
    for k, yy in enumerate((0.88, 0.94, 1.00)):
        wave(d, x + w * 0.05, y + h * yy, x + w * 0.95,
             h * 0.02, max(6, int(w / 22)), ink, max(1, sw - 1))


def draw_tunnel(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    # outer arch
    d.arc([x + w * 0.08, y + h * 0.10, x + w * 0.92, y + h * 0.95],
          180, 360, fill=ink, width=sw)
    d.line([(x + w * 0.08, y + h * 0.55), (x + w * 0.08, y + h * 0.92)],
           fill=ink, width=sw)
    d.line([(x + w * 0.92, y + h * 0.55), (x + w * 0.92, y + h * 0.92)],
           fill=ink, width=sw)
    # inner arch
    d.arc([x + w * 0.24, y + h * 0.28, x + w * 0.76, y + h * 0.92],
          180, 360, fill=ink, width=max(1, sw - 1))
    # road lines
    d.line([(x + w * 0.08, y + h * 0.92), (x + w * 0.92, y + h * 0.92)],
           fill=ink, width=sw)
    # flame inside the mouth
    flame(d, x + w * 0.50, y + h * 0.42, w * 0.16, h * 0.30, red)


def draw_flag(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    # pole + base
    d.line([(x + w * 0.20, y + h * 0.08), (x + w * 0.20, y + h * 0.92)],
           fill=ink, width=sw)
    d.line([(x + w * 0.12, y + h * 0.92), (x + w * 0.30, y + h * 0.92)],
           fill=ink, width=sw)
    # waving flag
    flag = [(x + w * 0.20, y + h * 0.10), (x + w * 0.82, y + h * 0.18),
            (x + w * 0.68, y + h * 0.30), (x + w * 0.88, y + h * 0.40),
            (x + w * 0.20, y + h * 0.46)]
    d.polygon(flag, outline=ink, width=sw)
    # small star on the flag
    cx, cy, r = x + w * 0.42, y + h * 0.26, w * 0.07
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        star.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(star, fill=red)


def draw_mine(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    # mountain
    d.polygon([(x + w * 0.04, y + h * 0.88), (x + w * 0.50, y + h * 0.10),
               (x + w * 0.96, y + h * 0.88)], outline=ink, width=sw)
    # snowcap zigzag
    d.line([(x + w * 0.38, y + h * 0.34), (x + w * 0.46, y + h * 0.26),
            (x + w * 0.54, y + h * 0.34), (x + w * 0.62, y + h * 0.27)],
           fill=ink, width=max(1, sw - 1))
    # tunnel entrance at the base
    d.rectangle([x + w * 0.40, y + h * 0.62, x + w * 0.60, y + h * 0.88],
                fill=ink)
    d.arc([x + w * 0.40, y + h * 0.52, x + w * 0.60, y + h * 0.72],
          180, 360, fill=ink, width=sw)


def draw_building(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    d.rectangle([x + w * 0.16, y + h * 0.18, x + w * 0.84, y + h * 0.92],
                outline=ink, width=sw)
    # windows
    for r in range(3):
        for c in range(3):
            wx = x + w * (0.28 + c * 0.20)
            wy = y + h * (0.30 + r * 0.18)
            d.rectangle([wx, wy, wx + w * 0.09, wy + h * 0.09],
                        outline=ink, width=max(1, sw - 1))
    # crack down the facade
    d.line([(x + w * 0.55, y + h * 0.18), (x + w * 0.48, y + h * 0.38),
            (x + w * 0.60, y + h * 0.55), (x + w * 0.50, y + h * 0.72),
            (x + w * 0.58, y + h * 0.92)], fill=red, width=sw)


def draw_dam(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    # dam wall: curved top, straight sides
    d.line([(x + w * 0.14, y + h * 0.22), (x + w * 0.14, y + h * 0.70)],
           fill=ink, width=sw)
    d.line([(x + w * 0.86, y + h * 0.22), (x + w * 0.86, y + h * 0.70)],
           fill=ink, width=sw)
    d.arc([x + w * 0.14, y + h * 0.02, x + w * 0.86, y + h * 0.42],
          180, 360, fill=ink, width=sw)
    d.line([(x + w * 0.14, y + h * 0.70), (x + w * 0.86, y + h * 0.70)],
           fill=ink, width=sw)
    # vertical joints on the wall
    for fx in (0.36, 0.50, 0.64):
        d.line([(x + w * fx, y + h * 0.24), (x + w * fx, y + h * 0.70)],
               fill=ink, width=max(1, sw - 1))
    # water below
    for yy in (0.80, 0.88, 0.96):
        wave(d, x + w * 0.08, y + h * yy, x + w * 0.92,
             h * 0.02, max(6, int(w / 22)), ink, max(1, sw - 1))


def draw_phone(d, x, y, w, h, ink, red):
    sw = max(2, int(min(w, h) / 26))
    d.rounded_rectangle([x + w * 0.30, y + h * 0.08, x + w * 0.70, y + h * 0.92],
                        radius=int(w * 0.08), outline=ink, width=sw)
    d.line([(x + w * 0.44, y + h * 0.14), (x + w * 0.56, y + h * 0.14)],
           fill=ink, width=max(1, sw - 1))
    d.line([(x + w * 0.38, y + h * 0.22), (x + w * 0.62, y + h * 0.22)],
           fill=ink, width=max(1, sw - 1))
    # prohibition circle + slash
    cx, cy, r = x + w * 0.50, y + h * 0.58, w * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=red, width=sw)
    d.line([(cx - r * 0.71, cy + r * 0.71), (cx + r * 0.71, cy - r * 0.71)],
           fill=red, width=sw)


ICONS = {
    "tanker": draw_tanker,
    "tunnel": draw_tunnel,
    "flag": draw_flag,
    "mine": draw_mine,
    "building": draw_building,
    "dam": draw_dam,
    "phone": draw_phone,
}


def render(news, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 46)
    f_date = font(SANS_B, 20)
    f_kick = font(SANS_B, 18)
    f_head = font(SERIF_B, 40)
    f_body = font(SANS, 17)
    f_card_kick = font(SANS_B, 16)
    f_card_head = font(SANS_B, 22)
    f_card_body = font(SANS, 16)
    f_foot = font(SANS, 14)

    # ---- masthead band + red rule ----
    d.rectangle([0, 0, W, 72], fill=BLACK)
    d.text((36, 12), news["masthead"], font=f_mast, fill=(255, 255, 255))
    date_txt = news["date"]
    dw = d.textlength(date_txt, font=f_date)
    d.text((W - 36 - dw, 24), date_txt, font=f_date, fill=(255, 255, 255))
    d.rectangle([0, 72, W, 78], fill=RED)

    # ---- headline panel ----
    head = news["head"]
    d.rectangle([36, 90, 988, 336], fill=CARD, outline=INK, width=2)
    ICONS[head["icon"]](d, 56, 116, 264, 196, INK, RED)
    tx = 340
    d.text((tx, 106), head["kicker"], font=f_kick, fill=RED)
    hy = 132
    for line in head["headline"]:
        d.text((tx, hy), line, font=f_head, fill=INK)
        hy += 46
    by = 232
    for line in wrap(d, head["body"], f_body, 988 - tx - 16):
        d.text((tx, by), line, font=f_body, fill=INK)
        by += 21

    # ---- six story cards, 2 x 3 ----
    cols = [36, 524]
    rows = [352, 560, 768]
    cw, ch = 464, 194
    for i, card in enumerate(news["cards"]):
        cx = cols[i % 2]
        cy = rows[i // 2]
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD, outline=INK,
                    width=2)
        d.text((cx + 16, cy + 13), card["kicker"], font=f_card_kick,
               fill=RED)
        ICONS[card["icon"]](d, cx + 16, cy + 42, 76, 76, INK, RED)
        hx = cx + 104
        hy = cy + 42
        for line in wrap(d, card["headline"], f_card_head, cw - 104 - 16):
            d.text((hx, hy), line, font=f_card_head, fill=INK)
            hy += 27
        by = cy + 128
        for line in wrap(d, card["body"], f_card_body, cw - 32):
            d.text((cx + 16, by), line, font=f_card_body, fill=INK)
            by += 20

    # ---- footer ----
    foot = news["footer"]
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 978), foot, font=f_foot, fill=GREY)

    img.save(out_path, format="PNG")
    return out_path


def main():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as f:
        news = json.load(f)
    out = os.path.join(HERE, "entry.png")
    render(news, out)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
