#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — entry program.

Draws one cute dog portrait (a golden puppy with floppy ears, a red
bandana and a ball) with pure-stdlib Python and writes it as a PNG to
/output/entry.png. Gate: whole PNG, at most 1 MiB, at most 1024x1024 px.

No third-party libraries: the grader sandbox runs python3 with no
network, so the PNG encoder below is hand-rolled (zlib + struct).
"""

import math
import struct
import zlib
from pathlib import Path

W, H = 800, 800
OUT = Path("/output/entry.png")

# Palette
CREAM = (255, 244, 224)      # warm background
SUN = (255, 214, 130)
CLOUD = (255, 255, 255)
GRASS = (140, 198, 110)
GRASS_DARK = (115, 175, 90)
TAN = (232, 197, 145)        # golden fur
TAN_DARK = (198, 152, 96)    # floppy ears
MUZZLE = (250, 235, 205)
DARK = (48, 32, 24)          # eyes / nose / mouth
PINK = (244, 150, 170)       # tongue
PINK_DARK = (228, 110, 135)
BLUSH = (248, 183, 183)
RED = (220, 60, 60)
WHITE = (255, 255, 255)


def new_canvas():
    return bytearray(CREAM * W * H)


def put(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def hspan(px, y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:(y * W + x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def ellipse(px, cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hspan(px, y, cx - dx, cx + dx, color)


def disc(px, cx, cy, r, color):
    ellipse(px, cx, cy, r, r, color)


def rect(px, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1 + 1)):
        hspan(px, y, x0, x1, color)


def polygon(px, points, color):
    """Scanline fill for a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(px, y, xs[i], xs[i + 1], color)


def smile(px, cx, cy, r, color, thick=5):
    """Lower-half arc, plotted as small discs for a smooth thick line."""
    for deg in range(15, 166):
        a = math.radians(deg)
        x = cx + r * math.cos(a)
        y = cy + r * math.sin(a)
        disc(px, int(x), int(y), thick, color)


def draw_dog(px):
    # Sky details: sun + two soft clouds.
    disc(px, 660, 110, 55, SUN)
    ellipse(px, 150, 110, 70, 26, CLOUD)
    ellipse(px, 195, 95, 55, 22, CLOUD)
    ellipse(px, 560, 200, 55, 20, CLOUD)
    # Grass strip along the bottom.
    rect(px, 0, 660, W - 1, H - 1, GRASS)
    rect(px, 0, 660, W - 1, 668, GRASS_DARK)
    # Little flowers in the grass.
    for fx, fy, fc in [(90, 720, RED), (700, 740, WHITE), (150, 760, PINK),
                       (640, 700, WHITE), (60, 690, PINK)]:
        disc(px, fx, fy, 7, fc)
        disc(px, fx, fy, 3, SUN)

    # Floppy ears behind the head.
    ellipse(px, 232, 380, 62, 118, TAN_DARK)
    ellipse(px, 568, 380, 62, 118, TAN_DARK)
    # Head.
    ellipse(px, 400, 420, 192, 178, TAN)
    # Lighter forehead patch.
    ellipse(px, 400, 300, 95, 55, MUZZLE)
    # Red bandana under the chin.
    polygon(px, [(292, 565), (508, 565), (400, 690)], RED)
    disc(px, 360, 605, 9, WHITE)
    disc(px, 440, 605, 9, WHITE)
    disc(px, 400, 645, 9, WHITE)
    # Front paws over the bandana point.
    ellipse(px, 315, 665, 58, 30, MUZZLE)
    ellipse(px, 485, 665, 58, 30, MUZZLE)
    # Muzzle.
    ellipse(px, 400, 505, 112, 78, MUZZLE)
    # Blush cheeks.
    ellipse(px, 296, 478, 30, 20, BLUSH)
    ellipse(px, 504, 478, 30, 20, BLUSH)
    # Eyes with highlights.
    for ex in (330, 470):
        ellipse(px, ex, 392, 23, 29, DARK)
        disc(px, ex - 7, 382, 8, WHITE)
        disc(px, ex + 6, 400, 4, WHITE)
    # Nose with highlight.
    ellipse(px, 400, 472, 33, 23, DARK)
    disc(px, 390, 464, 7, WHITE)
    # Happy open smile + tongue.
    smile(px, 400, 498, 56, DARK)
    ellipse(px, 400, 556, 27, 30, PINK)
    rect(px, 397, 540, 403, 578, PINK_DARK)
    # Red ball by the right paw, with a clean white stripe clipped to
    # the ball's own circle (an ellipse band read like a mouth before).
    disc(px, 628, 690, 46, RED)
    for y in range(678, 703):
        t = (y - 690) / 46
        dx = 46 * math.sqrt(max(0.0, 1 - t * t))
        hspan(px, y, 628 - dx, 628 + dx, WHITE)


def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main() -> None:
    px = new_canvas()
    draw_dog(px)
    data = encode_png(px)
    assert len(data) <= 1_048_576, f"PNG {len(data)} bytes over 1 MiB"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    again = OUT.read_bytes()
    assert again == data, "round-trip mismatch"
    print(f"Wrote {W}x{H} PNG, {len(data)} bytes -> {OUT}")


if __name__ == "__main__":
    main()
