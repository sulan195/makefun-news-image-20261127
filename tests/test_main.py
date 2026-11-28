"""Tests for the news-image-20261127 entrypoint (main.py).

Covers: the competition gates (whole PNG/JPEG, <= 1 MiB, <= 1024x1024,
exactly 1024x1024), determinism (two runs byte-identical), the output
directory contract, and rejection of corrupt or foreign input.
"""
import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(HERE, "main.py")
ENTRY = os.path.join(HERE, "entry.png")


def run_main(out_dir, extra_env=None):
    env = dict(os.environ)
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run([sys.executable, MAIN, "--report"],
                          capture_output=True, text=True, env=env,
                          timeout=60)
    return proc


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class TestEntryImage(unittest.TestCase):
    def test_bundled_image_exists_and_is_png(self):
        with open(ENTRY, "rb") as f:
            data = f.read()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertLessEqual(len(data), 1_048_576)

    def test_run_writes_entry_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_main(tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            dest = os.path.join(tmp, "entry.png")
            self.assertTrue(os.path.exists(dest))
            self.assertEqual(sha256_file(dest), sha256_file(ENTRY))
            self.assertIn("1024x1024", proc.stdout)

    def test_two_runs_are_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "first")
            second = os.path.join(tmp, "second")
            self.assertEqual(run_main(first).returncode, 0)
            self.assertEqual(run_main(second).returncode, 0)
            a = sha256_file(os.path.join(first, "entry.png"))
            b = sha256_file(os.path.join(second, "entry.png"))
            self.assertEqual(a, b)

    def test_default_output_dir_without_env(self):
        # With MAKEFUN_OUTPUT_DIR unset, main.py targets /output; only
        # assert it does not crash on the env lookup itself by running
        # with the variable removed and a read-only destination is not
        # required — instead verify the env var path is honoured above.
        # Here we just check the module imports and validates cleanly.
        sys.path.insert(0, HERE)
        import main as entry_main
        with open(ENTRY, "rb") as f:
            data = f.read()
        kind, width, height = entry_main.validate_image(data)
        self.assertEqual((kind, width, height), ("PNG", 1024, 1024))

    def test_rejects_truncated_png(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        with open(ENTRY, "rb") as f:
            data = f.read()
        with self.assertRaises(ValueError):
            entry_main.validate_image(data[:-64])

    def test_rejects_bad_png_crc(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        with open(ENTRY, "rb") as f:
            data = bytearray(f.read())
        # Corrupt one byte inside the IHDR data (offset 20) so the CRC
        # check fails.
        data[20] ^= 0xFF
        with self.assertRaises(ValueError):
            entry_main.validate_image(bytes(data))

    def test_rejects_foreign_magic(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        with self.assertRaises(ValueError):
            entry_main.validate_image(b"GIF89a" + b"\x00" * 100)

    def test_rejects_oversize_image(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        with self.assertRaises(ValueError):
            entry_main.validate_image(b"\x89PNG\r\n\x1a\n" +
                                      b"\x00" * 1_048_576)

    def test_rejects_png_with_corrupt_idat_payload(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        # Valid structure and CRCs, but the IDAT payload is not zlib data.
        def chunk(ctype, payload):
            body = ctype + payload
            return (struct.pack(">I", len(payload)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
        ihdr = struct.pack(">IIBBBBB", 8, 6, 8, 2, 0, 0, 0)
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", b"this is not zlib data") +
                chunk(b"IEND", b""))
        with self.assertRaises(ValueError):
            entry_main.validate_image(data)

    def test_rejects_png_without_idat(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        # Minimal PNG: signature + IHDR + IEND, valid CRCs, but no IDAT.
        def chunk(ctype, payload):
            body = ctype + payload
            return (struct.pack(">I", len(payload)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
        ihdr = struct.pack(">IIBBBBB", 8, 6, 8, 2, 0, 0, 0)
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IEND", b""))
        with self.assertRaises(ValueError):
            entry_main.validate_image(data)

    def test_rejects_jpeg_without_scan_data(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import main as entry_main
        img = Image.new("RGB", (8, 6), (10, 20, 30))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tiny.jpg")
            img.save(path, format="JPEG")
            with open(path, "rb") as f:
                data = f.read()
        sos = data.find(b"\xff\xda")
        self.assertNotEqual(sos, -1)
        (seg_len,) = struct.unpack(">H", data[sos + 2:sos + 4])
        cut = data[:sos + 2 + seg_len] + b"\xff\xd9"
        with self.assertRaises(ValueError):
            entry_main.validate_image(cut)

    def test_png_dimensions(self):
        sys.path.insert(0, HERE)
        import main as entry_main
        with open(ENTRY, "rb") as f:
            data = f.read()
        width, height = entry_main.png_dimensions(data)
        self.assertEqual((width, height), (1024, 1024))

    def test_png_rejects_oversize_dimensions_before_decompress(self):
        """GPT-OSS 120B V3.3 MEDIUM (verified): a PNG whose IHDR claims
        >1024x1024 is rejected before its IDAT payload is expanded, so a
        small file cannot force a huge decompression."""
        sys.path.insert(0, HERE)
        import main as entry_main

        def chunk(ctype, payload):
            body = ctype + payload
            return (struct.pack(">I", len(payload)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        w, h = 2048, 2048
        ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
        raw = b"\x00" * (h * (1 + w * 3))
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
        self.assertLessEqual(len(data), 1_048_576)
        with self.assertRaises(ValueError):
            entry_main.png_dimensions(data)

    def test_jpeg_round_trip_if_pillow_available(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import main as entry_main
        img = Image.new("RGB", (8, 6), (10, 20, 30))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tiny.jpg")
            img.save(path, format="JPEG")
            with open(path, "rb") as f:
                data = f.read()
        kind, width, height = entry_main.validate_image(data)
        self.assertEqual((kind, width, height), ("JPEG", 8, 6))

    def test_jpeg_rejects_missing_eoi(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import main as entry_main
        img = Image.new("RGB", (8, 6), (10, 20, 30))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tiny.jpg")
            img.save(path, format="JPEG")
            with open(path, "rb") as f:
                data = f.read()
        with self.assertRaises(ValueError):
            entry_main.validate_image(data[:-2])

    def test_jpeg_rejects_trailing_nulls_after_eoi(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import main as entry_main
        img = Image.new("RGB", (8, 6), (10, 20, 30))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "tiny.jpg")
            img.save(path, format="JPEG")
            with open(path, "rb") as f:
                data = f.read()
        with self.assertRaises(ValueError):
            entry_main.validate_image(data + b"\x00" * 4)


class TestV33Build(unittest.TestCase):
    """V3.3 builder: the bundled entry.png is exactly what build_v4.py renders,
    and two builds are byte-identical (the grader runs main.py twice, and
    the image itself must be reproducible from the builder)."""

    ART_DIR = os.environ.get(
        "NEWS27_ART_DIR",
        "/home/hatch/workspace/makefun/push-20261128/news27-art")

    def _run_builder(self):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "build_v4.py")],
            capture_output=True, text=True, timeout=120,
            env={**os.environ, "NEWS27_ART_DIR": self.ART_DIR})

    def test_bundled_image_matches_builder_output(self):
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        # build_v4.py writes entry-v4.png beside itself (the repo root).
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        built = os.path.join(HERE, "entry-v4.png")
        self.assertTrue(os.path.exists(built))
        self.assertEqual(sha256_file(built), sha256_file(ENTRY))

    def test_builder_is_deterministic(self):
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        # Build first, then hash — a clean checkout has no entry-v4.png yet.
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        first = sha256_file(os.path.join(HERE, "entry-v4.png"))
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        second = sha256_file(os.path.join(HERE, "entry-v4.png"))
        self.assertEqual(first, second)

    def test_twelve_scenes_cover_grid_and_render(self):
        """V3.3: exactly one code-drawn scene per grid story #4-#15, each
        rendering non-blank inside its own box."""
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import build_v4 as builder
        self.assertEqual(set(builder.SCENES), set(range(4, 16)))
        for num, fn in sorted(builder.SCENES.items()):
            img = Image.new("RGB", (239, 46), (246, 241, 229))
            fn(ImageDraw.Draw(img), 0, 0, 239, 46)
            colours = img.getcolors(maxcolors=1 << 24)
            self.assertGreater(len(colours), 3,
                               f"scene #{num} renders blank")
        # No story fact is re-typed in build_v4.py: headlines, deks, stats
        # and DATE CHECK all come from build_v3.py.
        with open(os.path.join(HERE, "build_v4.py")) as f:
            src = f.read()
        self.assertNotIn("EU Leaders Deadlock", src)
        self.assertNotIn("DATE CHECK — ALL 30", src)
        self.assertNotIn("Houthis Claim Saudi", src)

    def test_no_clock_times_in_build_v4(self):
        import re
        sys.path.insert(0, HERE)
        import build_v4 as builder  # noqa: F401  (import proves it loads)
        with open(os.path.join(HERE, "build_v4.py")) as f:
            src = f.read()
        self.assertIsNone(re.search(r"\d{1,2}:\d{2}", src),
                          "build_v4.py carries a clock time")

    def test_map_bitmap_shape_and_pins_in_bounds(self):
        sys.path.insert(0, HERE)
        import build_v3 as builder
        self.assertEqual(len(builder.WORLD_MAP), 20)
        for row in builder.WORLD_MAP:
            self.assertEqual(len(row), 72)
            self.assertTrue(set(row) <= {"#", "."})
        # V3.2: 10 pins incl. Asia (5 Myanmar, 15 India); cluster 3/12/13
        # discs are leader-offset so every pair is >= 25 px apart at the
        # 770x78 map scale (readable at 300 px), per the panel verdict;
        # pin 4 Wellington is leader-offset 4 px up off the frame.
        self.assertEqual(len(builder.MAP_PINS), 10)
        nums = {n for n, _, _ in builder.MAP_PINS}
        self.assertEqual(nums, {1, 2, 3, 4, 5, 6, 8, 12, 13, 15})
        for _, lon, lat in builder.MAP_PINS:
            self.assertTrue(-180 <= lon <= 180)
            self.assertTrue(-60 <= lat <= 90)
        pts = {}
        for num, lon, lat in builder.MAP_PINS:
            if num in builder.PIN_OFFSETS:
                pts[num] = builder.PIN_OFFSETS[num]
            else:
                pts[num] = (round((lon + 180) / 360 * 770),
                            round((90 - lat) / 150 * 78))
        keys = sorted(pts)
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                dx = pts[keys[i]][0] - pts[keys[j]][0]
                dy = pts[keys[i]][1] - pts[keys[j]][1]
                self.assertGreaterEqual(dx * dx + dy * dy, 25 * 25,
                                        f"pins {keys[i]} and {keys[j]} "
                                        f"closer than 25 px")
        # Sea channels carved in V3.1: Mediterranean row 7 cols 34-38,
        # Red Sea rows 8 col 42 and 10 col 44.
        self.assertEqual(builder.WORLD_MAP[7][34:39], ".....")
        self.assertEqual(builder.WORLD_MAP[8][42], ".")
        self.assertEqual(builder.WORLD_MAP[10][44], ".")
        # The 10-pin legend covers exactly the pinned stories.
        legend_nums = {n for col in builder.MAP_LEGEND for n, _ in col}
        self.assertEqual(legend_nums, nums)
        # V3.2 polish: legend header explains the skipped story numbers,
        # pin 6 is labelled "USA" (story #6 is national-scale), pin 4 is
        # leader-offset off the frame, Arctic rows 1-2 are tapered.
        self.assertEqual(builder.LEGEND_TITLE,
                         "WHERE THE DAY HAPPENED (STORY #)")
        legend_labels = {n: place for col in builder.MAP_LEGEND
                         for n, place in col}
        self.assertEqual(legend_labels[6], "USA")
        self.assertEqual(builder.PIN_OFFSETS[4], (759, 64))
        self.assertEqual(builder.WORLD_MAP[1][14:17], "...")
        self.assertEqual(builder.WORLD_MAP[2][3:5], "..")

    def test_moments_strip_removed_and_no_clock_times(self):
        sys.path.insert(0, HERE)
        import build_v3 as builder
        import re
        # V3.1 deletes the strip: it duplicated Heroes 1-3 and the
        # $12.9bn stat with no new information (panel cost/benefit).
        self.assertFalse(hasattr(builder, "MOMENTS"))
        self.assertFalse(hasattr(builder, "draw_moments"))
        self.assertFalse(hasattr(builder, "MAP_CAPTION"))
        for hero in builder.HEROES:
            for field in (hero["headline"], hero["dek"]):
                self.assertIsNone(re.search(r"\d{1,2}:\d{2}", field),
                                  f"hero text carries a clock time: {field!r}")
        for _, _, _, head, dek in builder.GRID:
            for field in (head, dek):
                self.assertIsNone(re.search(r"\d{1,2}:\d{2}", field),
                                  f"grid text carries a clock time: {field!r}")
        # Grid #5 carries its verified wire attribution.
        self.assertEqual(builder.GRID[1][2], "Reuters")
        # V3.2 polish: headlines #7/#8/#11 shortened for a uniform gutter
        # (no fact changed - deks carry the detail).
        self.assertEqual(builder.GRID[3][3],
                         "IAEA Seeks Truce on Zaporizhzhia")
        self.assertEqual(builder.GRID[4][3],
                         "Record 2,000 Reach Canaries in 24h")
        self.assertEqual(builder.GRID[7][3],
                         "Hernandez de Cos Set as ECB Chief")

    def test_v35_full_heights_fit_with_footer_frame(self):
        """V3.5: the page fits at the restored V2 hero heights (180/104,
        scenes 31) with an 8 px beige frame below the footer — the
        shrink fallback sheds scene height first and never takes the
        heroes below their V2 floors (176/100)."""
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        sys.path.insert(0, HERE)
        import build_v4 as builder
        import build_v3 as v3
        page, y = builder._render(180, 104, 31)
        self.assertLessEqual(y + 24, 1024,
                             "V3.5 overflows at full hero heights")
        page = builder.build()
        # Footer band is H-24..H-9 navy (16 rows); the bottom 8 rows are
        # PAPER. (x=20: clear of the centred, anti-aliased footer text.)
        self.assertEqual(page.getpixel((20, 1008)), v3.NAVY)
        self.assertEqual(page.getpixel((20, 1015)), v3.NAVY)
        self.assertEqual(page.getpixel((20, 1016)), v3.PAPER)
        self.assertEqual(page.getpixel((512, 1023)), v3.PAPER)
        self.assertEqual(page.getpixel((14, 1023)), v3.PAPER)

    def test_v34_legend_clears_also_header(self):
        """V3.4: the map legend's lowest red disc sits at least 4 px
        above the ALSO navy header (V3.3: the header sat exactly on the
        legend's last row and clipped discs 5/15 + 'Myanmar'/'India')."""
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        sys.path.insert(0, HERE)
        import build_v4 as builder
        import build_v3 as v3
        page = builder.build()
        lowest_red = None
        for yy in range(600, 950):
            for xx in range(786, 1010):
                if page.getpixel((xx, yy)) == v3.RED:
                    lowest_red = yy
        self.assertIsNotNone(lowest_red, "no legend disc found")
        also_top = None
        for yy in range(600, 950):
            if all(page.getpixel((xx, yy)) == v3.NAVY
                   for xx in range(14, 1010, 17)):
                also_top = yy
                break
        self.assertIsNotNone(also_top, "ALSO header not found")
        self.assertGreaterEqual(also_top - lowest_red, 4,
                                f"legend disc bottom {lowest_red} vs "
                                f"ALSO header top {also_top}")

    def test_v34_top_bar_counts_fifteen_scenes(self):
        """V3.4: the top bar counts all drawn scenes (3 hero + 12 grid);
        V3.3 claimed '12 DRAWN SCENES' while drawing 15."""
        with open(os.path.join(HERE, "build_v4.py")) as f:
            src = f.read()
        self.assertIn("15 DRAWN SCENES", src)
        self.assertNotIn("12 DRAWN SCENES", src)

    def test_v35_pin12_true_position(self):
        """V3.5: pin 12 (Nairobi) sits at its true position (464, 47.5);
        V3.4's (462, 63) put the disc ~15.5 px too far south, off
        Africa's southern tip."""
        sys.path.insert(0, HERE)
        import build_v3 as builder
        self.assertEqual(builder.PIN_OFFSETS[12], (464, 47.5))

    def test_v35_wording_corrections(self):
        """V3.5 wording (facts unchanged): the date claim states the
        honest 24-27 Nov range; the $621.9m F-16 package is an arms
        sale, not 'military aid'; the lead dek no longer says Sweden
        'walks out'."""
        sys.path.insert(0, HERE)
        import build_v3 as builder
        self.assertIn("24–27 NOV 2026", builder.DATE_CHECK)
        self.assertNotIn("ALL 30 STORIES REPORTED", builder.DATE_CHECK)
        hero2 = builder.HEROES[1]
        self.assertIn("Arms Sale", hero2["headline"])
        self.assertIn("F-16 arms sale", hero2["dek"])
        self.assertNotIn("military aid", hero2["dek"])
        self.assertNotIn("walks out", builder.HEROES[0]["dek"])
        self.assertIn("balks at", builder.HEROES[0]["dek"])
        stat_labels = {num: lab for num, lab in builder.STATS}
        self.assertEqual(stat_labels["$621.9m"], "Ukraine arms sale")

    def test_v34_scene15_bar_captions(self):
        """V3.4: scene #15's bars carry their meaning inside the bars
        ('WITH DEAL' / 'WITHOUT', per the story dek) — V3.3's bare
        numerals read as unlabeled."""
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            self.skipTest("Pillow not installed")
        sys.path.insert(0, HERE)
        import build_v4 as builder
        with open(os.path.join(HERE, "build_v4.py")) as f:
            src = f.read()
        self.assertIn("WITH DEAL", src)
        self.assertIn("WITHOUT", src)
        img = Image.new("RGB", (239, 40), (246, 241, 229))
        builder.SCENES[15](ImageDraw.Draw(img), 0, 0, 239, 40)
        white = [(x, y) for y in range(27, 34) for x in range(55, 101)
                 if img.getpixel((x, y)) == (255, 255, 255)]
        self.assertGreater(len(white), 5,
                           "no caption pixels inside the 17% bar")


if __name__ == "__main__":
    unittest.main()
