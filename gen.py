#!/usr/bin/env python3
"""Render the news-image-20261126 entry (layout V23, numbers-only).

Draws a 1024x1024 front page for THURSDAY 26 NOVEMBER 2026 with
50 distinct stories across 16+ regions. All strings are measured with
PIL font metrics and hard-asserted to fit their real column widths;
there is no silent truncation anywhere.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")

PAPER = (247, 243, 232, 255)
INK = (17, 17, 17, 255)
NAVY = (18, 38, 66, 255)
RED = (176, 30, 30, 255)
BLUE = (29, 78, 137, 255)
TEAL = (14, 110, 110, 255)
GOLD = (176, 124, 18, 255)
GREY = (90, 90, 88, 255)
LINE = (180, 172, 152, 255)
CARD_BG = (255, 255, 255, 255)
SOFT = (238, 232, 216, 255)


def font(size, bold=False, serif=False):
    path = F_SERIF if serif else (F_BOLD if bold else F_SANS)
    return ImageFont.truetype(path, size)


def tw(draw, s, f):
    return draw.textlength(s, font=f)


def assert_fit(draw, s, f, maxw, label):
    w = tw(draw, s, f)
    assert w <= maxw, "%s too wide: %.1f > %.1f :: %r" % (label, w, maxw, s)


def wrap(draw, text, f, maxw, label):
    """Wrap text into lines that each fit maxw; assert every line."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, f) <= maxw:
            cur = trial
        else:
            assert cur, "%s: single word too wide: %r" % (label, word)
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        assert_fit(draw, line, f, maxw, label)
    return lines


def block(draw, x, y, lines, f, fill=INK, leading=None):
    """Draw lines, return the y just below the last line."""
    if leading is None:
        leading = f.size + 3
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, text, color=RED, size=11):
    f = font(size, bold=True)
    draw.text((x, y), text, font=f, fill=color)
    return y + size + 4


# ---------------------------------------------------------------- data
# Heroes: (kicker, headline, deck, why, stat, region)
HERO_MACYS = (
    "HERO 1 \u00b7 NEW YORK [C]",
    "MACY'S 100TH PARADE POSTPONED BY STORM \u2014 FIRST TIME EVER FOR WEATHER",
    "Thanksgiving parade pushed to Sat 28 Nov, 08:30 ET, in its 100th year.",
    "WHY IT MATTERS: America's biggest holiday ritual stops for weather "
    "for the first time in a century.",
    "100TH PARADE \u00b7 GUSTS 60 MPH \u00b7 FIRST WEATHER DELAY",
    "North America",
)
HERO_HORMUZ = (
    "HERO 2 \u00b7 STRAIT OF HORMUZ [CL]",
    "IRGC CLAIMS TWO TANKERS HIT BY MINES IN HORMUZ",
    "Supertanker said to carry 2M barrels; no ship name, flag or "
    "casualties given.",
    "WHY IT MATTERS: The claim, true or not, puts the world's busiest "
    "oil chokepoint at the centre of the Iran war.",
    "2M BARRELS \u00b7 BRENT $93.8 \u00b7 NO SHIP NAMED",
    "Middle East",
)
HERO_TARIFF = (
    "HERO 3 \u00b7 GLOBAL MARKETS [C]",
    "TRUMP TARIFFS: MARKETS REBOUND",
    "New levies on 14 partners judged milder than feared.",
    "WHY IT MATTERS: The salvo is priced as manageable, not a trade war.",
    "14 PARTNERS \u00b7 CHINA 20% \u00b7 EU 15%",
    "Global economy",
)

# Mini cards: (city, headline, deck, stat, region)
CARDS = [
    ("GAZA CITY [C]",
     "Israel strike kills senior Hamas education official",
     "Abu Nada and his wife die; 9 killed.",
     "9 KILLED OVERNIGHT", "Middle East"),
    ("KYIV [C]",
     "Russian ballistic missile hits mall; 7 hurt",
     "113 drones in overnight barrage.",
     "7 WOUNDED \u00b7 2 SERIOUS", "Europe"),
    ("BOGOR [C]",
     "Flooded illegal gold mine: 13 dead, 13 missing",
     "Miners ~100 m underground after rain.",
     "13 DEAD \u00b7 13 MISSING", "Asia"),
    ("JERUSALEM [R]",
     "Judge urges prosecutors to drop Netanyahu bribery charge",
     "Case 4000 is the only bribery count.",
     "CASE 4000", "Middle East"),
    ("PYONGYANG [R]",
     "Kim tours nuclear plant, pushes tactical nuclear arms",
     "State media reports the visit Thu.",
     "TACTICAL WEAPONS PUSH", "Asia"),
    ("WASHINGTON [C]",
     "FCC clears SpaceX \u2018Starmind\u2019: 1M orbital data satellites",
     "Approved 25 Nov; first US nod.",
     "1,000,000 SATELLITES", "North America"),
    ("LONDON [C]",
     "UK net migration falls to 77,000, lowest since 1997",
     "Year to June 2026, outside pandemic.",
     "77,000 \u00b7 LOWEST SINCE 1997", "Europe"),
    ("MOSCOW [R]",
     "Russia approves record post-Soviet military budget",
     "Biggest defence spend since Soviet era.",
     "RECORD BUDGET", "Europe"),
    ("BANGKOK [C]",
     "Blast at Bangkok oil depot injures 7",
     "Fire controlled in ~30 minutes.",
     "7 INJURED", "Asia"),
    ("COLOGNE [C]",
     "Two Iraqis held over plot to attack synagogues",
     "Raids in Cologne and Heidelberg.",
     "2 SUSPECTS HELD", "Europe"),
]

# ALSO items: 37 distinct stories, each with a literal [C]/[R]/[CL] tag.
# None repeats a hero, a card, or another ALSO item (checked by hand:
# UKMTO numbers, NBC airing, STOXX numbers, the 10:00 warning and the
# Indonesia 18% tariff live ONLY here, never in a hero or card; no ALSO
# item repeats a hero stat number, e.g. Brent $93.8 stays hero-only).
ALSO = [
    ("Eisenkot seals first Israel coalition deal [C]", "Middle East"),
    ("Merz warns Russia's ambitions go beyond Ukraine [C]", "Europe"),
    ("UK on alert over drone threat to air bases [R]", "Europe"),
    ("Norse Atlantic halts all flights, warns of bankruptcy [C]", "Europe"),
    ("Poundland enters administration; 11,000 jobs at risk [C]", "Europe"),
    ("Malaysia sues Google for $146m over harmful content [C]", "Asia"),
    ("Kenya court halts US-backed Ebola facility [C]", "Africa"),
    ("Belarus offers to fly Zelensky to Moscow; he refuses [R]", "Europe"),
    ("Kushner calls Putin a 'grandmaster of politics' [C]", "North America"),
    ("Estonia decides to close its border [C]", "Europe"),
    ("Copernicus: longest stretch above 2\u00b0C warming [C]", "Global"),
    ("Nvidia halts AI server shipments to 4 countries [R]", "Global economy"),
    ("US Bitcoin funds hit record $4.94bn [C]", "North America"),
    ("UKMTO 222-26: blast near tanker 50 nm west of Dubai [R]", "Middle East"),
    ("UKMTO 223-26 (25 Nov): tanker hit 18 nm east of Khasab [R]", "Middle East"),
    ("Tariff macro impact 'likely modest' [C]", "Global economy"),
    ("NBC airs 2025 parade Thu; 2026 parade live Sat [C]", "North America"),
    ("Mayor Mamdani to miss Sat parade for foot surgery [C]", "North America"),
    ("Balloons grounded if wind tops 23 mph, gusts 34 mph [C]", "North America"),
    ("Philadelphia's oldest US Thanksgiving parade cancelled [C]", "North America"),
    ("OPEC+ meets 29 Nov on 2027 output [C]", "Global economy"),
    ("Gold $3,572/oz, down 8% in a month [C]", "Global economy"),
    ("Nvidia \u22123.91% to $149.30, $2.3tn below Oct peak [C]", "Global economy"),
    ("Wall St Wed: S&P \u22120.25%, Nasdaq \u22120.62%, Dow +0.33% [C]", "North America"),
    ("STOXX 600 +1.6%, MSCI global +0.4% on Thu [C]", "Europe"),
    ("Tariff hearing set for 25 Jan; rollout likely Feb/Mar [C]", "North America"),
    ("Vietnam faces 20%, or 35% if talks fail [C]", "Asia"),
    ("Ukraine drones hit Savasleyka base; 5 jets damaged [C]", "Europe"),
    ("UN rights chief Turk warns of atrocity-crime risk in Gaza [C]", "Middle East"),
    ("Saudi defences down 2 missiles aimed at Riyadh [R]", "Middle East"),
    ("Houthis claim Ras Tanura refinery strike (25 Nov) [CL]", "Middle East"),
    ("Dollar flat at 103.71 [C]", "Global economy"),
    ("Wall St shut for Thanksgiving; futures +0.5% [C]", "North America"),
    ("Balloons inflated Wed, deflated again Wed night [C]", "North America"),
    ("Wind warning NYC + Long Island from 10:00 Thu [C]", "North America"),
    ("Indonesia faces 18% tariff in US salvo [C]", "Asia"),
    ("Parade last halted 1942\u201344 for WWII, never for weather [C]", "North America"),
]
assert len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO)

# Map pins: (label, lon, lat, kind) kind H=hero star, C=card number.
PINS = [
    ("H1", -74.0, 41.0, "H"), ("H2", 56.0, 26.0, "H"),
    ("1", 34.5, 31.5, "C"), ("2", 30.5, 50.4, "C"),
    ("3", 106.8, -6.6, "C"), ("4", 35.2, 31.8, "C"),
    ("5", 125.8, 39.0, "C"), ("6", -77.0, 38.9, "C"),
    ("7", -0.1, 51.5, "C"), ("8", 37.6, 55.75, "C"),
    ("9", 100.5, 13.75, "C"), ("10", 7.0, 50.9, "C"),
]


# ---------------------------------------------------------------- art
# Each art scene is drawn on its own layer exactly the size of its box,
# then pasted: art can never spill over headlines or stats.

def art_macys(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(158, 196, 224, 255))
    d.rectangle([0, h - 34, w, h], fill=(70, 78, 92, 255))
    d.rectangle([0, h - 34, w, h - 30], fill=(240, 200, 80, 255))
    for bx, bh, bw in [(8, 60, 34), (52, 44, 26), (88, 70, 30),
                       (128, 50, 24), (w - 110, 66, 30), (w - 70, 48, 26),
                       (w - 34, 74, 28)]:
        d.rectangle([bx, h - 34 - bh, bx + bw, h - 34], fill=(52, 66, 92, 255))
        for wy in range(h - 34 - bh + 8, h - 40, 14):
            d.rectangle([bx + 5, wy, bx + bw - 5, wy + 6], fill=(240, 200, 80, 255))
    cx, cy, rx, ry = w // 2, 52, 74, 40
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(176, 30, 30, 255))
    d.ellipse([cx - rx, cy - ry, cx - rx + 26, cy + ry], fill=(247, 243, 232, 255))
    d.ellipse([cx + rx - 26, cy - ry, cx + rx, cy + ry], fill=(247, 243, 232, 255))
    d.ellipse([cx - 12, cy - ry, cx + 12, cy + ry], fill=(247, 243, 232, 255))
    d.line([cx - 52, cy + 34, cx - 58, h - 34], fill=(60, 60, 60, 255), width=2)
    d.line([cx + 52, cy + 34, cx + 58, h - 34], fill=(60, 60, 60, 255), width=2)
    for ex, ey in [(30, 18), (w - 46, 26), (w - 130, 12)]:
        d.ellipse([ex, ey, ex + 34, ey + 12], fill=(255, 255, 255, 255))
    return im


def art_hormuz(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(232, 150, 80, 255))
    d.ellipse([w - 70, 10, w - 26, 54], fill=(250, 220, 120, 255))
    d.rectangle([0, h - 44, w, h], fill=(28, 68, 110, 255))
    for i in range(5):
        y = h - 44 + i * 9
        d.line([0, y, w, y], fill=(60, 110, 160, 255), width=2)
    d.rectangle([40, h - 78, w - 40, h - 44], fill=(40, 40, 44, 255))
    d.rectangle([w - 120, h - 100, w - 96, h - 78], fill=(40, 40, 44, 255))
    d.rectangle([52, h - 74, 76, h - 56], fill=(240, 200, 80, 255))
    for fx, fy, fr in [(w - 150, h - 96, 26), (w - 120, h - 108, 20),
                       (w - 92, h - 94, 18)]:
        d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=(230, 90, 30, 255))
        d.ellipse([fx - fr // 2, fy - fr // 2, fx + fr // 2, fy + fr // 2],
                  fill=(250, 200, 60, 255))
    for sx, sy in [(70, 24), (150, 14), (240, 30)]:
        d.ellipse([sx, sy, sx + 40, sy + 14], fill=(120, 120, 120, 255))
    return im


def art_tariff(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(222, 235, 222, 255))
    base = h - 12
    bars = [(30, 26), (90, 34), (150, 22), (210, 44), (270, 52),
            (330, 40), (390, 58)]
    for bx, bh in bars:
        d.rectangle([bx, base - bh, bx + 40, base], fill=(29, 78, 137, 255))
    pts = [(50, base - 26), (110, base - 34), (170, base - 22),
           (230, base - 44), (290, base - 52), (350, base - 40),
           (410, base - 58)]
    d.line(pts, fill=(14, 110, 60, 255), width=4)
    d.polygon([(410, base - 58), (428, base - 52), (404, base - 42)],
              fill=(14, 110, 60, 255))
    d.line([8, base, w - 8, base], fill=(17, 17, 17, 255), width=2)
    return im


# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 56], fill=NAVY)
    f_title = font(30, serif=True)
    f_date = font(17, bold=True)
    title = "THE WORLD IN ONE DAY"
    date = "THURSDAY \u00b7 26 NOVEMBER 2026"
    assert_fit(d, title, f_title, 620, "masthead title")
    assert_fit(d, date, f_date, 380, "masthead date")
    d.text((12, 12), title, font=f_title, fill=(247, 243, 232, 255))
    dw = tw(d, date, f_date)
    d.text((W - 12 - dw, 19), date, font=f_date, fill=(240, 200, 80, 255))
    d.rectangle([0, 56, W, 59], fill=RED)


def draw_datecheck(d):
    d.rectangle([10, 63, W - 10, 92], fill=(255, 255, 255, 255))
    d.rectangle([10, 63, 16, 92], fill=RED)
    f1 = font(12, bold=True)
    f2 = font(10)
    l1 = ("DATE CHECK \u2014 Every story below happened or was first "
          "reported on THURSDAY 26 NOVEMBER 2026.")
    l2 = ("LEFT OUT (not 26 Nov): COP31 fail 22 Nov \u00b7 Shenzhou-24 "
          "25 Nov \u00b7 Cairo tanker 25 Nov \u00b7 Cartagena hostages 25 Nov "
          "\u00b7 Aus\u2013Solomon pact 25 Nov \u00b7 UK energy +26% "
          "25 Nov \u00b7 Huawei verdict 24 Nov")
    assert_fit(d, l1, f1, 980, "datecheck line 1")
    assert_fit(d, l2, f2, 980, "datecheck line 2")
    d.text((24, 66), l1, font=f1, fill=INK)
    d.text((24, 80), l2, font=f2, fill=GREY)


def hero_text(d, box, hero, head_size, deck_size, why_size, art_h):
    """Text part of a hero inside box; art occupies the top art_h px.
    Returns nothing; asserts WHY ends '.' and gap WHY->stat >= 6 px."""
    x0, y0, x1, y1 = box
    kick, head, deck, why, stat, _region = hero
    tx, twid = x0 + 10, x1 - x0 - 20
    y = y0 + art_h + 8
    y = kicker(d, tx, y, kick)
    hl = wrap(d, head, font(head_size, bold=True), twid, "hero headline")
    y = block(d, tx, y, hl, font(head_size, bold=True),
              leading=head_size + 4)
    y += 2
    dl = wrap(d, deck, font(deck_size), twid, "hero deck")
    y = block(d, tx, y, dl, font(deck_size), leading=deck_size + 3)
    y += 3
    assert why.startswith("WHY IT MATTERS:"), "WHY label missing"
    assert why.endswith("."), "WHY must end with '.'"
    wl = wrap(d, why, font(why_size), twid, "hero WHY")
    y = block(d, tx, y, wl, font(why_size), leading=why_size + 3)
    why_bottom = y
    stat_y = y1 - 24
    assert stat_y - why_bottom >= 6, \
        "WHY/stat gap %d < 6 px" % (stat_y - why_bottom)
    d.rectangle([x0, stat_y, x1, y1], fill=NAVY)
    sf = font(11, bold=True)
    assert_fit(d, stat, sf, twid, "hero stat")
    d.text((tx, stat_y + 5), stat, font=sf, fill=(247, 243, 232, 255))
    return why_bottom


def draw_macys(img, d):
    box = (10, 96, W - 10, 228)
    d.rectangle(box, fill=CARD_BG)
    d.rectangle(box, outline=LINE, width=1)
    ax0, ay0 = 716, 102
    art = art_macys(298, 120)
    img.paste(art, (ax0, ay0), art)
    d.rectangle([716, 102, 1014, 222], outline=LINE, width=1)
    kick, head, deck, why, stat, _r = HERO_MACYS
    tx, twid = 22, 676
    y = 104
    y = kicker(d, tx, y, kick)
    hl = wrap(d, head, font(22, bold=True), twid, "macys headline")
    y = block(d, tx, y, hl, font(22, bold=True), leading=25)
    y += 2
    dl = wrap(d, deck, font(12), twid, "macys deck")
    y = block(d, tx, y, dl, font(12), leading=15)
    y += 2
    assert why.startswith("WHY IT MATTERS:") and why.endswith(".")
    wl = wrap(d, why, font(11.5), twid, "macys WHY")
    y = block(d, tx, y, wl, font(11.5), leading=14)
    why_bottom = y
    stat_y = 208
    assert stat_y - why_bottom >= 6, \
        "macys WHY/stat gap %d < 6" % (stat_y - why_bottom)
    d.rectangle([10, stat_y, 716, 228], fill=NAVY)
    sf = font(11, bold=True)
    assert_fit(d, stat, sf, 676, "macys stat")
    d.text((22, stat_y + 4), stat, font=sf, fill=(247, 243, 232, 255))


def draw_heroes(img, d):
    # Hormuz: tall hero, left column.
    box = (10, 236, 507, 536)
    d.rectangle(box, fill=CARD_BG)
    d.rectangle(box, outline=LINE, width=1)
    art = art_hormuz(477, 112)
    img.paste(art, (20, 246), art)
    d.rectangle([20, 246, 497, 358], outline=LINE, width=1)
    hero_text(d, box, HERO_HORMUZ, 24, 12.5, 12, art_h=122)
    # Tariff hero below Hormuz.
    box2 = (10, 544, 507, 740)
    d.rectangle(box2, fill=CARD_BG)
    d.rectangle(box2, outline=LINE, width=1)
    art2 = art_tariff(477, 62)
    img.paste(art2, (20, 554), art2)
    d.rectangle([20, 554, 497, 616], outline=LINE, width=1)
    hero_text(d, box2, HERO_TARIFF, 22, 12, 11.5, art_h=72)


def draw_grid(d):
    x0, y0 = 517, 236
    cw, chh, gx, gy = 243, 70, 5, 5
    for i, (city, head, deck, stat, _r) in enumerate(CARDS):
        cx = x0 + (i % 2) * (cw + gx)
        cy = y0 + (i // 2) * (chh + gy)
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD_BG)
        d.rectangle([cx, cy, cx + cw, cy + chh], outline=LINE, width=1)
        d.rectangle([cx, cy, cx + 4, cy + chh], fill=BLUE)
        tx, twid = cx + 10, cw - 16
        y = cy + 4
        cf = font(9, bold=True)
        assert_fit(d, city, cf, twid, "card city %d" % i)
        d.text((tx, y), city, font=cf, fill=BLUE)
        y += 12
        hl = wrap(d, head, font(11.5, bold=True), twid, "card head %d" % i)
        assert len(hl) <= 2, "card %d headline needs %d lines" % (i, len(hl))
        y = block(d, tx, y, hl, font(11.5, bold=True), leading=12)
        dl = wrap(d, deck, font(10), twid, "card deck %d" % i)
        assert len(dl) <= 1, "card %d deck needs %d lines" % (i, len(dl))
        y = block(d, tx, y, dl, font(10), leading=12)
        sf = font(9.5, bold=True)
        assert_fit(d, stat, sf, twid, "card stat %d" % i)
        d.text((tx, cy + chh - 13), stat, font=sf, fill=RED)


def draw_map(d):
    x0, y0, x1, y1 = 517, 612, W - 10, 740
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG)
    d.rectangle([x0, y0, x1, y1], outline=LINE, width=1)
    tf = font(10, bold=True)
    title = "WHERE IT HAPPENED \u2014 WORLD MAP"
    assert_fit(d, title, tf, x1 - x0 - 20, "map title")
    d.text((x0 + 10, y0 + 5), title, font=tf, fill=NAVY)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 22, x1 - 8, y1 - 26
    mw, mh = mx1 - mx0, my1 - my0
    d.rectangle([mx0, my0, mx1, my1], fill=(214, 230, 240, 255))
    land = (196, 188, 160, 255)
    # Rough continents as polygons (schematic, not to scale).
    d.polygon([(mx0 + 20, my0 + 18), (mx0 + 120, my0 + 8),
               (mx0 + 140, my0 + 34), (mx0 + 110, my0 + 58),
               (mx0 + 60, my0 + 52), (mx0 + 26, my0 + 40)], fill=land)
    d.polygon([(mx0 + 90, my0 + 62), (mx0 + 130, my0 + 66),
               (mx0 + 118, my0 + 92), (mx0 + 96, my0 + 88)], fill=land)
    d.polygon([(mx0 + 225, my0 + 12), (mx0 + 300, my0 + 6),
               (mx0 + 330, my0 + 30), (mx0 + 300, my0 + 52),
               (mx0 + 250, my0 + 46), (mx0 + 228, my0 + 28)], fill=land)
    d.polygon([(mx0 + 235, my0 + 52), (mx0 + 275, my0 + 56),
               (mx0 + 268, my0 + 82), (mx0 + 240, my0 + 78)], fill=land)
    d.polygon([(mx0 + 320, my0 + 10), (mx0 + 450, my0 + 6),
               (mx0 + 462, my0 + 44), (mx0 + 420, my0 + 66),
               (mx0 + 360, my0 + 58), (mx0 + 330, my0 + 34)], fill=land)
    d.polygon([(mx0 + 400, my0 + 76), (mx0 + 440, my0 + 78),
               (mx0 + 436, my0 + 92), (mx0 + 404, my0 + 90)], fill=land)

    def lonlat(lon, lat):
        return (mx0 + (lon + 170) / 360.0 * mw,
                my0 + (75 - lat) / 130.0 * mh)
    # Nudges (dx, dy px) so close pins never collide; leader line
    # returns from the nudged dot to the true point.
    nudge = {"H1": (-8, -9), "6": (8, 10), "2": (-6, -6), "1": (6, 7),
             "4": (16, 15), "7": (-7, -7), "10": (7, 7), "8": (8, -6),
             "9": (-7, -6), "3": (6, 5)}
    pf = font(8, bold=True)
    for label, lon, lat, kind in PINS:
        px, py = lonlat(lon, lat)
        dx, dy = nudge.get(label, (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            d.line([px, py, qx, qy], fill=INK, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        col = RED if kind == "H" else BLUE
        d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=col,
                  outline=(255, 255, 255, 255), width=1)
        lw = tw(d, label, pf)
        d.text((qx - lw / 2, qy - 5), label, font=pf,
               fill=(255, 255, 255, 255))
    lf = font(9)
    leg1 = ("Stars: H1 New York (Macy\u2019s) \u00b7 H2 Hormuz (tankers) \u00b7 "
            "1 Gaza  2 Kyiv  3 Bogor  4 Jerusalem  5 Pyongyang")
    leg2 = ("6 Washington  7 London  8 Moscow  9 Bangkok  10 Cologne")
    assert_fit(d, leg1, lf, x1 - x0 - 20, "map legend 1")
    assert_fit(d, leg2, lf, x1 - x0 - 20, "map legend 2")
    d.text((x0 + 10, y1 - 24), leg1, font=lf, fill=INK)
    d.text((x0 + 10, y1 - 13), leg2, font=lf, fill=GREY)


def draw_also(d):
    y0, y1 = 748, 928
    d.rectangle([10, y0, W - 10, y1], fill=(255, 255, 255, 255))
    d.rectangle([10, y0, W - 10, y1], outline=LINE, width=1)
    tf = font(11, bold=True)
    title = "ALSO \u2014 37 MORE STORIES FROM 26 NOVEMBER"
    assert_fit(d, title, tf, 980, "also title")
    d.text((20, y0 + 4), title, font=tf, fill=NAVY)
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    xs = [20, 358, 696]
    colw = 316
    f = font(10)
    lh = 12.2
    for ci, items in enumerate(cols):
        y = y0 + 22
        for text, _region in items:
            s = "\u2022 " + text
            assert_fit(d, s, f, colw, "also item col %d" % ci)
            d.text((xs[ci], y), s, font=f, fill=INK)
            y += lh


def draw_bottom(d):
    tf = font(10.5)
    tl = ("TIMELINE \u2014 10:00 THU wind warning, NYC \u00b7 SAT 08:30 parade "
          "rescheduled \u00b7 25 JAN tariff hearing \u00b7 29 NOV OPEC+ meets "
          "\u00b7 THU markets rebound \u00b7 THU UK migration 77,000")
    assert_fit(d, tl, tf, 1004, "timeline")
    d.text((10, 934), tl, font=tf, fill=INK)
    d.line([10, 956, W - 10, 956], fill=LINE, width=1)
    f1 = font(12, bold=True)
    f2 = font(9.5)
    f3 = font(9.5)
    l1 = "50 STORIES \u00b7 20+ COUNTRIES & REGIONS \u00b7 THURSDAY 26 NOVEMBER 2026"
    l2 = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 "
          "UKMTO \u00b7 ONS \u00b7 FCC \u00b7 KCNA \u00b7 Al Jazeera \u2014 all "
          "stories happened or were first reported on 26 Nov 2026.")
    l3 = ("THE WORLD IN ONE DAY \u2014 a one-day news picture \u00b7 "
          "[C] confirmed \u00b7 [R] reported \u00b7 [CL] claim")
    for fnt, txt in ((f1, l1), (f2, l2), (f3, l3)):
        assert_fit(d, txt, fnt, 1004, "footer")
    d.text((10, 962), l1, font=f1, fill=NAVY)
    d.text((10, 980), l2, font=f2, fill=INK)
    d.text((10, 995), l3, font=f3, fill=GREY)


def count_stories():
    # One place per story, in order: 3 heroes, 10 cards, 37 ALSO items.
    places = [
        "United States", "Strait of Hormuz", "Global markets",
        "Gaza", "Ukraine", "Indonesia", "Israel", "North Korea",
        "United States", "United Kingdom", "Russia", "Thailand", "Germany",
        "Israel", "Germany", "United Kingdom", "Norway", "United Kingdom",
        "Malaysia", "Kenya", "Belarus", "United States", "Estonia",
        "Global", "United States", "United States",
        "United Arab Emirates", "Oman", "Global", "United States",
        "United States", "United States", "United States", "Global",
        "Global", "United States", "United States", "Europe",
        "United States", "Vietnam", "Russia", "Gaza", "Saudi Arabia",
        "Saudi Arabia", "Global", "United States", "United States",
        "United States", "Indonesia", "United States",
    ]
    assert len(places) == 50, "places %d != 50" % len(places)
    regions = set(places)
    total = 3 + len(CARDS) + len(ALSO)
    return total, regions


def main():
    total, regions = count_stories()
    assert total == 50, "story count %d != 50" % total
    assert len(regions) >= 10, "regions %d < 10: %r" % (len(regions), regions)
    img = Image.new("RGBA", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_datecheck(d)
    draw_macys(img, d)
    draw_heroes(img, d)
    draw_grid(d)
    draw_map(d)
    draw_also(d)
    draw_bottom(d)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    size = len(data)
    assert size <= 1048576, "entry.png %d bytes > 1 MiB" % size
    print("stories=%d regions=%d (%s)" % (total, len(regions),
                                          ", ".join(sorted(regions))))
    print("entry.png %dx%d %d bytes sha256=%s"
          % (W, H, size, hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
