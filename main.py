#!/usr/bin/env python3
"""Hand the finished front page to whoever runs this entry.

The picture sits beside this file as entry.png. It is checked first: the
bytes must form one whole PNG or JPEG, no wider or taller than 1024 pixels,
and no heavier than one mebibyte. A picture that fails any of that stops
the run with a complaint on stderr and a nonzero exit. A good one is copied
into the output directory: MAKEFUN_OUTPUT_DIR when that variable is set,
otherwise /output.
"""

import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(reason):
    print(f"entry refused: {reason}", file=sys.stderr)
    return 1


def png_size(data):
    """Return (width, height) if data is one whole PNG, else None."""
    if not data.startswith(PNG_MAGIC):
        return None
    pos = len(PNG_MAGIC)
    width = height = None
    seen_iend = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return None
        body = data[pos + 8:pos + 8 + length]
        (stored_crc,) = struct.unpack(">I", data[pos + 8 + length:end])
        if zlib.crc32(kind + body) & 0xFFFFFFFF != stored_crc:
            return None
        if kind == b"IHDR":
            if length < 8:
                return None
            width, height = struct.unpack(">II", body[:8])
        elif kind == b"IEND":
            seen_iend = True
            pos = end
            break
        pos = end
    if not seen_iend or width is None or pos != len(data):
        return None
    return width, height


def jpeg_size(data):
    """Return (width, height) if data is one whole JPEG, else None."""
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        (length,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if length < 2 or pos + 2 + length > len(data):
            return None
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xDA:
            break
        pos += 2 + length
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        return fail(f"no entry.png beside main.py (looked in {here})")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        return fail(f"entry.png is {len(data)} bytes, over the {MAX_BYTES}-byte limit")
    size = png_size(data) or jpeg_size(data)
    if size is None:
        return fail("entry.png is not one whole PNG or JPEG file")
    width, height = size
    if width > MAX_SIDE or height > MAX_SIDE:
        return fail(f"entry.png is {width}x{height}, over {MAX_SIDE}x{MAX_SIDE}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    print(f"entry.png ({width}x{height}, {len(data)} bytes) -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
