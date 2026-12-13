"""Metered penstock screens and the camera-side hanger for the landscape gate."""

import math
import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sections import V, X, Y, Z, beam, block, cylinder, emit, pipe

# Partly slatted acoustic screens set back behind the existing masonry piers.
p = V((0.8, 30.5, -6.16))
ca, sa = cos(math.radians(22)), sin(math.radians(22))


def pt(x, y, z):
    return p + V((ca * x + sa * y, -sa * x + ca * y, z))


for j, x in enumerate((-13.76, -6.88, 0, 6.88, 13.76)):
    for k in range(8):
        q = x + (k - 3.5) * 0.60
        top = -5.18 + 3.26 * math.sqrt(1 - ((q - x) / 2.63) ** 2)
        beam(
            pt(q, 1.05, -10.77),
            pt(q, 1.05, top),
            0.09,
            0.17,
            "Zinc" if j == 1 else "Steel",
        )
        if j in (1, 3, 4):
            for level in range(3):
                z = -8.41 + level * 1.69
                if k in ((2, 4, 5) if j == 1 else (1, 2, 3)) and level != 1:
                    beam(
                        pt(q - 0.24, 2.22, z),
                        pt(q + 0.24, 2.22, z),
                        1.52,
                        0.075,
                        "Window" if j != 3 else "Ice",
                    )
                beam(
                    pt(q - 0.29, 1.49, z),
                    pt(q + 0.29, 1.49, z),
                    1.58,
                    0.08,
                    "Glass" if j != 4 else "Frit",
                )
        if j == 2 and k % 3 == 0:
            cylinder(pt(q, 1.54, -10.77), pt(q, 1.54, top), 0.196, "Copper", 16)
    for z in (-8.88, -7.46, -5.88, -4.4):
        beam(pt(x - 2.59, 0.89, z), pt(x + 2.59, 0.89, z), 0.11, 0.20, "Cast")
    for h in range(6 if j == 1 else 14):
        z = -3.43 - h * 0.212
        w = min(2.50, 1.93 + 0.17 * h)
        beam(pt(x - w, 0.80, z), pt(x + w, 0.80, z), 0.086, 0.38, "RailSteel")
    for t in (-0.94, 0.94):
        cylinder(
            pt(x + t * 2.97, -0.88, -13), pt(x + t * 2.97, -0.88, -3.6), 0.091, "Steel"
        )
    for i in range(2):
        pipe(
            [
                pt(
                    x - 3.4 + 0.425 * k,
                    -0.81 + i * 0.08,
                    -10.77 - 0.18 * i - (0.49 + 0.32 * i) * sin(pi * k / 16),
                )
                for k in range(17)
            ],
            0.065,
            "Black",
            9,
        )
# Cable cleats, neutral battens and vent doors in the deep return, directly below the sign.
for i in range(3):
    x = 32.04 + i * 0.64
    pipe(
        [
            (x, 6.52, 19),
            (x, 5.34, 13.7),
            (x, 4.49, 12.56),
            (x, 4.39, -3),
            (x, 5.5, -4.36),
            (x, 10, -4.36),
        ],
        0.16 if i else 0.23,
        "Steel" if i != 1 else "Copper",
    )
    for z in (11.8, 7.2, 3.9, -1):
        cylinder((x, 4.39, z), (x, 4.39, z + 0.19), 0.25 if i else 0.35, "Zinc", 16)
for h in (12.01, 7.125, 3.91, -1):
    block((32.53, 4.48, h), (2.08, 1.23, 0.179), "Cast")
for x in (30.7, 31.32):
    block((x, 7.83, 9.2), (0.12, 1.09, 9.1), "RailSteel")
for j in range(3):
    pipe(
        [
            (30.96 + j * 0.185, 8.9, 13),
            (30.96 + j * 0.185, 7.13, 11.22),
            (30.96 + j * 0.25, 6.78, 6.32),
            (31.17 + j * 0.24, 5.55, 5.22),
            (32.04 + j * 0.64, 4.40, 4.015),
        ],
        0.07,
        "Black",
    )
emit("Intakes", 0.005)
# Suspended tray along the service gallery above the wide lens. Only part is seen.
for y in (-16.9, -18.15):
    for h in (46.45, 48.16):
        block((-17.6, y, h), (20.6, 0.27, 0.34), "RailSteel")
        block((-17.6, y, h - 0.15), (20.6, 0.43, 0.085), "Zinc")
    for j in range(11):
        x = -27.6 + 2 * j
        block((x, y, 47.27), (0.18, 0.2, 1.68), "Cast")
        beam((x, y, 46.48), (x + 2, y, 48.16), 0.16, 0.14, "Steel")
for j in range(5):
    x = -27 + 4 * j
    block((x, -17.58, 46.29), (0.42, 1.97, 0.13), "Steel")
    for y in (-16.9, -18.15):
        cylinder((x, y, 46.22), (x, y, 68), 0.084, "Steel")
        cylinder((x, y, 46.14), (x, y, 46.53), 0.18, "Cast", 8)
for k, r in enumerate((0.11, 0.07, 0.185, 0.21)):
    y = -18.4 + 0.36 * k
    pipe(
        [
            (x * 0.21 - 26, y, 46.31 - (0.69 + 0.24 * k) * sin(pi * (x - 15) / 57))
            for x in range(80)
        ],
        r,
        "Black" if k < 3 else "Cast",
        12,
    )
emit("CableTray", 0.009)

# Tie the south gallery back into the lift heads. The deck sits 1.2 m below
# handrail height. The terminal boxes carry the last span on paired trunnions.
for x, y in ((55.70, -49.90), (112.80, -24.40)):
    for z, r, h, m in [
        (-25, 2.19, 1.48, "Cast"),
        (-21, 1.52, 7.67, "Steel"),
        (-17.45, 1.84, 1.16, "RailSteel"),
        (-15.93, 2.18, 1.93, "Cast"),
    ]:
        cylinder((x, y, z - h / 2), (x, y, z + h / 2), r, m, 16)
    block((x, y, -14.72), (5.65, 5.56, 0.48), "Steel")
    for dz in (-17.7, -20, -22.3, -24.4):
        cylinder((x, y, dz - 0.08), (x, y, dz + 0.08), 1.836, "Zinc", 16)
    for i in range(8):
        d = V((cos(i * pi / 4), sin(i * pi / 4), 0))
        a = V((x, y, -18.75))
        beam(a + d * 1.3, a + d * 2.66 + Z * 3.84, 0.29, 0.31, "Steel")
for j, z in enumerate((-17.5, -18.58, -19.3)):
    y = (-3.25, -3.2, -3.17)[j]
    pipe(
        [
            (83.96, y, z),
            (84.74, y, z),
            (85.4, y, z - 0.23),
            (85.66, y, z - 0.82),
            (85.66, y, -64),
        ],
        0.24,
        "Steel",
    )
    for h in (-21, -29, -37, -45, -53, -61):
        cylinder((85.66, y, h), (85.66, y, h + 0.36), 0.39, "Cast", 14)
for h in (-20, -29, -37, -45, -53, -61):
    block((84, -2.2, h), (4.58, 3.04, 0.37), "Teal")
    beam((85.15, -1.74, h - 0.21), (80.61, -1.74, h - 4.48), 0.37, 0.34, "RailSteel")
    block((80.7, -1.74, h), (8.22, 1.41, 0.56), "Steel")
# Webbing and a third line laid alongside, taking intermittent light.
for j in range(15):
    x = 55.7 + j * 4.03
    y = -49.90 + j * 1.795
    a = V((x, y, -13.19))
    beam(a - Y * 1.31, a - Z * 2.24 - Y * 1.31, 0.11, 0.16, "Steel")
    if j == 14:
        break
    b = a + X * 4.03 + Y * 1.795
    for dy in (-1.31, 1.31):
        beam(a + Y * dy + Z * 0.59, b + Y * dy + Z * 0.59, 0.171, 0.19, "RailSteel")
        beam(a + Y * dy - Z * 1.81, b + Y * dy - Z * 1.81, 0.16, 0.28, "Steel")
        if j % 3 != 0:
            beam(a + Y * dy + Z * 0.57, b + Y * dy - Z * 1.76, 0.15, 0.18, "Steel")
    if j % 3 == 0:
        beam(a - Y * 1.5 + Z * 0.59, a + Y * 1.5 + Z * 0.59, 0.25, 0.35, "Cast")
        cylinder(a + Y * 1.45, a + Y * 1.45 - Z * 2.45, 0.09, "Flashing", 8)
    cylinder(a + Y * 1.72 - Z * 1.33, b + Y * 1.72 - Z * 1.33, 0.211, "Copper", 12)
emit("WideSaddle", 0.007)
