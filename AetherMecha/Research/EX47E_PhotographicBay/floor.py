"""Art-direct the service aisle in world centimetres. The set's photographed concrete remains underneath."""

from pathlib import Path
import cv2
import numpy as np

n = 3072
rng = np.random.default_rng(4713)


def layer():
    return np.zeros((n, n), np.uint8)


def pt(x, y):
    return (round((400 + x) * n / 800), round((320 + y) * n / 800))


def grain(k):
    a = rng.random((k, k), dtype="f")
    return cv2.resize(a, (n, n), interpolation=cv2.INTER_CUBIC)


oil, scuff, paint = layer(), layer(), layer()
# Absorption blooms around the drain and the wall valve. Several shallow overlapping contours.
for x, y, rx, ry, theta in [
    (208, -90, 24, 100, 13),
    (157, -67, 37, 18, 32),
    (224, 24, 13, 108, -11),
    (42, 381, 53, 19, 1),
    (-47, 47, 42, 28, 15),
    (176, -152, 33, 10, -14),
]:
    a = np.linspace(0, 2 * np.pi, 150)
    rr = 1 + 0.17 * np.sin(3 * a + 0.9) + 0.10 * np.sin(7 * a + 2) + 0.043 * np.cos(13 * a)
    dx, dy = rx * np.cos(a) * rr, ry * np.sin(a) * rr
    t = np.deg2rad(theta)
    coords = [
        pt(px, py)
        for px, py in zip(x + dx * np.cos(t) - dy * np.sin(t), y + dx * np.sin(t) + dy * np.cos(t))
    ]
    cv2.fillPoly(oil, [np.int32(coords)], 210, lineType=cv2.LINE_AA)
oil = cv2.GaussianBlur(oil, (0, 0), 5)
oil = np.uint8(np.clip(oil.astype("f") * (0.50 + 0.44 * grain(66) + 0.13 * grain(223)), 0, 255))
# Sinuous paired tracks from the wheeled service cart; incomplete where the slab is rough.
for offset in (0, 44):
    for k in range(17):
        x = 100 + offset + rng.normal(0, 2.6)
        y = rng.uniform(-135, -10)
        pts = [
            pt(x + np.sin(t * 2.3 + 0.3) * 14 + t * 24, y + t * 145) for t in np.linspace(0, 1, 60)
        ]
        cv2.polylines(
            scuff,
            [np.int32(pts)],
            False,
            int(rng.integers(45, 168)),
            int(rng.integers(1, 4)),
            cv2.LINE_AA,
        )
for _ in range(105):
    x, y = rng.uniform(54, 245), rng.uniform(-175, 100)
    cv2.line(
        scuff,
        pt(x, y),
        pt(x + rng.normal(6, 3), y + rng.uniform(3, 23)),
        int(rng.integers(55, 150)),
        1,
        cv2.LINE_AA,
    )
# Worn paired safety lines and bay number alongside the work pit, seen in perspective.
for x, width in [(170, 5.4), (181, 1.9)]:
    for y in range(-240, 357, 101):
        cv2.rectangle(paint, pt(x, y), pt(x + width, y + 80), 218, -1)
tile = np.zeros((175, 230), np.uint8)
cv2.putText(tile, "04", (0, 139), cv2.FONT_HERSHEY_DUPLEX, 5, 207, 10, cv2.LINE_AA)
tile = cv2.rotate(tile, cv2.ROTATE_90_CLOCKWISE)
cx, cy = pt(153, -133)
h, w = tile.shape
paint[cy : cy + h, cx : cx + w] = np.maximum(tile, paint[cy : cy + h, cx : cx + w])
erosion = np.clip((0.68 * grain(85) + 0.32 * grain(640) - 0.33) * 4, 0, 1)
paint = np.uint8(paint * erosion)
# Capillary fractures propagate from slab junctions. The larger crack divides into smaller ones.
# These become absorbed dark lines through the stain channel, not raised geometry.
for x, y, angle, length in [
    (95, -82.5, 0.74, 52),
    (95, -82.5, 2.63, 32),
    (194, -115, -0.66, 23),
    (285, -82.5, 2.91, 38),
    (-95, 82.5, 0.81, 39),
]:
    for branch in range(3):
        a = angle + branch * 0.13
        xx = x
        yy = y
        for j in range(15):
            a += rng.normal(0, 0.18)
            dx = length / 15 * np.cos(a)
            dy = length / 15 * np.sin(a)
            cv2.line(oil, pt(xx, yy), pt(xx + dx, yy + dy), int((1 - j / 19) * 140), 1, cv2.LINE_AA)
            xx += dx
            yy += dy
            if j == 7 and branch < 2:
                x, y = xx, yy
cv2.imwrite(
    str(Path(__file__).with_name("T_ServiceFloorHistory.png")), cv2.merge([paint, scuff, oil])
)
