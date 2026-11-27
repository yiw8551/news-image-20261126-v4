#!/usr/bin/env python3
"""Render the 26 Nov 2026 world-news-in-one-image entry (v4).

Pure standard library. Draws a 1024x1024 newspaper front page with a
5x7 bitmap font, then writes entry.png next to this file.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 glyphs, written as 7 rows of 5 characters ('#' = ink).
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    '\u00b0': ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u00d7': ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
    '\u2192': ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
    '\u2019': ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return sum((6 if ch != ' ' else 6) * scale for ch in text) - scale


def wrap_text(text, max_w, scale):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = color * (x1 - x0)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self._set(xx, yy, color)
                else:
                    if abs(d2 - r * r) <= r:
                        self._set(xx, yy, color)

    def polygon(self, pts, color):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)

    def text(self, x, y, s, scale, color):
        """Draw uppercase text; returns width used."""
        cx = x
        for ch in s.upper():
            g = GLYPHS.get(ch, GLYPHS[' '])
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + c * scale, y + r * scale, scale, scale, color)
            cx += 6 * scale
        return cx - x - scale

    def text_center(self, x, y, w, s, scale, color):
        tw = text_width(s, scale)
        self.text(x + (w - tw) // 2, y, s, scale, color)


def write_png(path, canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", comp))
        f.write(chunk(b"IEND", b""))

# ---------------------------------------------------------------- palette
PAPER = bytes([247, 243, 234])
CARD = bytes([255, 255, 255])
INK = bytes([26, 26, 26])
MUTED = bytes([107, 107, 107])
NAVY = bytes([22, 50, 79])
GOLD = bytes([217, 164, 65])
RED = bytes([192, 57, 43])
LIGHT = bytes([232, 228, 218])
RULE = bytes([200, 194, 182])

REGIONS = [
    ("N AMERICA", bytes([192, 57, 43])),
    ("S AMERICA", bytes([217, 164, 65])),
    ("EUROPE", bytes([31, 58, 95])),
    ("M EAST", bytes([125, 60, 152])),
    ("AFRICA", bytes([230, 126, 34])),
    ("E ASIA", bytes([14, 124, 123])),
    ("SE ASIA", bytes([46, 134, 193])),
    ("S ASIA", bytes([39, 174, 96])),
    ("OCEANIA", bytes([232, 67, 147])),
    ("GLOBAL", bytes([107, 107, 107])),
]
REGION_COLOR = {name: col for name, col in REGIONS}


# ---------------------------------------------------------------- icons
def icon_chart(cv, x, y, s, color):
    """Bar chart."""
    cv.rect(x, y + s, s // 3, 2 * s // 3, color)
    cv.rect(x + s // 3 + 2, y + s // 2, s // 3, s, color)
    cv.rect(x + 2 * s // 3 + 4, y, s // 3, 3 * s // 2, color)


def icon_cloud(cv, x, y, s, color):
    cv.circle(x + s // 3, y + s // 2, s // 3, color)
    cv.circle(x + 2 * s // 3, y + s // 3, s // 4, color)
    cv.rect(x + s // 4, y + s // 2, s, s // 3, color)


def icon_star(cv, x, y, s, color):
    cv.line(x + s // 2, y, x + s // 2, y + 2 * s, color, 2)
    cv.line(x, y + s // 2, x + 2 * s, y + s // 2, color, 2)
    cv.line(x + s // 4, y + s // 4, x + 3 * s // 4, y + 3 * s // 4, color, 2)
    cv.line(x + 3 * s // 4, y + s // 4, x + s // 4, y + 3 * s // 4, color, 2)


def icon_cross(cv, x, y, s, color):
    cv.rect(x + s // 2, y, s // 2, 2 * s, color)
    cv.rect(x, y + s // 2, 2 * s, s // 2, color)


def icon_burst(cv, x, y, s, color):
    cx, cy = x + s, y + s
    for ang in range(0, 360, 45):
        import math
        dx = int(math.cos(math.radians(ang)) * s)
        dy = int(math.sin(math.radians(ang)) * s)
        cv.line(cx, cy, cx + dx, cy + dy, color, 2)
    cv.circle(cx, cy, s // 3, color)


def icon_building(cv, x, y, s, color):
    cv.rect(x, y + s // 2, 2 * s, 3 * s // 2, color)
    cv.rect(x + s // 3, y, 4 * s // 3, s // 2, color)
    for i in range(3):
        cv.rect(x + s // 4 + i * (2 * s // 3), y + s, s // 4, s, PAPER)


def icon_ship(cv, x, y, s, color):
    cv.polygon([(x, y + s), (x + 2 * s, y + s), (x + 2 * s - s // 4, y + 2 * s),
                (x + s // 4, y + 2 * s)], color)
    cv.rect(x + s // 4, y, s // 2, s, RED)
    cv.rect(x + s, y + s // 3, s // 2, 2 * s // 3, GOLD)


def icon_flame(cv, x, y, s, color):
    cv.polygon([(x + s, y), (x + 2 * s, y + s), (x + 3 * s // 2, y + 2 * s),
                (x + s // 2, y + 2 * s), (x, y + s)], color)
    cv.circle(x + s, y + 3 * s // 2, s // 3, GOLD)


ICONS = {
    "chart": icon_chart, "cloud": icon_cloud, "star": icon_star,
    "cross": icon_cross, "burst": icon_burst, "building": icon_building,
    "ship": icon_ship, "flame": icon_flame,
}


def draw_lead_ship(cv, x, y, w, h):
    """Container ship + tariff bars illustration for the lead tile."""
    cv.rect(x, y, w, h, bytes([214, 234, 240]))
    cv.circle(x + w - 46, y + 26, 20, GOLD)
    # sea
    cv.rect(x, y + h - 26, w, 26, bytes([46, 134, 193]))
    cv.line(x + 10, y + h - 18, x + w - 10, y + h - 18, CARD, 2)
    cv.line(x + 30, y + h - 10, x + w - 30, y + h - 10, CARD, 2)
    # hull
    hull = [(x + 14, y + h - 52), (x + w - 14, y + h - 52),
            (x + w - 44, y + h - 26), (x + 44, y + h - 26)]
    cv.polygon(hull, NAVY)
    # containers
    cols = [RED, GOLD, bytes([14, 124, 123]), bytes([125, 60, 152])]
    cx = x + 26
    for i, c in enumerate(cols * 2):
        if cx + 34 > x + w - 20:
            break
        cv.rect(cx, y + h - 84, 32, 30, c)
        cv.rect(cx, y + h - 84, 32, 4, CARD)
        cx += 36
    # tariff bars
    bx = x + w - 108
    cv.text(bx, y + 8, "15-35%", 1, RED)
    for i, hh in enumerate((14, 22, 30)):
        cv.rect(bx + i * 14, y + 44 - hh + 8, 10, hh, NAVY if i < 2 else RED)

# ---------------------------------------------------------------- stories
# All items verified 27 Nov 2026 against BBC / Reuters / AP roundups of
# 26 Nov 2026 (see README for sources). Headlines kept short on purpose.
LEAD = {
    "kicker": "LEAD \u2022 TRADE WAR",
    "head": "US SLAPS NEW TARIFFS ON 14 ECONOMIES",
    "sub": ("USTR PROPOSES 15%-35% DUTIES ON EXCESS CAPACITY \u2014 CHINA 20%, "
            "INDIA 25%, VIETNAM 35%. HEARINGS FIRST; IN FORCE LATE JANUARY."),
}

KEY_NUMBERS = [
    ("31", "CAIRO TANKER DEAD"),
    ("12,021", "EBOLA CASES IN CONGO"),
    ("-6.2%", "KOSPI IN SEOUL"),
    ("1M", "SPACEX SATELLITES OK'D"),
    ("900K+", "HOMES WITHOUT POWER"),
]

# (region, headline, detail, icon)
STORIES = [
    ("N AMERICA", "MACY'S PARADE DELAYED", "100TH PARADE MOVED TO SATURDAY", "star"),
    ("N AMERICA", "NOR'EASTER BLACKOUT", "900,000+ HOMES WITHOUT POWER", "cloud"),
    ("N AMERICA", "US INFLATION 3.8% IN OCT", "Q3 GROWTH REVISED UP TO 4.3%", "chart"),
    ("N AMERICA", "JUDGE BLOCKS FCC ON ABC", "REVIEW HALTED AS RETALIATION", "building"),
    ("N AMERICA", "DOW TOPS 50,000", "WALL ST MILESTONE IN AI ROUT", "chart"),
    ("N AMERICA", "ARMY BLOWS UP 5 TONNES", "IOWA BLAST GOES OFF SAFELY", "burst"),
    ("N AMERICA", "TRUMP HOSTS NATO CHIEF", "THANKSGIVING TALKS IN FLORIDA", "building"),
    ("N AMERICA", "CIA SYSTEM BREACHED", "HACKERS HIT INTEL NETWORK", "burst"),
    ("S AMERICA", "CARTAGENA HOSTAGES FREED", "POLICE END SUPERMARKET SIEGE", "star"),
    ("EUROPE", "ZELENSKY VS TRUMP-PUTIN", "IN BBC INTERVIEW: 'STRANGE'", "building"),
    ("EUROPE", "RUSSIA HITS KYIV MALL", "7 HURT; GRAIN SHIPS HIT", "burst"),
    ("EUROPE", "POLAND PLANS NO-FLY ZONE", "MISSILES FELL ON POLISH SOIL", "burst"),
    ("EUROPE", "TANKER SINKS OFF IBIZA", "1 DEAD; 7,000T DIESEL ABOARD", "ship"),
    ("EUROPE", "UK MIGRATION AT 29-YEAR LOW", "NET 77,000, DOWN 90% FROM PEAK", "chart"),
    ("EUROPE", "DEPARDIEU TO STAND TRIAL", "TRIAL ORDERED OVER 2018 CASE", "building"),
    ("EUROPE", "SPAIN'S DE COS TIPPED FOR ECB", "FRONTRUNNER TO LEAD THE ECB", "chart"),
    ("EUROPE", "MIRREN SAVES OLIVE GROVES", "VS KILLER BACTERIUM IN ITALY", "star"),
    ("M EAST", "HOUTHIS HIT SAUDI REFINERY", "OIL PRICES JUMP AFTER STRIKE", "flame"),
    ("M EAST", "MINES HIT HORMUZ TANKERS", "TWO VESSELS STRUCK OFF OMAN", "ship"),
    ("M EAST", "KUWAIT BLAST KILLS TWO", "IRAN BLAMED; TEHRAN DENIES IT", "burst"),
    ("M EAST", "ISRAEL STRIKES GAZA", "HAMAS OFFICIAL AMONG 8 KILLED", "burst"),
    ("AFRICA", "CAIRO TANKER FIRE KILLS 31", "DRIVER ARRESTED AFTER CRASH", "flame"),
    ("AFRICA", "EBOLA PASSES 12,021 CASES", "DR CONGO TOLL 5,904 DEAD", "cross"),
    ("AFRICA", "GUINEA-BISSAU RULE DELAYED", "JUNTA PUSHES RETURN TO 2028", "building"),
    ("AFRICA", "SENEGAL REGAIN AFCON TITLE", "CUP WIN RESTORED ON APPEAL", "star"),
    ("AFRICA", "SUDAN DRONES KILL 19", "RSF ATTACKS ON CIVILIANS", "burst"),
    ("E ASIA", "KOSPI PLUNGES 6.2%", "CHIP ROUT WIPES OUT REBOUND", "chart"),
    ("E ASIA", "NVIDIA FACES DOWNGRADE", "SHARES DOWN 29% IN A MONTH", "chart"),
    ("E ASIA", "PAKISTAN'S FIRST SPACEMAN", "ZEESHAN ALI REACHES TIANGONG", "star"),
    ("E ASIA", "A YEAR AFTER HONG KONG FIRE", "ONE YEAR ON, 168 REMEMBERED", "flame"),
    ("E ASIA", "TINY ROBOTS FIGHT TUMOURS", "BOTS TARGET BRAIN TUMOURS", "cross"),
    ("SE ASIA", "BANGKOK REFINERY BLAST", "9 HURT, 3 CRITICALLY", "flame"),
    ("SE ASIA", "JAVA GOLD MINE FLOODS", "16 MINERS DEAD, 10 MISSING", "burst"),
    ("SE ASIA", "MYANMAR SNUBS ICJ RULING", "SNUBS PARTS OF GENOCIDE ORDER", "building"),
    ("S ASIA", "BANGLADESH WAGE PROTESTS", "WORKERS DEMAND HIGHER MINIMUM", "building"),
    ("OCEANIA", "SOLOMONS SIGN AUSSIE PACT", "BARS FOREIGN MILITARY BASES", "building"),
    ("OCEANIA", "NZ COALITION ONE SEAT SHORT", "RULING BLOC MISSES MAJORITY", "chart"),
    ("GLOBAL", "EARTH PASSES +2C FOR 6 DAYS", "FIRST SUCH STRETCH ON RECORD", "cloud"),
    ("GLOBAL", "NORSE ATLANTIC GROUNDS FLEET", "AIRLINE HALTS ALL FLIGHTS", "ship"),
]

# ---------------------------------------------------------------- layout
def draw_header(cv):
    cv.rect(0, 0, W, 92, NAVY)
    cv.text(16, 16, "THE WORLD IN ONE PAGE", 4, CARD)
    cv.text(16, 62, "40 STORIES \u2022 10 REGIONS \u2022 EVERY ITEM VERIFIED", 1, GOLD)
    d = "THURSDAY 26 NOVEMBER 2026"
    cv.text(W - 16 - text_width(d, 2), 20, d, 2, CARD)
    cv.text(W - 16 - text_width("ALL THE NEWS THAT FITS", 1), 62,
             "ALL THE NEWS THAT FITS", 1, GOLD)
    cv.rect(0, 92, W, 4, GOLD)


def draw_lead(cv):
    y0, y1 = 104, 240
    cv.rect(16, y0, W - 32, y1 - y0, CARD)
    cv.rect(16, y0, W - 32, 3, RED)
    cv.text(32, y0 + 14, LEAD["kicker"], 1, RED)
    head_lines = wrap_text(LEAD["head"], 600, 3)
    yy = y0 + 30
    for ln in head_lines:
        cv.text(32, yy, ln, 3, INK)
        yy += 26
    sub_lines = wrap_text(LEAD["sub"], 600, 2)
    for ln in sub_lines:
        cv.text(32, yy + 2, ln, 2, MUTED)
        yy += 18
    draw_lead_ship(cv, 668, y0 + 12, 324, y1 - y0 - 24)


def draw_key_numbers(cv):
    y0, y1 = 248, 296
    cv.rect(16, y0, W - 32, y1 - y0, LIGHT)
    cell = (W - 32) // 5
    for i, (num, lab) in enumerate(KEY_NUMBERS):
        x = 16 + i * cell
        if i:
            cv.vline(x, y0 + 8, y1 - y0 - 16, RULE, 2)
        cv.text_center(x, y0 + 6, cell, num, 3, RED if i % 2 == 0 else NAVY)
        cv.text_center(x, y0 + 30, cell, lab, 1, INK)


def draw_grid(cv):
    y0 = 304
    cols, rows = 5, 8
    cw = (W - 32 - (cols - 1) * 8) // cols
    ch = (912 - y0 - (rows - 1) * 6) // rows
    for idx, (region, head, detail, icon) in enumerate(STORIES):
        r, c = divmod(idx, cols)
        x = 16 + c * (cw + 8)
        y = y0 + r * (ch + 6)
        color = REGION_COLOR[region]
        cv.rect(x, y, cw, ch, CARD)
        cv.rect(x, y, cw, 4, color)
        cv.text(x + 8, y + 9, region, 1, color)
        ICONS[icon](cv, x + cw - 26, y + 8, 7, color)
        lines = wrap_text(head, cw - 16, 2)
        yy = y + 24
        for ln in lines[:2]:
            cv.text(x + 8, yy, ln, 2, INK)
            yy += 16
        det = wrap_text(detail, cw - 16, 1)
        if det:
            cv.text(x + 8, y + ch - 12, det[0][:29], 1, MUTED)
    # filler tile: the 40th slot
    idx = len(STORIES)
    r, c = divmod(idx, cols)
    x = 16 + c * (cw + 8)
    y = y0 + r * (ch + 6)
    cv.rect(x, y, cw, ch, NAVY)
    cv.text_center(x, y + 12, cw, "26 NOV 2026", 2, GOLD)
    cv.text_center(x, y + 34, cw, "40 STORIES", 2, CARD)
    cv.text_center(x, y + 54, cw, "10 REGIONS", 1, GOLD)


MAP_POLYS = [
    [(60, 952), (150, 942), (212, 948), (192, 976), (120, 986), (68, 974)],
    [(200, 984), (242, 978), (252, 1000), (216, 1014), (194, 996)],
    [(330, 944), (382, 938), (396, 954), (360, 966), (334, 958)],
    [(340, 968), (392, 964), (402, 996), (370, 1012), (344, 990)],
    [(402, 938), (622, 934), (662, 960), (602, 986), (482, 990), (410, 970)],
    [(600, 996), (652, 990), (662, 1006), (610, 1012)],
]
MAP_DOTS = [
    (130, 962, "1"), (222, 994, "2"), (362, 950, "3"), (432, 968, "4"),
    (368, 986, "5"), (540, 954, "6"), (586, 978, "7"), (506, 976, "8"),
    (632, 1001, "9"), (292, 1004, "10"),
]


def draw_map_strip(cv):
    y0 = 920
    cv.rect(16, y0, W - 32, H - y0 - 8, LIGHT)
    cv.text(28, y0 + 8, "WHERE IT HAPPENED", 1, NAVY)
    for poly in MAP_POLYS:
        cv.polygon(poly, bytes([190, 196, 200]))
    for cx, cy, num in MAP_DOTS:
        i = int(num) - 1
        color = REGIONS[i][1]
        cv.circle(cx, cy, 9, color)
        cv.circle(cx, cy, 9, CARD, fill=False)
        tw = text_width(num, 1)
        cv.text(cx - tw // 2, cy - 3, num, 1, CARD)
    # compact key, two columns at right
    kx = 700
    for i, (name, col) in enumerate(REGIONS):
        col_i, row_i = divmod(i, 5)
        x = kx + col_i * 150
        y = y0 + 26 + row_i * 15
        cv.rect(x, y, 8, 8, col)
        cv.text(x + 13, y + 1, "%d %s" % (i + 1, name), 1, INK)


def main():
    cv = Canvas(W, H, PAPER)
    draw_header(cv)
    draw_lead(cv)
    draw_key_numbers(cv)
    draw_grid(cv)
    draw_map_strip(cv)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    write_png(out, cv)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
