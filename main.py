#!/usr/bin/env python3
"""Entry point for make.fun bounty news-image-20261127.

Stdlib only. Validates entry.png (PNG magic, 1024x1024, <= 1 MiB) and
copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1 * 1024 * 1024


def validate(path):
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png too large: {len(data)} bytes (limit {MAX_BYTES})")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise SystemExit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, expected 1024x1024")
    return len(data)


def main():
    if not SRC.exists():
        raise SystemExit("entry.png not found next to main.py")
    size = validate(SRC)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    shutil.copyfile(SRC, out)
    print(f"copied entry.png ({size} bytes, 1024x1024) -> {out}")


if __name__ == "__main__":
    main()
