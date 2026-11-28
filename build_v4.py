#!/usr/bin/env python3
"""Build the V3.5 front page for news-image-20261127 (fix-first after the
V3.4 panel rejection).

V3.4's panel verdict (Neon 21.0 vs V2 23.5; AI Studio aggregate 13.25 vs
13.50) rejected it on one dominant HIGH, verified by zoom crops and code
reading: the heroes were slits — lead art 96 px and Heroes 2-3 art 68 px
against V2's 178/100 — so the lead chamber read as a cropped band, Hero
3's ship mast was cut and its drone lost, and the lead's REPORTED badge
swelled to ~19% of the art height (V2: ~11%). Two further verified
defects: map pin 12 (Nairobi) sat ~15.5 px too far south, off Africa's
southern tip; and three wording faults — the date claim said every story
was reported on 27 Nov although items are dated 24-26 Nov, the $621.9m
F-16 package was mislabelled "military aid" instead of an arms sale, and
the lead dek's "Sweden walks out" overstated the objection.

V3.5 restores the heroes to V2 scale (lead 180, Heroes 2-3 104) and pays
for the +120 px without touching any verified V3.4 fix: grid scenes go
40 -> 31 px and the card allowance is recomputed from the real worst
card (headline 2 lines + dek 1 line = scene + 56, so gh = scene_h + 57);
masthead/top bar tighten and the stat strip is sized so its sublabels
clear its bottom rule (36 px; see the V3.5.1 note below); hero text blocks use
V2's dek metrics for Heroes 2-3 (11 px font, 14 px advance); the ALSO
list reflows from 3 columns x 5 rows to 5 columns x 3 rows at the same
10 px floor. The map strip is untouched: legend discs 5 (Myanmar) and 15
(India) stay whole with the ~6 px beige strip above the ALSO banner, the
footer keeps its 8 px beige frame, the top bar still counts 15 scenes,
and scene #15 keeps its bar captions. Pin 12 moves to its true position
(464, 47.5) in build_v3.PIN_OFFSETS. Wording is corrected in build_v3.py
(date range 24-27 Nov everywhere the claim is made, arms-sale wording
for the F-16 package, "Sweden balks at"); no fact, figure or date of any
story changes. No clock time appears anywhere (no story carries a
verified time of day).

V3.5.1 (same evening; AI Studio panel finding, verified by crop zoom and
PIL glyph metrics): the first V3.5 cut tightened the stat strip to 31 px,
which let its bottom rule (+29) and the hero band (+31) slice the six
stat sublabels (glyph bottom +34). The strip returns to 36 px with the
rule at +34, paid for by scenes 32 -> 31 and the card allowance 58 -> 57;
the heroes stay 180/104 and no wording, story or other verified fix
changes.

Layout (1024x1024): navy top bar naming "15 DRAWN SCENES"; masthead;
6-stat strip; lead hero #1; heroes #2-#3; grid #4-#15 (4x3, each card:
region rule + drawn scene + kicker + headline + dek); world map + legend;
ALSO 15 stories; DATE CHECK; navy footer with an 8 px beige frame below.
Text floors: grid headline >= 11px, grid dek >= 10px, ALSO >= 10px,
legend >= 8px. If the vertical budget overflows, scene height shrinks
first — never the text, and the heroes only down to their V2 floors
(176/100).

Output: entry-v4.png, exactly 1024x1024, palette-quantized PNG <= 1,000,000 B.
Deterministic: no randomness, no time, no network.
"""

import os

from PIL import Image, ImageDraw

import build_v3 as v3

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.environ.get("NEWS27_ART_DIR", os.path.join(HERE, "art"))
W = H = 1024
M0 = v3.M0
CW = W - 2 * M0

PAPER = v3.PAPER
INK = v3.INK
NAVY = v3.NAVY
RED = v3.RED
GOLD = v3.GOLD
GRAY = v3.GRAY
RULE = v3.RULE

FOOTER = ("Sources: Reuters, AP, AFP, Yonhap, BBC · 30 stories dated "
          "24–27 Nov 2026 · Scenes are drawn illustrations, not photographs.")


def _mapper(x, y, w, h):
    """Return (pt, box, poly) mapping a 240x52 canonical grid into (x,y,w,h)."""
    def pt(u, v):
        px = x + round(u * (w - 1) / 240.0)
        py = y + round(v * (h - 1) / 52.0)
        return (max(x, min(x + w - 1, px)), max(y, min(y + h - 1, py)))

    def box(u0, v0, u1, v1):
        x0, y0 = pt(u0, v0)
        x1, y1 = pt(u1, v1)
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    def poly(pts):
        return [pt(u, v) for u, v in pts]

    return pt, box, poly


# ------------------------------------------------------------------ scenes
# One flat-editorial scene per grid story, drawn with PIL primitives only.
# Bold shapes, no fine detail, no text except the two numerals in #15 —
# each scene must still read when the page is viewed at ~300px wide.

def scene_04_nz(d, x, y, w, h):
    """#4 NZ count: parliament Beehive tiers + ballot box."""
    pt, box, poly = _mapper(x, y, w, h)
    teal = (34, 118, 110)
    d.rectangle(box(0, 0, 240, 52), fill=(231, 237, 240))
    d.rectangle(box(0, 46, 240, 52), fill=NAVY)
    d.rectangle(box(22, 38, 122, 46), fill=NAVY)
    for cu in (34, 54, 74, 94):
        d.rectangle(box(cu, 40, cu + 8, 46), fill=PAPER)
    for u0, v0, u1, v1 in ((28, 30, 116, 37), (36, 22, 108, 29),
                           (45, 14, 99, 21), (56, 8, 88, 13)):
        d.rounded_rectangle(box(u0, v0, u1, v1), radius=3, fill=GOLD,
                            outline=INK)
    d.line([pt(72, 2), pt(72, 8)], fill=INK, width=2)
    d.rectangle(box(73, 2, 82, 6), fill=RED)
    d.rectangle(box(148, 23, 214, 46), fill=teal, outline=INK)
    d.rectangle(box(144, 18, 218, 23), fill=NAVY)
    d.polygon(poly([(168, 5), (196, 8), (191, 19), (165, 19)]),
              fill=PAPER, outline=INK)
    d.line([pt(173, 34), pt(179, 40), pt(192, 28)], fill=PAPER, width=3)


def scene_05_myanmar(d, x, y, w, h):
    """#5 Myanmar: golden pagoda silhouette on deep teal sky."""
    pt, box, poly = _mapper(x, y, w, h)
    d.rectangle(box(0, 0, 240, 52), fill=(22, 104, 116))
    d.ellipse(box(86, 4, 154, 46), fill=(50, 132, 142))
    d.rectangle(box(0, 46, 240, 52), fill=NAVY)
    d.rectangle(box(64, 41, 176, 46), fill=GOLD)
    d.rectangle(box(78, 36, 162, 41), fill=GOLD)
    d.polygon(poly([(92, 36), (148, 36), (138, 24), (102, 24)]), fill=GOLD)
    d.polygon(poly([(105, 24), (135, 24), (120, 4)]), fill=GOLD)
    for rv, hw in ((21, 16), (16, 12), (11, 8)):
        d.rectangle(box(120 - hw, rv, 120 + hw, rv + 2), fill=GOLD,
                    outline=INK)
    d.ellipse(box(118, 2, 122, 6), fill=PAPER)
    d.polygon(poly([(40, 46), (60, 46), (50, 24)]), fill=GOLD)
    d.polygon(poly([(180, 46), (200, 46), (190, 24)]), fill=GOLD)
    # V3.4: ICJ scales cue (top-left, free teal sky) — the story is a
    # court ruling, not just a pagoda.
    d.line([pt(20, 8), pt(20, 28)], fill=PAPER, width=2)
    d.line([pt(10, 8), pt(30, 8)], fill=PAPER, width=2)
    d.line([pt(10, 8), pt(10, 14)], fill=PAPER, width=1)
    d.line([pt(30, 8), pt(30, 14)], fill=PAPER, width=1)
    d.pieslice(box(4, 13, 16, 21), 0, 180, fill=PAPER, outline=INK)
    d.pieslice(box(24, 13, 36, 21), 0, 180, fill=PAPER, outline=INK)


def scene_06_black_friday(d, x, y, w, h):
    """#6 Black Friday: shopping cart + red price tag with a $ sign."""
    pt, box, poly = _mapper(x, y, w, h)
    d.rectangle(box(0, 0, 240, 52), fill=(242, 235, 222))
    d.line([pt(12, 48), pt(228, 48)], fill=RULE, width=2)
    d.rectangle(box(54, 10, 78, 22), fill=GOLD, outline=INK)
    d.rectangle(box(82, 8, 108, 22), fill=(30, 128, 84), outline=INK)
    d.line([pt(22, 10), pt(36, 10), pt(48, 36), pt(114, 36)], fill=INK,
           width=3)
    d.polygon(poly([(40, 17), (122, 17), (113, 33), (47, 33)]), outline=NAVY)
    d.line([pt(44, 25), pt(118, 25)], fill=NAVY, width=2)
    d.line([pt(72, 17), pt(74, 33)], fill=NAVY, width=2)
    d.line([pt(96, 17), pt(94, 33)], fill=NAVY, width=2)
    d.ellipse(box(48, 39, 59, 48), fill=INK)
    d.ellipse(box(100, 39, 111, 48), fill=INK)
    d.polygon(poly([(140, 26), (156, 10), (218, 10), (218, 42), (156, 42)]),
              fill=RED, outline=INK)
    d.ellipse(box(152, 23, 160, 29), fill=PAPER)
    d.arc(box(178, 14, 198, 27), 110, 340, fill=PAPER, width=3)
    d.arc(box(178, 25, 198, 38), 290, 160, fill=PAPER, width=3)
    d.line([pt(188, 11), pt(188, 41)], fill=PAPER, width=3)


def scene_07_iaea(d, x, y, w, h):
    """#7 IAEA: atom with three orbits + power pylon."""
    import math
    pt, box, poly = _mapper(x, y, w, h)
    cyan = (22, 122, 180)
    d.rectangle(box(0, 0, 240, 52), fill=(227, 236, 244))
    d.rectangle(box(0, 47, 240, 52), fill=NAVY)
    cu, cv, rx, ry = 68.0, 25.0, 36.0, 11.0
    for deg in (0.0, 60.0, 120.0):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pts = []
        for step in range(25):
            t = 2.0 * math.pi * step / 24.0
            eu, ev = rx * math.cos(t), ry * math.sin(t)
            pts.append(pt(cu + eu * ca - ev * sa, cv + eu * sa + ev * ca))
        d.line(pts, fill=cyan, width=2)
    d.ellipse(box(62, 19, 74, 31), fill=RED, outline=INK)
    d.ellipse(box(101, 22, 107, 28), fill=NAVY)
    d.line([pt(158, 47), pt(173, 7), pt(178, 4), pt(183, 7), pt(198, 47)],
           fill=INK, width=3)
    d.line([pt(146, 16), pt(210, 16)], fill=INK, width=3)
    d.line([pt(152, 27), pt(204, 27)], fill=INK, width=3)
    d.line([pt(164, 34), pt(188, 18)], fill=NAVY, width=2)
    d.line([pt(192, 34), pt(168, 18)], fill=NAVY, width=2)
    d.arc(box(112, 8, 152, 24), 15, 165, fill=GRAY, width=2)


def scene_08_canaries(d, x, y, w, h):
    """#8 Canaries: boat with people on waves under a low sun."""
    pt, box, poly = _mapper(x, y, w, h)
    d.rectangle(box(0, 0, 240, 52), fill=(238, 230, 214))
    d.ellipse(box(192, 6, 214, 26), fill=GOLD)
    d.rectangle(box(0, 31, 240, 52), fill=(22, 92, 140))
    for pu in (74, 90, 106, 122, 138):
        d.rectangle(box(pu - 5, 20, pu + 5, 26), fill=RED)
        d.ellipse(box(pu - 4, 12, pu + 4, 20), fill=INK)
    d.polygon(poly([(50, 25), (162, 25), (146, 38), (66, 38)]),
              fill=(142, 64, 34), outline=INK)
    d.line([pt(55, 28), pt(157, 28)], fill=GOLD, width=2)
    for wu in range(8, 220, 28):
        d.arc(box(wu, 33, wu + 28, 43), 180, 360, fill=PAPER, width=3)
        d.arc(box(wu + 10, 40, wu + 38, 49), 180, 360, fill=PAPER, width=2)


def scene_09_depardieu(d, x, y, w, h):
    """#9 Depardieu trial: courthouse columns + gavel."""
    pt, box, poly = _mapper(x, y, w, h)
    burgundy = (136, 34, 52)
    d.rectangle(box(0, 0, 240, 52), fill=(238, 234, 225))
    d.polygon(poly([(18, 18), (68, 5), (118, 18)]), fill=NAVY, outline=INK)
    d.rectangle(box(24, 18, 112, 43), fill=burgundy)
    for cu in (30, 52, 74, 96):
        d.rectangle(box(cu, 20, cu + 8, 43), fill=PAPER)
    d.rectangle(box(16, 43, 120, 48), fill=NAVY)
    d.rectangle(box(172, 41, 220, 48), fill=INK)
    d.line([pt(136, 37), pt(188, 17)], fill=burgundy, width=5)
    d.polygon(poly([(176, 9), (186, 5), (204, 27), (194, 31)]),
              fill=INK, outline=GOLD)
    d.line([pt(182, 16), pt(196, 20)], fill=GOLD, width=2)
    d.line([pt(166, 35), pt(174, 38)], fill=RED, width=2)


def scene_10_cartel(d, x, y, w, h):
    """#10 Fragrance cartel: three perfume bottles, one tipped over."""
    pt, box, poly = _mapper(x, y, w, h)
    plum = (116, 54, 128)
    d.rectangle(box(0, 0, 240, 52), fill=(240, 233, 239))
    d.line([pt(12, 45), pt(228, 45)], fill=INK, width=2)
    d.rectangle(box(26, 17, 60, 44), fill=NAVY, outline=INK)
    d.rectangle(box(33, 25, 53, 35), fill=GOLD)
    d.rectangle(box(39, 12, 47, 17), fill=GOLD)
    d.rectangle(box(35, 7, 51, 12), fill=INK)
    d.ellipse(box(76, 19, 118, 44), fill=plum, outline=INK)
    d.rectangle(box(92, 14, 102, 19), fill=GOLD)
    d.ellipse(box(89, 7, 105, 14), fill=GOLD, outline=INK)
    d.rounded_rectangle(box(136, 27, 186, 44), radius=3, fill=RED,
                        outline=INK)
    d.rectangle(box(186, 32, 193, 39), fill=GOLD, outline=INK)
    d.rectangle(box(194, 30, 201, 41), fill=INK)
    d.ellipse(box(203, 41, 224, 47), fill=plum)


def scene_11_ecb(d, x, y, w, h):
    """#11 ECB chief: bank facade with columns + geometric euro emblem."""
    pt, box, poly = _mapper(x, y, w, h)
    eu_blue = (20, 68, 148)
    d.rectangle(box(0, 0, 240, 52), fill=(228, 235, 246))
    d.rectangle(box(16, 6, 124, 9), fill=GOLD)
    d.rectangle(box(20, 9, 120, 16), fill=eu_blue)
    d.rectangle(box(24, 16, 116, 43), fill=NAVY)
    for cu in (28, 46, 64, 82, 100):
        d.rectangle(box(cu, 17, cu + 8, 43), fill=PAPER)
    d.rectangle(box(16, 43, 124, 48), fill=eu_blue)
    # V3.5: coin narrowed in canonical u (66 -> 52) — the scene mapper
    # squashes v harder than u, so the old disc rendered as a wide oval.
    d.ellipse(box(150, 3, 202, 49), fill=GOLD, outline=eu_blue)
    d.arc(box(158, 12, 194, 40), 42, 318, fill=NAVY, width=5)
    d.rectangle(box(152, 22, 186, 25), fill=NAVY)
    d.rectangle(box(152, 29, 184, 32), fill=NAVY)


def scene_12_kenya(d, x, y, w, h):
    """#12 Kenya court: courthouse + scales of justice."""
    pt, box, poly = _mapper(x, y, w, h)
    ke_green = (26, 118, 72)
    d.rectangle(box(0, 0, 240, 52), fill=(240, 235, 224))
    d.polygon(poly([(14, 20), (58, 7), (102, 20)]), fill=ke_green,
              outline=INK)
    d.rectangle(box(20, 20, 96, 43), fill=PAPER, outline=INK)
    for cu in (24, 52, 80):
        d.rectangle(box(cu, 21, cu + 12, 43), fill=NAVY)
    d.rectangle(box(12, 43, 104, 48), fill=INK)
    d.rectangle(box(158, 44, 190, 48), fill=INK)
    d.rectangle(box(172, 9, 176, 44), fill=INK)
    d.ellipse(box(170, 5, 178, 11), fill=GOLD, outline=INK)
    d.line([pt(134, 14), pt(214, 18)], fill=INK, width=3)
    d.line([pt(136, 14), pt(126, 29)], fill=INK, width=2)
    d.line([pt(136, 14), pt(146, 29)], fill=INK, width=2)
    d.pieslice(box(124, 24, 148, 35), 0, 180, fill=GOLD, outline=INK)
    d.line([pt(212, 18), pt(202, 33)], fill=INK, width=2)
    d.line([pt(212, 18), pt(222, 33)], fill=INK, width=2)
    d.pieslice(box(200, 28, 224, 39), 0, 180, fill=RED, outline=INK)
    # V3.4: medical-cross cue (top-left, free sky) — the story is an
    # Ebola facility, not just a court. V3.5: disc stretched in canonical
    # v (16 -> 22) so the mapper's v-squash no longer pinches it.
    d.ellipse(box(2, 2, 18, 24), fill=PAPER, outline=INK)
    d.rectangle(box(8, 6, 12, 20), fill=RED)
    d.rectangle(box(5, 11, 15, 15), fill=RED)


def scene_13_sudan(d, x, y, w, h):
    """#13 Sudan drone: tilted UAV silhouette + downing burst."""
    pt, box, poly = _mapper(x, y, w, h)
    orange = (218, 84, 28)
    d.rectangle(box(0, 0, 240, 52), fill=(226, 235, 242))
    d.rectangle(box(0, 44, 240, 52), fill=(212, 182, 128))
    d.polygon(poly([(30, 15), (92, 22), (146, 29), (140, 34), (88, 27),
                    (26, 20)]), fill=INK)
    d.polygon(poly([(62, 32), (118, 17), (123, 22), (66, 37)]), fill=NAVY)
    d.polygon(poly([(52, 23), (65, 32), (59, 36)]), fill=INK)
    d.ellipse(box(134, 11, 148, 21), fill=GRAY)
    d.ellipse(box(148, 17, 164, 31), fill=orange)
    d.ellipse(box(152, 20, 160, 28), fill=GOLD)
    for idx, (ru, rv) in enumerate(((168, 12), (178, 20), (180, 30),
                                    (170, 39), (154, 40), (142, 37),
                                    (156, 8))):
        d.line([pt(156, 24), pt(ru, rv)], fill=RED if idx % 2 == 0
               else orange, width=2)


def scene_14_iraq(d, x, y, w, h):
    """#14 Iraq oil: lattice derrick + gas-flare flame."""
    pt, box, poly = _mapper(x, y, w, h)
    amber = (228, 106, 24)
    d.rectangle(box(0, 0, 240, 52), fill=(242, 232, 212))
    d.rectangle(box(0, 45, 240, 52), fill=INK)
    d.line([pt(52, 45), pt(73, 8)], fill=INK, width=3)
    d.line([pt(104, 45), pt(83, 8)], fill=INK, width=3)
    d.rectangle(box(68, 5, 88, 9), fill=NAVY)
    d.line([pt(78, 9), pt(78, 45)], fill=INK, width=2)
    for sv, u0, u1 in ((18, 67, 89), (28, 62, 94), (38, 56, 100)):
        d.line([pt(u0, sv), pt(u1, sv)], fill=NAVY, width=2)
    d.line([pt(67, 18), pt(94, 28), pt(56, 38)], fill=NAVY, width=2)
    d.line([pt(98, 40), pt(165, 40)], fill=NAVY, width=3)
    d.rectangle(box(162, 29, 168, 45), fill=INK)
    d.polygon(poly([(165, 5), (182, 18), (177, 29), (153, 29), (148, 18)]),
              fill=amber, outline=RED)
    d.polygon(poly([(165, 12), (174, 21), (171, 28), (159, 28), (156, 21)]),
              fill=GOLD)
    # V3.4: advance arrow (top-right, free amber sky) — the story is
    # forces advancing, not just an oil derrick.
    d.line([pt(196, 17), pt(222, 5)], fill=(26, 118, 72), width=4)
    d.polygon(poly([(226, 3), (212, 3), (226, 15)]), fill=(26, 118, 72))


def scene_15_india(d, x, y, w, h):
    """#15 US tariff India: two-bar chart, 17% vs 25%."""
    pt, box, poly = _mapper(x, y, w, h)
    slate = (44, 96, 138)
    d.rectangle(box(0, 0, 240, 52), fill=(239, 238, 232))
    d.line([pt(28, 20), pt(212, 20)], fill=RULE, width=1)
    d.line([pt(28, 32), pt(212, 32)], fill=RULE, width=1)
    b1 = box(52, 27, 104, 45)
    b2 = box(136, 17, 188, 45)
    d.rectangle(b1, fill=slate, outline=INK)
    d.rectangle(b2, fill=RED, outline=INK)
    d.line([pt(26, 45), pt(214, 45)], fill=INK, width=2)
    d.line([pt(120, 35), pt(120, 22)], fill=GOLD, width=3)
    d.polygon(poly([(114, 24), (120, 17), (126, 24)]), fill=GOLD)
    fnt = v3.font(v3.SANS_BLACK, 10)
    for (bx0, by0, bx1, by1), label, col in ((b1, "17%", NAVY),
                                             (b2, "25%", RED)):
        tw = v3.text_w(d, label, fnt)
        d.text(((bx0 + bx1 - tw) / 2, by0 - 12), label, font=fnt, fill=col)
    # V3.4: captions inside the bars — the numerals alone do not say
    # what the two rates mean ("17% with deal, 25% without; not in
    # force", per the story dek imported from build_v3.py).
    fcap = v3.font(v3.SANS_BLACK, 8)
    for (bx0, _by0, bx1, by1), cap in ((b1, "WITH DEAL"), (b2, "WITHOUT")):
        tw = v3.text_w(d, cap, fcap)
        d.text(((bx0 + bx1 - tw) / 2, by1 - 10), cap, font=fcap,
               fill=(255, 255, 255))


SCENES = {
    4: scene_04_nz, 5: scene_05_myanmar, 6: scene_06_black_friday,
    7: scene_07_iaea, 8: scene_08_canaries, 9: scene_09_depardieu,
    10: scene_10_cartel, 11: scene_11_ecb, 12: scene_12_kenya,
    13: scene_13_sudan, 14: scene_14_iraq, 15: scene_15_india,
}


# ------------------------------------------------------------------ layout
def _hero_block(page, d, x, y, w, art_h, hero, num_size=14, head_size=17,
                dek_size=12, dek_adv=15):
    """One hero: art + number disc + status badge + kicker + headline + dek.

    Returns the y just below the block. hero["status"] is (label, colour).
    The badge keeps V3.4's geometry (18 px tall, 10 px font — already
    under V2's 20 px / 11 px lead badge); at V3.5's restored art heights
    its share of the lead art drops back to ~10%, V2's proportion.
    """
    img = v3.cover(Image.open(os.path.join(ART, hero["art"])).convert("RGB"),
                   w, art_h, y_bias=0.65)
    page.paste(img, (x, y))
    d.rectangle([x, y, x + w, y + art_h], outline=INK, width=2)
    lbl, fill = hero["status"]
    nf = v3.font(v3.SERIF_BLACK, num_size)
    d.rectangle([x + 8, y + 8, x + 28, y + 28], fill=INK)
    d.text((x + 13, y + 10), str(hero["num"]), font=nf, fill=(255, 255, 255))
    wf = v3.font(v3.SANS_BLACK, 10)
    bw = v3.text_w(d, lbl, wf) + 18
    d.rectangle([x + w - bw - 6, y + 8, x + w - 6, y + 26], fill=fill)
    d.text((x + w - bw, y + 11), lbl, font=wf, fill=(255, 255, 255))
    ky = y + art_h + 4
    kf = v3.font(v3.SANS_BLACK, 10)
    label = f"{hero['num']}  ·  {hero['region']}"
    d.text((x + 1, ky), label, font=kf,
           fill=v3.REGION_COLORS[hero["region"]])
    sf = v3.font(v3.SANS_SEMI, 10)
    s = hero["source"]
    d.text((x + w - v3.text_w(d, s, sf), ky + 1), s, font=sf, fill=GRAY)
    ky += 13
    fh, lines = v3.fit_lines(d, hero["headline"], v3.SERIF_BOLD, head_size,
                             w - 2, 2, 13 if head_size < 20 else 20)
    for ln in lines:
        d.text((x + 1, ky), ln, font=fh, fill=INK)
        ky += head_size + 3
    fd = v3.font(v3.SANS, dek_size)
    for ln in v3.wrap(d, hero["dek"], fd, w - 2)[:2]:
        d.text((x + 1, ky + 1), ln, font=fd, fill=(52, 56, 66))
        ky += dek_adv
    return ky + 3


def _render(art1_h, art23_h, scene_h=32):
    """Render the page at the given hero art heights and scene height;
    return (page, y)."""
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    y = 0

    # --- top bar (V3.5: 24 px; date claim states the honest 24-27 range)
    d.rectangle([0, 0, W, 24], fill=NAVY)
    f = v3.font(v3.SANS_BOLD, 12)
    s = ("THE WORLD IN ONE DAY  ·  30 STORIES  ·  15 DRAWN SCENES  ·  "
         "7 REGIONS  ·  DATED 24–27 NOVEMBER 2026")
    d.text(((W - v3.text_w(d, s, f)) / 2, 5), s, font=f, fill=(240, 236, 224))
    y = 24

    # --- masthead (V3.5: 64 px, tightened offsets; title size unchanged)
    f = v3.font(v3.SERIF_BLACK, 52)
    d.text((M0, y + 6), "THE WORLD", font=f, fill=INK)
    tw = v3.text_w(d, "THE WORLD", f)
    d.rectangle([M0 + tw + 12, y + 12, M0 + tw + 15, y + 56], fill=RED)
    f2 = v3.font(v3.SERIF_BOLD, 27)
    d.text((M0 + tw + 26, y + 21), "Friday 27 November 2026", font=f2,
           fill=INK)
    fr = v3.font(v3.SANS_BLACK, 14)
    s1 = "30 STORIES · 7 REGIONS"
    d.text((W - M0 - v3.text_w(d, s1, fr), y + 13), s1, font=fr, fill=RED)
    s2 = "DATED 24–27 NOV 2026"
    d.text((W - M0 - v3.text_w(d, s2, fr), y + 34), s2, font=fr, fill=NAVY)
    d.rectangle([M0, y + 57, W - M0, y + 59], fill=NAVY)
    d.rectangle([M0, y + 61, W - M0, y + 62], fill=RED)
    y += 64

    # --- stat strip (V3.5.1: 36 px — sublabel glyphs end at +34
    # exclusive; bottom rule at +34, hero band top at +36)
    cell = CW / 6
    for i, (num, lab) in enumerate(v3.STATS):
        cx = M0 + i * cell
        fn_ = v3.font(v3.SANS_BLACK, 20)
        d.text((cx + (cell - v3.text_w(d, num, fn_)) / 2, y), num, font=fn_,
               fill=NAVY)
        fl = v3.font(v3.SANS_SEMI, 10)
        d.text((cx + (cell - v3.text_w(d, lab, fl)) / 2, y + 20), lab,
               font=fl, fill=GRAY)
        if i:
            d.line([cx, y + 2, cx, y + 32], fill=RULE, width=1)
    d.line([M0, y + 34, W - M0, y + 34], fill=RULE, width=1)
    y += 36

    # --- lead hero #1 (full width)
    y = _hero_block(page, d, M0, y, CW, art1_h, v3.HEROES[0], num_size=17,
                    head_size=26)
    d.line([M0, y, W - M0, y], fill=INK, width=2)
    y += 5

    # --- heroes #2-#3 (two columns; V3.5: V2 dek metrics, 11 px / 14 px)
    pw = (CW - 14) // 2
    y2 = _hero_block(page, d, M0, y, pw, art23_h, v3.HEROES[1],
                     dek_size=11, dek_adv=14)
    y3 = _hero_block(page, d, M0 + pw + 14, y, pw, art23_h, v3.HEROES[2],
                     dek_size=11, dek_adv=14)
    y = max(y2, y3) + 2
    d.line([M0, y, W - M0, y], fill=RULE, width=1)
    y += 4

    # --- grid #4-#15: 4 cols x 3 rows, each card with a drawn scene.
    # Card height is derived from scene_h (V3.5.1: scene + 57): region
    # rule 3 + gap 1 + scene + gap 2 + kicker 13 + headline + dek, where
    # the text allowance is the measured worst card in the data (headline
    # 2 lines + dek 1 line, or 1 + 2: 39 px) + 19 px of fixed spacing and
    # slack. The shrink fallback sheds scene height before hero height.
    cols, rows = 4, 3
    gw = (CW - (cols - 1) * 10) // cols
    gh, ggap = scene_h + 57, 3
    for idx, (num, region, source, head, dek) in enumerate(v3.GRID):
        cx = M0 + (idx % cols) * (gw + 10)
        cy = y + (idx // cols) * (gh + ggap)
        color = v3.REGION_COLORS[region]
        d.rectangle([cx, cy, cx + gw, cy + 3], fill=color)
        scene = Image.new("RGB", (gw, scene_h), PAPER)
        sd = ImageDraw.Draw(scene)
        SCENES[num](sd, 0, 0, gw, scene_h)
        sd.rectangle([0, 0, gw - 1, scene_h - 1], outline=RULE)
        page.paste(scene, (cx, cy + 4))
        ty = cy + 4 + scene_h + 2
        fk = v3.font(v3.SANS_BLACK, 10)
        d.text((cx, ty), f"#{num} {region}", font=fk, fill=color)
        fs = v3.font(v3.SANS_SEMI, 9)
        d.text((cx + gw - v3.text_w(d, source, fs), ty + 1), source,
               font=fs, fill=GRAY)
        ty += 13
        fh, lines = v3.fit_lines(d, head, v3.SANS_BOLD, 12, gw, 2, 11)
        for ln in lines:
            d.text((cx, ty), ln, font=fh, fill=INK)
            ty += 13
        fd = v3.font(v3.SANS, 10)
        for ln in v3.wrap(d, dek, fd, gw)[:2]:
            d.text((cx, ty), ln, font=fd, fill=(52, 56, 66))
            ty += 11
    y += rows * gh + (rows - 1) * ggap + 2

    # --- world-map strip (770 wide + 10-pin legend, from build_v3).
    # draw_map returns y + map_h, but the legend's 5th row reaches
    # y + 73 at map_h 66 (disc bottom y + 78) — the +14 clearance below
    # (V3.3 used +7, which sat the ALSO header exactly on the legend's
    # last row and clipped it) leaves 6 px below the lowest disc.
    d.line([M0, y, W - M0, y], fill=RULE, width=1)
    y = v3.draw_map(d, y + 4, 770, 66) + 14

    # --- bottom: ALSO + DATE CHECK
    d.rectangle([M0, y, W - M0, y + 17], fill=NAVY)
    fh = v3.font(v3.SANS_BLACK, 11)
    d.text((M0 + 8, y + 3), "ALSO ON 27 NOVEMBER — 15 MORE STORIES",
           font=fh, fill=(240, 236, 224))
    s = "3 HERO + 12 GRID + 15 ALSO = 30"
    d.text((W - M0 - 8 - v3.text_w(d, s, fh), y + 3), s, font=fh,
           fill=(240, 236, 224))
    y += 19
    # V3.5: 5 columns x 3 rows (was 3 x 5) — every item still fits its
    # 199 px column at the 10 px floor; the reflow frees 25 px for the
    # restored heroes.
    colw = CW // 5
    fn_ = v3.font(v3.SANS_BOLD, 10)
    ft = v3.font(v3.SANS, 10)
    for i, (num, txt) in enumerate(v3.ALSO):
        ax = M0 + (i // 3) * colw
        ay = y + (i % 3) * 11
        ns = f"#{num} "
        d.text((ax, ay), ns, font=fn_, fill=RED)
        d.text((ax + v3.text_w(d, ns, fn_), ay), txt, font=ft, fill=INK)
    y += 3 * 11 + 2
    fd = v3.font(v3.SANS_SEMI, 10)
    for ln in v3.wrap(d, v3.DATE_CHECK, fd, CW):
        d.text((M0, y), ln, font=fd, fill=(70, 60, 40))
        y += 13
    return page, y


def build():
    """Render with shrinking scene height first, then hero art down to
    its V2 floors (176/100), until the page fits with an 8 px beige
    frame below the footer (text never shrinks). V3.5 targets are the
    V2 hero heights: lead 180, Heroes 2-3 104, scenes 31."""
    art1_h, art23_h, scene_h = 180, 104, 31
    page, y = _render(art1_h, art23_h, scene_h)
    while y + 24 > H:
        if scene_h > 24:
            scene_h = max(24, scene_h - 2)
        elif art23_h > 100:
            art23_h = max(100, art23_h - (y + 24 - H))
        elif art1_h > 176:
            art1_h = max(176, art1_h - (y + 24 - H))
        else:
            break
        page, y = _render(art1_h, art23_h, scene_h)
    if y + 24 > H:
        raise RuntimeError(f"layout overflow: y={y} (require y+24 <= {H})")
    d = ImageDraw.Draw(page)
    # PIL rectangles are inclusive on both ends: H-24..H-9 is 16 rows,
    # leaving exactly 8 PAPER rows (H-8..H-1) below the footer.
    d.rectangle([M0, H - 24, W - M0, H - 9], fill=NAVY)
    ff = v3.font(v3.SANS_SEMI, 9)
    d.text(((W - v3.text_w(d, FOOTER, ff)) / 2, H - 21), FOOTER, font=ff,
           fill=(240, 236, 224))
    print(f"art_h lead={art1_h} heroes={art23_h} scene_h={scene_h} "
          f"content_bottom={y}")
    return page


def main():
    page = build()
    out = os.path.join(HERE, "entry-v4.png")
    size = None
    for colors in (256, 192, 128, 96):
        q = page.quantize(colors=colors, method=Image.MEDIANCUT,
                          dither=Image.FLOYDSTEINBERG)
        q.save(out, optimize=True)
        size = os.path.getsize(out)
        print(f"colors={colors} bytes={size}")
        if size <= 1_000_000:
            break
    if size is None or size > 1_000_000:
        raise SystemExit(f"error: built image is {size} bytes, over the "
                         f"1,000,000 byte gate even at 96 colours")
    print("saved", out)


if __name__ == "__main__":
    main()
