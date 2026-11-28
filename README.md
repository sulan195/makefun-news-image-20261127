# News Image — Friday, November 27, 2026

[![News Image](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/sulan195/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/sulan195/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the [News Image — 27 November 2026](https://make.fun/bounty/news-image-20261127) bounty on [make.fun](https://make.fun).

## The day in one image

A newspaper front page — masthead "THE WORLD", date line "Friday,
27 November 2026" — summing up the day's most consequential stories
across regions and fields, 30 stories in all:

- **Lead:** EU leaders deadlock on the €1.8tn budget and €45bn Ukraine
  loan in Brussels; Sweden balks; decision moves to December.
- **Kyiv:** Zelenskyy warns Russia plans a major offensive within days;
  the US clears a $621.9m F-16 arms sale.
- **Red Sea:** Houthis claim strikes on Saudi ports Jizan and the Ras
  Tanura refinery; coalition forces say drones were downed.
- **London:** Tube drivers start the first of eight strike days.
- **Wellington:** official count puts Labour at 29.88%, National on
  40 seats. **Black Friday:** US online spending forecast at $12.9bn.
- Plus a DATE CHECK line listing the big stories from other days
  that were deliberately left out (Cairo fire 25 Nov; Bangkok blast,
  Gaza strikes, Macy's delay, Kim visit, Yoon acquittal 26 Nov), and
  certainty tags (REPORTED / OFFICIALS SAY / CLAIM / FORECAST) on the
  claims that carry them.

Every headline and number was verified against same-day reporting
before the image was made. V3.5 (28 Nov 2026, fix-first after the V3.4
panel rejection) restores the three hero illustrations to V2 scale
(lead 180 px, Heroes 2–3 104 px — V3.4's 96/68 px slits cropped the
lead chamber, Hero 3's mast and its drones), moves map pin 12 (Nairobi)
to its true position, and corrects three wordings (stories dated
24–27 Nov, not all 27 Nov; the $621.9m F-16 package is an arms sale,
not military aid; Sweden balks, not walks out) — no fact changes.
V3.4 (28 Nov 2026, fix-first after the V3.3
panel rejection) rebuilds the front page around twelve code-drawn
editorial scenes — one per grid story #4–#15 (painted by `build_v4.py`
with flat PIL primitives: Beehive + ballot box, golden pagoda + ICJ
scales, shopping cart + price tag, atom + pylon, migrant boat,
courthouse + gavel, perfume bottles, bank + €, courthouse + scales +
medical cross, drone + burst, oil derrick + flare + advance arrow, 17%
vs 25% tariff bars labelled WITH DEAL / WITHOUT) — while keeping the
verified 30 stories, three painted hero illustrations, 10-pin world map,
ALSO list and DATE CHECK of V2/V3.2 unchanged; no clock time is invented.
Scenes are drawn illustrations, not photographs. The page is composed by
`build_v4.py` (PIL) from the session's illustration art (archived with the push session of 28 Nov 2026).

## How it works

`main.py` (Python 3.13, standard library only) copies the bundled
`entry.png` — a 1024×1024 PNG (258,706 bytes, under the 1 MiB gate) —
to `$MAKEFUN_OUTPUT_DIR/entry.png`, verifying first that it is a whole
PNG or JPEG, at most 1,048,576 bytes and exactly 1024×1024. Two runs
write byte-identical output (same SHA-256).

Rebuild the image from the art (needs the three hero webp files):

```
NEWS27_ART_DIR=<art-dir> python3 build_v4.py   # writes entry-v4.png
```

Run it outside the grader:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Run the tests:

```
python3 -m unittest discover -s tests
```

## License

MIT — see [LICENSE](LICENSE).
