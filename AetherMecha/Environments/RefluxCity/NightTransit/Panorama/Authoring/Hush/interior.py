"""RM lower line. Modular carriage from seat datum +0.579, gauge and rake unchanged."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forge import *


def seat(x, y):
    def p(a, b, d):
        return (a + x, b + y, d)

    # pressed pedestal with a rubber floating base, seat pan and sprung links
    for z, w, l, h, m in [
        (0.047, 0.385, 0.5, 0.035, "Steel"),
        (0.075, 0.32, 0.414, 0.028, "Gasket"),
        (0.233, 0.22, 0.318, 0.295, "Hull"),
        (0.396, 0.34, 0.48, 0.038, "Black"),
        (0.449, 0.48, 0.61, 0.066, "Frame"),
    ]:
        plaque(p(0 if z < 0.4 else 0.064, 0, z), X, Y, w, l, 0.058, h, m)
    for s in [-1, 1]:
        for a in [-0.135, 0.135]:
            cylinder(p(a, 0.20 * s, 0.064), p(a, 0.20 * s, 0.074), 0.015, "Zinc", 6)
        beam(p(-0.03, 0.14 * s, 0.16), p(0.187, 0.22 * s, 0.421), 0.035, 0.039, "Steel")
        pipe(
            [
                p(0.254, s * 0.295, 0.434),
                p(-0.12, s * 0.295, 0.434),
                p(-0.184, s * 0.295, 0.473),
                p(-0.29, s * 0.295, 1.055),
                p(-0.29, s * 0.295, 1.126),
            ],
            0.022,
            "BrushedMetal",
        )
        for b, r, m in [
            (0.3, 0.041, "Black"),
            (0.324, 0.029, "Steel"),
            (0.331, 0.013, "Zinc"),
        ]:
            cylinder(p(-0.186, s * (b - 0.015), 0.53), p(-0.186, s * b, 0.53), r, m)
    outline = rounded(0.53, 0.589, 0.073, 8)
    fab.loft(
        [
            [
                p(
                    0.08 + a * k,
                    b * k,
                    z - d * (1 - (a / 0.28) ** 2) * (1 - (b / 0.3) ** 2),
                )
                for a, b in outline
            ]
            for z, k, d in [
                (0.466, 0.92, 0),
                (0.481, 0.99, 0),
                (0.507, 1, 0),
                (0.543, 0.995, 0),
                (0.567, 0.958, 0.005),
                (0.578, 0.86, 0.009),
                (0.582, 0.55, 0.016),
                (0.58, 0.1, 0.018),
            ]
        ],
        "Wool",
        True,
    )
    pipe([p(0.08 + a, b, 0.524) for a, b in outline], 0.0035, "Welt", 10, True)

    # lumbar and crown with rolled margins, pressed rear shell and grab slot
    def bck(a, b, z):
        return p(a - 0.155 - (z - 0.57) * 0.138, b, z)

    plaque(bck(-0.075, 0, 0.813), Y, Z, 0.593, 0.62, 0.086, 0.042, "Hull")
    for i in range(5):
        block(bck(-0.106, 0, 0.884 + i * 0.024), (0.015, 0.36, 0.009), "Black")
    ring = rounded(0.59, 0.601, 0.077, 9)
    fab.loft(
        [
            [
                bck(
                    a + 0.012 * (b / 0.29) ** 2 + 0.011 * cos(d * 9 + 1.1),
                    b * k,
                    0.834 + d * k,
                )
                for b, d in ring
            ]
            for a, k in [
                (-0.069, 0.91),
                (-0.038, 0.998),
                (0.011, 1),
                (0.038, 0.945),
                (0.046, 0.85),
                (0.055, 0.70),
                (0.053, 0.35),
                (0.051, 0.05),
            ]
        ],
        "Wool",
        True,
    )
    for sign in [-1, 1]:
        for j in range(2):
            pts = [
                bck(
                    0.049 + 0.011 * cos(d * 9 + 1.1),
                    sign * (0.201 + 0.005 * j - 0.019 * cos(d * 10)),
                    0.834 + d,
                )
                for d in [-0.209 + i * 0.02 for i in range(23)]
            ]
            pipe(pts, 0.0015, "Welt" if j == 0 else "Twine", 6)
    for dx, m in [(-0.004, "Welt"), (0.005, "Twine")]:
        pipe(
            [bck(dx + 0.011 * cos(d * 9 + 1.1), b, 0.834 + d) for b, d in ring],
            0.0022,
            m,
            8,
            True,
        )
    for s in [-1, 1]:
        plaque(bck(0.002, s * 0.21, 1.077), Y, Z, 0.065, 0.091, 0.022, 0.128, "Frame")
        for z in (1.053, 1.102):
            cylinder(
                bck(0.065, s * 0.21, z), bck(0.068, s * 0.21, z), 0.004, "Steel", 10
            )
        for q in [-1, 1]:
            pipe(
                [
                    bck(0.068, s * 0.21 + q * 0.012 * sin(t), 1.077 + 0.014 * cos(t))
                    for t in [i * pi / 12 for i in range(13)]
                ],
                0.00155,
                "Zinc",
                6,
            )
        for d in [-1, 1]:
            beam(
                bck(0.068, s * 0.21 - 0.015, 1.077 + d * 0.004),
                bck(0.068, s * 0.21 + 0.015, 1.077 + d * 0.004),
                0.003,
                0.002,
                "Zinc",
            )
    pipe(
        [
            p(-0.285, 0.295 * cos(t), 1.113 + 0.078 * sin(t) ** 0.53)
            for t in [i * pi / 24 for i in range(25)]
        ],
        0.015,
        "BrushedMetal",
        16,
    )
    cylinder(p(-0.285, -0.116, 1.19), p(-0.285, 0.116, 1.19), 0.019, "Gasket")


seat(0, 0)
emit("Jumpseat", 0)
for x in [-2.90, -0.48, 2.15]:
    for s in [-1, 1]:
        seat(x, 0.86 * s)
emit("Saloon", 0)
# The load-bearing ribs and floor cassettes
block((0, 0, -0.19), (9.2, 2.91, 0.37), "DarkPlate")
block((0, 0, 0.003), (9.11, 2.87, 0.021), "Gasket")
block((0, 0, 2.58), (9.16, 2.90, 0.23), "Hull")
for i in range(-5, 6):
    for j in range(-1, 2):
        block(
            (0.82 * i, j * 0.91, 0.020),
            (0.816, 0.906, 0.016),
            "Tread" if i != 3 else "Gasket",
        )
for s in [-1, 1]:
    y = s * 1.41
    block((0, y, 0.345), (9.16, 0.11, 0.703), "Frame")
    block((0, y, 2.337), (9.16, 0.11, 0.27), "Frame")
    for z, w, m in [(0.71, 0.058, "Steel"), (2.178, 0.059, "Black")]:
        block((0, y, z), (9.14, 0.158, w), m)
        block((0, s * 1.313, z), (9.1, 0.034, 0.019), "BrushedMetal")
    for x in [-4.50, -3, -1.28, 1.28, 3, 4.50]:
        block((x, y, 1.447), (0.125, 0.139, 1.47), "Steel")
        block((x, s * 1.312, 1.359), (0.146, 0.06, 1.93), "Frame")
        block((x, s * 1.276, 1.47), (0.087, 0.022, 1.557), "Hull")
        block((x, s * 1.263, 1.47), (0.012, 0.011, 1.545), "BrushedMetal")
        fab.section(
            [
                (s * a, z)
                for a, z in [
                    (1.345, 2.065),
                    (1.235, 2.108),
                    (0.852, 2.394),
                    (0.81, 2.462),
                    (1.39, 2.492),
                ]
            ],
            x,
            0.129,
            "Frame",
        )
    for x, w in [(-2.14, 1.56), (0, 2.40), (2.14, 1.56)]:
        for i in [-1, 1]:
            xx = x + i * w / 4
            block(
                (xx, s * 1.332, 0.388),
                (w / 2 - 0.011, 0.041, 0.536),
                "Hull" if xx < 1 else "Spare",
            )
            block((xx, s * 1.304, 0.312), (w / 2 - 0.084, 0.02, 0.322), "Frame")
            for j in range(8):
                block(
                    (xx, s * 1.29, 0.207 + j * 0.029),
                    (w / 2 - 0.146, 0.014, 0.014),
                    "Black",
                )
        block((x, s * 1.294, 0.668), (w + 0.028, 0.125, 0.05), "Frame")
        block((x, s * 1.235, 0.68), (w - 0.017, 0.019, 0.013), "Zinc")
        block((x, s * 1.321, 0.086), (w + 0.024, 0.083, 0.111), "Gasket")
    # Paired pocket doors seated in the end bays
    for d in [-1, 1]:
        for t in [-1, 1]:
            x = 3.75 * d + 0.342 * t
            block((x, s * 1.32, 0.485), (0.668, 0.059, 0.88), "Hull")
            block((x, s * 1.32, 2.098), (0.668, 0.059, 0.163), "Hull")
            for i in [-1, 1]:
                block((x + i * 0.289, s * 1.32, 1.47), (0.09, 0.059, 1.097), "Hull")
            block((x - t * 0.332, s * 1.276, 1.125), (0.018, 0.035, 2.133), "Gasket")
            block((x, s * 1.281, 0.485), (0.562, 0.014, 0.635), "Steel")
            block((x, s * 1.27, 0.768), (0.54, 0.01, 0.035), "Ochre")
        block((d * 3.75, s * 1.24, 2.218), (1.46, 0.141, 0.144), "Frame")
        block((d * 3.75, s * 1.148, 2.202), (0.528, 0.047, 0.048), "Black")
    # Bulkhead, passage service riser and speaker
    block((s * 4.52, 0, 2.352), (0.116, 2.76, 0.236), "Frame")
    for t in [-1, 1]:
        block((s * 4.52, t * 0.946, 1.13), (0.116, 0.865, 2.26), "Frame")
        block((s * 4.435, t * 0.951, 1.11), (0.06, 0.71, 1.988), "Hull")
        block((s * 4.399, t * 0.951, 1.5), (0.029, 0.601, 0.813), "Black")
        for j in range(15):
            block(
                (s * 4.374, t * 0.951, 1.231 + j * 0.042),
                (0.037, 0.546, 0.021),
                "Steel",
            )
        block((s * 4.376, t * 0.951, 0.605), (0.051, 0.62, 0.793), "Spare")
        block((s * 4.39, t * 0.483, 1.105), (0.085, 0.131, 2.194), "Steel")
        block((s * 4.502, t * 0.204, 0.455), (0.04, 0.404, 0.881), "Hull")
        block((s * 4.502, t * 0.204, 2.069), (0.04, 0.404, 0.32), "Hull")
        for i in [-1, 1]:
            block(
                (s * 4.502, t * 0.204 + 0.169 * i, 1.406), (0.04, 0.064, 1.02), "Hull"
            )
        block((s * 4.466, t * 0.013, 1.105), (0.055, 0.022, 2.17), "Gasket")
    # faceted coves and HVAC trunk
    for j in range(-3, 4):
        x = j * 1.302
        fab.section(
            [
                (s * a, z)
                for a, z in [
                    (1.35, 2.164),
                    (1.172, 2.183),
                    (0.85, 2.409),
                    (0.82, 2.476),
                    (1.37, 2.477),
                ]
            ],
            x,
            1.293,
            "Hull" if j != -2 else "Spare",
        )
        block((x, s * 0.485, 2.436), (1.295, 0.643, 0.057), "Spare")
        block((x, s * 0.612, 2.392), (1.133, 0.161, 0.048), "Black")
        block(
            (x, s * 0.612, 2.363),
            (1.021, 0.085, 0.014),
            ("Pearl" if j == 0 else "Milk") if (j * s) not in (-1, 3) else "Frit",
        )
        for d in [-1, 1]:
            block((x + 0.506 * d, s * 0.612, 2.36), (0.051, 0.158, 0.033), "Steel")
        block((x, s * 1.167, 2.21), (1.21, 0.125, 0.058), "Frame")
        block((x, s * 1.104, 2.206), (1.11, 0.013, 0.012), "BrushedMetal")
        block((x, s * 0.77, 2.396), (0.807, 0.085, 0.04), "Gasket")
    block((0, s * 0.131, 2.406), (9, 0.034, 0.099), "Steel")
    for i in range(41):
        block((-4.4 + i * 0.22, 0.0, 2.377), (0.028, 0.226, 0.076), "Black")
    block((s * 4.351, 0, 2.233), (0.127, 1.202, 0.194), "Black")
    block((s * 4.28, 0, 2.233), (0.017, 1.117, 0.148), "Frit")
    block((s * 4.36, 0, 2.112), (0.108, 0.85, 0.019), "Milk")
emit("Shell", 0.0024)
# shadow lips, sill drains, inner pinch weld and kneeling seals
for s in [-1, 1]:
    for x, w in [(-2.14, 1.645), (0, 2.473), (2.14, 1.645)]:
        for y, width, rad, th, m in [
            (1.388, w, 0.158, 0.047, "Frame"),
            (1.35, w - 0.046, 0.133, 0.024, "BrushedMetal"),
            (1.395, w - 0.086, 0.107, 0.026, "Gasket"),
        ]:
            band(
                (x, s * y, 1.446),
                X,
                Z,
                width,
                1.469 + width - w,
                rad,
                0.095 if m == "Frame" else 0.048,
                th,
                m,
            )
        for j in range(9):
            block(
                (x + (j - 4) * w * 0.096, s * 1.277, 0.693),
                (0.087, 0.025, 0.004),
                "Black",
            )
        for i in [-1, 1]:
            for d in [-1, 1]:
                fab.dial(
                    x + i * (w * 0.5 - 0.162),
                    1.321 * s,
                    1.446 + d * 0.692,
                    0.008,
                    0.014,
                    "Zinc",
                    8,
                )
    for x in [-3.75, 3.75]:
        for t in [-1, 1]:
            band(
                (x + t * 0.342, s * 1.318, 1.47),
                X,
                Z,
                0.557,
                1.164,
                0.098,
                0.084,
                0.064,
                "Gasket",
            )
            band(
                (x + t * 0.342, s * 1.275, 1.47),
                X,
                Z,
                0.551,
                1.158,
                0.093,
                0.009,
                0.009,
                "BrushedMetal",
            )
        block(
            (x, s * 1.122, 2.202),
            (0.45, 0.008, 0.017),
            "Stop" if x * s > 0 else "Ember",
        )
        block((x, s * 1.195, 0.029), (1.367, 0.168, 0.012), "Steel")
        for j in range(5):
            block((x, s * (1.136 + j * 0.03), 0.036), (1.35, 0.011, 0.005), "Black")
        for d in [-1, 1]:
            t = x + 0.689 * d
            pipe(
                [
                    (t, s * y, z)
                    for y, z in [
                        (1.29, 0.848),
                        (1.226, 0.848),
                        (1.166, 0.877),
                        (1.154, 0.91),
                        (1.154, 1.862),
                        (1.169, 1.89),
                        (1.215, 1.91),
                        (1.29, 1.91),
                    ]
                ],
                0.016,
                "BrushedMetal",
            )
            for z in [0.848, 1.91]:
                fab.dial(t, s * 1.26, z, 0.035, 0.054, "Black")
    band((4.455 * s, 0, 1.131), Y, Z, 1.08, 2.218, 0.138, 0.171, 0.104, "Gasket")
    band((4.36 * s, 0, 1.131), Y, Z, 1.088, 2.226, 0.14, 0.018, 0.018, "Zinc")
    letters("AZURE GATE", (s * 4.268, 0, 2.234), s * Y, 0.071, 0.808, "Ember")
    for t in [-1, 1]:
        band(
            (4.474 * s, 0.204 * t, 1.406), Y, Z, 0.31, 1.1, 0.105, 0.048, 0.034, "Black"
        )
        letters("09", (s * 4.346, t * 0.95, 0.737), s * Y, 0.138, 0.226, "Porcelain")
        for j in range(4):
            cylinder(
                (s * 4.353, t * (0.8 + 0.08 * j), 1.972),
                (s * 4.327, t * (0.8 + 0.08 * j), 1.972),
                0.014,
                ("Stop", "Gasket", "Mint", "Black")[j],
                14,
            )
        for j in [-1, 1]:
            pipe(
                [
                    (s * x, t * (0.645 + j * 0.016), z)
                    for x, z in [
                        (4.306, 0.122),
                        (4.306, 1.941),
                        (4.311, 2.056),
                        (4.375, 2.09),
                        (4.463, 2.102),
                    ]
                ],
                0.01,
                "Black" if j < 0 else "Copper",
            )
    cable_y = 0.832 * s
    cylinder((-4.4, cable_y, 2.162), (4.4, cable_y, 2.162), 0.018, "BrushedMetal", 24)
    for i in range(-3, 4):
        xx = 1.302 * i
        for j in range(27):
            block(
                (xx + (j - 13) * 0.028, s * 0.77, 2.374), (0.009, 0.087, 0.012), "Steel"
            )
        for y in (0.945, 0.977, 1.009):
            cylinder(
                (xx - 0.645, s * y, 2.293 - (y - 0.945) * 0.71),
                (xx + 0.645, s * y, 2.293 - (y - 0.945) * 0.71),
                0.012,
                "Black" if y != 0.977 else "Steel",
                12,
            )
        for j in [-1, 1]:
            cylinder(
                (xx - 0.61, j * 0.075, 2.341),
                (xx + 0.61, j * 0.075, 2.341),
                0.01,
                "Black",
            )
        for j in range(3):
            cylinder(
                (xx + 0.39, s * 0.37, 2.41 - 0.005 * j),
                (xx + 0.39, s * 0.37, 2.405 - 0.005 * j),
                0.089 - 0.013 * j,
                ("Steel", "Black", "Frit")[j],
                32,
            )
        for j in range(7):
            block(
                (xx + 0.39, s * 0.37 + (j - 3) * 0.013, 2.393),
                (0.097, 0.004, 0.005),
                "Zinc",
            )
        xx += 0.343
        cylinder((xx, cable_y, 2.16), (xx, cable_y, 2.417), 0.015, "Steel")
        for z, r in [(2.162, 0.026), (2.364, 0.04)]:
            cylinder((xx, cable_y, z - 0.019), (xx, cable_y, z + 0.019), r, "Black")
        if i != 0 and i != 1:
            for shift in [0.19, 0.67]:
                xx = i * 1.302 + shift - 0.67
                cylinder(
                    (xx - 0.019, cable_y, 2.162),
                    (xx + 0.019, cable_y, 2.162),
                    0.028,
                    "Gasket",
                )
                block((xx, cable_y, 2.107), (0.035, 0.013, 0.091), "Black")
                band(
                    (xx, cable_y, 1.995),
                    X,
                    Z,
                    0.153,
                    0.148,
                    0.051,
                    0.021,
                    0.019,
                    "Spare",
                )
# vestibule grab rail sockets
for z in [0.04, 2.383]:
    cylinder((-1.8704, 0.1657, z - 0.03), (-1.8704, 0.1657, z + 0.03), 0.058, "Steel")
    cylinder(
        (-1.8704, 0.1657, z - 0.054), (-1.8704, 0.1657, z + 0.054), 0.035, "Gasket"
    )
emit("Fascia", 0)
# single transmitting surface seated inside a solid encapsulated edge
for s in [-1, 1]:
    for x, w in [
        (-2.14, 1.598),
        (0, 2.438),
        (2.14, 1.598),
        *[(t * 3.75 + q * 0.342, 0.49) for t in [-1, 1] for q in [-1, 1]],
    ]:
        z, h = (1.446, 1.399) if w > 1 else (1.47, 1.091)
        y = s * (1.404 if w > 1 else 1.318)
        a = len(fab.verts)
        fab.verts.extend(
            fab.point((x + u, y, z + v)) for u, v in rounded(w, h, 0.08, 8)
        )
        fab.face(list(range(a, len(fab.verts)))[::s], "Pane")
    for y in [-0.204, 0.204]:
        a = len(fab.verts)
        fab.verts.extend(
            fab.point((s * 4.51, y + u, 1.406 + v))
            for u, v in rounded(0.269, 1.063, 0.079)
        )
        fab.face(list(range(a, len(fab.verts))), "Pane")
emit("Laminate", 0)
save("LowerLine")
