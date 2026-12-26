#!/usr/bin/env python3
"""Validate the bundled ramen-chef illustration and copy it to /output/entry.png."""
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_entry(path):
    """Check existence, size, PNG signature, and IHDR dimensions.

    Raises SystemExit with a clear message if any check fails, so a bad
    bundled asset fails loudly instead of producing an invalid entry.
    """
    if not os.path.isfile(path):
        raise SystemExit(f"entry.png not found beside main.py: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(
            f"entry.png is {size} bytes, exceeding the {MAX_BYTES}-byte limit"
        )
    # PNG layout: 8-byte signature, then IHDR chunk: 4-byte length,
    # 4-byte type "IHDR", then width and height as big-endian uint32.
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise SystemExit("entry.png does not start with a valid PNG signature")
    if header[12:16] != b"IHDR":
        raise SystemExit("entry.png first chunk is not IHDR; not a valid PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return size, width, height


def main():
    # The artwork ships beside this script; the grader expects it in /output.
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    destination = "/output/entry.png"
    validate_entry(source)
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copyfile(source, destination)
    # Byte-for-byte copy keeps the 1024x1024 PNG exactly as authored.
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
