from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import argparse
from functools import lru_cache
from itertools import pairwise

W, H = 680, 245
paper, ink, mute = "#f9faf7", "#21334c", "#4d5c6e"
blue, blue0, teal, teal0, stroke = "#345da3", "#e3ecfa", "#2e7165", "#ddede6", "#aebccb"
fontfile = None


@lru_cache()
def f(size):
    return ImageFont.truetype(fontfile, size)


def label(d, xy, text, size=16, color=ink, anchor="la"):
    d.text(xy, text, font=f(size), fill=color, anchor=anchor, stroke_width=0)


def box(d, coords, fill, edge=stroke, rad=5, width=1):
    d.rounded_rectangle(coords, radius=rad, fill=fill, outline=edge, width=width)


def pill(d, xy, text, active, size=16):
    x, y = xy
    col, bg = (teal, teal0) if active else (mute, "#ecedf0")
    box(d, (x, y, x + 103, y + 29), bg, col, 4)
    label(d, (x + 51, y + 14), text, size, col, "mm")


def base():
    im = Image.new("RGB", (W, H), paper)
    return im, ImageDraw.Draw(im)


# The two states follow the same physical stroke. Thresholds below are illustrative.
rt_depths = [0.0, 0.6, 1.1, 3.0, 2.6, 2.7, 3.0, 0.0]
ad_depths = [(0, 0), (2.4, 0), (2.4, 1.4), (2.2, 2.8), (2.7, 1.3), (2.7, 0), (0, 0)]


class RTState:
    def __init__(self):
        self.fixed = self.rt = self.armed = False
        self.extreme = 0.0

    def update(self, v):
        eps = 1e-8
        if v + eps >= 1:
            self.fixed = True
        if v <= 0.7 + eps:
            self.fixed = False
        if v <= eps:
            self.armed = self.rt = False
            self.extreme = 0
        elif not self.armed and v + eps >= 1:
            self.armed = self.rt = True
            self.extreme = v
        elif self.armed and self.rt:
            self.extreme = max(v, self.extreme)
            if self.extreme - v + eps >= 0.3:
                self.rt = False
                self.extreme = v
        elif self.armed:
            self.extreme = min(v, self.extreme)
            if v - self.extreme + eps >= 0.3:
                self.rt = True
                self.extreme = v
        return self.fixed, self.rt


def render_rt(v, status):
    im, d = base()
    label(d, (15, 10), "Switch cross-section", 17)
    # Fixed board and guides, moving cap, stem, magnet and compressing return spring.
    box(d, (24, 91, 243, 201), "#e9eef2", "#acb8c6", 9, 2)
    box(d, (42, 101, 226, 198), "#fafbf9", "#c0cbd2", 5)
    cap_y = 41 + round(v * 15)
    box(d, (33, cap_y, 230, cap_y + 26), blue0, blue, 5, 2)
    box(d, (110, cap_y + 25, 153, cap_y + 58), "#99adc6", "#4e6886", 2)
    box(d, (116, cap_y + 54, 148, cap_y + 69), "#d89c70", "#8a532e", 3)
    sy = cap_y + 29
    coords = [(64, sy)]
    for i in range(1, 10):
        coords.append((55 if i % 2 else 72, sy + (191 - sy) * i / 10))
    coords.append((64, 191))
    d.line(coords, fill="#6a7785", width=2)
    d.rectangle((25, 201, 243, 209), fill="#528d76")
    box(d, (112, 184, 153, 201), "#426c5a", "#385848", 2)
    label(d, (20, 217), "PCB", 15, teal)
    label(d, (75, 217), "Hall sensor", 15, teal)
    label(d, (173, cap_y + 54), "Magnet", 14, "#874b2b")
    d.line((164, cap_y + 62, 148, cap_y + 62), fill="#874b2b", width=1)
    x = 267
    ty = 65
    d.line((x, ty, x, ty + 99), fill=stroke, width=2)
    for div in (0, 1, 2, 3):
        yy = ty + div * 28
        d.line((x - 3, yy, x + 6, yy), fill=mute, width=2)
        label(d, (x + 9, yy), str(div), 13, mute, "lm")
    yy = ty + v * 28
    d.polygon(((x - 2, yy), (x - 13, yy - 5), (x - 13, yy + 5)), fill=blue)
    label(d, (250, 177), "mm", 13, mute)
    d.line((301, 20, 301, 225), fill=stroke)
    label(d, (320, 18), "One stroke, two reports", 20)
    label(d, (320, 53), f"Current depth  {v:.1f} mm", 18, blue)
    label(d, (320, 92), "Fixed thresholds", 17)
    pill(d, (553, 87), "Down" if status[0] else "Up", status[0])
    label(d, (320, 126), "Press at 1.0 mm. Reset at 0.7 mm.", 15, mute)
    label(d, (320, 166), "Rapid Trigger", 17)
    pill(d, (553, 161), "Down" if status[1] else "Up", status[1])
    label(d, (320, 200), "First press at 1.0 mm, then 0.3 mm reversal.", 15, mute)
    return im


class DirectionState:
    """Illustrate unfiltered, deeper-key, last-pressed and neutral A/D policies."""

    def __init__(self):
        self.previous = set()
        self.last_pressed = None
        self.deeper = None

    def update(self, a, d):
        pressed = {key for key, depth in (("A", a), ("D", d)) if depth >= 1.0}
        down = pressed - self.previous
        self.previous = pressed
        if len(down) == 1:
            self.last_pressed = next(iter(down))
        elif down:
            self.last_pressed = None  # No ordering information at the same sample.
        if len(pressed) < 2:
            single = next(iter(pressed), "None")
            self.deeper = self.last_pressed = single if pressed else None
            return (single,) * 4
        if a != d:
            self.deeper = "A" if a > d else "D"
        return ("A + D", self.deeper or "None", self.last_pressed or "None", "None")


def render_ad(a, b, reports):
    im, d = base()
    label(d, (17, 10), "A and D key travel", 17)
    for col, (key, v) in enumerate(zip(("A", "D"), (a, b))):
        x = 29 + col * 136
        box(d, (x, 61, x + 103, 183), "#edf0f1", "#b0bdca", 7, 2)
        for n in (1, 2, 3):
            yy = 73 + n * 28
            d.line((x + 76, yy, x + 91, yy), fill=stroke, width=1)
        yy = 59 + int(v * 28)
        box(
            d,
            (x + 7, yy, x + 78, yy + 29),
            blue0 if key == "A" else teal0,
            blue if key == "A" else teal,
            5,
            2,
        )
        label(d, (x + 43, yy + 14), key, 20, blue if key == "A" else teal, "mm")
        label(d, (x + 50, 205), f"{v:.1f} mm", 20, ink, "mm")
    d.line((300, 20, 300, 225), fill=stroke)
    label(d, (320, 15), "Direction reported to the PC", 19)
    for j, (name, val) in enumerate(
        zip(
            ("Unfiltered keys", "RS · deeper key", "SOCD · last input", "SOCD · neutral"), reports
        )
    ):
        y = 51 + j * 44
        label(d, (320, y + 3), name, 17)
        pill(d, (553, y), val, val != "None")
    return im


def mobile_layout(pose):
    # Stack the two illustrated panels so each label stays readable on phones.
    sheet = Image.new("RGB", (394, 466), paper)
    sheet.paste(pose.crop((0, 0, 298, 238)), (48, 0))
    sheet.paste(pose.crop((310, 0, 680, 225)), (12, 239))
    ImageDraw.Draw(sheet).line((12, 235, 382, 235), fill=stroke, width=1)
    return sheet


def animation(prefix, depths):
    poses = []
    expanded = []
    times = []
    state = RTState() if prefix == "rt" else DirectionState()

    def shot(v):
        if prefix == "rt":
            return render_rt(v, state.update(v))
        return render_ad(*v, state.update(*v))

    initial = shot(depths[0])
    poses.append(initial)
    expanded.append(initial)
    times.append(950)
    for left, right in pairwise(depths):
        for t in (1 / 3, 2 / 3, 1):
            val = (
                left + (right - left) * t
                if prefix == "rt"
                else tuple(x + (y - x) * t for x, y in zip(left, right))
            )
            image = shot(val)
            expanded.append(image)
            times.append(90 if t != 1 else 1200)
        poses.append(image)
    buf = BytesIO()
    expanded[0].save(
        buf,
        format="GIF",
        save_all=True,
        append_images=expanded[1:],
        duration=times,
        optimize=True,
        loop=0,
        disposal=1,
    )
    return poses, buf.getvalue()


def main():
    global fontfile
    parser = argparse.ArgumentParser(description="Render keyboard diagrams and GIFs.")
    parser.add_argument(
        "--font",
        required=True,
        type=Path,
        help="local TrueType/OpenType font with Latin characters",
    )
    args = parser.parse_args()
    fontfile = str(args.font.resolve())
    if not args.font.is_file():
        parser.error("font file does not exist")
    output = Path(__file__).resolve().parents[2] / "assets" / "keyboard"
    output.mkdir(parents=True, exist_ok=True)
    for name, depths in (("rt", rt_depths), ("rs", ad_depths)):
        frames, gif = animation(name, depths)
        for index, frame in enumerate(frames, 1):
            frame.save(output / f"{name}-{index:02}.png", optimize=True)
            mobile_layout(frame).save(
                output / f"{name}-{index:02}-mobile.png", optimize=True
            )
        (output / f"{name}.gif").write_bytes(gif)


if __name__ == "__main__":
    main()
