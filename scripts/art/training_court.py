"""Draw a controlled training-court illustration at consistent camera and sampling settings."""

from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFilter

folder = Path(__file__).resolve().parents[2] / "assets" / "graphics"
F = 2
W, H = 960, 540


def picture(x=533, decoration=False):
    im = Image.new("RGB", (W * F, H * F))
    d = ImageDraw.Draw(im)

    def coords(points):
        return [(round(a * F), round(b * F)) for a, b in points]

    def poly(points, c):
        d.polygon(coords(points), fill=c)

    def line(points, c, width=1):
        d.line(coords(points), fill=c, width=max(1, round(width * F)))

    def rect(a, b, c):
        d.rectangle(coords([a, b]), fill=c)

    def ellipse(a, b, c):
        d.ellipse(coords([a, b]), fill=c)

    for i in range(H * F):
        t = min(1, i / (270 * F))
        c = tuple(
            round(a + (b - a) * t) for a, b in zip((74, 121, 143), (198, 216, 209))
        )
        d.line((0, i, W * F, i), fill=c)
    poly(
        [
            (0, 231),
            (77, 202),
            (161, 216),
            (226, 172),
            (310, 208),
            (386, 172),
            (460, 201),
            (525, 185),
            (610, 203),
            (676, 178),
            (757, 199),
            (826, 177),
            (960, 201),
            (960, 284),
            (0, 284),
        ],
        (149, 170, 163),
    )
    # Far wall and backlit opening.
    rect((299, 201), (658, 326), (207, 188, 150))
    rect((336, 193), (637, 201), (175, 151, 122))
    for i in [352, 409, 457, 575, 622]:
        rect((i, 223), (i + 18, 248), (102, 110, 104))
        rect((i + 4, 225), (i + 15, 246), (69, 88, 92))
    poly(
        [(0, 352), (456, 284), (583, 278), (960, 308), (960, 540), (0, 540)],
        (175, 164, 142),
    )
    for xx in [-1050, -470, -100, 195, 400, 640, 875, 1280, 1860]:
        line([(488, 272), (xx, 560)], (146, 142, 127), 1)
    for yy in [310, 326, 350, 383, 427, 493]:
        line([(0, yy), (960, yy)], (152, 147, 132), 1)
    # Left warehouse, with its garage and blue sign.
    poly(
        [(0, 111), (129, 116), (305, 183), (380, 207), (380, 305), (0, 419)],
        (206, 176, 131),
    )
    poly(
        [(0, 103), (130, 108), (380, 199), (380, 210), (129, 123), (0, 120)],
        (229, 207, 164),
    )
    poly([(0, 338), (381, 280), (381, 302), (0, 419)], (126, 114, 91))
    poly([(0, 172), (150, 186), (150, 354), (0, 390)], (52, 83, 86))
    for nx in range(4, 155, 11):
        line([(nx, 172 + nx * 0.093), (nx, 390 - nx * 0.24)], (77, 101, 100), 2)
    poly([(39, 137), (111, 145), (111, 171), (39, 163)], (48, 104, 119))
    line([(52, 150), (92, 154)], (217, 221, 191), 3)
    for a, bb in [(177, 209), (229, 252), (291, 308)]:
        poly(
            [
                (a, 184 + a * 0.12),
                (bb, 184 + bb * 0.12),
                (bb, 245 + bb * 0.01),
                (a, 245 + a * 0.01),
            ],
            (110, 112, 97),
        )
    # Right wall, roll-up door, red banner outside the 4:3 crop.
    poly([(594, 211), (784, 123), (960, 94), (960, 417), (594, 286)], (153, 157, 140))
    poly(
        [(594, 203), (782, 115), (960, 84), (960, 99), (784, 130), (594, 216)],
        (192, 189, 159),
    )
    poly([(700, 211), (828, 166), (828, 350), (700, 301)], (67, 94, 93))
    for yy in [0, 18, 36, 54, 72, 90, 108]:
        line([(700, 216 + yy * 0.66), (828, 173 + yy * 1.5)], (82, 105, 100), 2)
    poly([(881, 117), (908, 110), (908, 194), (894, 189), (881, 198)], (148, 71, 61))
    line([(871, 116), (918, 102)], (54, 71, 71), 3)
    rect((771, 177), (786, 184), (233, 207, 144))
    rect((773, 174), (784, 179), (93, 91, 70))
    # Suspended cable laid over the sky and a standing prop at the far corner.
    line(
        [
            (5, 38),
            (127, 60),
            (238, 74),
            (354, 81),
            (467, 84),
            (575, 83),
            (685, 78),
            (797, 66),
            (925, 42),
        ],
        (79, 94, 93),
        1.5,
    )

    def crate(a, b, width, height):
        poly(
            [(a, b), (a + width, b - 7), (a + width, b - height - 7), (a, b - height)],
            (134, 126, 93),
        )
        poly(
            [
                (a + width, b - 7),
                (a + width + 16, b - 15),
                (a + width + 16, b - height - 14),
                (a + width, b - height - 7),
            ],
            (92, 99, 81),
        )
        poly(
            [
                (a, b - height),
                (a + width, b - height - 7),
                (a + width + 16, b - height - 14),
                (a + 16, b - height - 8),
            ],
            (183, 164, 119),
        )
        line([(a + 3, b - 3), (a + width - 3, b - height - 4)], (101, 96, 72), 3)

    crate(388, 333, 64, 43)
    # Persistent smoke volume. This stays identical across cosmetic settings.
    cloud = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    rnd = Random(12)
    for i in range(230):
        px = 689 + rnd.gauss(0, 25)
        py = 288 + rnd.gauss(0, 14)
        rx = rnd.uniform(5, 18)
        ry = rx * rnd.uniform(0.65, 1.12)
        g = rnd.randrange(99, 129)
        cd.ellipse(
            coords([(px - rx, py - ry), (px + rx, py + ry)]),
            fill=(g - 9, g + 2, g + 7, 235),
        )
    cloud = cloud.filter(ImageFilter.GaussianBlur(3.8 * F))
    im.paste(cloud, (0, 0), cloud)
    # Target and its directional shadow are preserved in every variant.
    poly([(x - 14, 337), (x + 15, 338), (x + 69, 322), (x + 52, 321)], (108, 110, 94))
    poly(
        [(x - 10, 299), (x - 1, 299), (x - 4, 329), (x - 9, 337), (x - 15, 336)],
        (57, 67, 70),
    )
    poly(
        [(x + 1, 299), (x + 10, 299), (x + 15, 335), (x + 10, 337), (x + 4, 320)],
        (52, 64, 66),
    )
    poly(
        [
            (x - 11, 274),
            (x - 7, 265),
            (x + 6, 263),
            (x + 13, 274),
            (x + 10, 303),
            (x - 9, 303),
        ],
        (180, 93, 52),
    )
    poly(
        [
            (x - 10, 269),
            (x - 18, 282),
            (x - 19, 295),
            (x - 15, 298),
            (x - 11, 285),
            (x - 6, 277),
        ],
        (99, 78, 58),
    )
    poly(
        [
            (x + 7, 267),
            (x + 18, 280),
            (x + 20, 293),
            (x + 16, 298),
            (x + 12, 284),
            (x + 5, 277),
        ],
        (115, 81, 57),
    )
    ellipse((x - 7, 248), (x + 7, 264), (75, 77, 68))
    rect((x - 5, 253), (x + 6, 256), (190, 176, 128))
    line([(x - 8, 277), (x + 8, 277)], (216, 148, 76), 2)
    # Cover in front of left edge of the moving target for temporal examples.
    crate(463, 348, 45, 61)
    if decoration:
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        for radius in range(48, 0, -2):
            alpha = round(2 + 105 * (1 - radius / 48) ** 2)
            od.ellipse(
                coords(
                    [
                        (778 - radius, 180 - radius * 0.85),
                        (778 + radius, 180 + radius * 0.85),
                    ]
                ),
                fill=(255, 211, 115, alpha),
            )
        im = Image.alpha_composite(im.convert("RGBA"), overlay)
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        rnd = Random(393)
        for i in range(90):
            px = rnd.uniform(340, 790)
            py = rnd.uniform(225, 336)
            size = rnd.uniform(0.8, 3)
            od.line(
                coords([(px, py), (px + size * 1.5, py - size * 0.5)]),
                fill=(255, 214, 136, rnd.randrange(75, 200)),
                width=round(size * F),
            )
        im = Image.alpha_composite(im, overlay).convert("RGB")
    return im


def save(name, im, size):
    im.resize(size, Image.Resampling.LANCZOS).save(
        folder / (name + ".webp"), quality=87, method=4
    )


def main():
    folder.mkdir(parents=True, exist_ok=True)
    native = picture()
    save("native", native, (768, 432))
    save(
        "low",
        native.resize((1280, 720), Image.Resampling.BOX).resize(
            (1920, 1080), Image.Resampling.BILINEAR
        ),
        (768, 432),
    )
    four = native.crop((240, 0, 1680, 1080)).resize(
        (1280, 960), Image.Resampling.LANCZOS
    )
    bars = Image.new("RGB", (1920, 1080), (26, 34, 43))
    bars.paste(four.resize((1440, 1080), Image.Resampling.BILINEAR), (240, 0))
    save("bars", bars, (768, 432))
    save("stretch", four, (768, 432))
    save("dressed", picture(decoration=True), (768, 432))
    for name, x in [("a", 503), ("mid", 535), ("b", 567)]:
        save("motion-" + name, picture(x).crop((820, 365, 1240, 652)), (300, 205))


if __name__ == "__main__":
    main()
