#!/usr/bin/env python3
"""Ta-Da! The Leaning Loaf.

Entry for the make.fun competition "One Image: A Friendly Robot Trying
to Bake Bread". Writes the 1024x1024 picture of a tiny flour-dusted
kitchen robot proudly hoisting its hilariously lopsided sourdough loaf
-- one half ballooned into a dome, the other collapsed and drooping --
to /output/entry.png, after checking the picture really is a whole
1024x1024 JPEG of at most 1 MiB, as the competition gate requires.
"""
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
DEST = Path("/output/entry.png")
MAX_BYTES = 1_048_576
WANT = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG")
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def main() -> None:
    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.jpg is {len(data)} bytes, over the 1 MiB cap")
    size = jpeg_size(data)
    if size != WANT:
        raise SystemExit(f"entry.jpg is {size[0]}x{size[1]}, want 1024x1024")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_bytes(data)
    print(f"wrote {DEST}: {size[0]}x{size[1]} JPEG, {len(data)} bytes")


if __name__ == "__main__":
    main()
