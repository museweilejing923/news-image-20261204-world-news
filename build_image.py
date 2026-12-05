#!/usr/bin/env python3
"""Build entry.png v2: dense one-image summary of 4 December 2026 news.

Local build step only (Pillow). Sandbox entrypoint main.py copies the
finished entry.png into the output directory. Layout v2 (dense):
masthead + big date, a compact Hormuz hero scene (~30% with its
headline), a 3x3 panel grid (9 stories), a 3-line ALSO TODAY strip
and a source footer. 13 stories in total, flat editorial style.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 240, 225)
NAVY = (20, 48, 79)
SEA = (18, 58, 86)
SAND = (227, 201, 143)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
AMBER = (198, 122, 14)
INK = (26, 26, 26)
MUTED = (96, 86, 70)
WHITE = (255, 255, 255)
CARD = (255, 253, 248)
ORANGE = (240, 120, 30)
YELLOW = (250, 200, 60)
SMOKE = (120, 120, 125)
GREEN = (46, 125, 50)
PURPLE = (94, 53, 177)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MIN_FONT = 16  # no text below this size except the source footer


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
        draw.line([(x, y), (x + dx * (r + 6), y + dy * (r + 6))], fill=(15, 15, 18), width=4)
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(15, 15, 18))


def draw_tanker(draw, cx, cy, s=1.0, fire=False):
    """Flat side-view oil tanker centred on (cx, cy)."""
    hull_w, hull_h = 200 * s, 32 * s
    x0, y0 = cx - hull_w / 2, cy - hull_h / 2
    hull = [(x0, y0), (x0 + hull_w - 24 * s, y0), (x0 + hull_w, y0 + hull_h * 0.55),
            (x0 + hull_w - 28 * s, y0 + hull_h), (x0 + 13 * s, y0 + hull_h), (x0, y0 + hull_h * 0.5)]
    draw.polygon(hull, fill=(140, 32, 28))
    draw.rectangle([x0 + 8 * s, y0 - 8 * s, x0 + hull_w - 32 * s, y0], fill=(90, 90, 96))
    draw.rectangle([x0 + 10 * s, y0 - 32 * s, x0 + 38 * s, y0 - 8 * s], fill=WHITE)
    draw.rectangle([x0 + 14 * s, y0 - 28 * s, x0 + 34 * s, y0 - 19 * s], fill=NAVY)
    draw.rectangle([x0 + 42 * s, y0 - 24 * s, x0 + 51 * s, y0 - 8 * s], fill=(60, 60, 66))
    if fire:
        fx, fy = cx + 18 * s, y0 - 9 * s
        for i, (r, col) in enumerate([(30, ORANGE), (21, (245, 160, 40)), (13, YELLOW)]):
            draw.ellipse([fx - r * s, fy - (r + 22) * s + i * 5 * s, fx + r * s, fy + 7 * s], fill=col)
        for i in range(3):
            r = (8 + i * 3) * s
            sx, sy = fx + 10 * s + i * 13 * s, fy - (44 + i * 12) * s
            draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SMOKE)


def draw_scene(draw, box):
    """Compact Hormuz hero scene for the dense v2 layout."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=16, fill=SEA)
    iran = [(x0, y0), (x0 + 500, y0), (x0 + 380, y0 + 74), (x0 + 250, y0 + 96), (x0, y0 + 118)]
    oman = [(x1, y1), (x1, y0 + 70), (x1 - 170, y0 + 92), (x1 - 270, y0 + 146), (x1 - 410, y1)]
    draw.polygon(iran, fill=SAND)
    draw.polygon(oman, fill=SAND)
    draw.text((x0 + 62, y0 + 16), "IRAN", font=font(28), fill=NAVY)
    draw.text((x1 - 138, y1 - 48), "OMAN", font=font(28), fill=NAVY)
    draw_tanker(draw, x0 + 390, y0 + 102, s=0.92, fire=True)
    draw_tanker(draw, x0 + 650, y0 + 72, s=0.56)
    draw_tanker(draw, x0 + 220, y0 + 132, s=0.5)
    draw_mine(draw, x0 + 530, y0 + 124)
    draw_mine(draw, x0 + 720, y0 + 98, r=7)
    draw_mine(draw, x0 + 315, y0 + 122, r=7)
    ax, ay = x0 + 708, y0 + 72
    draw.arc([ax - 40, ay - 26, ax + 40, ay + 26], start=300, end=140, fill=WHITE, width=5)
    draw.polygon([(ax - 38, ay + 15), (ax - 21, ay + 22), (ax - 35, ay + 32)], fill=WHITE)
    for wx, wy in [(x0 + 105, y0 + 138), (x0 + 545, y0 + 150), (x0 + 815, y0 + 36)]:
        draw.arc([wx, wy, wx + 50, wy + 16], start=0, end=180, fill=(140, 190, 215), width=4)
    centered(draw, x0 + 350, y1 - 38, "STRAIT OF HORMUZ", font(25), WHITE)


def draw_panel(draw, box, tag, color, title, fact, big):
    """One dense-grid panel: tag, bold title, one fact, big number."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=12, fill=CARD, outline=(216, 204, 178), width=2)
    draw.rectangle([x0, y0 + 8, x0 + 8, y1 - 8], fill=color)
    tx = x0 + 20
    draw.text((tx, y0 + 7), tag, font=font(16), fill=color)
    big_f = fit(draw, big, 104, 30)
    bw = text_w(draw, big, big_f)
    draw.text((x1 - 14 - bw, y0 + 26), big, font=big_f, fill=color)
    title_f = font(26)
    ty = y0 + 28
    for line in wrap(draw, title, title_f, (x1 - tx) - bw - 26)[:2]:
        draw.text((tx, ty), line, font=title_f, fill=NAVY)
        ty += 29
    fact_f = font(17, bold=False)
    for line in wrap(draw, fact, fact_f, (x1 - tx) - 14)[:2]:
        draw.text((tx, ty + 3), line, font=fact_f, fill=INK)
        ty += 21


PANELS = [
    ("EUROPE · WAR", RED, "44 of 71 Drones Downed",
     "Ukraine stopped 44 of 71 Russian drones; 12 places hit.", "44/71"),
    ("AMERICAS · POLITICS", TEAL, "González Returns Home",
     "Opposition leader, 77, back after 2+ years in exile.", "77"),
    ("CLIMATE · WORLD", AMBER, "Strongest El Niño Ever",
     "WMO: strongest since 1950; Pacific +3.7°C, peak Dec–Jan.", "+3.7°"),
    ("SPACE · SCIENCE", NAVY, "Clipper Skims Earth",
     "Europa Clipper passed 3,200 km away; Jupiter in 2030.", "2030"),
    ("TECH · AMERICAS", PURPLE, "TSMC +$100B",
     "Phoenix chip campus grows to $365B with Trump attending.", "$365B"),
    ("ECONOMY · WORLD", GREEN, "OECD Raises Growth",
     "World growth seen at 3.2% in 2026, up from 2.9%.", "3.2%"),
    ("ASIA · DISASTER", RED, "3,915 Declared Dead",
     "Nepal: 3,915 August-flood missing declared dead.", "3,915"),
    ("AFRICA · POLITICS", TEAL, "Ex-Leader Wanted",
     "Madagascar seeks Rajoelina over 5 jets sent to Iran.", "5 JETS"),
    ("OCEANIA · CLIMATE", AMBER, "Sydney Hits 40°C",
     "First summer heatwave; total fire bans in force.", "40°C"),
]

ALSO_TODAY = [
    "MARKETS — AI fears hit stocks: Korea's Kospi −5%, Bitcoin ≈ $51,500, a 2-year low",
    "SPORT — U-17 World Cup: Brazil 2–0 Morocco · Spain 1–0 Ireland · Italy 2–0 Belgium",
    "G20 — Trump: Putin likely skips Florida summit Dec 14–15; Lavrov leads Russia",
]


def build(path="entry.png"):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # masthead
    centered(d, cx, 16, "W O R L D   N E W S", font(28), RED)
    date = "FRIDAY, 4 DECEMBER 2026"
    centered(d, cx, 50, date, fit(d, date, 940, 72), NAVY)
    d.rectangle([42, 138, 982, 144], fill=RED)

    # hero story (scene + headline ≈ 30% of the page height)
    draw_scene(d, (42, 156, 982, 336))
    title = "3 TANKERS HIT MINES IN HORMUZ"
    centered(d, cx, 344, title, fit(d, title, 940, 52), NAVY)
    sub = "Iran says 3 oil tankers exploded and burned; 2 more turned back."
    centered(d, cx, 404, sub, fit(d, sub, 940, 22, bold=False), INK)
    note = "Reuters could not independently verify the report."
    centered(d, cx, 430, note, font(18, bold=False), MUTED)

    # 3x3 dense panel grid
    pw, ph, gap = 306, 136, 9
    for i, (tag, color, ptitle, fact, big) in enumerate(PANELS):
        px = 42 + (i % 3) * (pw + gap)
        py = 454 + (i // 3) * (ph + gap)
        draw_panel(d, (px, py, px + pw, py + ph), tag, color, ptitle, fact, big)

    # also today strip (3 short items)
    ay = 454 + 3 * ph + 2 * gap + 8
    d.text((42, ay), "ALSO TODAY", font=font(19), fill=RED)
    for j, line in enumerate(ALSO_TODAY):
        d.text((42, ay + 25 + j * 23), line, font=fit(d, line, 940, 19, bold=False), fill=INK)

    footer = "Reported 4 Dec 2026 · Sources: Reuters · AP · WMO · NASA · OECD · Ukrainska Pravda"
    centered(d, cx, 986, footer, fit(d, footer, 940, 15, bold=False), MUTED)
    d.rectangle([0, 1010, W, H], fill=NAVY)

    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
