#!/usr/bin/env python3
"""Generate the PWA PNG icons with only the Python standard library.

The PNG files are build artifacts: the GitHub Pages workflow runs this
script before deploying, so the repository itself stays text-only and
every icon change is versioned through this generator and icons/icon.svg.
"""
import pathlib
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"

BG = (14, 20, 27)        # #0e141b
BLUE = (23, 105, 194)    # #1769c2
TEAL = (11, 133, 119)    # #0b8577
RED = (217, 35, 35)      # #d92323
WHITE = (242, 245, 248)  # #f2f5f8


def draw(size, maskable=False):
    """Return rows of RGB pixels for a bar-chart icon at the given size."""
    # Maskable icons need the artwork inside the central safe zone.
    scale = 0.78 if maskable else 1.0
    offset = (1.0 - scale) / 2.0

    def x(v):
        return (offset + v * scale) * size

    bars = [
        (0.1875, 0.5625, 0.3125, 0.8125, BLUE),
        (0.375, 0.421875, 0.5, 0.8125, TEAL),
        (0.5625, 0.28125, 0.6875, 0.8125, RED),
    ]
    # Rising trend line as thick segments (point-to-segment distance).
    points = [(0.1875, 0.5), (0.4375, 0.34375), (0.625, 0.21875), (0.8125, 0.125)]
    line_half = 0.027 * scale * size

    def seg_dist(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        cx, cy = ax + t * dx, ay + t * dy
        return ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5

    rows = []
    for j in range(size):
        row = bytearray()
        for i in range(size):
            px, py = i + 0.5, j + 0.5
            color = BG
            for x0, y0, x1, y1, bar_color in bars:
                if x(x0) <= px < x(x1) and x(y0) <= py < x(y1):
                    color = bar_color
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                if seg_dist(px, py, x(ax), x(ay), x(bx), x(by)) <= line_half:
                    color = WHITE
            row.extend(color)
        rows.append(bytes(row))
    return rows


def write_png(path, size, maskable=False):
    rows = draw(size, maskable)
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)
    print(f"wrote {path} ({len(png)} bytes)")


def main():
    ICONS.mkdir(parents=True, exist_ok=True)
    write_png(ICONS / "icon-192.png", 192)
    write_png(ICONS / "icon-512.png", 512)
    write_png(ICONS / "icon-maskable-512.png", 512, maskable=True)


if __name__ == "__main__":
    main()
