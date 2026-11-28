#!/usr/bin/env python3
"""Render Friday 27 November 2026's world news as one 1024x1024 image.

Reads news.json next to this script and writes entry.png to
$MAKEFUN_OUTPUT_DIR (default /output). Nothing is written beside the
script. Deterministic: fixed geometry, fixed fonts, no clock, no
randomness, no network. DejaVu fonts only, every load guarded with a
fallback to ImageFont.load_default().

Editorial concept — FRIDAY, HOUR BY HOUR: the day as a newsroom's
day-log. The page is organised by UTC time blocks (OVERNIGHT 00-06,
MORNING 06-12, AFTERNOON 12-18, EVENING 18-24); every illustrated
story carries its UTC time stamp or time block, and a 6-marker exact
UTC timeline runs under the numbers band. Three large illustrated
leads and ten small illustrated cards (13 illustrated in total), a
numbers band, a locator map with 13 numbered pins, a compact register
grouped by region, a red-bordered DATE CHECK and a full source footer.
Bright cream paper, dark ink, red time-stamps. Every illustration is a
bright flat PIL vector scene on a light background.

The 40 stories and every fact are the verified ones in news.json /
verification.md (64-story deduped pool, 10 genuinely independent
ranking passes). If Pillow cannot be imported, the bundled entry.png
is copied to the output path instead.
"""

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or \
    os.environ.get("MAKEFUN_OUTPUT_PATH") or "/output"
OUTPUT = os.path.join(_OUT, "entry.png") if not _OUT.endswith(".png") else _OUT

W, H = 1024, 1024
MARGIN = 32
CW = W - 2 * MARGIN  # 960 content width

PAPER = (247, 242, 231)
INK = (28, 30, 34)
MUTED = (96, 100, 104)
RED = (179, 38, 30)
RULE = (28, 30, 34)
CARD = (255, 255, 255)
CARD_LINE = (205, 200, 188)
TILE = (238, 233, 220)
SEA = (214, 228, 236)
LAND = (196, 205, 190)
LAND_LINE = (150, 162, 148)
TEAL = (13, 110, 110)
BLUE = (30, 80, 140)
AMBER = (178, 110, 10)
GREEN = (46, 125, 60)
PURPLE = (110, 70, 130)
BROWN = (140, 90, 40)
PINK = (178, 60, 90)
CYAN = (20, 130, 150)
GREY = (110, 110, 108)

DJ = "/usr/share/fonts/truetype/dejavu/"
SERIF_BOLD = DJ + "DejaVuSerif-Bold.ttf"
SERIF = DJ + "DejaVuSerif.ttf"
SANS = DJ + "DejaVuSans.ttf"
SANS_BOLD = DJ + "DejaVuSans-Bold.ttf"

LABEL_COLOR = {"OFFICIAL": BLUE, "REPORTED": TEAL, "CLAIM": AMBER}
LABEL_CODE = {"OFFICIAL": "OFF", "REPORTED": "REP", "CLAIM": "CLM"}
REGION_COLOR = {
    "Europe": BLUE, "Middle East": AMBER, "North America": TEAL,
    "East & SE Asia": GREEN, "South Asia": PURPLE, "Africa": BROWN,
    "Latin America": PINK, "Oceania": CYAN, "Global": GREY,
}

# --- simplified continent outlines in (lon, lat); schematic only ---
NORTH_AMERICA = [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 72),
                 (-85, 70), (-80, 73), (-70, 62), (-60, 55), (-55, 47),
                 (-65, 44), (-70, 41), (-75, 35), (-80, 32), (-84, 30),
                 (-90, 21), (-87, 13), (-83, 9), (-79, 8), (-86, 12),
                 (-92, 15), (-97, 20), (-105, 23), (-114, 29), (-120, 34),
                 (-124, 42), (-124, 48), (-130, 54), (-140, 60),
                 (-155, 58), (-165, 60)]
GREENLAND = [(-45, 60), (-35, 66), (-25, 70), (-20, 74), (-30, 80),
             (-45, 80), (-55, 76), (-58, 70), (-52, 64)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-79, -9), (-75, -15),
                 (-70, -20), (-70, -30), (-72, -38), (-73, -48),
                 (-68, -54), (-65, -45), (-60, -35), (-52, -32),
                 (-44, -23), (-39, -15), (-35, -8), (-38, -4), (-45, -2),
                 (-50, 0), (-54, 5), (-60, 8), (-68, 11), (-75, 10)]
AFRICA = [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
          (40, 18), (43, 12), (48, 11), (51, 10), (45, 2), (41, -5),
          (39, -13), (35, -20), (32, -28), (27, -34), (20, -35),
          (15, -28), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8),
          (-17, 15), (-17, 22), (-15, 28), (-10, 31)]
EUROPE = [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53),
          (8, 57), (10, 59), (18, 56), (21, 55), (24, 59), (28, 60),
          (30, 62), (30, 66), (35, 66), (40, 68), (42, 66), (45, 60),
          (40, 55), (35, 50), (30, 46), (28, 44), (23, 40), (19, 42),
          (15, 44), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37),
          (-6, 36), (-9, 38)]
ASIA = [(30, 62), (40, 68), (55, 68), (68, 73), (80, 73), (95, 76),
        (110, 76), (125, 72), (140, 72), (155, 70), (165, 69), (175, 66),
        (178, 64), (170, 60), (162, 56), (158, 52), (150, 59), (142, 54),
        (140, 45), (135, 42), (130, 40), (127, 38), (122, 37), (120, 32),
        (115, 28), (110, 21), (108, 18), (105, 10), (100, 8), (97, 12),
        (94, 17), (91, 22), (88, 22), (85, 19), (80, 13), (77, 8),
        (75, 12), (72, 20), (68, 23), (62, 25), (57, 26), (54, 27),
        (50, 29), (48, 30), (44, 29), (40, 32), (36, 36), (33, 36),
        (30, 36), (28, 40), (30, 44), (32, 48), (35, 52), (38, 58),
        (36, 62), (32, 64)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (120, -34), (125, -33),
             (130, -32), (135, -35), (138, -35), (140, -38), (145, -38),
             (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
             (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20)]
NEW_ZEALAND = [(167, -45), (170, -43), (174, -41), (177, -38), (175, -37),
               (173, -35), (172, -41), (168, -44)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-2, 50)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE,
              ASIA, AUSTRALIA, NEW_ZEALAND, UK]


def main():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        src = os.path.join(HERE, "entry.png")
        os.makedirs(os.path.dirname(OUTPUT) or ".", exist_ok=True)
        shutil.copyfile(src, OUTPUT)
        return 0

    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as f:
        data = json.load(f)

    def font(path, size):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()

    F = {
        "kicker": font(SANS_BOLD, 11),
        "title": font(SERIF_BOLD, 36),
        "spec": font(SANS_BOLD, 11),
        "subhead": font(SANS_BOLD, 11),
        "chip": font(SANS_BOLD, 10),
        "tl_head": font(SANS_BOLD, 10),
        "tl_time": font(SANS_BOLD, 11),
        "tl_event": font(SANS, 10),
        "tl_end": font(SANS, 9),
        "tag": font(SANS_BOLD, 9),
        "stamp": font(SANS_BOLD, 8),
        "src": font(SANS, 8),
        "lead_h": font(SERIF_BOLD, 13),
        "lead_s": font(SANS, 11),
        "why_l": font(SANS_BOLD, 10),
        "why": font(SANS, 10),
        "card_h": font(SERIF_BOLD, 12),
        "card_s": font(SANS, 9),
        "num_v": font(SERIF_BOLD, 17),
        "num_l": font(SANS, 9),
        "map_t": font(SANS_BOLD, 10),
        "map_k": font(SANS, 8),
        "reg_h": font(SANS_BOLD, 10),
        "reg_n": font(SANS_BOLD, 10),
        "reg_i": font(SANS, 10),
        "reg_c": font(SANS_BOLD, 7),
        "reg_s": font(SANS, 8),
        "dc_t": font(SANS_BOLD, 11),
        "dc": font(SANS, 11),
        "foot": font(SANS, 8),
        "pin": font(SANS_BOLD, 10),
    }

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def text_w(s, f):
        return d.textbbox((0, 0), s, font=f)[2]

    def wrap(s, f, width):
        words = s.split()
        lines, cur = [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if text_w(t, f) <= width:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w_
        if cur:
            lines.append(cur)
        return lines

    def draw_wrapped(x, y, s, f, width, fill, spacing=2, max_lines=None):
        lines = wrap(s, f, width)
        if max_lines is not None:
            lines = lines[:max_lines]
        for line in lines:
            d.text((x, y), line, font=f, fill=fill)
            y += f.size + spacing
        return y

    def trunc(s, f, width):
        if text_w(s, f) <= width:
            return s
        while s and text_w(s + "…", f) > width:
            s = s[:-1]
        return s + "…" if s else "…"

    y = 12
    # ---------- masthead ----------
    d.text((MARGIN, y), data["kicker"], font=F["kicker"], fill=RED)
    y += 13
    d.text((MARGIN, y), data["title"], font=F["title"], fill=INK)
    y += 40
    d.text((MARGIN, y), data["spec"], font=F["spec"], fill=INK)
    y += 13
    d.text((MARGIN, y), data["subhead"], font=F["subhead"], fill=RED)
    y += 14
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 6

    # ---------- region chips ----------
    chip_y = y
    cx = MARGIN
    for name, count in data["chips"]:
        label = "%s %d" % (name.upper(), count)
        wch = text_w(label, F["chip"]) + 18
        d.rounded_rectangle([cx, chip_y, cx + wch, chip_y + 18], radius=4,
                            fill=REGION_COLOR[name])
        d.text((cx + 9, chip_y + 4), label, font=F["chip"],
               fill=(255, 255, 255))
        cx += wch + 8
    y = chip_y + 18 + 5

    # ---------- 3 large leads ----------
    lead_y = y
    lead_h = 176
    col_w = 304
    gap = (CW - 3 * col_w) // 2
    cols = [MARGIN + i * (col_w + gap) for i in range(3)]
    for cx, story in zip(cols, data["featured"][:3]):
        draw_lead(d, F, cx, lead_y, col_w, lead_h, story, wrap, text_w,
                  draw_wrapped, trunc)
    y = lead_y + lead_h + 6

    # ---------- 10 small illustrated cards, 2 rows of 5 ----------
    card_w = (CW - 4 * 8) // 5  # 185
    card_h = 128
    cards = data["featured"][3:]
    for row in range(2):
        cy = y + row * (card_h + 6)
        for i in range(5):
            story = cards[row * 5 + i]
            cx = MARGIN + i * (card_w + 8)
            draw_card(d, F, cx, cy, card_w, card_h, story, wrap, text_w,
                      draw_wrapped, trunc)
    y = y + 2 * card_h + 6 + 6

    # ---------- numbers band ----------
    num_y = y
    num_h = 40
    d.rectangle([MARGIN, num_y, W - MARGIN, num_y + num_h], fill=TILE)
    cell_w = CW // 6
    for i, n in enumerate(data["numbers"]):
        x = MARGIN + i * cell_w
        if i:
            d.line([(x, num_y + 7), (x, num_y + num_h - 7)], fill=CARD_LINE)
        vx = x + 10
        d.text((vx, num_y + 2), n["value"], font=F["num_v"], fill=INK)
        draw_wrapped(vx, num_y + 22, n["label"], F["num_l"], cell_w - 20,
                     MUTED, spacing=0, max_lines=2)
    y = num_y + num_h + 2

    # ---------- UTC timeline strip ----------
    tl_y = y
    d.text((MARGIN, tl_y), "THE DAY IN UTC — FIRST REPORTS",
           font=F["tl_head"], fill=MUTED)
    # header gets its own row: the line sits 28 px below the header so
    # the red time labels above the line (line_y - 15) can never touch
    # it — at line_y = tl_y + 18 the 04:25 label printed on top of
    # "REPORTS" (fresh-eyes review, 2026-11-28)
    line_y = tl_y + 28
    d.line([(MARGIN, line_y), (W - MARGIN, line_y)], fill=RULE, width=1)
    d.text((MARGIN, line_y + 8), "00:00", font=F["tl_end"], fill=MUTED)
    d.text((W - MARGIN - text_w("24:00", F["tl_end"]), line_y + 8), "24:00",
           font=F["tl_end"], fill=MUTED)
    # dx nudges keep the close 15:51 / 19:45 labels apart (correction 34)
    dxs = [0, 0, 0, -50, 0, 20]
    for i, m in enumerate(data["timeline"]):
        hh, mm = m["time"].split(":")
        frac = (int(hh) + int(mm) / 60.0) / 24.0
        x = MARGIN + frac * CW
        d.ellipse([x - 4, line_y - 4, x + 4, line_y + 4], fill=RED)
        tw = text_w(m["time"], F["tl_time"])
        tx = max(MARGIN, min(W - MARGIN - tw, x - tw / 2))
        d.text((tx, line_y - 15), m["time"], font=F["tl_time"], fill=RED)
        ew = text_w(m["label"], F["tl_event"])
        ex = max(MARGIN, min(W - MARGIN - ew, x + dxs[i] - ew / 2))
        ey = line_y + 7 if i % 2 == 0 else line_y + 18
        d.text((ex, ey), m["label"], font=F["tl_event"], fill=INK)
        if dxs[i]:
            d.line([(x, line_y + 5), (ex + ew / 2, ey - 1)],
                   fill=(200, 120, 110), width=1)
    y = line_y + 28

    # ---------- locator map + register ----------
    mr_y = y
    mr_h = 222
    map_x, map_w = MARGIN, 320
    reg_x = MARGIN + map_w + 16
    reg_w = W - MARGIN - reg_x
    pin_centres = draw_map(d, F, data, map_x, mr_y, map_w, mr_h, text_w)
    draw_register(d, F, data, reg_x, mr_y, reg_w, mr_h, text_w, trunc)
    y = mr_y + mr_h + 3

    # ---------- DATE CHECK ----------
    dc_y = y
    dc_lines = wrap(data["datecheck"], F["dc"], CW - 20)
    dc_h = 22 + len(dc_lines) * 12 + 6
    d.rectangle([MARGIN, dc_y, W - MARGIN, dc_y + dc_h],
                fill=(253, 240, 238), outline=RED, width=2)
    d.text((MARGIN + 10, dc_y + 6), "DATE CHECK", font=F["dc_t"], fill=RED)
    draw_wrapped(MARGIN + 10, dc_y + 22, data["datecheck"], F["dc"], CW - 20,
                 INK, spacing=1)
    y = dc_y + dc_h + 2

    # ---------- footer ----------
    fy = draw_wrapped(MARGIN, y, data["sources"], F["foot"], CW, MUTED,
                      spacing=1)
    d.text((MARGIN, fy + 1), data["legend"], font=F["foot"], fill=INK)
    final_y = fy + 1 + F["foot"].size

    # diagnostics (stdout only; never written into the image)
    print("final_y", final_y, "page", H)
    print("datecheck_lines", len(dc_lines))
    print("pin_min_distance", min_pin_distance(pin_centres))

    os.makedirs(os.path.dirname(OUTPUT) or ".", exist_ok=True)
    img.save(OUTPUT, "PNG", optimize=True)
    print("wrote", OUTPUT, os.path.getsize(OUTPUT), "bytes")
    return 0


def min_pin_distance(centres):
    best = None
    for i in range(len(centres)):
        for j in range(i + 1, len(centres)):
            dx = centres[i][0] - centres[j][0]
            dy = centres[i][1] - centres[j][1]
            dist = (dx * dx + dy * dy) ** 0.5
            if best is None or dist < best[0]:
                best = (dist, i + 1, j + 1)
    return best


def draw_lead(d, F, x, y, w, h, story, wrap, text_w, draw_wrapped, trunc):
    """One large lead: bright scene + tag/stamp + headline + summary + WHY."""
    ph = 56
    draw_scene(d, story["num"], x, y, w, ph)
    ty = y + ph + 5
    tag = story["label"]
    col = LABEL_COLOR[tag]
    tw = text_w(tag, F["tag"]) + 12
    d.rectangle([x, ty, x + tw, ty + 15], fill=col)
    d.text((x + 6, ty + 3), tag, font=F["tag"], fill=(255, 255, 255))
    stamp = story["block"]
    if story.get("time"):
        stamp += " · " + story["time"] + " UTC"
    d.text((x + tw + 8, ty + 3), stamp, font=F["stamp"], fill=RED)
    sx = x + tw + 8 + text_w(stamp, F["stamp"]) + 8
    srcs = " · ".join(story["sources"])
    d.text((sx, ty + 3), trunc(srcs, F["src"], x + w - sx),
           font=F["src"], fill=MUTED)
    hy = ty + 20
    hy = draw_wrapped(x, hy, story["headline"], F["lead_h"], w, INK,
                      spacing=1, max_lines=2)
    hy = draw_wrapped(x, hy + 2, story["display"], F["lead_s"], w,
                      (60, 68, 78), spacing=2, max_lines=2)
    wy = hy + 3
    d.text((x, wy), "WHY IT MATTERS", font=F["why_l"], fill=RED)
    draw_wrapped(x, wy + 12, story["why"], F["why"], w, INK,
                 spacing=1, max_lines=2)


def draw_card(d, F, x, y, w, h, story, wrap, text_w, draw_wrapped, trunc):
    """One small illustrated card: bright scene + tag/stamp + headline
    + short summary + sources."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    ph = 46
    draw_scene(d, story["num"], x + 1, y + 1, w - 2, ph)
    ty = y + ph + 5
    tag = story["label"]
    col = LABEL_COLOR[tag]
    tw = text_w(tag, F["tag"]) + 12
    d.rectangle([x + 8, ty, x + 8 + tw, ty + 14], fill=col)
    d.text((x + 14, ty + 2), tag, font=F["tag"], fill=(255, 255, 255))
    stamp = story["block"]
    if story.get("time"):
        stamp += " " + story["time"]
    d.text((x + 8 + tw + 6, ty + 3), stamp, font=F["stamp"], fill=RED)
    hy = ty + 18
    hy = draw_wrapped(x + 8, hy, story["headline"], F["card_h"], w - 16,
                      INK, spacing=1, max_lines=2)
    hy = draw_wrapped(x + 8, hy + 1, story["short"], F["card_s"], w - 16,
                      (60, 68, 78), spacing=1, max_lines=2)
    srcs = " · ".join(story["sources"])
    d.text((x + 8, y + h - 10), trunc(srcs, F["src"], w - 16),
           font=F["src"], fill=MUTED)


def draw_map(d, F, data, x, y, w, h, text_w):
    """Locator map with 13 numbered pins. Returns pin centres (for the
    spacing check). Leader lines are drawn in a first pass so none
    crosses a pin face; no true-location dots (correction 73)."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE)
    d.text((x + 10, y + 7), "WHERE IT HAPPENED — 13 PINS",
           font=F["map_t"], fill=INK)
    mx, my, mw, mh = x + 8, y + 26, w - 16, 150
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA)
    for gx in range(1, 6):
        lx = mx + gx * mw / 6
        d.line([(lx, my), (lx, my + mh)], fill=(205, 214, 220))
    for gy in range(1, 4):
        ly = my + gy * mh / 4
        d.line([(mx, ly), (mx + mw, ly)], fill=(205, 214, 220))
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = mx + (lon + 180) / 360.0 * mw
            py = my + (90 - lat) / 180.0 * mh
            pts.append((px, py))
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # first pass: leader lines from the true spot to the offset centre
    centres = []
    for story in data["featured"]:
        tx = mx + (story["lon"] + 180) / 360.0 * mw
        ty = my + (90 - story["lat"]) / 180.0 * mh
        cx = tx + story.get("dx", 0)
        cy = ty + story.get("dy", 0)
        centres.append((cx, cy, story["num"]))
        if story.get("dx", 0) or story.get("dy", 0):
            d.line([(tx, ty), (cx, cy)], fill=RED, width=1)
    # second pass: pins
    for cx, cy, num in centres:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(num)
        lw = text_w(label, F["pin"])
        d.text((cx - lw / 2, cy - 6), label, font=F["pin"],
               fill=(255, 255, 255))
    key = ["1 Brussels  2 Beijing  3 New York  4 Wellington  5 Zaporizhzhia",
           "6 Washington DC  7 Tehran  8 Mombasa  9 Kampala  10 Rome",
           "11 Gaza City  12 Shanghai  13 Cape May"]
    ky = my + mh + 6
    for line in key:
        d.text((x + 10, ky), line, font=F["map_k"], fill=MUTED)
        ky += 10
    return [(cx, cy) for cx, cy, _ in centres]


def draw_register(d, F, data, x, y, w, h, text_w, trunc):
    """Compact register grouped by region, two columns. Each item: red
    number + 3-letter label chip + headline + source (correction 62)."""
    d.text((x, y), "THE REST OF THE DAY — BY REGION", font=F["map_t"],
           fill=INK)
    groups = [("EUROPE", "Europe"), ("MIDDLE EAST", "Middle East"),
              ("NORTH AMERICA", "North America"),
              ("EAST & SE ASIA", "East & SE Asia"),
              ("SOUTH ASIA", "South Asia"), ("AFRICA", "Africa"),
              ("LATIN AMERICA", "Latin America"), ("OCEANIA", "Oceania"),
              ("GLOBAL", "Global")]
    by_region = {}
    for s in data["secondary"]:
        by_region.setdefault(s["region"], []).append(s)
    col_w = w // 2
    col1 = groups[:3]   # Europe 6 + Middle East 4 + North America 3
    col2 = groups[3:]   # East & SE Asia 5 + South Asia 2 + Africa 2 +
                        # Latin America 3 + Oceania 1 + Global 1
    for col_i, group_list in enumerate((col1, col2)):
        cx = x + col_i * col_w
        cy = y + 16
        for gname, key in group_list:
            items = by_region.get(key, [])
            if not items:
                continue
            d.text((cx, cy), gname, font=F["reg_h"],
                   fill=REGION_COLOR[key])
            cy += 11
            for s in items:
                nw = text_w(str(s["num"]) + ".", F["reg_n"])
                d.text((cx, cy), str(s["num"]) + ".", font=F["reg_n"],
                       fill=RED)
                code = LABEL_CODE[s["label"]]
                cw = text_w(code, F["reg_c"]) + 8
                chip_x = cx + nw + 4
                d.rectangle([chip_x, cy + 1, chip_x + cw, cy + 11],
                            fill=LABEL_COLOR[s["label"]])
                d.text((chip_x + 4, cy + 2), code, font=F["reg_c"],
                       fill=(255, 255, 255))
                src = s["source"]
                sw = text_w(src, F["reg_s"])
                hx = chip_x + cw + 4
                hw = cx + col_w - 4 - sw - 4 - hx
                d.text((hx, cy), trunc(s["headline"], F["reg_i"], hw),
                       font=F["reg_i"], fill=INK)
                d.text((cx + col_w - 4 - sw, cy + 1), src, font=F["reg_s"],
                       fill=MUTED)
                cy += 10


# ---------------------------------------------------------------- scenes
# Every scene is a bright flat vector mini-scene on a light background,
# drawn with fractions of its panel so leads and cards share the art.

def _u(x, y, w, h):
    return (lambda fx, fy: (x + fx * w, y + fy * h))


def scene_eu(d, x, y, w, h):
    """L1: EU summit — blue circle of stars, hemicycle, red NO DEAL tag."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 247))
    cx, cy = P(0.30, 0.46)
    r = h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 60, 140))
    import math
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + r * 0.72 * math.cos(a)
        sy = cy + r * 0.72 * math.sin(a)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(250, 210, 60))
    # hemicycle seats
    for i in range(7):
        bx = x + w * (0.52 + i * 0.065)
        d.rectangle([bx, y + h * 0.62, bx + w * 0.045, y + h * 0.92],
                    fill=(120, 140, 165))
    d.rectangle([x + w * 0.52, y + h * 0.58, x + w * 0.97, y + h * 0.64],
                fill=(90, 110, 140))
    d.rectangle([x + w * 0.78, y + h * 0.10, x + w * 0.97, y + h * 0.30],
                fill=RED)
    d.text((x + w * 0.80, y + h * 0.14), "NO DEAL", font=_scene_font(10),
           fill=(255, 255, 255))


def scene_chips(d, x, y, w, h):
    """L2: Beijing chips — green rising bars + chip square, red arrow."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(232, 244, 232))
    base = y + h * 0.88
    bars = [(0.10, 0.30), (0.22, 0.48), (0.34, 0.66)]
    for fx, fh in bars:
        d.rectangle([x + fx * w, base - fh * h, x + (fx + 0.09) * w, base],
                    fill=(46, 125, 60))
    # chip
    cx0, cy0 = P(0.52, 0.22)
    cw, ch = w * 0.30, h * 0.56
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=(40, 44, 52))
    for i in range(4):
        py = cy0 + ch * (0.15 + i * 0.23)
        d.line([(cx0 - w * 0.04, py), (cx0, py)], fill=(200, 170, 60),
               width=2)
        d.line([(cx0 + cw, py), (cx0 + cw + w * 0.04, py)],
               fill=(200, 170, 60), width=2)
    d.text((cx0 + cw * 0.28, cy0 + ch * 0.38), "+17.6%",
           font=_scene_font(11), fill=(255, 255, 255))
    # red arrow up
    ax, ay = P(0.88, 0.72)
    d.line([(ax - w * 0.05, ay), (ax, ay - h * 0.42)], fill=RED, width=3)
    d.line([(ax, ay - h * 0.42), (ax - w * 0.035, ay - h * 0.28)],
           fill=RED, width=3)
    d.line([(ax, ay - h * 0.42), (ax + w * 0.035, ay - h * 0.28)],
           fill=RED, width=3)


def scene_wallstreet(d, x, y, w, h):
    """L3: Wall Street — pale skyline, green rising line, 50,000 banner."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(253, 244, 224))
    base = y + h * 0.92
    for fx, fh, fw in [(0.04, 0.42, 0.10), (0.16, 0.62, 0.09),
                       (0.27, 0.50, 0.11), (0.70, 0.55, 0.10),
                       (0.82, 0.38, 0.09)]:
        d.rectangle([x + fx * w, base - fh * h, x + (fx + fw) * w, base],
                    fill=(150, 165, 185))
    pts = [(x + w * 0.05, y + h * 0.78), (x + w * 0.25, y + h * 0.62),
           (x + w * 0.45, y + h * 0.66), (x + w * 0.65, y + h * 0.42),
           (x + w * 0.85, y + h * 0.30), (x + w * 0.96, y + h * 0.18)]
    d.line(pts, fill=(30, 140, 70), width=3)
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - w * 0.03, ey + h * 0.10),
               (ex + w * 0.02, ey + h * 0.10)], fill=(30, 140, 70))
    d.rectangle([x + w * 0.42, y + h * 0.06, x + w * 0.68, y + h * 0.26],
                fill=(28, 30, 34))
    d.text((x + w * 0.45, y + h * 0.10), "50,000", font=_scene_font(11),
           fill=(255, 255, 255))


def scene_hormuz(d, x, y, w, h):
    """S1: Hormuz — tanker in a narrow strait, red warning triangle."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(205, 232, 244))
    d.polygon([(x, y), (x + w * 0.30, y), (x + w * 0.18, y + h),
               (x, y + h)], fill=(196, 205, 190))
    d.polygon([(x + w, y), (x + w * 0.72, y), (x + w * 0.84, y + h),
               (x + w, y + h)], fill=(196, 205, 190))
    # tanker
    d.rectangle([x + w * 0.30, y + h * 0.58, x + w * 0.70, y + h * 0.78],
                fill=(40, 44, 52))
    for i, c in enumerate([(200, 60, 60), (60, 140, 200), (240, 180, 60)]):
        d.rectangle([x + w * (0.33 + i * 0.11), y + h * 0.40,
                     x + w * (0.42 + i * 0.11), y + h * 0.58], fill=c)
    d.rectangle([x + w * 0.66, y + h * 0.44, x + w * 0.70, y + h * 0.58],
                fill=(240, 240, 240))
    # warning triangle
    tx, ty = P(0.86, 0.22)
    d.polygon([(tx, ty - h * 0.16), (tx - w * 0.06, ty + h * 0.12),
               (tx + w * 0.06, ty + h * 0.12)], fill=(240, 180, 30),
              outline=RED)
    d.text((tx - 2, ty - h * 0.06), "!", font=_scene_font(11), fill=RED)


def scene_court(d, x, y, w, h):
    """S2: Mackenzie — courthouse columns, gavel, red 123."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    d.polygon([(x + w * 0.06, y + h * 0.30), (x + w * 0.30, y + h * 0.08),
               (x + w * 0.54, y + h * 0.30)], fill=(150, 140, 125))
    for fx in (0.10, 0.24, 0.38):
        d.rectangle([x + fx * w, y + h * 0.32, x + (fx + 0.06) * w,
                     y + h * 0.86], fill=(220, 212, 196))
    d.rectangle([x + w * 0.06, y + h * 0.86, x + w * 0.54, y + h * 0.92],
                fill=(150, 140, 125))
    # gavel
    d.rectangle([x + w * 0.62, y + h * 0.30, x + w * 0.92, y + h * 0.44],
                fill=(140, 90, 40))
    d.rectangle([x + w * 0.74, y + h * 0.44, x + w * 0.80, y + h * 0.80],
                fill=(120, 75, 35))
    d.rectangle([x + w * 0.62, y + h * 0.80, x + w * 0.92, y + h * 0.86],
                fill=(140, 90, 40))
    d.text((x + w * 0.62, y + h * 0.06), "123", font=_scene_font(12),
           fill=RED)


def scene_ballot(d, x, y, w, h):
    """S3: NZ hung parliament — ballot box, paper, 65/130 chip."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(226, 238, 248))
    # parliament building
    d.rectangle([x + w * 0.06, y + h * 0.42, x + w * 0.38, y + h * 0.90],
                fill=(200, 210, 220))
    d.polygon([(x + w * 0.06, y + h * 0.42), (x + w * 0.22, y + h * 0.22),
               (x + w * 0.38, y + h * 0.42)], fill=(150, 165, 185))
    for i in range(3):
        d.rectangle([x + w * (0.11 + i * 0.09), y + h * 0.56,
                     x + w * (0.16 + i * 0.09), y + h * 0.90],
                    fill=(240, 244, 248))
    # ballot box
    d.rectangle([x + w * 0.52, y + h * 0.52, x + w * 0.88, y + h * 0.90],
                fill=(30, 80, 140))
    d.rectangle([x + w * 0.52, y + h * 0.44, x + w * 0.88, y + h * 0.52],
                fill=(24, 64, 112))
    d.rectangle([x + w * 0.63, y + h * 0.20, x + w * 0.77, y + h * 0.46],
                fill=(255, 255, 255), outline=(28, 30, 34))
    d.line([(x + w * 0.66, y + h * 0.34), (x + w * 0.70, y + h * 0.40),
            (x + w * 0.75, y + h * 0.28)], fill=RED, width=2)
    d.rectangle([x + w * 0.55, y + h * 0.06, x + w * 0.86, y + h * 0.18],
                fill=RED)
    d.text((x + w * 0.57, y + h * 0.07), "65/130", font=_scene_font(9),
           fill=(255, 255, 255))


def scene_drones(d, x, y, w, h):
    """S4: drones — pale sky, three drone silhouettes, orange burst."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(222, 235, 246))
    d.ellipse([x + w * 0.68, y + h * 0.08, x + w * 0.98, y + h * 0.38],
              fill=(250, 220, 120))
    for fx, fy, s in [(0.18, 0.30, 1.0), (0.45, 0.55, 0.8),
                      (0.62, 0.28, 0.65)]:
        cx, cy = P(fx, fy)
        r = h * 0.16 * s
        d.rectangle([cx - r * 2.2, cy - r * 0.4, cx + r * 2.2, cy + r * 0.4],
                    fill=(40, 44, 52))
        d.rectangle([cx - r * 0.4, cy - r * 2.2, cx + r * 0.4, cy + r * 2.2],
                    fill=(40, 44, 52))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 44, 52))
    # interception burst
    bx, by = P(0.82, 0.72)
    for dx_, dy_ in [(0, -1), (0.7, -0.7), (1, 0), (0.7, 0.7), (0, 1),
                     (-0.7, 0.7), (-1, 0), (-0.7, -0.7)]:
        d.line([(bx, by), (bx + dx_ * w * 0.07, by + dy_ * h * 0.28)],
               fill=(230, 120, 30), width=2)
    d.text((x + w * 0.04, y + h * 0.06), "155", font=_scene_font(12),
           fill=RED)


def scene_chip(d, x, y, w, h):
    """S5: Blackwell — chip under a magnifier, red BANNED tag."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(236, 240, 244))
    cx0, cy0 = P(0.08, 0.24)
    cw, ch = w * 0.42, h * 0.60
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=(40, 44, 52))
    for i in range(3):
        py = cy0 + ch * (0.2 + i * 0.3)
        d.line([(cx0 - w * 0.04, py), (cx0, py)], fill=(200, 170, 60),
               width=2)
        d.line([(cx0 + cw, py), (cx0 + cw + w * 0.04, py)],
               fill=(200, 170, 60), width=2)
    d.text((cx0 + cw * 0.18, cy0 + ch * 0.36), "GB300",
           font=_scene_font(10), fill=(255, 255, 255))
    # magnifier
    mx, my = P(0.72, 0.42)
    mr = h * 0.26
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=RED, width=3)
    d.line([(mx + mr * 0.7, my + mr * 0.7), (mx + mr * 1.5, my + mr * 1.5)],
           fill=RED, width=3)
    d.rectangle([x + w * 0.60, y + h * 0.72, x + w * 0.96, y + h * 0.92],
                fill=RED)
    d.text((x + w * 0.63, y + h * 0.75), "BANNED", font=_scene_font(9),
           fill=(255, 255, 255))


def scene_cloud(d, x, y, w, h):
    """S6: Cloud One — white cloud, server racks, red crack."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(228, 238, 246))
    # server racks
    for fx in (0.08, 0.30, 0.52):
        d.rectangle([x + fx * w, y + h * 0.58, x + (fx + 0.16) * w,
                     y + h * 0.92], fill=(90, 105, 125))
        for i in range(3):
            d.rectangle([x + (fx + 0.02) * w, y + h * (0.63 + i * 0.09),
                         x + (fx + 0.14) * w, y + h * (0.68 + i * 0.09)],
                        fill=(200, 220, 90))
    # cloud
    cx, cy = P(0.68, 0.32)
    d.ellipse([cx - w * 0.20, cy - h * 0.22, cx + w * 0.20, cy + h * 0.22],
              fill=(255, 255, 255), outline=(120, 150, 180))
    d.ellipse([cx - w * 0.12, cy - h * 0.34, cx + w * 0.10, cy + h * 0.10],
              fill=(255, 255, 255))
    # red crack
    d.line([(cx - w * 0.02, cy - h * 0.20), (cx + w * 0.04, cy),
            (cx - w * 0.02, cy + h * 0.18)], fill=RED, width=3)


def scene_storm(d, x, y, w, h):
    """S7: nor'easter — storm cloud, rain, leaning power pole, 500K."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(216, 226, 234))
    cx, cy = P(0.30, 0.34)
    d.ellipse([cx - w * 0.22, cy - h * 0.20, cx + w * 0.22, cy + h * 0.20],
              fill=(90, 100, 115))
    d.ellipse([cx - w * 0.10, cy - h * 0.34, cx + w * 0.14, cy + h * 0.08],
              fill=(110, 120, 135))
    for i in range(5):
        rx = x + w * (0.10 + i * 0.07)
        d.line([(rx, y + h * 0.60), (rx - w * 0.02, y + h * 0.88)],
               fill=(60, 110, 160), width=2)
    # leaning pole
    d.line([(x + w * 0.68, y + h * 0.92), (x + w * 0.78, y + h * 0.30)],
           fill=(90, 70, 50), width=3)
    d.line([(x + w * 0.72, y + h * 0.44), (x + w * 0.86, y + h * 0.40)],
           fill=(90, 70, 50), width=2)
    d.line([(x + w * 0.86, y + h * 0.40), (x + w * 0.86, y + h * 0.52)],
           fill=(90, 70, 50), width=2)
    d.text((x + w * 0.60, y + h * 0.06), "500K DARK", font=_scene_font(9),
           fill=RED)


def scene_trial(d, x, y, w, h):
    """S8: Ebola trial — vial, syringe, green cross, 224 volunteers."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(230, 244, 232))
    # green cross badge
    d.rectangle([x + w * 0.06, y + h * 0.10, x + w * 0.20, y + h * 0.42],
                fill=(255, 255, 255), outline=(46, 125, 60))
    d.rectangle([x + w * 0.10, y + h * 0.16, x + w * 0.16, y + h * 0.36],
                fill=(46, 125, 60))
    d.rectangle([x + w * 0.075, y + h * 0.21, x + w * 0.185, y + h * 0.31],
                fill=(46, 125, 60))
    # vial
    d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.46, y + h * 0.90],
                fill=(255, 255, 255), outline=(28, 30, 34))
    d.rectangle([x + w * 0.33, y + h * 0.20, x + w * 0.43, y + h * 0.30],
                fill=(120, 140, 160))
    d.rectangle([x + w * 0.32, y + h * 0.58, x + w * 0.44, y + h * 0.88],
                fill=(120, 200, 120))
    # syringe
    d.line([(x + w * 0.58, y + h * 0.84), (x + w * 0.88, y + h * 0.24)],
           fill=(150, 150, 150), width=4)
    d.rectangle([x + w * 0.62, y + h * 0.52, x + w * 0.74, y + h * 0.72],
                fill=(255, 255, 255), outline=(28, 30, 34))
    d.rectangle([x + w * 0.66, y + h * 0.60, x + w * 0.70, y + h * 0.68],
                fill=(120, 200, 120))
    d.text((x + w * 0.55, y + h * 0.06), "224", font=_scene_font(11),
           fill=(46, 125, 60))


def scene_hunger(d, x, y, w, h):
    """S9: hunger — wheat stalks, empty bowl, red 16."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(248, 240, 216))
    for fx in (0.16, 0.30):
        sx = x + fx * w
        d.line([(sx, y + h * 0.90), (sx, y + h * 0.30)], fill=(180, 140, 60),
               width=2)
        for i in range(3):
            gy = y + h * (0.34 + i * 0.14)
            d.ellipse([sx - w * 0.035, gy, sx + w * 0.035, gy + h * 0.12],
                      fill=(220, 170, 60))
    # empty bowl
    bx, by = P(0.68, 0.66)
    d.polygon([(bx - w * 0.16, by), (bx + w * 0.16, by),
               (bx + w * 0.11, by + h * 0.22),
               (bx - w * 0.11, by + h * 0.22)], fill=(200, 190, 170))
    d.ellipse([bx - w * 0.16, by - h * 0.05, bx + w * 0.16, by + h * 0.05],
              fill=(230, 222, 205))
    d.text((x + w * 0.62, y + h * 0.06), "16", font=_scene_font(12),
           fill=RED)


def scene_dove(d, x, y, w, h):
    """S10: Gaza ceasefire — white dove, olive branch, grey broken wall."""
    P = _u(x, y, w, h)
    d.rectangle([x, y, x + w, y + h], fill=(220, 236, 248))
    # broken wall
    d.rectangle([x, y + h * 0.78, x + w * 0.42, y + h], fill=(160, 160, 155))
    d.rectangle([x + w * 0.58, y + h * 0.86, x + w, y + h],
                fill=(160, 160, 155))
    # dove body
    cx, cy = P(0.45, 0.45)
    d.ellipse([cx - w * 0.16, cy - h * 0.14, cx + w * 0.16, cy + h * 0.14],
              fill=(255, 255, 255))
    d.ellipse([cx + w * 0.08, cy - h * 0.26, cx + w * 0.20, cy - h * 0.06],
              fill=(255, 255, 255))
    d.ellipse([cx + w * 0.17, cy - h * 0.24, cx + w * 0.19, cy - h * 0.22],
              fill=(28, 30, 34))
    # wing
    d.polygon([(cx - w * 0.10, cy - h * 0.10), (cx - w * 0.02, cy - h * 0.42),
               (cx + w * 0.10, cy - h * 0.08)], fill=(235, 235, 235),
              outline=(180, 180, 180))
    # olive branch
    d.line([(cx + w * 0.18, cy + h * 0.02), (cx + w * 0.34, cy + h * 0.10)],
           fill=(46, 125, 60), width=2)
    for dx_, dy_ in [(0.02, -0.04), (0.06, 0.0), (0.10, 0.04)]:
        d.ellipse([cx + w * (0.24 + dx_) - 3, cy + h * (0.06 + dy_) - 2,
                   cx + w * (0.24 + dx_) + 3, cy + h * (0.06 + dy_) + 2],
                  fill=(46, 125, 60))


_SCENE_FONT_CACHE = {}


def _scene_font(size):
    if size not in _SCENE_FONT_CACHE:
        try:
            from PIL import ImageFont
            _SCENE_FONT_CACHE[size] = ImageFont.truetype(
                SANS_BOLD, size)
        except Exception:
            from PIL import ImageFont
            _SCENE_FONT_CACHE[size] = ImageFont.load_default()
    return _SCENE_FONT_CACHE[size]


SCENES = {1: scene_eu, 2: scene_chips, 3: scene_wallstreet,
          4: scene_ballot, 5: scene_drones, 6: scene_cloud,
          7: scene_hormuz, 8: scene_court, 9: scene_trial,
          10: scene_hunger, 11: scene_dove, 12: scene_chip,
          13: scene_storm}


def draw_scene(d, num, x, y, w, h):
    SCENES[num](d, x, y, w, h)


if __name__ == "__main__":
    sys.exit(main())
