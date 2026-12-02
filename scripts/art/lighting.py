"""Render the same small synthetic scene for classroom comparisons."""

from pathlib import Path
import numpy as np
from PIL import Image

OUTPUT = Path(__file__).resolve().parents[2] / "assets" / "graphics"
W, H = 512, 256
INF = 1e5
CAM = np.array([2.85, 2.05, 4.7])
TARGET = np.array([0.0, 0.64, 0.0])


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


FORWARD = unit(TARGET - CAM)
RIGHT = unit(np.cross(FORWARD, np.array([0.0, 1.0, 0.0])))
UP = unit(np.cross(RIGHT, FORWARD))
pixel_y, pixel_x = np.mgrid[:H, :W]
RAYS = unit(
    FORWARD
    + ((pixel_x + 0.5 - W / 2) / (H * 0.5) * 0.37)[..., None] * RIGHT
    + ((H / 2 - pixel_y - 0.5) / (H * 0.5) * 0.37)[..., None] * UP
)
LIGHT = unit(np.array([-2.6, 5.0, 3.8]))
BOXES = [
    (np.array([-1.25, 0.0, -0.50]), np.array([-0.24, 1.11, 0.48])),
    (np.array([0.70, 0.0, -1.22]), np.array([1.12, 1.30, -0.82])),
]
COLORS = np.array(
    [
        [0.44, 0.57, 0.70],
        [0.72, 0.73, 0.69],
        [0.63, 0.70, 0.75],
        [0.08, 0.28, 0.47],
        [0.22, 0.48, 0.43],
        [0.93, 0.34, 0.095],
    ]
)


def intersect(o, d, ball_x=0.64):
    shape = np.broadcast_shapes(np.shape(o)[:-1], np.shape(d)[:-1])
    o, d = np.broadcast_to(o, shape + (3,)), np.broadcast_to(d, shape + (3,))
    t = np.full(shape, INF)
    ids = np.zeros(shape, dtype=np.int8)
    normals = np.zeros(shape + (3,))

    def register(candidate, normal, obj):
        valid = (candidate > 0.001) & (candidate < t)
        t[valid], ids[valid] = candidate[valid], obj
        normals[valid] = np.broadcast_to(normal, shape + (3,))[valid]

    for axis, level, n, obj in [(1, 0.0, [0, 1, 0], 1), (2, -2.0, [0, 0, 1], 2)]:
        denom = np.where(abs(d[..., axis]) < 1e-9, 1e-9, d[..., axis])
        register((level - o[..., axis]) / denom, n, obj)
    for boxno, (lo, hi) in enumerate(BOXES):
        denom = np.where(abs(d) < 1e-10, 1e-10, d)
        a = (lo - o) / denom
        b = (hi - o) / denom
        near = np.minimum(a, b)
        start = near.max(axis=-1)
        end = np.maximum(a, b).min(axis=-1)
        normal = np.eye(3)[near.argmax(axis=-1)] * -np.sign(denom)
        register(np.where(end >= start, start, INF), normal, 3 + boxno)
    center = np.array([ball_x, 0.35, 0.68])
    v = o - center
    b = (v * d).sum(axis=-1)
    det = b * b - (v * v).sum(axis=-1) + 0.35**2
    start = -b - np.sqrt(np.maximum(0, det))
    register(np.where(det >= 0, start, INF), (v + start[..., None] * d) / 0.35, 5)
    return t, ids, normals


def shade(o, d, ball_x=0.64, ao=False):
    t, ids, n = intersect(o, d, ball_x)
    point = o + np.minimum(t, 100)[..., None] * d
    start = point + n * 0.003
    blocked = intersect(start, np.broadcast_to(LIGHT, n.shape), ball_x)[0] < 50
    diff = np.maximum(0, (n * LIGHT).sum(axis=-1))
    ambient = np.ones(t.shape)
    if ao:
        tangent = unit(
            np.cross(
                n,
                np.where(
                    (abs(n[..., 1]) < 0.8)[..., None], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]
                ),
            )
        )
        bitangent = np.cross(n, tangent)
        for i in range(28):
            z = np.sqrt(1 - (i + 0.5) / 28)
            r = np.sqrt(1 - z * z)
            angle = i * 2.399963
            direction = (
                n * z + tangent * (r * np.cos(angle)) + bitangent * (r * np.sin(angle))
            )
            distance = intersect(start, direction, ball_x)[0]
            ambient -= 0.93 / 28 * np.maximum(0, 1 - distance / 1.25)
    factor = 0.48 * ambient + 0.64 * diff * np.where(blocked, 0.04, 1.0)
    col = COLORS[ids].copy()
    seam = (
        np.minimum(
            abs((point[..., 0] + 0.75) % 1.5 - 0.75),
            abs((point[..., 2] + 0.75) % 1.5 - 0.75),
        )
        < 0.014
    ) & (ids == 1)
    col[seam] *= 0.86
    col = col * factor[..., None]
    col = np.where((ids != 0)[..., None], col, COLORS[0])
    return col, point, n, ids, t


def particles(col, depth, count):
    col = col.copy()
    rng = np.random.default_rng(62)
    # Prefixes are identical at both particle counts.
    for i in range(count):
        h = rng.uniform(0.08, 1.58)
        pos = np.array(
            [
                -0.01 + rng.normal(0, 0.05 + h * 0.14),
                h,
                0.43 + rng.normal(0, 0.05 + h * 0.11),
            ]
        )
        vec = pos - CAM
        z = np.dot(vec, FORWARD)
        x = int(W / 2 + np.dot(vec, RIGHT) / z * H / 0.74)
        y = int(H / 2 - np.dot(vec, UP) / z * H / 0.74)
        radius = rng.uniform(3, 7) + h * 2 if i % 4 else rng.uniform(1, 2.7)
        x0, x1 = max(0, x - int(3 * radius) - 1), min(W, x + int(3 * radius) + 2)
        y0, y1 = max(0, y - int(3 * radius) - 1), min(H, y + int(3 * radius) + 2)
        if x0 >= x1 or y0 >= y1:
            continue
        yy, xx = np.ogrid[y0:y1, x0:x1]
        r2 = ((xx - x) / radius) ** 2 + ((yy - y) / radius) ** 2
        alpha = (np.exp(-r2 * 0.9) * (0.22 if i % 4 else 0.92)) * (
            depth[y0:y1, x0:x1] + 0.05 > np.linalg.norm(vec)
        )
        tint = np.array([0.38, 0.45, 0.51]) if i % 4 else np.array([1.0, 0.54, 0.14])
        region = col[y0:y1, x0:x1]
        region[:] = region * (1 - alpha[..., None]) + tint * alpha[..., None]
    return col


def save(name, image):
    pixels = np.uint8(np.clip(np.maximum(0, image) ** (1 / 2.2), 0, 1) * 255 + 0.5)
    Image.fromarray(pixels).save(
        OUTPUT / (name + ".jpg"), quality=88, optimize=True, subsampling=0
    )


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    base, points, n, ids, depth = shade(CAM, RAYS)
    save("base", base)
    floor = ids == 1
    occluded = shade(CAM, RAYS, ao=True)[0]
    save("ao", occluded)
    reflect = (
        RAYS[floor]
        - 2 * np.sum(RAYS[floor] * n[floor], axis=-1, keepdims=True) * n[floor]
    )
    reflected = shade(points[floor] + n[floor] * 0.003, reflect)[0]
    gloss = base.copy()
    gloss[floor] = base[floor] * 0.47 + reflected * 0.53
    save("reflect", gloss)
    save("sparse", particles(base, depth, 16))
    save("dense", particles(base, depth, 155))
    images = [
        shade(CAM, RAYS, ball_x=float(x))[0] for x in np.linspace(-0.10, 0.64, 13)
    ]
    save("blur", np.mean(images, axis=0))


if __name__ == "__main__":
    main()
