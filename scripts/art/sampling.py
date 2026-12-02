import struct
import zlib
from pathlib import Path
from math import hypot

WIDTH, HEIGHT = 96, 48
PALETTE = [
    (230, 238, 244),
    (208, 221, 228),
    (181, 200, 211),
    (236, 212, 175),
    (181, 131, 91),
    (75, 98, 116),
    (38, 61, 81),
]


def sample(x, y):
    top, bottom = 10.5 - x * 0.058, 45.7 - x * 0.044
    if abs(y - top) < 0.8 or abs(y - bottom) < 0.7:
        return 6
    if top < y < bottom:
        if abs(x - 13.3) < 0.76 or abs(x - 77) < 0.78:
            return 6
        for slope, phase in [(0.71, 0.75), (-0.71, 1.85)]:
            period = 11.35
            distance = abs(
                (y - slope * x + phase + period / 2) % period - period / 2
            ) / hypot(1, slope)
            if distance < 0.41:
                return 5
    if 58 < x < 70 and 22.3 < y < 32:
        return 4
    if 48 < x < 77 and y > 17.8 + abs(x - 63.2) * 0.48:
        return 3
    if y > 36 - x * 0.05:
        return 2
    if y > 28.8 + abs(x - 25) * 0.055:
        return 1
    return 0


def linear(channel):
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb(c):
    value = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return min(255, max(0, round(value * 255)))


COLORS = [[linear(channel) for channel in color] for color in PALETTE]


def chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def render_png(scale, count):
    w, h = WIDTH * scale // 100, HEIGHT * scale // 100
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            taps = [
                sample(
                    (x + (i + 0.5) / count) * WIDTH / w,
                    (y + (j + 0.5) / count) * HEIGHT / h,
                )
                for j in range(count)
                for i in range(count)
            ]
            if count == 1:
                rows.extend(PALETTE[taps[0]])
            else:
                rows.extend(
                    srgb(sum(COLORS[t][channel] for t in taps) / len(taps))
                    for channel in range(3)
                )
    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )
    return png


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[2] / "assets" / "graphics"
    folder.mkdir(parents=True, exist_ok=True)
    for scale in (100, 75, 50):
        for per_axis in (1, 4):
            name = f"sampling-{scale}-{per_axis**2}.png"
            (folder / name).write_bytes(render_png(scale, per_axis))
