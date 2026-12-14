"""Exterior kit, at carriage datum. Passenger stock only. Retain the Azure Gate lead unit."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forge import *

# Wide formed aluminium skins, inset loading panels, replaceable shoes.
for s in [-1, 1]:

    def plate(x, y, z, w, h, r, d, m):
        plaque((x, s * y, z), X, Z, w, h, r, d, m)

    def edge(x, y, z, w, h, r, d, l, m):
        band((x, s * y, z), X, Z, w, h, r, d, l, m)

    def steel(x, y, z, w, h, r, m):
        rim(
            (x, s * y, z),
            X,
            Z,
            w,
            h,
            r,
            [
                (k, -s * a)
                for k, a in [
                    (0, -0.039),
                    (0.013, 0.012),
                    (0.024, 0.022),
                    (0.042, 0.022),
                    (0.052, 0.009),
                    (0.062, -0.041),
                ]
            ],
            m,
        )

    def cap(x, y, z, r=0.015):
        for d, t, mat, n in [(0, 0.008, "Black", 14), (0.006, 0.013, "Steel", 6)]:
            fab.dial(x, (y + d) * s, z, r if not d else r * 0.69, t, mat, n)

    def label(t, x, y, z, h, w, m):
        letters(t, (x, s * y, z), s * X, h, w, m)

    for xx, w in [(-2.14, 1.705), (0, 2.54), (2.14, 1.705)]:
        plate(xx, 1.476, 0.36, w - 0.008, 0.705, 0.04, 0.038, "Bottle")
        steel(xx, 1.496, 1.45, w, 1.524, 0.187, "Steel")
        edge(xx, 1.461, 1.45, w - 0.117, 1.413, 0.132, 0.095, 0.023, "Gasket")
        edge(xx, 1.474, 1.45, w - 0.148, 1.384, 0.112, 0.024, 0.011, "BrushedMetal")
        plate(xx, 1.50, 0.372, w - 0.115, 0.481, 0.048, 0.028, "Frame")
        edge(xx, 1.524, 0.372, w - 0.122, 0.471, 0.04, 0.014, 0.012, "RailSteel")
        for u1 in [-1, 1]:
            for z in [0.179, 0.565]:
                cap(xx + u1 * (w / 2 - 0.129), 1.52, z, 0.013)
        if xx:
            for j in range(16):
                x = xx + (j - 7.5) * 0.081
                plate(x, 1.518, 0.378, 0.05, 0.235, 0.023, 0.016, "Black")
                plate(x - 0.014, 1.53, 0.378, 0.013, 0.216, 0.006, 0.017, "RailSteel")
        else:
            label("REFLUX   METRO", 0, 1.526, 0.408, 0.124, 1.66, "Porcelain")
            label(
                "LOWER  LINE    /    AZURE  GATE",
                0,
                1.527,
                0.249,
                0.039,
                0.977,
                "Ochre",
            )
            for i in range(3):
                x = 1.014 * s
                beam(
                    (x + (0.011 + i * 0.045) * s, s * 1.54, 0.289),
                    (x + (-0.07 + i * 0.045) * s, s * 1.54, 0.497),
                    0.027,
                    0.023,
                    "Ochre",
                )
        for a in [-1, 1]:
            x = xx + a * (w / 2 - 0.14)
            plate(x, 1.533, 0.649, 0.19, 0.026, 0.009, 0.026, "Black")
            plate(x, 1.548, 0.649, 0.133, 0.013, 0.006, 0.009, "Ember")
            for z in [0.774, 2.14]:
                cap(x, 1.509, z, 0.013)
        for j in [-1, 1]:
            x = xx + j * 0.25 * w
            plate(
                x,
                1.479,
                2.336,
                w * 0.499 - 0.014,
                0.219,
                0.025,
                0.032,
                "Bottle" if j < 0 or xx else "Frame",
            )
            for i in [-1, 1]:
                cap(x + i * (0.25 * w - 0.048), 1.503, 2.346, 0.011)
        for z in [2.247, 0.114]:
            plate(xx, 1.51, z, w - 0.042, 0.022, 0.009, 0.016, "Steel")
    for d in [-1, 1]:
        x = d * 3.753
        steel(x, 1.487, 1.206, 1.552, 2.442, 0.167, "Frame")
        for a in [-1, 1]:
            t = x + a * 0.348
            steel(t, 1.458, 1.47, 0.62, 1.218, 0.121, "Steel")
            edge(t, 1.407, 1.47, 0.51, 1.112, 0.088, 0.117, 0.031, "Gasket")
            plate(t, 1.432, 0.489, 0.684, 0.821, 0.039, 0.056, "Frame")
            plate(
                t,
                1.47,
                0.458,
                0.614,
                0.62,
                0.054,
                0.038,
                "Bottle" if a == 1 else "Hull",
            )
            edge(t, 1.496, 0.458, 0.606, 0.609, 0.052, 0.017, 0.014, "RailSteel")
            plate(t, 1.44, 2.152, 0.674, 0.215, 0.043, 0.036, "Bottle")
            for k in [-1, 1]:
                plate(t + k * 0.30, 1.435, 1.487, 0.084, 1.215, 0.021, 0.045, "Frame")
            plate(t - a * 0.327, 1.471, 1.162, 0.042, 2.119, 0.019, 0.027, "Black")
            plate(t, 1.469, 0.806, 0.61, 0.039, 0.018, 0.02, "Ochre")
            for j in range(5):
                plate(t, 1.496, 0.26 + 0.052 * j, 0.428, 0.022, 0.01, 0.013, "Steel")
            for j in [-1, 1]:
                cap(t + j * 0.215, 1.498, 0.677, 0.013)
            pipe(
                [
                    (t - a * 0.222, yy * s, z)
                    for yy, z in [
                        (1.46, 0.87),
                        (1.512, 0.885),
                        (1.529, 0.91),
                        (1.529, 1.128),
                        (1.516, 1.15),
                        (1.46, 1.175),
                    ]
                ],
                0.014,
                "Zinc",
            )
        plate(x, 1.494, 2.302, 1.226, 0.2, 0.041, 0.042, "Black")
        plate(x, 1.52, 2.305, 1.16, 0.155, 0.029, 0.017, "Frit")
        label(
            "AZURE  GATE" if s * d > 0 else "R  09",
            x,
            1.538,
            2.304,
            0.082,
            0.858 if s * d > 0 else 0.466,
            "Ember",
        )
        for k in range(3):
            plate(x, 1.515, 0.095 + k * 0.023, 1.28, 0.011, 0.005, 0.055, "Steel")
        for z in [0.59, 2.028]:
            plate(4.501 * d, 1.501, z, 0.127, 0.221, 0.061, 0.053, "Black")
            plate(
                4.501 * d,
                1.533,
                z,
                0.067,
                0.143,
                0.026,
                0.016,
                "Stop" if d < 0 else "Milk",
            )
        for j in range(6):
            cap(d * 2.986, 1.517, 0.89 + j * 0.217, 0.011)
    # conductive cap rail with interrupts and mount cleats
    for i in range(7):
        x = (i - 3) * 1.284
        cylinder(
            (x - 0.629, 1.509 * s, 2.446), (x + 0.629, 1.509 * s, 2.446), 0.022, "Steel"
        )
        for a in [-1, 1]:
            cylinder(
                (x + a * 0.547, 1.509 * s, 2.446),
                (x + a * 0.582, 1.509 * s, 2.446),
                0.032,
                "Black",
            )
        plate(x, 1.482, -0.041, 1.27, 0.128, 0.029, 0.046, "DarkPlate")
    for d in [-1, 1]:
        x = d * 1.174
        plate(x, 1.363, -0.299, 2.021, 0.423, 0.063, 0.105, "Gasket")
        plate(x, 1.439, -0.261, 1.982, 0.31, 0.046, 0.056, "RunningGear")
        for a in [-1, 1]:
            plate(
                x + a * 0.443,
                1.479,
                -0.249,
                0.812,
                0.227,
                0.035,
                0.035,
                "RailSteel" if a == d else "Frame",
            )
            for j in range(9):
                plate(
                    x + a * 0.443 + 0.078 * (j - 4),
                    1.496,
                    -0.253,
                    0.047,
                    0.156,
                    0.019,
                    0.022,
                    "Black",
                )
        for j in [-1, 0, 1]:
            cap(x + 0.91 * j, 1.472, -0.284, 0.022)
        for j in range(3):
            cylinder(
                (x - 1.08, 1.25 * s, -0.543 - j * 0.045),
                (x + 1.08, 1.25 * s, -0.543 - j * 0.045),
                0.019,
                "Black" if j else "Oxidized",
            )
        for b in [-0.65, 0.15, 0.76]:
            block((x + b, 1.25 * s, -0.44), (0.047, 0.08, 0.34), "Steel")
    # end roll posts and lower rub strip
    for x in [-4.539, -3.0, -1.28, 1.28, 3.0, 4.539]:
        plate(x, 1.47, 1.456, 0.096, 1.584, 0.039, 0.059, "Bottle")
        plate(x, 1.515, 1.456, 0.035, 1.41, 0.017, 0.022, "RailSteel")
    for x in [-4.46, 4.46]:
        block((x, 1.367 * s, 1.296), (0.156, 0.202, 2.563), "Frame")
emit("Pressings", 0)


# Roof silhouette. Joint laps, inspection covers, stacks, service harness and ceramic glands.
def crown(t):
    return 2.495 + 0.333 * sin(t) ** 0.74


profile = [
    (1.519 * cos(pi * i / 36), crown(pi * i / 36) + 0.087 * sin(pi * i / 36) ** 0.43)
    for i in range(37)
]
for i in range(5):
    x = (i - 2) * 1.832
    fab.section(profile, x, 1.825, "RunningGear" if i != 3 else "DarkRoof")
    for a in [-1, 1]:
        pipe([(x + a * 0.891, y, z + 0.009) for y, z in profile], 0.018, "Steel", 12)
for a in [-1, 1]:
    for j in range(3):
        y = a * (0.71 + 0.118 * j)
        z = 2.85 - 0.041 * j
        cylinder(
            (-4.414, y, z),
            (4.414, y, z),
            0.033 if j == 0 else 0.022,
            "Gasket" if j else "RailSteel",
            18,
        )
        for x in [-4.4, -2.57, -0.745, 1.08, 2.91, 4.4]:
            cylinder((x - 0.047, y, z), (x + 0.047, y, z), 0.044, "Steel")
            block((x, y, z - 0.085), (0.054, 0.071, 0.158), "Frame")
    for x in [-3.74, -1.94, 0, 1.762, 3.59]:
        for j in range(6):
            beam(
                (x + (j - 2.5) * 0.154, 1.05 * a, 2.737),
                (x + (j - 2.5) * 0.154, 1.409 * a, 2.63),
                0.091,
                0.074,
                "Gasket",
            )
    x = a * 2.273
    for z, w, l, h, m in [
        (2.822, 2.056, 1.24, 0.13, "Black"),
        (2.933, 1.983, 1.204, 0.138, "Frame"),
        (3.012, 1.856, 1.153, 0.058, "Steel"),
    ]:
        plaque((x, 0, z), X, Y, w, l, 0.082, h, m)
    for d in [-1, 1]:
        xx = x + 0.46 * d
        cylinder((xx, 0, 3.026), (xx, 0, 3.055), 0.412, "Black", 60)
        for i in range(11):
            t = i * tau / 11
            beam(
                (xx, 0, 3.064),
                (xx + 0.367 * cos(t), 0.367 * sin(t), 3.064),
                0.068,
                0.017,
                "Cast",
            )
        cylinder((xx, 0, 3.055), (xx, 0, 3.099), 0.097, "RailSteel", 32)
        for r in [0.126, 0.17, 0.22, 0.28, 0.337, 0.38, 0.407]:
            pipe(
                [
                    (xx + r * cos(k * tau / 48), r * sin(k * tau / 48), 3.103)
                    for k in range(48)
                ],
                0.009 if r < 0.40 else 0.021,
                "Steel",
                8,
                True,
            )
        for k in range(4):
            t = k * pi / 2
            beam(
                (xx, 0, 3.111),
                (xx + 0.419 * cos(t), 0.419 * sin(t), 3.111),
                0.019,
                0.026,
                "Zinc",
            )
        for k in range(18):
            block(
                (x + (k - 8.5) * 0.097, d * 0.604, 2.94), (0.057, 0.015, 0.077), "Black"
            )
    for j in range(3):
        x = 0.574 * a
        y = (j - 1) * 0.337
        cylinder((x, y, 2.798), (x, y, 3.027), 0.039, "Frame")
        for k in range(5):
            cylinder(
                (x, y, 2.871 + 0.029 * k), (x, y, 2.883 + 0.029 * k), 0.078, "Porcelain"
            )
        if a == 1:
            cylinder((-0.585, y, 3.033), (0.585, y, 3.033), 0.021, "Copper")
# Folded fabric gangway between successive cars.
for i in range(7):
    x = 4.586 + i * 0.064
    band((x, 0, 1.282), Y, Z, 1.874, 2.561, 0.213, 0.04, 0.153, "Gasket")
    band((x, 0, 1.282), Y, Z, 1.903, 2.59, 0.23, 0.018, 0.021, "Steel")
block((4.78, 0, -0.116), (0.58, 0.965, 0.185), "Steel")
for s in [-1, 1]:
    pipe(
        [
            (x, s * y, z)
            for x, y, z in [
                (4.471, 0.624, 0.121),
                (4.635, 0.718, -0.188),
                (4.755, 0.737, -0.247),
                (4.885, 0.734, -0.185),
                (5.054, 0.633, 0.123),
            ]
        ],
        0.04,
        "Gasket",
    )
emit("Crown", 0)
# Running gear. Axle centres retain 10 mm rail head height above the datum.
for d in [-1, 1]:
    x = 3.161 * d
    block((x, 0, -0.426), (1.61, 1.608, 0.209), "RunningGear")
    for j in [-1, 1]:
        a = x + 0.373 * j
        cylinder((a, -1.193, -0.615), (a, 1.193, -0.615), 0.084, "Cast", 28)
        for s in [-1, 1]:

            def disk(radius, y, width, mat, n=40):
                fab.dial(a, s * y, -0.615, radius, width, mat, n)

            disk(0.325, 0.86, 0.153, "RailSteel", 64)
            disk(0.338, 0.787, 0.021, "Steel", 64)
            disk(0.288, 0.944, 0.02, "Black")
            disk(0.228, 0.972, 0.048, "Cast")
            disk(0.178, 1.008, 0.045, "DarkPlate")
            disk(0.102, 1.052, 0.094, "Steel")
            disk(0.095, 1.248, 0.083, "Cast")
            disk(0.061, 1.302, 0.024, "Zinc")
            for k in range(8):
                t = k * pi / 4
                fab.dial(
                    a + 0.071 * cos(t),
                    1.3 * s,
                    -0.615 + 0.071 * sin(t),
                    0.011,
                    0.018,
                    "Black",
                    6,
                )
            for w in [-1, 1]:
                block(
                    (a + w * 0.119, 1.167 * s, -0.509),
                    (0.049, 0.137, 0.246),
                    "RailSteel",
                )
            for pos in [1.127, 1.232]:
                pipe(
                    [
                        (
                            a + 0.077 * cos(t),
                            s * pos + 0.077 * sin(t),
                            -0.388 + t * 0.006,
                        )
                        for t in [k * tau / 18 for k in range(109)]
                    ],
                    0.013,
                    "Steel",
                    8,
                )
            beam(
                (a + j * 0.237, s * 1.247, -0.541),
                (a + j * 0.043, s * 1.247, -0.231),
                0.052,
                0.054,
                "Cast",
            )
            for z in [-0.399, -0.297]:
                cylinder((a, 1.163 * s, z), (a, 1.163 * s, z + 0.028), 0.126, "Gasket")
    for s in [-1, 1]:
        plaque((x, 1.16 * s, -0.538), X, Z, 1.433, 0.269, 0.092, 0.147, "RunningGear")
        plaque((x, 1.24 * s, -0.53), X, Z, 0.37, 0.163, 0.037, 0.026, "Steel")
        for i in [-1, 1]:
            fab.dial(x + 0.134 * i, 1.27 * s, -0.529, 0.021, 0.037, "Zinc", 6)
emit("Bogies", 0)
save("Coachworks")
