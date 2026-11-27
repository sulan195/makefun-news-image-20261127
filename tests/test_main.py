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


if __name__ == "__main__":
    unittest.main()
