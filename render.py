#!/usr/bin/env python3
"""Draw the 1024x1024 front page for Friday 4 December 2026.

Everything on the page is drawn with plain shapes and text: a cream sheet,
black ink, brick red, deep navy and mustard accents. The picture is built at
twice its final size and shrunk down so the small type stays crisp.
"""

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor
W = H = 1024

CREAM = (247, 241, 227)
INK = (20, 20, 20)
RED = (179, 58, 43)
NAVY = (29, 58, 110)
MUSTARD = (154, 107, 20)
MUSTARD_FILL = (217, 164, 65)
HAIR = (120, 110, 92)
CARD_BG = (252, 248, 238)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, int(round(size * SS)))


def s(v):
    return int(round(v * SS))


img = Image.new("RGB", (W * SS, H * SS), CREAM)
d = ImageDraw.Draw(img)


def line(x0, y0, x1, y1, fill=INK, width=1):
    d.line([s(x0), s(y0), s(x1), s(y1)], fill=fill, width=max(1, s(width)))


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([s(x0), s(y0), s(x1), s(y1)], fill=fill, outline=outline,
                width=max(1, s(width)))


def text_w(txt, font):
    return d.textlength(txt, font=font) / SS


def draw_text(x, y, txt, font, fill=INK, anchor="la"):
    d.text((s(x), s(y)), txt, font=font, fill=fill, anchor=anchor)


def tracked_width(txt, font, tracking):
    return sum(text_w(ch, font) for ch in txt) + tracking * (len(txt) - 1)


def draw_tracked(cx, y, txt, font, tracking, fill=INK):
    """Draw centred text with extra space between the letters."""
    total = tracked_width(txt, font, tracking)
    x = cx - total / 2
    for ch in txt:
        draw_text(x, y, ch, font, fill)
        x += text_w(ch, font) + tracking


def fit_font(txt, path, start, max_w, floor=10):
    size = start
    while size > floor and text_w(txt, F(path, size)) > max_w:
        size -= 1
    return F(path, size), size


def wrap(txt, font, max_w):
    words, lines, cur = txt.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


MX = 28            # side margin
CW = W - 2 * MX    # content width: 968
CX = W / 2

# ---------------------------------------------------------------- masthead
line(MX, 9, W - MX, 9, INK, 1.5)
date_font, _ = fit_font("FRIDAY 4 DECEMBER 2026", SERIF_B, 76, CW)
draw_text(CX, 13, "FRIDAY 4 DECEMBER 2026", date_font, INK, anchor="ma")
sub_font = F(SANS_B, 22)
sub_w = tracked_width("THE WORLD IN ONE DAY", sub_font, 7)
line(MX, 97, CX - sub_w / 2 - 16, 97, INK, 1.5)
line(CX + sub_w / 2 + 16, 97, W - MX, 97, INK, 1.5)
draw_tracked(CX, 86, "THE WORLD IN ONE DAY", sub_font, 7)
rect(MX, 113, W - MX, 119, fill=INK)
line(MX, 123, W - MX, 123, INK, 1.5)

# ---------------------------------------------------------------- pictograms
def pic_kyiv(x, y, w, h):
    """Chunky rooftops in a row, one burst above them, a missile diving in."""
    import math
    base = y + h
    heights = [0.55, 0.85, 0.65, 0.95, 0.6, 0.8]
    bw = w / (len(heights) * 1.45)
    bx = x
    for i, hf in enumerate(heights):
        bh = h * hf
        rect(bx, base - bh, bx + bw, base, fill=NAVY if i % 2 else INK)
        for wy in range(2):
            for wx in range(2):
                rect(bx + 5 + wx * (bw / 2), base - bh + 6 + wy * 11,
                     bx + 10 + wx * (bw / 2), base - bh + 11 + wy * 11,
                     fill=MUSTARD_FILL)
        bx += bw * 1.45
    cxb, cyb = x + w * 0.7, y + h * 0.24
    star = []
    for i in range(16):
        ang = i * math.pi / 8
        r = h * 0.42 if i % 2 == 0 else h * 0.18
        star.append((s(cxb + r * math.cos(ang)), s(cyb + r * math.sin(ang))))
    d.polygon(star, fill=RED)
    d.ellipse([s(cxb - 5), s(cyb - 5), s(cxb + 5), s(cyb + 5)], fill=MUSTARD_FILL)
    line(x + w * 0.06, y + 1, cxb - 9, cyb - 3, RED, 3.5)
    d.polygon([(s(x + w * 0.06), s(y + 1)), (s(x + w * 0.06 + 13), s(y + 4)),
               (s(x + w * 0.06 + 3), s(y + 12))], fill=RED)


def pic_sarov(x, y, w, h):
    """An atom squeezed to fit its band: three orbit rings round a nucleus.

    Each ring is plotted, measured, then scaled so no point of it can stray
    outside the band it was given.
    """
    import math
    cxb, cyb = x + w / 2, y + h / 2
    rings = []
    for tilt in (0.0, 1.05, 2.1):
        ring = []
        for i in range(65):
            t = i * 2 * math.pi / 64
            ex, ey = math.cos(t), 0.36 * math.sin(t)
            ring.append((ex * math.cos(tilt) - ey * math.sin(tilt),
                         ex * math.sin(tilt) + ey * math.cos(tilt)))
        rings.append(ring)
    gx = max(abs(p[0]) for ring in rings for p in ring) or 1
    gy = max(abs(p[1]) for ring in rings for p in ring) or 1
    atom_w = min(w * 0.52, h * 3.4)
    for ring in rings:
        pts = [(s(cxb + px / gx * atom_w / 2), s(cyb + py / gy * h * 0.47))
               for px, py in ring]
        d.line(pts, fill=NAVY, width=s(3))
    d.ellipse([s(cxb - 8), s(cyb - 8), s(cxb + 8), s(cyb + 8)], fill=RED)
    d.ellipse([s(cxb - 3.5), s(cyb - 3.5), s(cxb + 3.5), s(cyb + 3.5)],
              fill=MUSTARD_FILL)


def pic_flame(x, y, w, h):
    import math
    cxb = x + w / 2
    outer = [(cxb, y), (cxb + w * 0.3, y + h * 0.45), (cxb + w * 0.36, y + h * 0.72),
             (cxb + w * 0.18, y + h), (cxb - w * 0.18, y + h),
             (cxb - w * 0.36, y + h * 0.72), (cxb - w * 0.3, y + h * 0.45)]
    d.polygon([(s(px), s(py)) for px, py in outer], fill=RED)
    inner = [(cxb, y + h * 0.42), (cxb + w * 0.17, y + h * 0.68),
             (cxb + w * 0.1, y + h * 0.92), (cxb - w * 0.1, y + h * 0.92),
             (cxb - w * 0.17, y + h * 0.68)]
    d.polygon([(s(px), s(py)) for px, py in inner], fill=MUSTARD_FILL)
    _ = math  # keep the import honest


def pic_downchart(x, y, w, h):
    line(x + 4, y + 2, x + 4, y + h - 4, INK, 2.5)
    line(x + 4, y + h - 4, x + w - 2, y + h - 4, INK, 2.5)
    pts = [(x + 8, y + h * 0.2), (x + w * 0.38, y + h * 0.42),
           (x + w * 0.62, y + h * 0.34), (x + w * 0.9, y + h * 0.78)]
    d.line([(s(px), s(py)) for px, py in pts], fill=RED, width=s(4))
    d.polygon([(s(x + w * 0.9), s(y + h * 0.78)), (s(x + w * 0.74), s(y + h * 0.72)),
               (s(x + w * 0.86), s(y + h * 0.58))], fill=RED)


def pic_uparrow(x, y, w, h):
    for i, hf in enumerate((0.3, 0.5, 0.72)):
        bx = x + 6 + i * (w / 3)
        rect(bx, y + h * (1 - hf), bx + w / 4.2, y + h - 2,
             fill=NAVY if i < 2 else MUSTARD_FILL)
    line(x + 6, y + h * 0.62, x + w * 0.88, y + h * 0.12, RED, 4)
    d.polygon([(s(x + w * 0.88), s(y + h * 0.12)), (s(x + w * 0.68), s(y + h * 0.14)),
               (s(x + w * 0.84), s(y + h * 0.3))], fill=RED)


def pic_chip(x, y, w, h):
    m = w * 0.2
    rect(x + m, y + h * 0.18, x + w - m, y + h * 0.82, fill=NAVY)
    rect(x + w * 0.38, y + h * 0.36, x + w * 0.62, y + h * 0.64, fill=MUSTARD_FILL)
    for i in range(3):
        px = x + w * (0.32 + i * 0.18)
        line(px, y + 2, px, y + h * 0.18, INK, 3)
        line(px, y + h * 0.82, px, y + h - 2, INK, 3)
        py = y + h * (0.32 + i * 0.18)
        line(x + 2, py, x + m, py, INK, 3)
        line(x + w - m, py, x + w - 2, py, INK, 3)


def pic_ship(x, y, w, h):
    hull = [(x + 4, y + h * 0.55), (x + w - 4, y + h * 0.55),
            (x + w * 0.82, y + h * 0.8), (x + w * 0.2, y + h * 0.8)]
    d.polygon([(s(px), s(py)) for px, py in hull], fill=NAVY)
    rect(x + w * 0.3, y + h * 0.34, x + w * 0.52, y + h * 0.55, fill=RED)
    rect(x + w * 0.56, y + h * 0.42, x + w * 0.72, y + h * 0.55, fill=MUSTARD_FILL)
    for i in range(3):
        wx = x + 6 + i * w * 0.3
        d.arc([s(wx), s(y + h * 0.82), s(wx + w * 0.24), s(y + h * 0.98)],
              0, 180, fill=NAVY, width=s(2.5))
    mx, my = x + w * 0.86, y + h * 0.3
    d.ellipse([s(mx - 6), s(my - 6), s(mx + 6), s(my + 6)], fill=INK)
    for dx, dy in ((0, -11), (0, 11), (-11, 0), (11, 0), (-8, -8), (8, 8)):
        line(mx, my, mx + dx, my + dy, INK, 2.5)


def pic_train(x, y, w, h):
    rect(x + 4, y + h * 0.3, x + w - 4, y + h * 0.66, fill=NAVY)
    rect(x + 4, y + h * 0.3, x + w - 4, y + h * 0.42, fill=RED)
    for i in range(4):
        wx = x + 10 + i * (w / 4.4)
        rect(wx, y + h * 0.46, wx + w / 6.5, y + h * 0.6, fill=MUSTARD_FILL)
    for fx in (0.22, 0.5, 0.78):
        cxb = x + w * fx
        d.ellipse([s(cxb - 6), s(y + h * 0.66), s(cxb + 6), s(y + h * 0.66 + 12)],
                  fill=INK)
    line(x + 2, y + h * 0.92, x + w - 2, y + h * 0.92, INK, 3)
    line(x + w * 0.5, y + h * 0.3, x + w * 0.38, y + h * 0.12, INK, 2.5)
    line(x + w * 0.5, y + h * 0.3, x + w * 0.62, y + h * 0.12, INK, 2.5)
    line(x + w * 0.3, y + h * 0.12, x + w * 0.7, y + h * 0.12, INK, 2.5)


# ---------------------------------------------------------------- co-leads
CO_TOP = 131
CO_W = (CW - 24) / 2
line(CX, CO_TOP + 2, CX, CO_TOP + 170, HAIR, 1.5)

coleads = [
    dict(tag="EUROPE · WAR", tag_c=RED, head="KYIV HIT AGAIN",
         sub="Ballistic missiles kill 2, wound 17 — hours after a day of mourning for 13",
         fact="Six homes hit in the Dniprovskyi district", pic=pic_kyiv),
    dict(tag="EUROPE · RUSSIA", tag_c=NAVY, head="BLAST AT NUCLEAR CITY",
         sub="5 dead at Sarov weapons centre — Russia says no radiation leak",
         fact="Arzamas-16, heart of Russia's weapons programme", pic=pic_sarov),
]

for i, co in enumerate(coleads):
    x = MX + i * (CO_W + 24)
    y = CO_TOP
    draw_text(x, y, co["tag"], F(SANS_B, 19), co["tag_c"])
    hf, _ = fit_font(co["head"], SERIF_B, 40, CO_W, floor=32)
    draw_text(x, y + 23, co["head"], hf, INK)
    co["pic"](x + 6, y + 68, CO_W - 12, 50)
    sub_lines = wrap(co["sub"], F(SANS, 21), CO_W)
    for j, ln in enumerate(sub_lines[:2]):
        draw_text(x, y + 122 + j * 22, ln, F(SANS, 21), INK)
    draw_text(x, y + 168, co["fact"], F(SANS_I, 18), (70, 62, 48))

# ---------------------------------------------------------------- number strip
ST_TOP = 322
line(MX, ST_TOP, W - MX, ST_TOP, INK, 2.5)
cells = [("62", "PAPUA DEAD", RED), ("-6,000", "US JOBS", NAVY),
         ("41.7°C", "SYDNEY", RED), ("-5.01%", "KOSPI", NAVY),
         ("6.00%", "INDIA RATE", MUSTARD), ("-2.37%", "NASDAQ", RED)]
cell_w = CW / 6
for i, (num, lab, col) in enumerate(cells):
    cxb = MX + cell_w * (i + 0.5)
    if i:
        line(MX + cell_w * i, ST_TOP + 5, MX + cell_w * i, ST_TOP + 47, HAIR, 1)
    nf, _ = fit_font(num, SANS_B, 32, cell_w - 10, floor=22)
    draw_text(cxb, ST_TOP + 5, num, nf, col, anchor="ma")
    draw_text(cxb, ST_TOP + 39, lab, F(SANS_B, 15), INK, anchor="ma")
line(MX, ST_TOP + 57, W - MX, ST_TOP + 57, INK, 2.5)

# ---------------------------------------------------------------- cards
CARDS = [
    ("OCEANIA", RED, "PAPUA RIOTS KILL 62", "69 hurt, 11,000 flee their homes", pic_flame),
    ("AMERICAS", NAVY, "AMERICA SHEDS JOBS", "Payrolls fall 6,000; jobless 4.0%", pic_downchart),
    ("ASIA", MUSTARD, "INDIA HIKES RATES", "Central bank lifts rate to 6.00%", pic_uparrow),
    ("AMERICAS · TECH", NAVY, "CHIPS BREAK GROUND", "TSMC adds $100B in Arizona", pic_chip),
    ("MIDDLE EAST", RED, "HORMUZ MINE CLAIM", "Iran says tanker struck a mine", pic_ship),
    ("ASIA", MUSTARD, "KIM HOME AT DAWN", "Back from first China state visit", pic_train),
]
CARD_TOP = 387
CARD_W = (CW - 16) / 3
CARD_H = 94
for i, (tag, col, head, sub, pic) in enumerate(CARDS):
    cx0 = MX + (i % 3) * (CARD_W + 8)
    cy0 = CARD_TOP + (i // 3) * (CARD_H + 8)
    rect(cx0, cy0, cx0 + CARD_W, cy0 + CARD_H, fill=CARD_BG, outline=HAIR, width=1.2)
    rect(cx0, cy0, cx0 + CARD_W, cy0 + 6, fill=col)
    draw_text(cx0 + 10, cy0 + 9, tag, F(SANS_B, 15), col)
    hf, _ = fit_font(head, SERIF_B, 27, CARD_W - 18, floor=20)
    draw_text(cx0 + 10, cy0 + 26, head, hf, INK)
    sub_lines = wrap(sub, F(SANS, 18), CARD_W - 74)
    for j, ln in enumerate(sub_lines[:2]):
        draw_text(cx0 + 10, cy0 + 57 + j * 19, ln, F(SANS, 18), (45, 42, 36))
    pic(cx0 + CARD_W - 58, cy0 + 53, 48, 38)

# ---------------------------------------------------------------- briefs
BRIEFS = [
    ("BOLTON JAILED", "6 months over classified diaries"),
    ("WALL STREET SINKS", "Nvidia -7.8% drags Nasdaq down"),
    ("F1: NORRIS TOPS", "Abu Dhabi practice; $10M fight for third"),
    ("CHESS: SINDAROV HELD", "game 9 drawn, leads 5.5-3.5"),
    ("SEC SUES CHESS CHIEF", "$4B IPO fraud alleged; firm denies it"),
    ("LEBANON 'DAY OF RAGE'", "Hezbollah rallies nationwide"),
    ("PUTIN TO SKIP G20", "Lavrov leads Russia in Florida"),
    ("LAGARDE TO LEAD DAVOS", "elected World Economic Forum chair"),
    ("MADAGASCAR WARRANT", "ex-president wanted over terror financing"),
    ("WALTZ NAMED", "Trump picks press secretary"),
    ("ISRAEL STRIKES", "armed suspects hit in south Syria, army says"),
    ("SYDNEY SWELTERS", "41.7°C scorcher grips the city"),
    ("EL NIÑO RECORD", "strongest since 1950, UN says"),
    ("WOOLWORTHS BREACH", "14 million customer records exposed"),
]

BH_TOP = 586
bh_font = F(SANS_B, 20)
bh_w = tracked_width("THE BRIEFS", bh_font, 6)
line(MX, BH_TOP + 11, CX - bh_w / 2 - 14, BH_TOP + 11, INK, 2)
line(CX + bh_w / 2 + 14, BH_TOP + 11, W - MX, BH_TOP + 11, INK, 2)
draw_tracked(CX, BH_TOP, "THE BRIEFS", bh_font, 6, INK)

BR_TOP = BH_TOP + 28
BR_PITCH = 54
BR_COL_W = (CW - 24) / 2
line(CX, BR_TOP + 2, CX, BR_TOP + 7 * BR_PITCH - 6, HAIR, 1)

lead_font = F(SANS_B, 26)
rest_font = F(SANS, 26)


def brief_lines(lead, rest, max_w):
    """Wrap one brief: bold lead-in words first, then the plain remainder."""
    tokens = [(w, lead_font) for w in lead.split()]
    tokens.append(("—", rest_font))
    tokens += [(w, rest_font) for w in rest.split()]
    lines, cur = [], []
    space_w = text_w(" ", rest_font)

    def line_w(toks):
        return sum(text_w(t, f) for t, f in toks) + space_w * (len(toks) - 1)

    for tok in tokens:
        if cur and line_w(cur + [tok]) > max_w:
            lines.append(cur)
            cur = [tok]
        else:
            cur.append(tok)
    if cur:
        lines.append(cur)
    return lines


for i, (lead, rest) in enumerate(BRIEFS):
    col = 0 if i < 7 else 1
    row = i % 7
    x = MX + col * (BR_COL_W + 24)
    y = BR_TOP + row * BR_PITCH
    if row:
        line(x, y - 5, x + BR_COL_W, y - 5, (205, 196, 172), 1)
    rect(x, y + 9, x + 5, y + 14, fill=RED if i % 2 == 0 else NAVY)
    lines = brief_lines(lead, rest, BR_COL_W - 14)
    for j, toks in enumerate(lines[:2]):
        tx = x + 14
        for tok, fnt in toks:
            draw_text(tx, y + j * 27, tok, fnt, INK)
            tx += text_w(tok, fnt) + text_w(" ", rest_font)

# ---------------------------------------------------------------- footer
line(MX, 998, W - MX, 998, INK, 2)
draw_text(CX, 1002,
          "Friday 4 December 2026 · 22 stories · six continents · every story reported Friday",
          F(SANS_B, 17), INK, anchor="ma")

out = img.resize((W, H), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("entry.png written")
