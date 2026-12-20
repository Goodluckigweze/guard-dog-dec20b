"""Publish the wordless snack-heist artwork for judging.
The scene: a cheerful guard dog lifts a raccoon toward the
snack jars in a moonlit kitchen and aims a torch at the loot.
No caption is needed; the betrayal is the whole joke.
"""
import shutil
import struct
import sys
from pathlib import Path
EXPECTED_SIZE = (1024, 1024)
PNG_MARKER = b"\x89PNG\r\n\x1a\n"
MINIMUM_BYTES = 1024
def inspect_artwork(path):
    payload = path.read_bytes()
    if len(payload) < MINIMUM_BYTES:
        raise ValueError(f"Artwork looks truncated: {len(payload)} bytes")
    if payload[:8] != PNG_MARKER:
        raise ValueError("Artwork lacks a PNG signature")
    if payload[12:16] != b"IHDR":
        raise ValueError("Artwork lacks an IHDR header chunk")
    width, height = struct.unpack(">II", payload[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"Expected 1024x1024, found {width}x{height}")
    bit_depth = payload[24]
    if bit_depth not in (8, 16):
        raise ValueError(f"Unexpected PNG bit depth: {bit_depth}")
    return width, height, len(payload)
def publish():
    artwork = Path(__file__).resolve().parent / "entry.png"
    target = Path("/output/entry.png")
    if not artwork.is_file():
        print(f"Missing bundled artwork: {artwork}", file=sys.stderr)
        return 1
    width, height, total = inspect_artwork(artwork)
    print(f"Checked artwork: {width}x{height} PNG, {total} bytes")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(artwork, target)
    if target.stat().st_size != total:
        print("Copy size mismatch after publishing", file=sys.stderr)
        return 1
    print(f"Published {target} ({total} bytes)")
    print("Guard duty has never looked this unhelpful.")
    return 0
if __name__ == "__main__":
    raise SystemExit(publish())
