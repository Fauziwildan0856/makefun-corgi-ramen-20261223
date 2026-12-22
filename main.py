#!/usr/bin/env python3
"""Entry program: copy the bundled entry.png to the output directory.

Stdlib only. Verifies the PNG signature, IHDR dimensions (exactly
1024x1024) and the 1 MiB size limit before and after copying, and
exits nonzero if any check fails.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def verify_png(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB limit")
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"{path} is {width}x{height}, expected 1024x1024")
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    verify_png(source)
    shutil.copyfile(source, dest)
    size = verify_png(dest)
    with open(source, "rb") as fh:
        source_hash = hashlib.sha256(fh.read()).hexdigest()
    with open(dest, "rb") as fh:
        dest_hash = hashlib.sha256(fh.read()).hexdigest()
    if source_hash != dest_hash:
        raise ValueError("copied entry.png does not match the bundled original")
    print(f"entry.png written to {dest} ({size} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
