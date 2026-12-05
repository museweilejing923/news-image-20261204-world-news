#!/usr/bin/env python3
"""Build entry.png v3: polished dense summary of 4 December 2026 news.

Local build step only (Pillow). Sandbox entrypoint main.py copies the
finished entry.png into the output directory. Layout v3 (19 stories):
masthead with double rule, polished Hormuz hero scene, a 3x3 panel
grid with a coloured icon disc per panel, a row of 4 mini cards and a
5-line ALSO TODAY strip. Warm paper background, flat editorial style.
Each panel's key number appears once, as a large visual anchor.
"""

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
        for i, (dx, dy, r) in enumerate([(8, -48, 11), (22, -60, 14), (38, -70, 17)]):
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
    draw.rectangle([x0 + 6, y0 + 52, x1 - 6, y0 + 86], fill=SEA2)
    draw.rectangle([x0 + 6, y0 + 112, x1 - 6, y1 - 6], fill=SEA3)
    iran = [(x0, y0), (x0 + 500, y0), (x0 + 380, y0 + 74), (x0 + 250, y0 + 96), (x0, y0 + 118)]
    oman = [(x1, y1), (x1, y0 + 70), (x1 - 170, y0 + 92), (x1 - 270, y0 + 146), (x1 - 410, y1)]
    draw.polygon(iran, fill=SAND)
    draw.polygon(oman, fill=SAND)
    draw_refinery(draw, x0 + 196, y0 + 58)
    draw.text((x0 + 62, y0 + 16), "IRAN", font=font(28), fill=NAVY)
    draw.text((x1 - 138, y1 - 48), "OMAN", font=font(28), fill=NAVY)
    draw_tanker(draw, x0 + 390, y0 + 100, s=0.92, fire=True)
    draw_tanker(draw, x0 + 648, y0 + 72, s=0.56)
    draw_tanker(draw, x0 + 168, y0 + 126, s=0.5)
    draw_mine(draw, x0 + 530, y0 + 126)
    draw_mine(draw, x0 + 722, y0 + 100, r=7)
    draw_mine(draw, x0 + 288, y0 + 114, r=7)
    # dashed U-turn trail for the two tankers that turned back
    dashed_arc(draw, [x0 + 700, y0 + 44, x0 + 792, y0 + 104], 300, 480, WHITE, width=4)
    chip = "2 TURNED BACK"
    cf = font(16)
    cw = text_w(draw, chip, cf) + 18
    cx0, cy0 = x0 + 716, y0 + 18
    draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 28], radius=8, fill=WHITE)
    draw.text((cx0 + 9, cy0 + 4), chip, font=cf, fill=NAVY)
    for wx, wy in [(x0 + 105, y0 + 140), (x0 + 548, y0 + 150), (x0 + 826, y0 + 34)]:
        draw.arc([wx, wy, wx + 50, wy + 16], start=0, end=180, fill=(150, 196, 220), width=4)
    centered(draw, x0 + 460, y1 - 36, "STRAIT OF HORMUZ", font(25), WHITE)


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


def card(draw, box, color):
    """White card: soft shadow, 1px border, 12px radius, 6px side bar."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=12, fill=SHADOW)
    draw.rounded_rectangle(box, radius=12, fill=CARD, outline=BORDER, width=1)
    draw.rounded_rectangle([x0, y0 + 10, x0 + 6, y1 - 10], radius=3, fill=color)


def draw_panel(draw, box, tag, color, kind, title, fact, big):
    """Panel: icon disc + tag, word-only title, fact, one number anchor."""
    x0, y0, x1, y1 = box
    card(draw, box, color)
    icon(draw, kind, x0 + 34, y0 + 26, 20, color)
    draw.text((x0 + 62, y0 + 8), tag, font=font(15), fill=color)
    big_f = fit(draw, big, 118, 30)
    bw = text_w(draw, big, big_f)
    draw.text((x1 - 14 - bw, y1 - 40), big, font=big_f, fill=color)
    ty = y0 + 28
    for line in wrap(draw, title, font(24), (x1 - x0) - 76)[:2]:
        draw.text((x0 + 62, ty), line, font=font(24), fill=NAVY)
        ty += 27
    fy = y0 + 84
    for line in wrap(draw, fact, font(16, bold=False), (x1 - x0) - 34 - bw)[:2]:
        draw.text((x0 + 20, fy), line, font=font(16, bold=False), fill=INK)
        fy += 19


PANELS = [
    ("EUROPE · WAR", RED, "drone", "Drones Downed",
     "Ukraine stopped most; 12 places hit.", "44/71"),
    ("AMERICAS · POLITICS", TEAL, "home", "González Returns Home",
     "Opposition leader back from exile.", "77"),
    ("CLIMATE · WORLD", AMBER, "sun", "Strongest El Niño",
     "WMO: strongest since 1950, peak Dec–Jan.", "+3.7°"),
    ("SPACE · SCIENCE", NAVY, "orbit", "Clipper Skims Earth",
     "Flew by Earth; Jupiter in 2030.", "3,200km"),
    ("TECH · AMERICAS", PURPLE, "chip", "TSMC Expands in US",
     "Phoenix +$100B, Trump there.", "$365B"),
    ("ECONOMY · WORLD", GREEN, "chart", "OECD Raises Outlook",
     "2026 forecast raised from 2.9%.", "3.2%"),
    ("ASIA · DISASTER", RED, "wave", "Nepal Flood Toll",
     "August flood missing declared dead.", "3,915"),
    ("AFRICA · POLITICS", TEAL, "jet", "Ex-Leader Wanted",
     "Seeks Rajoelina over jets to Iran.", "5 JETS"),
    ("OCEANIA · CLIMATE", AMBER, "heat", "Sydney Heatwave",
     "First summer heat; fire bans.", "40°C"),
]

MINIS = [
    ("MIDEAST", NAVY, "dome", "Israel Govt Near",
     "Eisenkot deadline Sunday; +3% shares."),
    ("EUROPE", TEAL, "tyre", "EU Tyre Duties",
     "Anti-subsidy duties near 24% on China tyres."),
    ("WORLD", PURPLE, "peaks", "Lagarde Leads WEF",
     "ECB chief elected World Economic Forum chair."),
    ("ASIA", RED, "plane", "SpiceJet Paused",
     "India orders airline to suspend flights."),
]

ALSO_TODAY = [
    ("MARKETS", RED, "AI fears hit stocks: Kospi −5%, Bitcoin ≈ $51,500, a 2-year low"),
    ("SPORT", TEAL, "U-17 World Cup: Brazil 2–0 Morocco · Spain 1–0 Ireland · Italy 2–0 Belgium"),
    ("G20", NAVY, "Trump: Putin likely skips Florida summit Dec 14–15; Lavrov leads Russia"),
    ("AFRICA", AMBER, "Mozambique says Paris Club debt-relief talks are at an advanced stage"),
    ("AMERICAS", GREEN, "Canada Ivey PMI falls to 55.8, a four-month low"),
]


def draw_mini(draw, box, tag, color, kind, title, fact):
    """Mini card: small icon, 22px title, one 16px fact."""
    x0, y0, x1, y1 = box
    card(draw, box, color)
    icon(draw, kind, x0 + 28, y0 + 22, 15, color)
    draw.text((x0 + 50, y0 + 6), tag, font=font(15), fill=color)
    tf = fit(draw, title, (x1 - x0) - 60, 22)
    draw.text((x0 + 50, y0 + 24), title, font=tf, fill=NAVY)
    fy = y0 + 50
    for line in wrap(draw, fact, font(15, bold=False), (x1 - x0) - 30)[:2]:
        draw.text((x0 + 16, fy), line, font=font(15, bold=False), fill=INK)
        fy += 18


def build(path="entry.png"):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # masthead: slogan, huge date, fine double rule
    centered(d, cx, 12, "WORLD NEWS IN ONE IMAGE", font(20), RED)
    date = "FRIDAY, 4 DECEMBER 2026"
    centered(d, cx, 38, date, fit(d, date, 940, 68), NAVY)
    d.rectangle([42, 118, 982, 121], fill=NAVY)
    d.rectangle([42, 125, 982, 127], fill=RED)

    # hero story
    draw_scene(d, (42, 136, 982, 290))
    title = "3 TANKERS HIT MINES IN HORMUZ"
    centered(d, cx, 296, title, fit(d, title, 940, 48), NAVY)
    sub = "Iran says 3 oil tankers exploded and burned; 2 more turned back."
    centered(d, cx, 348, sub, fit(d, sub, 940, 22, bold=False), INK)
    note = "Reuters could not independently verify the report."
    centered(d, cx, 374, note, font(18, bold=False), MUTED)

    # 3x3 panel grid
    pw, ph, gap = 306, 120, 9
    for i, (tag, color, kind, ptitle, fact, big) in enumerate(PANELS):
        px = 42 + (i % 3) * (pw + gap)
        py = 398 + (i // 3) * (ph + gap)
        draw_panel(d, (px, py, px + pw, py + ph), tag, color, kind, ptitle, fact, big)

    # mini-card row
    mw, mh, mgap = 228, 88, 9
    my = 398 + 3 * ph + 2 * gap + 8
    for i, (tag, color, kind, mtitle, fact) in enumerate(MINIS):
        mx = 42 + i * (mw + mgap)
        draw_mini(d, (mx, my, mx + mw, my + mh), tag, color, kind, mtitle, fact)

    # also today strip: colour square + bold keyword + one-line fact
    ay = my + mh + 8
    d.text((42, ay), "ALSO TODAY", font=font(19), fill=RED)
    ly = ay + 22
    for tag, color, line in ALSO_TODAY:
        d.rectangle([42, ly + 4, 54, ly + 16], fill=color)
        d.text((62, ly), tag, font=font(17), fill=color)
        tw = text_w(d, tag, font(17))
        d.text((62 + tw + 10, ly), line, font=fit(d, line, 940 - tw - 42, 17, bold=False), fill=INK)
        ly += 20

    footer = "Reported 4 Dec 2026 · Sources: Reuters · AP · WMO · NASA · OECD · Ukrainska Pravda"
    centered(d, cx, 1003, footer, font(14, bold=False), MUTED)
    d.rectangle([0, 1018, W, H], fill=NAVY)

    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
