#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261127 entry.

Your program writes one image that sums up the world's news of Friday
27 November 2026 to `/output/entry.png`.

The entry image is the bundled `entry.png` beside this file: a 1024x1024
PNG front page ("THE WORLD — Friday 27 November 2026", 30 stories, drawn
editorial illustrations, no photographs). V3.3 REDESIGN (28 Nov 2026)
rebuilds the front page around twelve code-drawn scenes — one per grid
story #4-#15, painted by `build_v4.py` with flat PIL primitives — while
keeping V2/V3.2's verified 30 stories, three painted hero illustrations,
10-pin world map, ALSO list and DATE CHECK unchanged; no clock time is
invented (no story carries a verified time of day). The page is composed by
`build_v4.py` (PIL) from the session's illustration art. The bundled image
is 175,553 bytes, sha256 03ccdc9d540e6568c9df24be4dfb53bce033643adba00de1f99e7ef1a2f1fa71.
This program copies it byte for byte to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output) after verifying the competition gates: a whole PNG or
JPEG, at most 1,048,576 bytes and exactly 1024x1024 pixels. Two runs write
byte-identical output (same SHA-256).

Usage:
    python3 main.py [--report]

Outside the grader: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a PNG byte string and prove it is whole.

    Walks every chunk, verifies each chunk's CRC, records dimensions from
    IHDR, requires at least one IDAT chunk carrying image data, decompresses
    the IDAT payload to prove it is valid zlib data, and requires the IEND
    chunk at the end. Raises ValueError on any structural problem.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG byte string (bad signature)")
    pos = 8
    width = height = None
    seen_idat = False
    seen_iend = False
    idat_parts = []
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError(f"PNG chunk {ctype!r} overruns the file")
        chunk = data[pos + 4:end - 4]
        (crc_stored,) = struct.unpack(">I", data[end - 4:end])
        crc = zlib.crc32(chunk) & 0xFFFFFFFF
        if crc & 0xFFFFFFFF != crc_stored:
            raise ValueError(f"PNG chunk {ctype!r} has a bad CRC")
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("PNG IHDR has the wrong length")
            width, height = struct.unpack(">II", chunk[4:12])
        if ctype == b"IDAT":
            if length == 0:
                raise ValueError("PNG IDAT chunk is empty")
            seen_idat = True
            idat_parts.append(chunk[4:])
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("PNG has trailing bytes after IEND")
            break
        pos = end
    if width is None or height is None:
        raise ValueError("PNG has no IHDR chunk")
    if not seen_idat:
        raise ValueError("PNG has no IDAT chunk (no image data)")
    if not seen_iend:
        raise ValueError("PNG is missing its IEND chunk")
    # Bound the decompressed size BEFORE decompressing: the gate allows at
    # most 1024x1024, so a header claiming more is rejected without ever
    # expanding its IDAT payload (decompression-bomb guard).
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            f"PNG claims {width}x{height}, over the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} gate")
    try:
        zlib.decompress(b"".join(idat_parts))
    except zlib.error as exc:
        raise ValueError(f"PNG IDAT payload is not valid zlib data: {exc}")
    return width, height


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a JPEG byte string and prove it is whole.

    Walks the full marker sequence: records dimensions at the first SOF
    frame marker (any legal frame type), requires a SOS scan segment after
    it with at least one byte of scan data before the EOI marker, and
    requires the EOI marker at the end. Skips 0xFF fill bytes
    between markers. Raises ValueError on any structural problem.
    """
    if len(data) < 4 or data[:2] != JPEG_SOI:
        raise ValueError("not a JPEG byte string (bad SOI marker)")
    if not data.endswith(JPEG_EOI):
        raise ValueError("JPEG is missing its EOI marker")
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    pos = 2
    width = height = None
    seen_sos = False
    scan_start = None
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"JPEG marker expected at offset {pos}")
        marker = data[pos + 1]
        if marker == 0xFF:  # fill byte: stay on the same marker run
            pos += 1
            continue
        if marker == 0xD8:  # SOI (only legal at the start)
            pos += 2
            continue
        if marker == 0xD9:  # EOI
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:  # TEM / RSTn
            pos += 2
            continue
        if pos + 4 > len(data):
            raise ValueError("JPEG segment header overruns the file")
        (seg_len,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError("JPEG segment overruns the file")
        if marker in sof_markers:
            if seg_len < 7:
                raise ValueError("JPEG SOF segment too short")
            height, width = struct.unpack(
                ">HH", data[pos + 5:pos + 9])
        if marker == 0xDA:  # SOS: scan data follows; skip to EOI
            seen_sos = True
            scan_start = pos + 2 + seg_len
            break
        pos += 2 + seg_len
    if width is None or height is None:
        raise ValueError("JPEG has no SOF frame marker")
    if not seen_sos:
        raise ValueError("JPEG has no SOS scan segment")
    if scan_start is None or len(data) - 2 <= scan_start:
        raise ValueError("JPEG has no scan data between SOS and EOI")
    return width, height


def validate_image(data: bytes) -> tuple[str, int, int]:
    """Return (kind, width, height) or raise ValueError."""
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"image is {len(data)} bytes, over the {MAX_BYTES} byte gate")
    if data[:8] == PNG_SIGNATURE:
        width, height = png_dimensions(data)
        return "PNG", width, height
    if data[:2] == JPEG_SOI:
        width, height = jpeg_dimensions(data)
        return "JPEG", width, height
    raise ValueError("image is neither PNG nor JPEG (unknown magic bytes)")


def main(argv: list[str]) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    try:
        with open(source, "rb") as f:
            data = f.read()
    except OSError as exc:
        print(f"error: cannot read bundled entry.png: {exc}", file=sys.stderr)
        return 1
    try:
        kind, width, height = validate_image(data)
    except ValueError as exc:
        print(f"error: bundled entry.png fails the gate: {exc}",
              file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"error: image is {width}x{height}, over the "
              f"{MAX_DIMENSION}x{MAX_DIMENSION} gate", file=sys.stderr)
        return 1
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(f"error: image is {width}x{height}, expected "
              f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        dest = os.path.join(out_dir, "entry.png")
        with open(dest, "wb") as f:
            f.write(data)
    except OSError as exc:
        print(f"error: cannot write {out_dir}/entry.png: {exc}",
              file=sys.stderr)
        return 1
    digest = sha256_bytes(data)
    if "--report" in argv:
        print(f"{kind} {width}x{height} {len(data)} bytes "
              f"sha256={digest} -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
