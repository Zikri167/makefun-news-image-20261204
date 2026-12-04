#!/usr/bin/env python3
"""Render entry.png: Friday 4 December 2026 world news on one newspaper page.

Flat PIL shapes only, no network, deterministic output.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W = H = 1024
M = 28  # page margin
CW = W - 2 * M  # content width

PAPER = (250, 246, 236)
INK = (20, 20, 20)
SOFT = (74, 70, 62)
RED = (179, 35, 27)
BLUE = (29, 78, 158)
TEAL = (14, 116, 110)
ORANGE = (214, 110, 20)
GREEN = (46, 120, 52)
PURPLE = (104, 62, 140)
GOLD = (176, 128, 16)
UKR_BLUE = (46, 107, 196)
UKR_YEL = (242, 197, 0)
RULE = (20, 20, 20)
PANEL = (243, 237, 222)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
SANS_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(d, text, font):
    return d.textlength(text, font=font)


def fit(d, text, path, size, max_w, min_size=10):
    """Shrink font until text fits max_w."""
    while size > min_size and tw(d, text, F(path, size)) > max_w:
        size -= 1
    return F(path, size)


def wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(d, t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def centered(d, cx, y, text, font, fill=INK):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


# ---------------------------------------------------------------- data
NUMBERS = [
    ("-6,000", "US PAYROLLS"), ("4.0%", "US JOBLESS"), ("62", "PAPUA DEAD"),
    ("41.7°C", "SYDNEY HEAT"), ("-5.01%", "KOSPI CLOSE"), ("6.00%", "RBI REPO"),
    ("14M", "WOOLWORTHS"), ("$265B", "TSMC PLAN"), ("5.5-3.5", "CHESS SCORE"),
    ("-2.37%", "NASDAQ"),
]

CITIES = [  # (name, rough longitude)
    ("Phoenix", -112), ("Caracas", -67), ("Geneva", 6), ("Kyiv", 30),
    ("Gaza", 34), ("Beirut", 35), ("Hormuz", 56), ("Seoul", 127),
    ("Papua", 140), ("Sydney", 151),
]

CARDS = [  # (tag, headline, sublabel, color, icon)
    ("OCEANIA · FRI", "PAPUA RIOTS KILL 62", "Police: 69 hurt · 11,111 flee homes", RED, "flame"),
    ("AMERICAS · FRI", "AMERICA SHEDS JOBS", "Payrolls fall 6,000 · jobless 4.0%", BLUE, "down"),
    ("ASIA · FRI", "INDIA HIKES RATES", "RBI lifts repo 50bp to 6.00%", ORANGE, "up"),
    ("ASIA · FRI", "SEOUL SLIDES 5%", "KOSPI -5.01% · chip stocks tumble", PURPLE, "down"),
    ("AMERICAS · FRI", "CHIPS BREAK GROUND", "Trump at TSMC fifth fab · $265B plan", TEAL, "chip"),
    ("MIDDLE EAST · FRI", "HORMUZ MINE CLAIM", "Iran says tanker hit mine · unverified", GOLD, "mine"),
    ("ASIA · FRI", "KIM HOME AT DAWN", "Pyongyang leader ends China visit", GREEN, "dawn"),
    ("CLIMATE · PACIFIC", "RECORD EL NINO", "UN: strongest since 1950 · +3.6°C", RED, "wave"),
]

BRIEFS = [  # (day, headline, sublabel)
    ("FRI", "OPENAI TRAILS TARGET", "$50B pace, 20% below outlook"),
    ("FRI", "WALL STREET SINKS", "Nasdaq -2.37% · Nvidia -7.8%"),
    ("FRI", "14M RECORDS BREACHED", "Woolworths hack, Australia"),
    ("FRI", "SYDNEY BAKES 41.7°C", "hottest night in 10 years"),
    ("FRI", "ITALY STOPS FOR A DAY", "strike halts trains, flights"),
    ("FRI", "BOLTON GETS 6 MONTHS", "jailed over classified notes"),
    ("FRI", "SINDAROV HELD 5.5-3.5", "game 9 drawn in Geneva"),
    ("FRI", "SEC SUES CHESS CHIEF", "$4B fraud alleged, denied"),
    ("FRI", "EISENKOT RACES CLOCK", "bloc ready, deadline Sunday"),
    ("FRI", "LAGARDE TO LEAD DAVOS", "ex-ECB chief elected WEF chair"),
    ("FRI", "MADAGASCAR WARRANT", "ex-president wanted by court"),
    ("FRI", "LEBANON DAY OF RAGE", "Hezbollah rallies nationwide"),
    ("FRI", "PUTIN TO SKIP G20", "Lavrov to lead Russia"),
    ("FRI", "PLATINI SUES FIFA", "seeks 50M euros over 2015 bid"),
    ("FRI", "EU TAXES CHINA TYRES", "duties up to 70% on paper"),
    ("FRI", "SPICEJET GROUNDED", "India orders airline pause"),
    ("FRI", "LOST OFF MAURITANIA", "100+ feared dead, 176 ashore"),
    ("WED", "GAZA CAMPS FLOOD", "boy, 5, drowns · 22,500 tents hit"),
    ("THU", "GONZALEZ COMES HOME", "Venezuela winner returns"),
    ("THU", "RIYADH DEBRIS HURTS 4", "missile intercepted"),
    ("WED", "NINE KILLED IN BORNO", "suspected Boko Haram ambush"),
    ("THU", "FLU FILLS WARDS", "record 3,834 patients a day"),
    ("THU", "SUMMER COSTS EUROPE", "study: extremes cut 112B euros"),
    ("FRI", "WOMEN GET A THIRD", "India votes 33% seats"),
    ("FRI", "YOON GETS 23 YEARS", "Seoul court cuts term"),
    ("THU", "BITCOIN 2-YEAR LOW", "slides near $51,000"),
    ("FRI", "OIL EASES NEAR $91", "Brent slips 2.6%"),
    ("WED", "HUANG UNDER OATH", "denies chip diversion"),
    ("WED", "TURKEY QUAKE M5.5", "Corum shaken, no casualties"),
    ("FRI", "IVF DATA BREACHED", "Monash hack exposes files"),
    ("FRI", "TAEKWONDO BID", "South Korea seeks UNESCO listing"),
    ("FRI", "BARKER RETIRES", "Wales cycling star ends career"),
    ("THU", "AI ACCORD TALKS", "White House meets tech chiefs"),
]

DAY_COLOR = {"FRI": RED, "THU": BLUE, "WED": TEAL}


# ---------------------------------------------------------------- icons
def icon(d, kind, x, y, s, color):
    """Small flat one-colour icon in an s-by-s box at (x, y)."""
    if kind == "flame":
        d.polygon([(x + s * .5, y), (x + s * .85, y + s * .55), (x + s * .72, y + s),
                   (x + s * .28, y + s), (x + s * .15, y + s * .55)], fill=color)
    elif kind == "down":
        d.line([(x, y + s * .2), (x + s * .35, y + s * .45), (x + s * .6, y + s * .35),
                (x + s, y + s * .85)], fill=color, width=4)
        d.polygon([(x + s, y + s * .85), (x + s * .72, y + s * .82), (x + s * .97, y + s * .58)], fill=color)
    elif kind == "up":
        d.line([(x, y + s * .85), (x + s * .35, y + s * .55), (x + s * .6, y + s * .65),
                (x + s, y + s * .15)], fill=color, width=4)
        d.polygon([(x + s, y + s * .15), (x + s * .72, y + s * .18), (x + s * .97, y + s * .42)], fill=color)
    elif kind == "chip":
        d.rectangle([x + s * .2, y + s * .2, x + s * .8, y + s * .8], outline=color, width=3)
        d.rectangle([x + s * .38, y + s * .38, x + s * .62, y + s * .62], fill=color)
        for t in (.32, .5, .68):
            d.line([(x + s * t, y + s * .04), (x + s * t, y + s * .2)], fill=color, width=2)
            d.line([(x + s * t, y + s * .8), (x + s * t, y + s * .96)], fill=color, width=2)
            d.line([(x + s * .04, y + s * t), (x + s * .2, y + s * t)], fill=color, width=2)
            d.line([(x + s * .8, y + s * t), (x + s * .96, y + s * t)], fill=color, width=2)
    elif kind == "mine":
        cx, cy, r = x + s / 2, y + s / 2, s * .3
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)]:
            d.line([(cx, cy), (cx + dx * s * .48, cy + dy * s * .48)], fill=color, width=4)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    elif kind == "dawn":
        d.pieslice([x + s * .1, y + s * .15, x + s * .9, y + s * .95], 180, 360, fill=color)
        d.line([(x, y + s * .55), (x + s, y + s * .55)], fill=color, width=4)
        d.line([(x + s * .15, y + s * .8), (x + s * .85, y + s * .8)], fill=color, width=3)
    elif kind == "wave":
        pts = [(x + s * t / 20, y + s * (.45 + .18 * ((t % 10) / 10 - .5) * (1 if (t // 10) % 2 == 0 else -1)))
               for t in range(21)]
        d.line(pts, fill=color, width=4)
        d.ellipse([x + s * .62, y, x + s * .95, y + s * .33], fill=color)


def burst(d, cx, cy, r, color):
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rad = r if i % 2 == 0 else r * .45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=color)


def lead_art(d, x, y, w, h):
    """Flat skyline, Ukrainian flag, missile arc and burst."""
    base = y + h - 8
    buildings = [(0, .55), (.10, .8), (.22, .62), (.33, .95), (.46, .7),
                 (.57, .5), (.67, .85), (.79, .6), (.89, .75)]
    bw = w * .115
    for i, (fx, fh) in enumerate(buildings):
        bx = x + fx * w
        top = base - fh * h * .72
        d.rectangle([bx, top, bx + bw, base], fill=INK if i % 2 == 0 else (52, 52, 52))
        for wy in range(int(top) + 8, int(base) - 8, 13):
            d.rectangle([bx + 5, wy, bx + 10, wy + 6], fill=PAPER)
    d.rectangle([x - 4, base, x + w + 4, base + 4], fill=INK)
    # flag on the tall building
    fx = x + .33 * w + bw / 2
    fy = base - .95 * h * .72
    d.line([(fx, fy), (fx, fy - 30)], fill=INK, width=3)
    d.rectangle([fx, fy - 30, fx + 34, fy - 21], fill=UKR_BLUE)
    d.rectangle([fx, fy - 21, fx + 34, fy - 12], fill=UKR_YEL)
    # missile arc from top-right down to a burst over the skyline
    import math
    sx, sy = x + w - 6, y + 6
    ex, ey = x + w * .62, base - h * .52
    for t in [i / 26 for i in range(27)]:
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t - math.sin(t * math.pi) * h * .30
        if t % .12 < .07:
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=RED)
    burst(d, ex, ey, 26, ORANGE)
    burst(d, ex, ey, 13, RED)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = M, W - M
    cx = W // 2

    # masthead
    y = 16
    d.rectangle([x0, y, x1, y + 5], fill=INK)
    y += 11
    mast = fit(d, "FRIDAY 4 DECEMBER 2026", SERIF_BLACK, 64, CW, 40)
    centered(d, cx, y, "FRIDAY 4 DECEMBER 2026", mast)
    y += mast.size + 5
    sub = F(SANS_BOLD, 20)
    centered(d, cx, y, "T H E   W O R L D   I N   O N E   D A Y", sub)
    y += 26
    leg = F(SANS_SEMI, 13)
    centered(d, cx, y, "FRI = Friday's results  ·  THU / WED = reported earlier this week", leg, SOFT)
    y += 21
    d.rectangle([x0, y, x1, y + 3], fill=INK)
    y += 9

    # lead story
    lead_top = y
    art_w = 400
    tx1 = x1 - art_w - 18
    tag = F(SANS_BOLD, 15)
    d.text((x0, y), "EUROPE · WAR · FRI", font=tag, fill=RED)
    y += 23
    head = fit(d, "KYIV HIT AGAIN", SERIF_BLACK, 56, tx1 - x0, 30)
    d.text((x0, y), "KYIV HIT AGAIN", font=head, fill=INK)
    y += head.size + 7
    subf = F(SANS_SEMI, 17)
    for line in wrap(d, "Mourning 13 killed, then ballistic missiles Friday evening", subf, tx1 - x0):
        d.text((x0, y), line, font=subf, fill=(40, 40, 40))
        y += 22
    lead_art(d, x1 - art_w, lead_top + 4, art_w, 142)
    y = lead_top + 152
    d.rectangle([x0, y, x1, y + 2], fill=INK)
    y += 8

    # friday in numbers
    d.rectangle([x0, y, x1, y + 100], fill=PANEL)
    d.rectangle([x0, y, x1, y + 3], fill=INK)
    d.text((x0 + 10, y + 6), "FRIDAY IN NUMBERS", font=F(SANS_BOLD, 14.5), fill=INK)
    cell_w = CW / 5
    num_f = F(SERIF_BOLD, 24)
    lab_f = F(SANS_BOLD, 11)
    for i, (num, lab) in enumerate(NUMBERS):
        col, row = i % 5, i // 5
        ccx = x0 + col * cell_w + cell_w / 2
        yy = y + 25 + row * 36
        centered(d, ccx, yy, num, num_f, RED if i % 3 == 0 else INK)
        lw = tw(d, lab, lab_f)
        d.text((ccx - lw / 2, yy + 26), lab, font=lab_f, fill=SOFT)
    y += 100 + 8

    # where it happened strip: (name, longitude, side, label nudge px)
    d.text((x0, y), "WHERE IT HAPPENED", font=F(SANS_BOLD, 14.5), fill=INK)
    line_y = y + 36
    d.line([(x0 + 6, line_y), (x1 - 6, line_y)], fill=INK, width=2)
    city_f = F(SANS_BOLD, 13)
    placed = [("Phoenix", -112, 1, 0), ("Caracas", -67, -1, 0), ("Geneva", 6, -1, -6),
              ("Kyiv", 30, 1, -16), ("Gaza", 34, -1, 8), ("Beirut", 35, 1, 18),
              ("Hormuz", 56, -1, 0), ("Seoul", 127, 1, -4), ("Papua", 140, -1, 0),
              ("Sydney", 151, 1, 0)]
    for name, lon, side, nudge in placed:
        px = x0 + 30 + (lon + 125) / 285 * (CW - 60)
        d.ellipse([px - 4, line_y - 4, px + 4, line_y + 4], fill=RED)
        wname = tw(d, name, city_f)
        tx = min(max(px - wname / 2 + nudge, x0), x1 - wname)
        ty = line_y - 23 if side < 0 else line_y + 8
        d.text((tx, ty), name, font=city_f, fill=INK)
    y = line_y + 32
    d.rectangle([x0, y, x1, y + 2], fill=INK)
    y += 8

    # eight cards, 4 x 2
    gap = 8
    card_w = (CW - 3 * gap) / 4
    card_h = 106
    for i, (ctag, chead, csub, color, ic) in enumerate(CARDS):
        col, row = i % 4, i // 4
        bx = x0 + col * (card_w + gap)
        by = y + row * (card_h + gap)
        d.rectangle([bx, by, bx + card_w, by + card_h], outline=INK, width=2)
        d.rectangle([bx, by, bx + card_w, by + 6], fill=color)
        d.text((bx + 9, by + 10), ctag, font=F(SANS_BOLD, 11), fill=color)
        icon(d, ic, bx + card_w - 33, by + 9, 23, color)
        # two balanced headline lines at the largest size that fits
        words = chead.split()
        inner = card_w - 18
        size = 22
        while size > 13:
            hf = F(SERIF_BOLD, size)
            splits = [(" ".join(words[:k]), " ".join(words[k:]))
                      for k in range(1, len(words))]
            best = min(splits, key=lambda p: max(tw(d, p[0], hf), tw(d, p[1], hf)))
            if max(tw(d, best[0], hf), tw(d, best[1], hf)) <= inner:
                break
            size -= 1
        yy = by + 27
        for line in best:
            d.text((bx + 9, yy), line, font=hf, fill=INK)
            yy += 24
        yy = by + 76
        sf = F(SANS_SEMI, 11.5)
        for line in wrap(d, csub, sf, card_w - 18)[:2]:
            d.text((bx + 9, yy), line, font=sf, fill=(40, 40, 40))
            yy += 14
    y += 2 * card_h + gap + 10

    # briefs, two columns
    d.rectangle([x0, y, x1, y + 2], fill=INK)
    y += 7
    d.text((x0, y), "AROUND THE WORLD — 33 MORE STORIES", font=F(SANS_BOLD, 15.5), fill=INK)
    d.text((x1 - tw(d, "42 STORIES IN ALL", F(SANS_BOLD, 15.5)), y), "42 STORIES IN ALL",
           font=F(SANS_BOLD, 15.5), fill=RED)
    y += 24
    col_w = (CW - 24) / 2
    per_col = (len(BRIEFS) + 1) // 2
    row_h = min(14.6, (982 - y) / per_col)
    for idx, (day, head_t, sub_t) in enumerate(BRIEFS):
        col = 0 if idx < per_col else 1
        r = idx if col == 0 else idx - per_col
        bx = x0 + col * (col_w + 24)
        by = y + r * row_h
        df = F(SANS_BOLD, 12)
        d.text((bx, by), day, font=df, fill=DAY_COLOR[day])
        hx = bx + tw(d, "WED ", df) + 2
        avail = col_w - (hx - bx)
        hf = F(SANS_BOLD, 12)
        sf = F(SANS_REG, 12)
        full = f"{head_t} — {sub_t}"
        while tw(d, full, hf) > avail and hf.size > 10:
            hf = F(SANS_BOLD, hf.size - .5)
            sf = F(SANS_REG, sf.size - .5)
        d.text((hx, by), head_t + " — ", font=hf, fill=INK)
        d.text((hx + tw(d, head_t + " — ", hf), by), sub_t, font=sf, fill=(40, 40, 40))
    y += per_col * row_h + 7

    # footer
    d.rectangle([x0, y, x1, y + 3], fill=INK)
    y += 7
    centered(d, cx, y, "World news · Friday 4 December 2026 · 42 stories · 6 continents",
             F(SANS_BOLD, 14))

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
