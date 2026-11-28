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
  loan in Brussels; Sweden walks out; decision moves to December.
- **Kyiv:** Zelenskyy warns Russia plans a major offensive within days;
  the US clears $621.9m in military aid.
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
before the image was made. V3.1 (revision, 28 Nov 2026) keeps V2/V3's
verified 30 stories and leads with three large ink-and-gouache editorial
illustrations — the deadlocked EU council chamber under a storm sky,
Kyiv's golden domes under searchlights and drones, a Red Sea tanker at
sunset — over cream newsprint, navy and one red accent; large type, clean
panels, no body text — the image reads at a glance, including at ~300
pixels across. V3.1 deletes V3's "THE DAY IN FIVE MOMENTS" strip (it
duplicated Heroes 1–3 and the $12.9bn stat with no new information) and
widens the dot-matrix world map to 770×78 with 10 story-numbered pins
(1 Brussels, 2 Kyiv, 3 Jizan, 4 Wellington, 5 Myanmar, 6 USA,
8 Canaries, 12 Nairobi, 13 Kordofan, 15 India), a two-column pin legend,
leader-separated cluster pins 3/12/13, and open Mediterranean and Red Sea
channels; grid #5 carries its verified Reuters wire attribution. V3.2 (polish, 28 Nov 2026) adds '(STORY #)' to the legend header, lifts pin 4 Wellington 4 px off the map frame, tapers the high-Arctic coastline, and shortens headlines #7/#8/#11 for a uniform gutter; no fact changed. Scenes
are drawn illustrations, not photographs. The page is composed by
`build_v3.py` (PIL) from the session's illustration art (archived with the push session of 28 Nov 2026).

## How it works

`main.py` (Python 3.13, standard library only) copies the bundled
`entry.png` — a 1024×1024 PNG (243,701 bytes, under the 1 MiB gate) —
to `$MAKEFUN_OUTPUT_DIR/entry.png`, verifying first that it is a whole
PNG or JPEG, at most 1,048,576 bytes and exactly 1024×1024. Two runs
write byte-identical output (same SHA-256).

Rebuild the image from the art (needs the three hero webp files):

```
NEWS27_ART_DIR=<art-dir> python3 build_v3.py   # writes entry-v3.png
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
