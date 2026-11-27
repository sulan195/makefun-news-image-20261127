#!/usr/bin/env python3
"""Build the V2 front page for news-image-20261127 (revision of a065330).

Same verified news content as V1 (30 stories, all dated 27 Nov 2026), new
visual execution: three rich editorial illustrations (generated in-session,
stored under art/) composed with crisp programmatic typography via PIL.
Output: entry.png, exactly 1024x1024, palette-quantized PNG <= 1,048,576 B.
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


def chip(draw, x, y, label, fill, fnt_size=11):
    fnt = font(SANS_BLACK, fnt_size)
    w_ = text_w(draw, label, fnt) + 14
    draw.rectangle([x, y, x + w_, y + fnt_size + 9], fill=fill)
    draw.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w_


# ---------------------------------------------------------------- content
STATS = [
    ("€1.8tn", "EU budget stalled"),
    ("€45bn", "Ukraine loan hold"),
    ("$621.9m", "US Ukraine aid"),
    ("$517m", "EU cartel fine"),
    ("2,000", "Canary arrivals"),
    ("$12.9bn", "US Black Fri est."),
]

HEROES = [
    dict(num=1, region="EUROPE", source="Reuters/AP", status=("REPORTED", NAVY),
         art="media-generation-hero-eu-deadlock-0-b3f01720-1ea4-478a-ad75-8ac1e478219d.webp",
         headline="EU Leaders Deadlock on €1.8tn Budget and €45bn Kyiv Loan",
         dek="Brussels talks collapse after Sweden walks out over 2028–2034 "
             "spending (~€1.7–1.8tn) and the Ukraine loan; decision moves to Dec."),
    dict(num=2, region="EUROPE", source="Reuters/AP", status=("OFFICIALS SAY", GOLD),
         art="media-generation-hero-kyiv-searchlights-0-751470c6-03eb-4357-ab6c-ec6c94e3780e.webp",
         headline="Zelenskyy Warns of Russian Push; US Clears $621.9m Aid",
         dek="Kyiv warns Moscow plans a major offensive within days "
             "[OFFICIALS SAY], as Washington approves $621.9m military aid [REPORTED]."),
    dict(num=3, region="MIDEAST", source="Reuters", status=("CLAIM", RED),
         art="media-generation-hero-red-sea-tanker-0-014b286f-6822-41ee-a952-1a2e51a5d721.webp",
         headline="Houthis Claim Saudi Port Hits; Coalition Downs Red Sea Drones",
         dek="Houthis claim strikes on Saudi port Jizan and Ras Tanura refinery "
             "[CLAIM]; coalition forces say drones downed [REPORTED]."),
]

GRID = [
    (4, "OCEANIA", "Reuters", "NZ Official Count: Labour Hits 29.88%",
     "Official tally: Labour 29.88%, National takes 40 seats."),
    (5, "ASIA-PAC", "", "Myanmar Defies ICJ Genocide Ruling",
     "Authorities reject compliance with UN top court ruling."),
    (6, "AMERICAS", "AP", "US Black Friday Web Spend Seen $12.9bn",
     "Online holiday sales seen at $12.9bn [FORECAST]."),
    (7, "WORLD", "Reuters", "IAEA Seeks Truce on Zaporizhzhia Power",
     "UN body works with Moscow and Kyiv to fix grid link."),
    (8, "EUROPE", "AFP", "Record 2,000 Reach Canaries in One Day",
     "Roughly 2,000 migrants land on Spanish islands in 24h."),
    (9, "EUROPE", "AFP", "Depardieu Ordered to Trial over Rape",
     "French actor Gerard Depardieu to stand trial on rape charge."),
    (10, "EUROPE", "Reuters", "EU Fines Fragrance Cartel $517m Total",
     "Three scent producers fined $517m in antitrust case."),
    (11, "EUROPE", "Reuters", "Hernandez de Cos Set as Next ECB Chief",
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

DATE_CHECK = ("DATE CHECK — ALL 30 STORIES REPORTED 27 NOV 2026. LEFT OUT: "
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


def build():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    M = 14                      # side margin
    CW = W - 2 * M              # content width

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
    y = 110
    cell = CW / 6
    for i, (num, lab) in enumerate(STATS):
        cx = M + i * cell
        fn_ = font(SANS_BLACK, 20)
        d.text((cx + (cell - text_w(d, num, fn_)) / 2, y), num, font=fn_, fill=NAVY)
        fl = font(SANS_SEMI, 10)
        d.text((cx + (cell - text_w(d, lab, fl)) / 2, y + 25), lab, font=fl, fill=GRAY)
        if i:
            d.line([cx, y + 2, cx, y + 32], fill=RULE, width=1)
    d.line([M, y + 40, W - M, y + 40], fill=RULE, width=1)

    # --- lead panel
    y = 158
    hero = HEROES[0]
    img = cover(Image.open(os.path.join(ART, hero["art"])).convert("RGB"), CW, 178,
                y_bias=0.68)
    page.paste(img, (M, y))
    d.rectangle([M, y, W - M, y + 178], outline=INK, width=2)
    lbl, fill = hero["status"]
    wf = font(SANS_BLACK, 11)
    d.rectangle([W - M - text_w(d, lbl, wf) - 22, y + 10, W - M - 8, y + 30], fill=fill)
    d.text((W - M - text_w(d, lbl, wf) - 15, y + 13), lbl, font=wf, fill=(255, 255, 255))
    nf = font(SERIF_BLACK, 17)
    d.rectangle([M + 10, y + 10, M + 34, y + 34], fill=INK)
    d.text((M + 17, y + 12), "1", font=nf, fill=(255, 255, 255))
    y += 186
    kicker(d, M + 2, y, hero, W - M - 2)
    y += 19
    fh, lines = fit_lines(d, hero["headline"], SERIF_BOLD, 26, CW - 4, 2, 20)
    for ln in lines:
        d.text((M + 2, y), ln, font=fh, fill=INK)
        y += 30
    fd = font(SANS, 12)
    for ln in wrap(d, hero["dek"], fd, CW - 4):
        d.text((M + 2, y + 1), ln, font=fd, fill=(52, 56, 66))
        y += 16
    lead_bottom = y + 6
    d.line([M, lead_bottom, W - M, lead_bottom], fill=INK, width=2)

    # --- hero panels 2 and 3
    y = lead_bottom + 10
    pw = (CW - 14) // 2
    for j, hero in enumerate(HEROES[1:]):
        x = M + j * (pw + 14)
        img = cover(Image.open(os.path.join(ART, hero["art"])).convert("RGB"), pw, 100)
        page.paste(img, (x, y))
        d.rectangle([x, y, x + pw, y + 100], outline=INK, width=2)
        lbl, fill = hero["status"]
        wf = font(SANS_BLACK, 10)
        d.rectangle([x + pw - text_w(d, lbl, wf) - 18, y + 8, x + pw - 6, y + 26], fill=fill)
        d.text((x + pw - text_w(d, lbl, wf) - 12, y + 11), lbl, font=wf, fill=(255, 255, 255))
        nf = font(SERIF_BLACK, 14)
        d.rectangle([x + 8, y + 8, x + 28, y + 28], fill=INK)
        d.text((x + 13, y + 10), str(hero["num"]), font=nf, fill=(255, 255, 255))
        ky = y + 106
        kicker(d, x + 1, ky, hero, x + pw - 1)
        ky += 17
        fh, lines = fit_lines(d, hero["headline"], SERIF_BOLD, 17, pw - 2, 2, 13)
        for ln in lines:
            d.text((x + 1, ky), ln, font=fh, fill=INK)
            ky += 20
        fd = font(SANS, 11)
        for ln in wrap(d, hero["dek"], fd, pw - 2)[:3]:
            d.text((x + 1, ky + 1), ln, font=fd, fill=(52, 56, 66))
            ky += 14
    heroes_bottom = y + 208
    d.line([M, heroes_bottom, W - M, heroes_bottom], fill=RULE, width=1)

    # --- grid 4-15
    y = heroes_bottom + 8
    cols, rows = 4, 3
    gw = (CW - (cols - 1) * 10) // cols
    gh = 63
    for idx, (num, region, source, head, dek) in enumerate(GRID):
        cx = M + (idx % cols) * (gw + 10)
        cy = y + (idx // cols) * (gh + 5)
        color = REGION_COLORS[region]
        d.rectangle([cx, cy, cx + gw, cy + 3], fill=color)
        fk = font(SANS_BLACK, 10)
        d.text((cx, cy + 6), f"#{num} {region}", font=fk, fill=color)
        if source:
            fs = font(SANS_SEMI, 9)
            d.text((cx + gw - text_w(d, source, fs), cy + 7), source, font=fs, fill=GRAY)
        fh, lines = fit_lines(d, head, SANS_BOLD, 12, gw, 2, 10)
        ly = cy + 19
        for ln in lines:
            d.text((cx, ly), ln, font=fh, fill=INK)
            ly += 14
        fd = font(SANS, 10)
        for ln in wrap(d, dek, fd, gw)[:2]:
            d.text((cx, ly), ln, font=fd, fill=(52, 56, 66))
            ly += 12
    grid_bottom = y + rows * gh + (rows - 1) * 5

    # --- bottom: also-list + date check
    y = grid_bottom + 8
    d.rectangle([M, y, W - M, y + 17], fill=NAVY)
    fh = font(SANS_BLACK, 11)
    d.text((M + 8, y + 3), "ALSO ON 27 NOVEMBER — 15 MORE STORIES", font=fh,
           fill=(240, 236, 224))
    s = "3 HERO + 12 GRID + 15 ALSO = 30"
    d.text((W - M - 8 - text_w(d, s, fh), y + 3), s, font=fh, fill=(240, 236, 224))
    y += 22
    colw = CW // 3
    fn_ = font(SANS_BOLD, 10)
    ft = font(SANS, 10)
    for i, (num, txt) in enumerate(ALSO):
        cx = M + (i // 5) * colw
        cy = y + (i % 5) * 14
        ns = f"#{num} "
        d.text((cx, cy), ns, font=fn_, fill=RED)
        d.text((cx + text_w(d, ns, fn_), cy), txt, font=ft, fill=INK)
    y += 5 * 14 + 4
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
    out = os.path.join(HERE, "entry-v2.png")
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
