#!/usr/bin/env python3
"""Entry for make.fun news-image-20261206.

Copies the pre-rendered news poster (entry.png, in this repository) to
the output directory as /output/entry.png.

The image sums up Sunday 6 December 2026's world news in one poster:
Hormuz tankers ablaze, the Reko Diq mine attack in Pakistan, the Fort
Hood gunman's firing-squad execution in Texas, Russian strikes on
Ukraine (Kaniv dam hit), the Hamas military chief killed in Gaza, and
the deadly tunnel fire in Fujian, China.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def validate(path: str) -> None:
    """Check the image is a valid PNG/JPEG within the gate limits."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"entry too large: {size} bytes > {MAX_BYTES}")
    with open(path, "rb") as f:
        head = f.read(33)
    if head.startswith(PNG_MAGIC):
        width, height = struct.unpack(">II", head[16:24])
    elif head.startswith(JPEG_MAGIC):
        width, height = _jpeg_size(path)
    else:
        raise SystemExit("entry is not a PNG or JPEG (bad magic bytes)")
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"entry too large: {width}x{height} > {MAX_DIM}x{MAX_DIM}")
    try:
        from PIL import Image

        with Image.open(path) as im:
            im.verify()
    except ImportError:
        pass  # PIL not available; magic bytes + header checks suffice
    print(f"validated {path}: {width}x{height}, {size} bytes")


def _jpeg_size(path: str) -> tuple:
    with open(path, "rb") as f:
        data = f.read()
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + seg_len
    raise SystemExit("could not read JPEG dimensions")


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    validate(SRC)
    shutil.copyfile(SRC, dst)
    validate(dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
