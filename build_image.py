#!/usr/bin/env python3
"""Build entry.png v4: polished dense summary of 4 December 2026 news.

Local build step only (Pillow). Sandbox entrypoint main.py copies the
finished entry.png into the output directory. Layout v4 (30 stories):
masthead with double rule, polished Hormuz hero scene, a 4x3 panel
grid with a coloured icon disc per panel, two rows of 4 mini cards
and a two-column ALSO TODAY strip. Warm paper background, flat
editorial style. Each panel's key number appears once, as a large
visual anchor. v4 adds the day's verified major stories v3 missed
(Kyiv mourning, Kim's return, US jobs, India rate hike, Papua,
Tunisia, Italy strike, Sarov, Bolton, Sverdlov strike, Gaza force).
"""

import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 241, 226)
NAVY = (20, 48, 79)
SEA = (16, 56, 84)
SEA2 = (24, 74, 104)
SEA3 = (36, 94, 124)
SAND = (230, 203, 146)
SAND_D = (196, 164, 104)
RED = (188, 54, 40)
TEAL = (13, 122, 120)
AMBER = (196, 118, 12)
INK = (28, 28, 28)
MUTED = (100, 90, 72)
WHITE = (255, 255, 255)
CARD = (255, 254, 250)
BORDER = (222, 210, 186)
SHADOW = (232, 222, 198)
ORANGE = (240, 120, 30)
YELLOW = (250, 200, 60)
GREEN = (42, 120, 48)
PURPLE = (96, 52, 168)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MIN_FONT = 15  # no text below this size except the 14px source footer


def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, max(size, 10))


def text_w(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def fit(draw, text, max_w, size, bold=True):
    """Shrink the font until the text fits max_w pixels."""
    while size > MIN_FONT and text_w(draw, text, font(size, bold)) > max_w:
        size -= 2
    return font(size, bold)


def centered(draw, cx, y, text, fnt, fill):
    w = text_w(draw, text, fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_mine(draw, x, y, r=9):
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        draw.line([(x, y), (x + dx * (r + 7), y + dy * (r + 7))], fill=(12, 14, 18), width=4)
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(12, 14, 18))
    draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(70, 76, 84))


def draw_tanker(draw, cx, cy, s=1.0, fire=False):
    """Flat side-view oil tanker centred on (cx, cy), with a wake."""
    hull_w, hull_h = 200 * s, 32 * s
    x0, y0 = cx - hull_w / 2, cy - hull_h / 2
    for i, wl in enumerate([46, 34, 22]):
        wy = y0 + hull_h + 3 + i * 5 * s
        draw.line([(x0 - wl * s, wy), (x0 + 14 * s, wy)], fill=(150, 196, 220), width=max(2, int(3 * s)))
    hull = [(x0, y0), (x0 + hull_w - 24 * s, y0), (x0 + hull_w, y0 + hull_h * 0.55),
            (x0 + hull_w - 28 * s, y0 + hull_h), (x0 + 13 * s, y0 + hull_h), (x0, y0 + hull_h * 0.5)]
    draw.polygon(hull, fill=(140, 32, 28))
    draw.rectangle([x0 + 8 * s, y0 - 8 * s, x0 + hull_w - 32 * s, y0], fill=(92, 92, 98))
    draw.rectangle([x0 + 10 * s, y0 - 32 * s, x0 + 38 * s, y0 - 8 * s], fill=WHITE)
    draw.rectangle([x0 + 14 * s, y0 - 28 * s, x0 + 34 * s, y0 - 19 * s], fill=NAVY)
    draw.rectangle([x0 + 42 * s, y0 - 24 * s, x0 + 51 * s, y0 - 8 * s], fill=(60, 60, 66))
    if fire:
        fx, fy = cx + 18 * s, y0 - 9 * s
        for i, (r, col) in enumerate([(30, ORANGE), (21, (245, 160, 40)), (13, YELLOW)]):
            draw.ellipse([fx - r * s, fy - (r + 22) * s + i * 5 * s, fx + r * s, fy + 7 * s], fill=col)
        for i, (dx, dy, r) in enumerate([(8, -34, 8), (20, -43, 10), (33, -50, 12)]):
            sx, sy = fx + dx * s, fy + dy * s
            rr = r * s
            draw.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(128, 128, 134))


def draw_refinery(draw, x, y):
    """Small refinery skyline silhouette on the Iran shore."""
    col = SAND_D
    draw.rectangle([x, y - 18, x + 26, y], fill=col)
    draw.rectangle([x + 30, y - 30, x + 38, y], fill=col)
    draw.rectangle([x + 42, y - 22, x + 66, y], fill=col)
    draw.ellipse([x + 70, y - 16, x + 92, y], fill=col)
    draw.rectangle([x + 96, y - 36, x + 103, y], fill=col)
    draw.ellipse([x + 92, y - 46, x + 108, y - 34], fill=(170, 160, 140))


def dashed_arc(draw, box, start, end, fill, width=4, step=14):
    """Draw an arc as short dashes."""
    a = start
    while a < end:
        draw.arc(box, start=a, end=min(a + step, end), fill=fill, width=width)
        a += step * 2


def draw_scene(draw, box):
    """Polished Hormuz hero scene: layered sea, shores, dashed U-turn."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=16, fill=SEA)
    draw.rectangle([x0 + 6, y0 + 40, x1 - 6, y0 + 66], fill=SEA2)
    draw.rectangle([x0 + 6, y0 + 84, x1 - 6, y1 - 6], fill=SEA3)
    iran = [(x0, y0), (x0 + 500, y0), (x0 + 380, y0 + 56), (x0 + 250, y0 + 72), (x0, y0 + 88)]
    oman = [(x1, y1), (x1, y0 + 52), (x1 - 170, y0 + 68), (x1 - 270, y0 + 104), (x1 - 410, y1)]
    draw.polygon(iran, fill=SAND)
    draw.polygon(oman, fill=SAND)
    draw_refinery(draw, x0 + 196, y0 + 42)
    draw.text((x0 + 62, y0 + 12), "IRAN", font=font(26), fill=NAVY)
    draw.text((x1 - 138, y1 - 38), "OMAN", font=font(26), fill=NAVY)
    draw_tanker(draw, x0 + 390, y0 + 72, s=0.8, fire=True)
    draw_tanker(draw, x0 + 648, y0 + 52, s=0.5)
    draw_tanker(draw, x0 + 168, y0 + 92, s=0.44)
    draw_mine(draw, x0 + 530, y0 + 94)
    draw_mine(draw, x0 + 722, y0 + 74, r=7)
    draw_mine(draw, x0 + 288, y0 + 84, r=7)
    # dashed U-turn trail for the two tankers that turned back
    dashed_arc(draw, [x0 + 700, y0 + 26, x0 + 792, y0 + 72], 300, 480, WHITE, width=4)
    chip = "2 TURNED BACK"
    cf = font(16)
    cw = text_w(draw, chip, cf) + 18
    cx0, cy0 = x0 + 716, y0 + 10
    draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 28], radius=8, fill=WHITE)
    draw.text((cx0 + 9, cy0 + 4), chip, font=cf, fill=NAVY)
    for wx, wy in [(x0 + 105, y0 + 100), (x0 + 548, y0 + 106), (x0 + 826, y0 + 26)]:
        draw.arc([wx, wy, wx + 50, wy + 16], start=0, end=180, fill=(150, 196, 220), width=4)
    centered(draw, x0 + 460, y1 - 28, "STRAIT OF HORMUZ", font(22), WHITE)


def icon(draw, kind, cx, cy, r, color):
    """Coloured disc with a simple white flat glyph, readable at 300px."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    w = 4
    if kind == "drone":
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            ex, ey = cx + dx * r * 0.55, cy + dy * r * 0.55
            draw.line([(cx, cy), (ex, ey)], fill=WHITE, width=w)
            draw.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=WHITE)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=WHITE)
    elif kind == "home":
        draw.polygon([(cx - 13, cy - 2), (cx, cy - 14), (cx + 13, cy - 2)], fill=WHITE)
        draw.rectangle([cx - 10, cy - 2, cx + 10, cy + 12], fill=WHITE)
        draw.rectangle([cx - 3, cy + 4, cx + 3, cy + 12], fill=color)
    elif kind == "sun":
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=WHITE)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
            draw.line([(cx + dx * 11, cy + dy * 11), (cx + dx * 16, cy + dy * 16)], fill=WHITE, width=w)
    elif kind == "orbit":
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=WHITE)
        draw.ellipse([cx - 17, cy - 8, cx + 17, cy + 8], outline=WHITE, width=3)
        draw.ellipse([cx + 12, cy - 13, cx + 19, cy - 6], fill=WHITE)
    elif kind == "chip":
        draw.rectangle([cx - 10, cy - 10, cx + 10, cy + 10], fill=WHITE)
        for t in (-6, 0, 6):
            draw.line([(cx + t, cy - 16), (cx + t, cy - 10)], fill=WHITE, width=3)
            draw.line([(cx + t, cy + 10), (cx + t, cy + 16)], fill=WHITE, width=3)
            draw.line([(cx - 16, cy + t), (cx - 10, cy + t)], fill=WHITE, width=3)
            draw.line([(cx + 10, cy + t), (cx + 16, cy + t)], fill=WHITE, width=3)
    elif kind == "chart":
        pts = [(cx - 14, cy + 10), (cx - 5, cy + 2), (cx + 3, cy + 6), (cx + 13, cy - 10)]
        draw.line(pts, fill=WHITE, width=w)
        draw.polygon([(cx + 13, cy - 14), (cx + 7, cy - 9), (cx + 14, cy - 6)], fill=WHITE)
    elif kind == "wave":
        for dy in (-7, 4):
            draw.arc([cx - 16, cy + dy - 6, cx - 1, cy + dy + 8], start=0, end=180, fill=WHITE, width=w)
            draw.arc([cx + 1, cy + dy - 6, cx + 16, cy + dy + 8], start=0, end=180, fill=WHITE, width=w)
    elif kind == "jet":
        draw.polygon([(cx + 16, cy), (cx - 4, cy - 4), (cx - 10, cy - 13), (cx - 13, cy - 4),
                      (cx - 16, cy - 4), (cx - 16, cy + 4), (cx - 13, cy + 4), (cx - 10, cy + 13),
                      (cx - 4, cy + 4)], fill=WHITE)
    elif kind == "heat":
        draw.ellipse([cx - 12, cy - 14, cx + 2, cy], fill=WHITE)
        for i, dy in enumerate([6, 12]):
            draw.arc([cx - 14, cy + dy - 5, cx + 2, cy + dy + 7], start=0, end=180, fill=WHITE, width=3)
            draw.arc([cx + 1, cy + dy - 5, cx + 16, cy + dy + 7], start=0, end=180, fill=WHITE, width=3)
    elif kind == "dome":
        draw.arc([cx - 13, cy - 13, cx + 13, cy + 7], start=180, end=360, fill=WHITE, width=w)
        draw.line([(cx, cy - 16), (cx, cy - 10)], fill=WHITE, width=w)
        draw.line([(cx - 14, cy + 2), (cx + 14, cy + 2)], fill=WHITE, width=w)
        for t in (-9, -3, 3, 9):
            draw.line([(cx + t, cy + 5), (cx + t, cy + 13)], fill=WHITE, width=3)
    elif kind == "tyre":
        draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=WHITE, width=6)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=WHITE)
    elif kind == "peaks":
        draw.polygon([(cx - 15, cy + 11), (cx - 5, cy - 10), (cx + 2, cy + 2),
                      (cx + 8, cy - 7), (cx + 15, cy + 11)], fill=WHITE)
    elif kind == "plane":
        draw.polygon([(cx + 15, cy - 12), (cx - 2, cy + 3), (cx - 12, cy + 1), (cx - 6, cy + 8),
                      (cx - 13, cy + 13), (cx - 4, cy + 13), (cx + 6, cy + 6), (cx + 12, cy + 12),
                      (cx + 14, cy + 2)], fill=WHITE)
    elif kind == "flag":
        draw.line([(cx - 9, cy - 14), (cx - 9, cy + 14)], fill=WHITE, width=w)
        draw.rectangle([cx - 9, cy - 4, cx + 11, cy + 4], fill=WHITE)
    elif kind == "train":
        draw.rectangle([cx - 11, cy - 12, cx + 11, cy + 6], fill=WHITE)
        draw.rectangle([cx - 7, cy - 8, cx + 7, cy - 1], fill=color)
        draw.ellipse([cx - 9, cy + 8, cx - 3, cy + 14], fill=WHITE)
        draw.ellipse([cx + 3, cy + 8, cx + 9, cy + 14], fill=WHITE)
    elif kind == "briefcase":
        draw.rectangle([cx - 13, cy - 3, cx + 13, cy + 11], fill=WHITE)
        draw.arc([cx - 6, cy - 12, cx + 6, cy - 2], start=180, end=360, fill=WHITE, width=3)
        draw.rectangle([cx - 3, cy + 2, cx + 3, cy + 6], fill=color)
    elif kind == "percent":
        draw.ellipse([cx - 13, cy - 13, cx - 4, cy - 4], outline=WHITE, width=4)
        draw.ellipse([cx + 4, cy + 4, cx + 13, cy + 13], outline=WHITE, width=4)
        draw.line([(cx + 10, cy - 12), (cx - 10, cy + 12)], fill=WHITE, width=w)
    elif kind == "flame":
        draw.polygon([(cx, cy - 15), (cx + 9, cy + 1), (cx + 6, cy + 11),
                      (cx - 6, cy + 11), (cx - 9, cy + 1)], fill=WHITE)
        draw.ellipse([cx - 3, cy + 2, cx + 3, cy + 9], fill=color)
    elif kind == "chartdown":
        pts = [(cx - 14, cy - 10), (cx - 5, cy - 2), (cx + 3, cy - 6), (cx + 13, cy + 10)]
        draw.line(pts, fill=WHITE, width=w)
        draw.polygon([(cx + 13, cy + 14), (cx + 7, cy + 9), (cx + 14, cy + 6)], fill=WHITE)
    elif kind == "blast":
        pts = []
        for i in range(16):
            ang = i * 3.14159 / 8
            rr = 15 if i % 2 == 0 else 7
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=WHITE)
    elif kind == "atom":
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=WHITE)
        draw.ellipse([cx - 16, cy - 7, cx + 16, cy + 7], outline=WHITE, width=3)
        draw.ellipse([cx - 7, cy - 16, cx + 7, cy + 16], outline=WHITE, width=3)
    elif kind == "boat":
        draw.polygon([(cx - 15, cy + 4), (cx + 15, cy + 4), (cx + 9, cy + 12), (cx - 9, cy + 12)], fill=WHITE)
        draw.line([(cx, cy + 4), (cx, cy - 13)], fill=WHITE, width=3)
        draw.polygon([(cx + 2, cy - 12), (cx + 2, cy + 2), (cx + 12, cy + 2)], fill=WHITE)
    elif kind == "sign":
        draw.rectangle([cx - 12, cy - 14, cx + 12, cy - 2], fill=WHITE)
        draw.rectangle([cx - 2, cy - 2, cx + 2, cy + 14], fill=WHITE)
    elif kind == "bars":
        for t in (-12, -4, 4, 12):
            draw.line([(cx + t, cy - 13), (cx + t, cy + 13)], fill=WHITE, width=w)
        draw.line([(cx - 15, cy - 13), (cx + 15, cy - 13)], fill=WHITE, width=3)
    elif kind == "shield":
        draw.polygon([(cx - 10, cy - 12), (cx + 10, cy - 12), (cx + 10, cy + 2),
                      (cx, cy + 14), (cx - 10, cy + 2)], fill=WHITE)


def card(draw, box, color):
    """White card: soft shadow, 1px border, 12px radius, 6px side bar."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=12, fill=SHADOW)
    draw.rounded_rectangle(box, radius=12, fill=CARD, outline=BORDER, width=1)
    draw.rounded_rectangle([x0, y0 + 10, x0 + 6, y1 - 10], radius=3, fill=color)


def draw_panel(draw, box, tag, color, kind, title, fact, big):
    """Panel: icon disc + tag, word-only 22px title, fact, one number."""
    x0, y0, x1, y1 = box
    card(draw, box, color)
    icon(draw, kind, x0 + 30, y0 + 24, 18, color)
    draw.text((x0 + 54, y0 + 6), tag, font=font(13), fill=color)
    big_f = fit(draw, big, 92, 23)
    bw = text_w(draw, big, big_f)
    draw.text((x1 - 12 - bw, y1 - 25), big, font=big_f, fill=color)
    ty = y0 + 22
    for line in wrap(draw, title, font(22), (x1 - x0) - 62)[:2]:
        draw.text((x0 + 54, ty), line, font=font(22), fill=NAVY)
        ty += 25
    fy = y0 + 73
    fact_w = (x1 - x0) - 16 - 12 - bw - 6
    full_w = (x1 - x0) - 28
    words, fact_lines, cur, widths = fact.split(), [], "", [full_w, fact_w]
    for word in words:
        limit = widths[min(len(fact_lines), 1)]
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, font(15, bold=False)) <= limit or not cur:
            cur = trial
        else:
            fact_lines.append(cur)
            cur = word
    if cur:
        fact_lines.append(cur)
    if len(fact_lines) > 2:
        print(f"WARN fact truncated: {title!r} -> {fact_lines}")
    for line in fact_lines[:2]:
        draw.text((x0 + 16, fy), line, font=font(15, bold=False), fill=INK)
        fy += 16


PANELS = [
    ("EUROPE · WAR", RED, "flag", "Kyiv Mourns",
     "13 dead; 44 of 71 drones downed", "13"),
    ("ASIA · POLITICS", NAVY, "train", "Kim Returns",
     "8th Xi meeting; home by train", "8th"),
    ("AMERICAS · JOBS", TEAL, "briefcase", "US Jobs Fall",
     "Payrolls shrink; jobless 4.0%", "−6,000"),
    ("ASIA · ECONOMY", GREEN, "percent", "India Hikes Rates",
     "50bp hike; inflation over 6%", "6.00%"),
    ("ASIA · UNREST", RED, "flame", "Papua Riots",
     "Dead in riots; 11,111 evacuated", "62"),
    ("TECH · MARKETS", PURPLE, "chartdown", "AI Stocks Fall",
     "Nvidia leads; Nasdaq −2.4%", "−7.8%"),
    ("EUROPE · WAR", AMBER, "blast", "Plant Struck",
     "Sverdlov plant + 3 sites struck", "4"),
    ("AMERICAS · POLITICS", TEAL, "home", "González Home",
     "Opposition leader back from exile", "77"),
    ("CLIMATE · WORLD", AMBER, "sun", "Strongest El Niño",
     "Strongest since 1950", "+3.7°"),
    ("SPACE · SCIENCE", NAVY, "orbit", "Clipper Flyby",
     "Earth flyby; Jupiter 2030", "3,200km"),
    ("TECH · AMERICAS", PURPLE, "chip", "TSMC Expands",
     "Phoenix plant; Trump there", "$365B"),
    ("ECONOMY · WORLD", GREEN, "chart", "OECD Upgrades",
     "2026 growth forecast raised", "3.2%"),
]

MINIS = [
    ("EUROPE", NAVY, "atom", "Sarov Blast",
     "5 dead at nuclear centre; no radiation leak"),
    ("AFRICA", TEAL, "boat", "Tunisia Boat",
     "23 migrants dead, incl. 4 children"),
    ("EUROPE", AMBER, "sign", "Italy Strikes",
     "24-hour general strike hits travel"),
    ("AMERICAS", RED, "bars", "Bolton Jailed",
     "6 months in prison; $2.25M fine"),
    ("MIDEAST", NAVY, "shield", "Gaza Force",
     "First 500 troops within 60 days"),
    ("ASIA", RED, "wave", "Nepal Toll",
     "3,915 flood missing declared dead"),
    ("OCEANIA", AMBER, "heat", "Sydney Heat",
     "40°C heat; total fire bans"),
    ("MIDEAST", TEAL, "dome", "Israel Govt",
     "Govt near; Sunday deadline, +3%"),
]

ALSO_TODAY = [
    ("MARKETS", RED, "Kospi −5%; Bitcoin ≈$51,500, 2-yr low"),
    ("SPORT", TEAL, "U-17 WC: Brazil 2–0, Spain 1–0, Italy 2–0"),
    ("G20", NAVY, "Trump: Putin likely skips Florida summit"),
    ("EUROPE", TEAL, "EU tyre duties near 24% on China tyres"),
    ("WORLD", PURPLE, "Lagarde elected WEF chair"),
    ("ASIA", RED, "SpiceJet: India orders flights paused"),
    ("AFRICA", AMBER, "Madagascar seeks ex-leader over 5 jets"),
    ("AFRICA", GREEN, "Mozambique debt talks at advanced stage"),
]


def draw_mini(draw, box, tag, color, kind, title, fact):
    """Mini card: small icon, 22px title, one 15px fact."""
    x0, y0, x1, y1 = box
    card(draw, box, color)
    icon(draw, kind, x0 + 26, y0 + 20, 15, color)
    draw.text((x0 + 46, y0 + 5), tag, font=font(13), fill=color)
    tf = fit(draw, title, (x1 - x0) - 56, 22)
    draw.text((x0 + 46, y0 + 20), title, font=tf, fill=NAVY)
    fy = y0 + 46
    for line in wrap(draw, fact, font(15, bold=False), (x1 - x0) - 28)[:2]:
        draw.text((x0 + 14, fy), line, font=font(15, bold=False), fill=INK)
        fy += 17


def build(path="entry.png"):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # masthead: slogan with story count, huge date, fine double rule
    centered(d, cx, 8, "WORLD NEWS IN ONE IMAGE — 30 STORIES, 6 CONTINENTS", font(19), RED)
    date = "FRIDAY, 4 DECEMBER 2026"
    centered(d, cx, 32, date, fit(d, date, 940, 62), NAVY)
    d.rectangle([42, 102, 982, 105], fill=NAVY)
    d.rectangle([42, 108, 982, 110], fill=RED)

    # hero story
    draw_scene(d, (42, 114, 982, 226))
    title = "3 TANKERS HIT MINES IN HORMUZ"
    centered(d, cx, 232, title, fit(d, title, 940, 44), NAVY)
    sub = "Iran says 3 oil tankers exploded and burned; 2 more turned back."
    centered(d, cx, 280, sub, fit(d, sub, 940, 20, bold=False), INK)
    note = "Reuters could not independently verify the report."
    centered(d, cx, 302, note, font(15, bold=False), MUTED)

    # 4x3 panel grid
    pw, ph, gap = 229, 112, 8
    for i, (tag, color, kind, ptitle, fact, big) in enumerate(PANELS):
        px = 42 + (i % 4) * (pw + gap)
        py = 324 + (i // 4) * (ph + gap)
        draw_panel(d, (px, py, px + pw, py + ph), tag, color, kind, ptitle, fact, big)

    # two mini-card rows
    mw, mh, mgap = 229, 82, 8
    my = 324 + 3 * ph + 2 * gap + 8
    for i, (tag, color, kind, mtitle, fact) in enumerate(MINIS):
        mx = 42 + (i % 4) * (mw + mgap)
        myy = my + (i // 4) * (mh + mgap)
        draw_mini(d, (mx, myy, mx + mw, myy + mh), tag, color, kind, mtitle, fact)

    # also today strip: two columns of colour square + keyword + fact
    ay = my + 2 * mh + mgap + 8
    d.text((42, ay), "ALSO TODAY", font=font(18), fill=RED)
    for i, (tag, color, line) in enumerate(ALSO_TODAY):
        col_x = 42 if i < 4 else 522
        ly = ay + 24 + (i % 4) * 21
        d.rectangle([col_x, ly + 3, col_x + 11, ly + 14], fill=color)
        d.text((col_x + 18, ly), tag, font=font(15), fill=color)
        tw = text_w(d, tag, font(15))
        d.text((col_x + 18 + tw + 8, ly), line,
               font=fit(d, line, 460 - tw - 26, 15, bold=False), fill=INK)

    footer = "Reported 4 Dec 2026 · Sources: Reuters · AP · AFP · WMO · NASA · OECD · BLS · RBI"
    centered(d, cx, 982, footer, font(14, bold=False), MUTED)
    d.rectangle([0, 1018, W, H], fill=NAVY)

    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
