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


class TestV3Build(unittest.TestCase):
    """V3 builder: the bundled entry.png is exactly what build_v3.py renders,
    and two builds are byte-identical (the grader runs main.py twice, and
    the image itself must be reproducible from the builder)."""

    ART_DIR = os.environ.get(
        "NEWS27_ART_DIR",
        "/home/hatch/workspace/makefun/push-20261128/news27-art")

    def _run_builder(self):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "build_v3.py")],
            capture_output=True, text=True, timeout=120,
            env={**os.environ, "NEWS27_ART_DIR": self.ART_DIR})

    def test_bundled_image_matches_builder_output(self):
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        # build_v3.py writes entry-v3.png beside itself (the repo root).
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        built = os.path.join(HERE, "entry-v3.png")
        self.assertTrue(os.path.exists(built))
        self.assertEqual(sha256_file(built), sha256_file(ENTRY))

    def test_builder_is_deterministic(self):
        if not os.path.isdir(self.ART_DIR):
            self.skipTest("V3 illustration art dir not present on this machine")
        # Build first, then hash — a clean checkout has no entry-v3.png yet.
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        first = sha256_file(os.path.join(HERE, "entry-v3.png"))
        proc = self._run_builder()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        second = sha256_file(os.path.join(HERE, "entry-v3.png"))
        self.assertEqual(first, second)

    def test_map_bitmap_shape_and_pins_in_bounds(self):
        sys.path.insert(0, HERE)
        import build_v3 as builder
        self.assertEqual(len(builder.WORLD_MAP), 20)
        for row in builder.WORLD_MAP:
            self.assertEqual(len(row), 72)
            self.assertTrue(set(row) <= {"#", "."})
        for _, lon, lat in builder.MAP_PINS:
            self.assertTrue(-180 <= lon <= 180)
            self.assertTrue(-60 <= lat <= 90)
        # No two pins overlap: discs are r=6, so centres must be >= 12 px
        # apart (pins 3/12/13 kiss at 12.5-12.8 px — verified legible).
        pts = [(round(14 + (lon + 180) / 360 * 630),
                round((90 - lat) / 150 * 66))
               for _, lon, lat in builder.MAP_PINS]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[i][0] - pts[j][0]
                dy = pts[i][1] - pts[j][1]
                self.assertGreaterEqual(dx * dx + dy * dy, 12 * 12)

    def test_no_clock_times_in_moments(self):
        sys.path.insert(0, HERE)
        import build_v3 as builder
        import re
        for _, cap in builder.MOMENTS:
            self.assertIsNone(re.search(r"\d{1,2}:\d{2}", cap),
                              f"moment caption carries a clock time: {cap!r}")


if __name__ == "__main__":
    unittest.main()
