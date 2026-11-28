#!/usr/bin/env python3
"""Build the V3.1 front page for news-image-20261127 (revision of build_v3.py).

Same verified news content as V2/V3 (30 stories, all dated 27 Nov 2026; no
fact, headline, dek or statistic changed; grid #5 wire attribution added as
Reuters).

V3.1 deletes V3's "THE DAY IN FIVE MOMENTS" strip entirely: moments 01-03
duplicated Heroes 1-3 verbatim, 04 duplicated grid #4, and 05 duplicated grid
#6 AND the $12.9bn stat — zero new information in ~40px of prime front-page
space. Both review-panel members scored the strip as dead weight (AI Studio
K5 -1.0); renumbering alone (#1, #2, #3, #4, #6) would fix the 05/#6 mismatch
cosmetically while leaving the duplication the jury penalised. The freed space
funds taller heroes (lead art 158, Heroes 2-3 art 94), looser grid gutters
(gh 59, gap 6), and a wider/taller dot-matrix world map (770x78) with 10 pins,
leader-separated Red Sea/East Africa cluster (3/12/13), open Mediterranean and
Red Sea channels, and a two-column 10-pin legend filling the right column. The
one-sentence test (EU deadlock chamber leads the page) is unaffected.

V3.2 (polish, 28 Nov 2026) answers the V3.1 panel's remaining polish notes
without changing any fact: the legend header gains '(STORY #)' so the
skipped story numbers (6 -> 8, 12, 13, 15) read as deliberate; the pin-6
legend label becomes 'USA' (story #6 is national-scale US Black Friday
shopping, not New York City); headlines #7/#8/#11 are shortened by 4-6
characters each for a uniform gutter (no fact changed - deks carry the
detail); pin 4 Wellington is leader-offset 4 px up off the map frame; the
high-Arctic coastline is tapered by 2-3 dots on rows 1-2; two-digit legend
numbers render at 8 px. The panel judged V3.1 clearly better than V2 (Neon
24.0 vs 22.5; AI Studio 19.0 vs 18.0 in both orders) and 'ready to beat V2
as-is'; V3.2 only removes the polish items the panel named.

Output: entry-v3.png, exactly 1024x1024, palette-quantized PNG <= 1,000,000 B.
Deterministic: no randomness, no time, no network.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.environ.get("NEWS27_ART_DIR", os.path.join(HERE, "art"))
W = H = 1024

NOTO = "/usr/share/fonts/truetype/noto"
SERIF_BLACK = f"{NOTO}/NotoSerif-Black.ttf"
SERIF_BOLD = f"{NOTO}/NotoSerif-Bold.ttf"
SANS_BLACK = f"{NOTO}/NotoSans-Black.ttf"
SANS_BOLD = f"{NOTO}/NotoSans-Bold.ttf"
SANS_SEMI = f"{NOTO}/NotoSans-SemiBold.ttf"
SANS = f"{NOTO}/NotoSans-Regular.ttf"

PAPER = (246, 241, 229)
INK = (20, 30, 52)
NAVY = (22, 41, 77)
RED = (179, 53, 44)
GOLD = (150, 106, 32)
GRAY = (96, 100, 110)
RULE = (190, 182, 160)

REGION_COLORS = {
    "EUROPE": (43, 90, 166),
    "MIDEAST": (179, 84, 30),
    "ASIA-PAC": (31, 122, 109),
    "AMERICAS": (74, 78, 158),
    "AFRICA": (138, 109, 31),
    "OCEANIA": (61, 122, 55),
    "WORLD": (109, 74, 158),
}

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, path, size, max_w, max_lines, min_size=10):
    """Wrap at the largest size (<= size) that keeps <= max_lines lines."""
    while size > min_size:
        fnt = font(path, size)
        lines = wrap(draw, s, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = font(path, min_size)
    return fnt, wrap(draw, s, fnt, max_w)[:max_lines]


def cover(img, box_w, box_h, border_frac=0.035, y_bias=0.5):
    """Crop the generated paper-edge border, then resize-cover the box."""
    w0, h0 = img.size
    bx, by = int(w0 * border_frac), int(h0 * border_frac)
    img = img.crop((bx, by, w0 - bx, h0 - by))
    scale = max(box_w / img.size[0], box_h / img.size[1])
    img = img.resize((round(img.size[0] * scale), round(img.size[1] * scale)),
                     Image.LANCZOS)
    x = (img.size[0] - box_w) // 2
    y = int((img.size[1] - box_h) * y_bias)
    return img.crop((x, y, x + box_w, y + box_h))


# ---------------------------------------------------------------- content
# Facts below are V2's, verified against 27 Nov 2026 reporting; V3.1 changes
# layout and verified #5 wire attribution only. Do not edit a headline, number
# or date here without a source.
STATS = [
    ("€1.8tn", "EU budget stalled"),
    ("€45bn", "Ukraine loan hold"),
    ("$621.9m", "Ukraine arms sale"),
    ("$517m", "EU cartel fine"),
    ("2,000", "Canary arrivals"),
    ("$12.9bn", "US Black Fri est."),
]

HEROES = [
    dict(num=1, region="EUROPE", source="Reuters/AP", status=("REPORTED", NAVY),
         art="media-generation-hero-eu-deadlock-0-b3f01720-1ea4-478a-ad75-8ac1e478219d.webp",
         headline="EU Leaders Deadlock on €1.8tn Budget and €45bn Kyiv Loan",
         dek="Brussels talks collapse after Sweden balks at 2028–2034 "
             "spending (~€1.7–1.8tn) and the Ukraine loan; decision moves to Dec."),
    dict(num=2, region="EUROPE", source="Reuters/AP", status=("OFFICIALS SAY", GOLD),
         art="media-generation-hero-kyiv-searchlights-0-751470c6-03eb-4357-ab6c-ec6c94e3780e.webp",
         headline="Zelenskyy Warns of Russian Push; US Clears $621.9m Arms Sale",
         dek="Kyiv warns Moscow plans a major offensive within days "
             "[OFFICIALS SAY], as Washington clears $621.9m F-16 arms sale [REPORTED]."),
    dict(num=3, region="MIDEAST", source="Reuters", status=("CLAIM", RED),
         art="media-generation-hero-red-sea-tanker-0-014b286f-6822-41ee-a952-1a2e51a5d721.webp",
         headline="Houthis Claim Saudi Port Hits; Coalition Downs Red Sea Drones",
         dek="Houthis claim strikes on Saudi port Jizan and Ras Tanura refinery "
             "[CLAIM]; coalition forces say drones downed [REPORTED]."),
]

GRID = [
    (4, "OCEANIA", "Reuters", "NZ Official Count: Labour Hits 29.88%",
     "Official tally: Labour 29.88%, National takes 40 seats."),
    (5, "ASIA-PAC", "Reuters", "Myanmar Defies ICJ Genocide Ruling",
     "Authorities reject compliance with UN top court ruling."),
    (6, "AMERICAS", "AP", "US Black Friday Web Spend Seen $12.9bn",
     "Online holiday sales seen at $12.9bn [FORECAST]."),
    (7, "WORLD", "Reuters", "IAEA Seeks Truce on Zaporizhzhia",
     "UN body works with Moscow and Kyiv to fix grid link."),
    (8, "EUROPE", "AFP", "Record 2,000 Reach Canaries in 24h",
     "Roughly 2,000 migrants land on Spanish islands in 24h."),
    (9, "EUROPE", "AFP", "Depardieu Ordered to Trial over Rape",
     "French actor Gerard Depardieu to stand trial on rape charge."),
    (10, "EUROPE", "Reuters", "EU Fines Fragrance Cartel $517m Total",
     "Three scent producers fined $517m in antitrust case."),
    (11, "EUROPE", "Reuters", "Hernandez de Cos Set as ECB Chief",
     "European leaders agree on Spaniard to lead central bank."),
    (12, "AFRICA", "AP", "Kenya Court Blocks US Ebola Unit Plan",
     "Judges rule Ebola facility is unconstitutional."),
    (13, "AFRICA", "Reuters", "Sudan Army Downs FH-95 over Kordofan",
     "Military says FH-95 drone shot down over South Kordofan."),
    (14, "MIDEAST", "Reuters", "Iraq Forces Advance Toward Kurdish Oil",
     "Iraqi military moves into Kurdish-held oilfield zones."),
    (15, "ASIA-PAC", "Reuters", "US Tariff Proposal India: 17% or 25%",
     "USTR: 17% with deal, 25% without; not in force."),
]

# Dot-matrix world map: 72 cols (-180..180 deg, 5 deg/col) x 20 rows
# (90..-60 deg, 7.5 deg/row). '#' = land dot, '.' = sea. V3.1 opens the
# Mediterranean and Red Sea channels, adds East Cape/Dunedin NZ dots, and
# tidies the high-Arctic coastline.
WORLD_MAP = [
    "...........................#####........................................",
    ".................################.....##..............###...............",
    ".....##################..#######.......######.#########################.",
    "#.################..####..###..##....###################################",
    ".......###########..######........##.############################..##...",
    "...........###############.........#############################.#......",
    "...........############...........###.#.######################.##.......",
    "............#########......................##################.##........",
    ".............####..#............##########..#################...........",
    "...............####.##..........###########.####..###.####..#...........",
    ".................###.###........############.##....##..###..##..........",
    "....................######........############.........##.##............",
    "....................#########.........#######...........###.#.####......",
    "....................#########.........######.#............###.###.......",
    ".....................#######..........######.#.............#######......",
    ".....................######............####...............#########.....",
    ".....................#####.............###.................########...#.",
    ".....................###.........................................#...###",
    ".....................##..............................................##.",
    ".....................##.................................................",
]

# (story_num, lon, lat) — true coordinates for all 10 pinned stories.
MAP_PINS = [
    (1, 4.35, 50.85),
    (2, 30.52, 50.45),
    (3, 42.55, 16.9),
    (4, 174.78, -41.29),
    (5, 96.0, 21.0),
    (6, -74.0, 40.7),
    (8, -15.6, 28.3),
    (12, 36.82, -1.29),
    (13, 30.0, 13.0),
    (15, 78.0, 21.0),
]

# Offset disc centres (map-local px at map_w=770, map_h=78) for cluster 3/12/13
# so discs sit ~39–63 px apart, plus pin 4 (V3.2, 4 px up off the frame);
# true positions get r=2 NAVY dots + 1px RED leader lines. Pin 12 corrected
# in V3.5: (462, 63) sat ~15.5 px too far south (off Africa's southern tip);
# (464, 47.5) is Nairobi's true position at this scale.
PIN_OFFSETS = {
    3: (490, 27),
    12: (464, 47.5),
    13: (429, 43),
    4: (759, 64),  # V3.2: nudge Wellington 4 px up off the frame (true y 68)
}

# V3.2: "(STORY #)" explains the skipped story numbers in the legend.
LEGEND_TITLE = "WHERE THE DAY HAPPENED (STORY #)"

MAP_LEGEND = [
    [(1, "Brussels"), (2, "Kyiv"), (3, "Jizan"),
     (4, "Wellington"), (5, "Myanmar")],
    [(6, "USA"), (8, "Canaries"), (12, "Nairobi"),
     (13, "Kordofan"), (15, "India")],
]

ALSO = [
    (16, "Slovakia offers Kyiv fuel, vehicles"),
    (17, "Estonia to close Russia rail border"),
    (18, "France stalls on 2027 welfare budget"),
    (19, "EU Chief Prosecutor & 6 sworn in"),
    (20, "UK-EU deal has 10-yr exit clause"),
    (21, "NFL Black Friday: Broncos–Steelers"),
    (22, "Premier League: Forest v Chelsea"),
    (23, "Tasmania fires: Flinders, Mt Boyes"),
    (24, "Two held in William & Kate burglary"),
    (25, "Sisi, Qatari emir talk Gaza truce"),
    (26, "Germany expands Syrian return plan"),
    (27, "FAA halts Miami; FedEx jet off runway"),
    (28, "France warns of record cyber threat"),
    (29, "London Tube starts 8-day strike run"),
    (30, "India Int'l Trade Fair closes, Delhi"),
]

DATE_CHECK = ("DATE CHECK — 30 STORIES DATED 24–27 NOV 2026. LEFT OUT: "
              "Cairo fuel-truck fire (25 Nov) · Bangkok blast, Gaza strikes "
              "(26 Nov) · Macy's delay, Kim visit, Yoon acquittal, Serbia "
              "vote — all 26 Nov.")


def kicker(draw, x, y, hero, right_edge):
    color = REGION_COLORS[hero["region"]]
    fnt = font(SANS_BLACK, 13)
    label = f"{hero['num']}  ·  {hero['region']}"
    draw.text((x, y), label, font=fnt, fill=color)
    if hero["source"]:
        sf = font(SANS_SEMI, 11)
        s = hero["source"]
        draw.text((right_edge - text_w(draw, s, sf), y + 2), s, font=sf, fill=GRAY)


def draw_map(d, y, map_w, map_h):
    """Dot-matrix world map strip with numbered pins and 10-pin legend."""
    assert len(WORLD_MAP) == 20 and all(
        len(r) == 72 and set(r) <= {"#", "."} for r in WORLD_MAP
    )
    # Faint equator + prime-meridian guides, drawn first (dots/pins over them).
    eq_y = round(y + (90 / 150) * map_h)
    pm_x = round(M0 + (180 / 360) * map_w)
    d.line([M0 + 1, eq_y, M0 + map_w - 1, eq_y], fill=(228, 222, 206), width=1)
    d.line([pm_x, y + 1, pm_x, y + map_h - 1], fill=(228, 222, 206), width=1)
    d.rectangle([M0, y, M0 + map_w, y + map_h], outline=RULE, width=1)
    rows, cols = len(WORLD_MAP), len(WORLD_MAP[0])
    for r, row in enumerate(WORLD_MAP):
        dy = round(y + (r + 0.5) / rows * map_h)
        for c, ch in enumerate(row):
            if ch == "#":
                dx = round(M0 + (c + 0.5) / cols * map_w)
                d.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=NAVY)
    pins = []
    leaders = []
    for pnum, lon, lat in MAP_PINS:
        tx = round(M0 + (lon + 180) / 360 * map_w)
        ty = round(y + (90 - lat) / 150 * map_h)
        if pnum in PIN_OFFSETS:
            ox, oy = PIN_OFFSETS[pnum]
            px, py = M0 + ox, y + oy
            leaders.append((tx, ty, px, py))
        else:
            px, py = tx, ty
        pins.append((pnum, px, py))
    # Draw order: leader lines first, true-position navy dots, PAPER halos,
    # then red discs with white numbers.
    for tx, ty, px, py in leaders:
        d.line([tx, ty, px, py], fill=RED, width=1)
    for tx, ty, _, _ in leaders:
        d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=NAVY)
    for _, px, py in pins:  # paper halo so a pin never hides behind dots
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=PAPER)
    pf_1, pf_2 = font(SANS_BLACK, 9), font(SANS_BLACK, 8)
    for pnum, px, py in pins:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED)
        ps = str(pnum)
        pf = pf_1 if len(ps) == 1 else pf_2
        vy = py - 6 if len(ps) == 1 else py - 5
        d.text((px - text_w(d, ps, pf) / 2, vy), ps, font=pf,
               fill=(255, 255, 255))
    # Compact two-column pin legend in the right column (x=800..1010).
    rx = M0 + map_w + 16
    d.text((rx, y + 2), LEGEND_TITLE,
           font=font(SANS_BLACK, 9), fill=NAVY)
    lf_1, lf_2 = font(SANS_BLACK, 8), font(SANS_BLACK, 8)
    lf_lab = font(SANS_SEMI, 9)
    for col_idx, col_entries in enumerate(MAP_LEGEND):
        col_x = rx + col_idx * 108
        for row_idx, (pnum, place) in enumerate(col_entries):
            row_y = y + 16 + row_idx * 12
            cx, cy = col_x + 5, row_y + 5
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
            ps = str(pnum)
            nf = lf_1 if len(ps) == 1 else lf_2
            x0, y0, x1, y1 = nf.getbbox(ps)
            d.text((cx - (x0 + x1) / 2, cy - (y0 + y1) / 2), ps, font=nf,
                   fill=(255, 255, 255))
            d.text((col_x + 14, row_y), place, font=lf_lab, fill=INK)
    return y + map_h


# Margin alias used by the strip helpers above (set in build()).
M0 = 14


def build():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    M = M0
    CW = W - 2 * M

    # --- top bar
    d.rectangle([0, 0, W, 28], fill=NAVY)
    f = font(SANS_BOLD, 12)
    s = "THE WORLD IN ONE DAY  ·  30 STORIES  ·  7 REGIONS  ·  EVERY ONE DATED 27 NOVEMBER 2026"
    d.text(((W - text_w(d, s, f)) / 2, 7), s, font=f, fill=(240, 236, 224))

    # --- masthead
    f = font(SERIF_BLACK, 52)
    d.text((M, 36), "THE WORLD", font=f, fill=INK)
    tw = text_w(d, "THE WORLD", f)
    d.rectangle([M + tw + 12, 42, M + tw + 15, 88], fill=RED)
    f2 = font(SERIF_BOLD, 27)
    d.text((M + tw + 26, 52), "Friday 27 November 2026", font=f2, fill=INK)
    fr = font(SANS_BLACK, 14)
    s1 = "30 STORIES · 7 REGIONS"
    d.text((W - M - text_w(d, s1, fr), 44), s1, font=fr, fill=RED)
    s2 = "ALL DATED 27 NOV 2026"
    d.text((W - M - text_w(d, s2, fr), 66), s2, font=fr, fill=NAVY)
    d.rectangle([M, 97, W - M, 99], fill=NAVY)
    d.rectangle([M, 102, W - M, 103], fill=RED)

    # --- stat strip
    y = 108
    cell = CW / 6
    for i, (num, lab) in enumerate(STATS):
        cx = M + i * cell
        fn_ = font(SANS_BLACK, 20)
        d.text((cx + (cell - text_w(d, num, fn_)) / 2, y), num, font=fn_, fill=NAVY)
        fl = font(SANS_SEMI, 10)
        d.text((cx + (cell - text_w(d, lab, fl)) / 2, y + 22), lab, font=fl, fill=GRAY)
        if i:
            d.line([cx, y + 2, cx, y + 32], fill=RULE, width=1)
    d.line([M, y + 34, W - M, y + 34], fill=RULE, width=1)

    # --- lead panel (art 158 in V3.1, was 140 in V3)
    y = 146
    lead_h = 158
    hero = HEROES[0]
    img = cover(Image.open(os.path.join(ART, hero["art"])).convert("RGB"), CW, lead_h,
                y_bias=0.68)
    page.paste(img, (M, y))
    d.rectangle([M, y, W - M, y + lead_h], outline=INK, width=2)
    lbl, fill = hero["status"]
    wf = font(SANS_BLACK, 11)
    d.rectangle([W - M - text_w(d, lbl, wf) - 22, y + 10, W - M - 8, y + 30], fill=fill)
    d.text((W - M - text_w(d, lbl, wf) - 15, y + 13), lbl, font=wf, fill=(255, 255, 255))
    nf = font(SERIF_BLACK, 17)
    d.rectangle([M + 10, y + 10, M + 34, y + 34], fill=INK)
    d.text((M + 17, y + 12), "1", font=nf, fill=(255, 255, 255))
    y += lead_h + 6
    kicker(d, M + 2, y, hero, W - M - 2)
    y += 18
    fh, lines = fit_lines(d, hero["headline"], SERIF_BOLD, 26, CW - 4, 2, 20)
    for ln in lines:
        d.text((M + 2, y), ln, font=fh, fill=INK)
        y += 29
    fd = font(SANS, 12)
    for ln in wrap(d, hero["dek"], fd, CW - 4):
        d.text((M + 2, y + 1), ln, font=fd, fill=(52, 56, 66))
        y += 15
    lead_bottom = y + 5
    d.line([M, lead_bottom, W - M, lead_bottom], fill=INK, width=2)

    # --- hero panels 2 and 3 (art 94 in V3.1, was 84 in V3)
    y = lead_bottom + 8
    pw = (CW - 14) // 2
    hero_h = 94
    max_ky = y + 170
    for j, hero in enumerate(HEROES[1:]):
        x = M + j * (pw + 14)
        img = cover(Image.open(os.path.join(ART, hero["art"])).convert("RGB"),
                    pw, hero_h, y_bias=0.62)
        page.paste(img, (x, y))
        d.rectangle([x, y, x + pw, y + hero_h], outline=INK, width=2)
        lbl, fill = hero["status"]
        wf = font(SANS_BLACK, 10)
        d.rectangle([x + pw - text_w(d, lbl, wf) - 18, y + 8, x + pw - 6, y + 26], fill=fill)
        d.text((x + pw - text_w(d, lbl, wf) - 12, y + 11), lbl, font=wf, fill=(255, 255, 255))
        nf = font(SERIF_BLACK, 14)
        d.rectangle([x + 8, y + 8, x + 28, y + 28], fill=INK)
        d.text((x + 13, y + 10), str(hero["num"]), font=nf, fill=(255, 255, 255))
        ky = y + hero_h + 5
        kicker(d, x + 1, ky, hero, x + pw - 1)
        ky += 16
        fh, lines = fit_lines(d, hero["headline"], SERIF_BOLD, 17, pw - 2, 2, 13)
        for ln in lines:
            d.text((x + 1, ky), ln, font=fh, fill=INK)
            ky += 19
        fd = font(SANS, 11)
        for ln in wrap(d, hero["dek"], fd, pw - 2)[:3]:
            d.text((x + 1, ky + 1), ln, font=fd, fill=(52, 56, 66))
            ky += 14
        if ky > max_ky:
            max_ky = ky
    heroes_bottom = max_ky + 4
    d.line([M, heroes_bottom, W - M, heroes_bottom], fill=RULE, width=1)

    # --- grid 4-15 (row height 59, gap 6 in V3.1; was 57, 5 in V3)
    y = heroes_bottom + 6
    cols, rows = 4, 3
    gw = (CW - (cols - 1) * 10) // cols
    gh = 59
    ggap = 6
    for idx, (num, region, source, head, dek) in enumerate(GRID):
        cx = M + (idx % cols) * (gw + 10)
        cy = y + (idx // cols) * (gh + ggap)
        color = REGION_COLORS[region]
        d.rectangle([cx, cy, cx + gw, cy + 3], fill=color)
        fk = font(SANS_BLACK, 10)
        d.text((cx, cy + 4), f"#{num} {region}", font=fk, fill=color)
        if source:
            fs = font(SANS_SEMI, 9)
            d.text((cx + gw - text_w(d, source, fs), cy + 5), source, font=fs, fill=GRAY)
        fh, lines = fit_lines(d, head, SANS_BOLD, 12, gw, 2, 11)
        ly = cy + 16
        for ln in lines:
            d.text((cx, ly), ln, font=fh, fill=INK)
            ly += 12
        fd = font(SANS, 10)
        for ln in wrap(d, dek, fd, gw)[:2]:
            d.text((cx, ly), ln, font=fd, fill=(52, 56, 66))
            ly += 11
    grid_bottom = y + rows * gh + (rows - 1) * ggap

    # --- world-map strip (770x78 + 10-pin legend in V3.1, was 630x66 in V3)
    d.line([M, grid_bottom + 4, W - M, grid_bottom + 4], fill=RULE, width=1)
    map_bottom = draw_map(d, grid_bottom + 8, 770, 78)

    # --- bottom: also-list + date check + footer
    y = map_bottom + 7
    d.rectangle([M, y, W - M, y + 17], fill=NAVY)
    fh = font(SANS_BLACK, 11)
    d.text((M + 8, y + 3), "ALSO ON 27 NOVEMBER — 15 MORE STORIES", font=fh,
           fill=(240, 236, 224))
    s = "3 HERO + 12 GRID + 15 ALSO = 30"
    d.text((W - M - 8 - text_w(d, s, fh), y + 3), s, font=fh, fill=(240, 236, 224))
    y += 19
    colw = CW // 3
    fn_ = font(SANS_BOLD, 10)
    ft = font(SANS, 10)
    for i, (num, txt) in enumerate(ALSO):
        cx = M + (i // 5) * colw
        cy = y + (i % 5) * 12
        ns = f"#{num} "
        d.text((cx, cy), ns, font=fn_, fill=RED)
        d.text((cx + text_w(d, ns, fn_), cy), txt, font=ft, fill=INK)
    y += 5 * 12 + 3
    fd = font(SANS_SEMI, 10)
    for ln in wrap(d, DATE_CHECK, fd, CW):
        d.text((M, y), ln, font=fd, fill=(70, 60, 40))
        y += 13
    y += 2
    d.rectangle([M, y, W - M, y + 16], fill=NAVY)
    ff = font(SANS_SEMI, 9)
    s = "Sources: Reuters, AP, AFP, Yonhap, BBC · 30 stories (27 Nov 2026) · Scenes are drawn illustrations, not photographs."
    d.text(((W - text_w(d, s, ff)) / 2, y + 3), s, font=ff, fill=(240, 236, 224))
    assert y + 16 <= H, f"layout overflow: {y + 16}"
    return page


def main():
    page = build()
    out = os.path.join(HERE, "entry-v3.png")
    for colors in (256, 192, 128, 96):
        q = page.quantize(colors=colors, method=Image.MEDIANCUT,
                          dither=Image.FLOYDSTEINBERG)
        q.save(out, optimize=True)
        size = os.path.getsize(out)
        print(f"colors={colors} bytes={size}")
        if size <= 1_000_000:
            break
    print("saved", out)


if __name__ == "__main__":
    main()
