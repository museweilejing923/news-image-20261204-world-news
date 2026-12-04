#!/usr/bin/env python3
"""Build entry.png: one-image summary of 4 December 2026 world news.

Local build step only (Pillow). The sandbox entrypoint is main.py,
which copies the finished entry.png into the output directory.
Layout: masthead + date, one big Hormuz scene, a 2x2 panel grid,
an ALSO TODAY strip and a source footer. Flat editorial style.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 240, 225)
NAVY = (20, 48, 79)
SEA = (18, 58, 86)
SAND = (227, 201, 143)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
AMBER = (214, 138, 20)
INK = (26, 26, 26)
MUTED = (96, 86, 70)
WHITE = (255, 255, 255)
CARD = (255, 253, 248)
ORANGE = (240, 120, 30)
YELLOW = (250, 200, 60)
SMOKE = (120, 120, 125)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)


def text_w(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def fit(draw, text, max_w, size, bold=True):
    """Shrink the font until the text fits max_w pixels."""
    while size > 10 and text_w(draw, text, font(size, bold)) > max_w:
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


def draw_mine(draw, x, y, r=10):
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        draw.line([(x, y), (x + dx * (r + 7), y + dy * (r + 7))], fill=(15, 15, 18), width=4)
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(15, 15, 18))


def draw_tanker(draw, cx, cy, s=1.0, fire=False):
    """Flat side-view oil tanker centred on (cx, cy)."""
    hull_w, hull_h = 210 * s, 34 * s
    x0, y0 = cx - hull_w / 2, cy - hull_h / 2
    hull = [(x0, y0), (x0 + hull_w - 26 * s, y0), (x0 + hull_w, y0 + hull_h * 0.55),
            (x0 + hull_w - 30 * s, y0 + hull_h), (x0 + 14 * s, y0 + hull_h), (x0, y0 + hull_h * 0.5)]
    draw.polygon(hull, fill=(140, 32, 28))
    draw.rectangle([x0 + 8 * s, y0 - 8 * s, x0 + hull_w - 34 * s, y0], fill=(90, 90, 96))
    draw.rectangle([x0 + 10 * s, y0 - 34 * s, x0 + 40 * s, y0 - 8 * s], fill=WHITE)
    draw.rectangle([x0 + 14 * s, y0 - 30 * s, x0 + 36 * s, y0 - 20 * s], fill=NAVY)
    draw.rectangle([x0 + 44 * s, y0 - 26 * s, x0 + 54 * s, y0 - 8 * s], fill=(60, 60, 66))
    if fire:
        fx, fy = cx + 20 * s, y0 - 10 * s
        for i, (r, col) in enumerate([(34, ORANGE), (24, (245, 160, 40)), (15, YELLOW)]):
            draw.ellipse([fx - r * s, fy - (r + 26) * s + i * 6 * s, fx + r * s, fy + 8 * s], fill=col)
        for i in range(3):
            r = (9 + i * 4) * s
            sx, sy = fx + 12 * s + i * 15 * s, fy - (52 + i * 15) * s
            draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SMOKE)


def draw_scene(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=18, fill=SEA)
    iran = [(x0, y0), (x0 + 520, y0), (x0 + 390, y0 + 104), (x0 + 260, y0 + 134), (x0, y0 + 164)]
    oman = [(x1, y1), (x1, y0 + 104), (x1 - 182, y0 + 134), (x1 - 282, y0 + 204), (x1 - 422, y1)]
    draw.polygon(iran, fill=SAND)
    draw.polygon(oman, fill=SAND)
    draw.text((x0 + 70, y0 + 26), "IRAN", font=font(32), fill=NAVY)
    draw.text((x1 - 150, y1 - 58), "OMAN", font=font(32), fill=NAVY)
    draw_tanker(draw, x0 + 400, y0 + 162, s=1.0, fire=True)
    draw_tanker(draw, x0 + 660, y0 + 110, s=0.62)
    draw_tanker(draw, x0 + 230, y0 + 214, s=0.55)
    draw_mine(draw, x0 + 545, y0 + 198)
    draw_mine(draw, x0 + 735, y0 + 152, r=8)
    draw_mine(draw, x0 + 320, y0 + 196, r=8)
    # turn-back arrow near the second tanker
    ax, ay = x0 + 720, y0 + 110
    draw.arc([ax - 46, ay - 30, ax + 46, ay + 30], start=300, end=140, fill=WHITE, width=6)
    draw.polygon([(ax - 44, ay + 18), (ax - 24, ay + 26), (ax - 40, ay + 38)], fill=WHITE)
    for wx, wy in [(x0 + 110, y0 + 216), (x0 + 560, y0 + 238), (x0 + 830, y0 + 56)]:
        draw.arc([wx, wy, wx + 56, wy + 18], start=0, end=180, fill=(140, 190, 215), width=4)
    label = "STRAIT OF HORMUZ"
    centered(draw, x0 + 360, y1 - 44, label, font(28), WHITE)


def draw_panel(draw, box, tag, color, title, fact, big):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=14, fill=CARD, outline=(216, 204, 178), width=2)
    draw.rectangle([x0, y0 + 10, x0 + 9, y1 - 10], fill=color)
    tx = x0 + 24
    draw.text((tx, y0 + 10), tag, font=font(17), fill=color)
    big_f = fit(draw, big, 150, 46)
    bw = text_w(draw, big, big_f)
    draw.text((x1 - 18 - bw, y0 + 34), big, font=big_f, fill=color)
    title_f = font(30)
    ty = y0 + 32
    for line in wrap(draw, title, title_f, (x1 - tx) - 170)[:2]:
        draw.text((tx, ty), line, font=title_f, fill=NAVY)
        ty += 34
    fact_f = font(20, bold=False)
    for line in wrap(draw, fact, fact_f, (x1 - tx) - 16)[:2]:
        draw.text((tx, ty + 4), line, font=fact_f, fill=INK)
        ty += 25


def build(path="entry.png"):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # masthead
    centered(d, cx, 22, "W O R L D   N E W S", font(30), RED)
    date = "FRIDAY, 4 DECEMBER 2026"
    centered(d, cx, 58, date, fit(d, date, 940, 76), NAVY)
    d.rectangle([42, 152, 982, 158], fill=RED)

    # main story
    draw_scene(d, (42, 176, 982, 450))
    title = "3 TANKERS HIT MINES IN HORMUZ"
    centered(d, cx, 462, title, fit(d, title, 940, 62), NAVY)
    sub = "Iran says 3 oil tankers exploded and burned; 2 more turned back"
    centered(d, cx, 532, sub, fit(d, sub, 940, 26, bold=False), INK)
    note = "Reuters could not independently verify the report"
    centered(d, cx, 556, note, font(19, bold=False), MUTED)

    # 2x2 panels
    panels = [
        ("EUROPE · WAR", RED, "44 of 71 Drones Downed",
         "Ukraine says defences stopped 44 of 71 Russian drones; hits at 12 places.", "44/71"),
        ("AMERICAS · POLITICS", TEAL, "González Returns Home",
         "Venezuela's opposition leader, 77, flew back from Spain after 2+ years in exile.", "2+ YRS"),
        ("CLIMATE · WORLD", AMBER, "Strongest El Niño Ever",
         "WMO: strongest since 1950; peak Dec–Jan, near-100% to March 2027.", "+3.7°C"),
        ("SPACE · SCIENCE", NAVY, "Clipper Skims Past Earth",
         "NASA's Europa Clipper flew 3,200 km from Earth, bound for Jupiter in 2030.", "2030"),
    ]
    pw, ph, gap = 462, 156, 12
    for i, (tag, color, ptitle, fact, big) in enumerate(panels):
        px = 42 + (i % 2) * (pw + gap)
        py = 580 + (i // 2) * (ph + gap)
        draw_panel(d, (px, py, px + pw, py + ph), tag, color, ptitle, fact, big)

    # also today
    ay = 580 + 2 * ph + gap + 14
    d.text((42, ay), "ALSO TODAY", font=font(20), fill=RED)
    lines = [
        "ECONOMY — Markets slide on AI fears: Korea's Kospi −5%, Bitcoin ≈ $51,500, a 2-year low",
        "SPORT — U-17 World Cup, Qatar: Brazil 2–0 Morocco · Spain 1–0 Ireland · Italy 2–0 Belgium",
    ]
    for j, line in enumerate(lines):
        d.text((42, ay + 28 + j * 27), line, font=fit(d, line, 940, 21, bold=False), fill=INK)

    footer = "Reported 4 Dec 2026 · Sources: Reuters · AP · WMO · Ukrainska Pravda · Anadolu · The Daily Star"
    centered(d, cx, 994, footer, fit(d, footer, 940, 15, bold=False), MUTED)
    d.rectangle([0, 1014, W, H], fill=NAVY)

    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
