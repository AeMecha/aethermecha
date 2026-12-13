"""The Exchange, suspension and freight bend in metres."""

import math
import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sections import V, X, Y, Z, beam, block, bolt, cylinder, emit, fab, flange, pipe


# The two returns beneath Pressure Exchange. Same piers, sign centre and roof
# heights as TwinReturn. X positive to camera right in the local elevation.
def rail(x0, x1, y, z):
    n = math.ceil((x1 - x0) / 1.55)
    for i in range(n + 1):
        block((x0 + (x1 - x0) * i / n, y, z + 0.56), (0.065, 0.075, 1.14), "Zinc")
    for h in (0.52, 1.12):
        cylinder(
            (x0, y, z + h), (x1, y, z + h), 0.041, "Ochre" if h > 1 else "Steel", 8
        )


def apron(x0, x1, y, z, out, finish="RailSteel"):
    block(((x0 + x1) / 2, y - out / 2, z - 0.135), (x1 - x0, out, 0.27), finish)
    block(((x0 + x1) / 2, y - out, z - 0.21), (x1 - x0, 0.16, 0.42), "Cast")
    n = math.ceil((x1 - x0) / 2.52)
    for i in range(n + 1):
        x = x0 + 0.11 + (x1 - x0 - 0.22) * i / n
        beam((x, y, z - 1.68), (x, y - out + 0.21, z - 0.34), 0.16, 0.14, "Steel")
        block((x, y - out / 2, z - 0.36), (0.19, out, 0.22), "Steel")
    rail(x0 + 0.1, x1 - 0.1, y - out + 0.11, z)


def plant(cx, y, z, w, h, n, skin):
    block((cx, y, z), (w, 0.36, h), "Black")
    for j in (-1, 1):
        block((cx + j * w / 2, y - 0.17, z), (0.125, 0.58, h + 0.1), skin)
    for i in range(n):
        zz = z - h / 2 + (i + 0.5) * h / n
        for j in (-1, 1):
            x = cx + j * w * 0.244
            fab.section(
                [
                    (y - 0.1, zz + 0.07),
                    (y - 0.49, zz - 0.055),
                    (y - 0.49, zz - 0.113),
                    (y - 0.1, zz + 0.012),
                ],
                x,
                w * 0.48,
                skin,
            )
    block((cx, y - 0.3, z), (0.11, 0.39, h), "Cast")


def glazing(x, y, z, w, h, count, pattern):
    # Deep pockets with offset shades and a second skin. Lamps alternate
    # between occupied, shuttered and empty bays along the pressure gallery.
    block((x, y + 0.31, z), (w + 0.24, 0.28, h + 0.22), "Black")
    dx = w / count
    for i in range(count):
        cx = x - w * 0.5 + dx * (i + 0.5)
        code = pattern[i % len(pattern)]
        if code in "ba":
            block(
                (cx, y + 0.131, z + h * 0.11),
                (dx * 0.94, 0.05, h * 0.72),
                "Ice" if code == "b" else "Window",
            )
        block(
            (cx, y - 0.02 - 0.035 * (i % 3), z),
            (dx - 0.036, 0.074, h),
            "Glass" if code != "x" else "Frit",
        )
        block((cx - dx * 0.5, y - 0.117, z), (0.079, 0.28, h + 0.05), "Steel")
        if code in "ba":
            block(
                (cx, y - 0.16, z + h * (0.31 - 0.13 * (i % 3))),
                (dx, 0.104, h * (0.33 + 0.23 * (i % 3))),
                "RailSteel",
            )
    for hz in (h / 2, h * 0.05, -h / 2):
        block((x, y - 0.112, z + hz), (w + 0.07, 0.38, 0.082), "Zinc")


def tower(x, y, w, l, cut, H, annex=False):
    a, b = x - w / 2, x + w / 2
    L, R = a + cut, b - cut

    def band(base, top, m, e=0, front=0):
        outline = [
            (L, y + front - e),
            (R, y + front - e),
            (b + e, y + cut),
            (b + e, y + l - cut),
            (R, y + l + e),
            (L, y + l + e),
            (a - e, y + l - cut),
            (a - e, y + cut),
        ]
        fab.loft([[(xx, yy, z) for xx, yy in outline] for z in (base, top)], m)

    band(-3, H - 0.2, "DarkPlate", -0.41, 0.82)
    for xl in (a, b, L, R):
        yy = y + cut if xl in (a, b) else y
        block((xl, yy + 0.23, H / 2), (0.36, 0.8, H), "Cast")
        block((xl, yy - 0.21, H / 2), (0.19, 0.127, H), "Zinc")
    for xl, xc in ((a, L), (b, R)):
        for j in range(2):
            t = 0.18 + j * 0.58
            cx = xl + (xc - xl) * t
            cy = y + cut * (1 - t)
            cylinder(
                (cx, cy, 2),
                (cx, cy, H),
                0.169 if j else 0.11,
                "Copper" if j else "Steel",
            )
            for z in range(8, int(H), 9):
                cylinder((cx, cy, z), (cx, cy, z + 0.28), 0.226, "Flashing")
        for i in range(1, int(H / 3)):
            z = i * 3
            beam((xl, y + cut, z), (xc, y, z), 0.26, 0.2, "Cast")
            if i % 4 == 1:
                beam((xl, y + cut, z), (xc, y, z + 2.9), 0.157, 0.18, "RailSteel")
    for j in range(int(H / 3)):
        z = 1.5 + j * 3
        if j % 4 in (0, 2):
            band(z - 1.62, z - 1.33, "Steel" if j % 4 else "RailSteel", 0.075)
        # Separate side cladding leaves a return slot for the hoist.
        for sign in (-1, 1):
            for k in range(3):
                yy = y + cut + (k + 0.5) * (l - 2 * cut) / 3
                block(
                    (x + sign * (w / 2 - 0.18), yy, z),
                    (0.28, (l - 2 * cut) / 3 - 0.08, 2.79),
                    ("TankPlate", "Teal", "AgedPaint", "RailSteel", "AgedPaint")[
                        (k + 2 * (j // 3)) % 5
                    ],
                )
                if k == 0 and j % 3 == 1:
                    block(
                        (x + sign * (w / 2 + 0.004), yy, z + 0.61),
                        (0.11, 1.45, 0.47),
                        "Frit" if j % 4 else "Window",
                    )
        if (not annex and 14 <= j <= 18) or (annex and 12 <= j <= 16):
            continue
        if j % 5 == 2 and j < 20:
            plant(x, y + 0.23, z, R - L - 0.52, 2.2, 7, "Steel")
        else:
            pattern = ["ooxbao", "baaxoo", "xooxxo", "oxoooa", "aaxboo", "xbooxo"][
                j % 6
            ]
            glazing(
                x, y + 0.14, z + 0.22, R - L - 0.41, 1.84, 5 if annex else 7, pattern
            )
            block(
                (x, y + 0.06, z - 1.10),
                (R - L - 0.32, 0.37, 0.64),
                "AgedPaint" if j % 3 else "TankPlate",
            )
    band(H - 0.34, H + 0.08, "RailSteel", 0.19)
    for i in range(2):
        cx = x + (i - 0.5) * w * 0.41
        cy = y + l * 0.45
        r = w * 0.15
        cylinder((cx, cy, H), (cx, cy, H + 1.47), r, "Cast", 32)
        for z in (0.37, 1.45):
            cylinder((cx, cy, H + z), (cx, cy, H + z + 0.13), r + 0.08, "Zinc", 32)
        cylinder((cx, cy, H + 1.59), (cx, cy, H + 1.64), r * 0.90, "Black", 32)
        for j in range(-5, 6):
            t = j * 0.146
            block(
                (cx, cy + r * t, H + 1.72),
                (1.94 * r * math.sqrt(0.81 - t * t), 0.09, 0.11),
                "Steel",
            )
    if not annex:
        for z in (63, 66, 69):
            band(z - 0.13, z + 0.16, "Scarlet", 0.11)
            for i in (L + 0.4, R - 0.4):
                block((i, y - 0.145, z), (0.38, 0.09, 0.52), "Steel")


tower(4, -7.3, 11.8, 14.6, 2.2, 72.3)
tower(-6, -3.2, 8, 11.4, 1.6, 55, True)
# Raised operations room between the old ribbed tower and the replacement chillers.
for z in (15, 34, 51):
    block((-1.94, 1, z), (0.98, 4.25, 1.72), "Steel")
apron(-10.45, 1.64, -3.05, 46.46, 2.57)
apron(-8.38, -2.03, -3.12, 36.25, 1.51)
block((-5.9, -3.84, 48.3), (7.45, 2.96, 3.57), "ReplacedPlate")
glazing(-5.86, -5.61, 48.52, 6.9, 2.34, 7, "aoaaoba")
block((-5.83, -4.29, 50.16), (8.3, 3.55, 0.28), "Flashing")
plant(-5.97, -3.11, 52.21, 4.18, 3.24, 10, "Teal")
plant(-6.93, -3.48, 41.42, 2.34, 6.71, 19, "RailSteel")
for i in range(3):
    x = -5.1 + 0.68 * i
    cylinder((x, -3.65, 36.4), (x, -3.65, 46.44), 0.235, "Copper" if i else "Steel")
    for z in (37, 40.68, 44.46):
        flange(x, -3.65, z, 0.235)
apron(-1.48, 9.19, -6.72, 45.16, 2.79)
apron(-1.32, 8.23, -6.81, 54.24, 2.27)
glazing(4, -7.51, 43.77, 6.84, 1.91, 8, "bbbxxboo")
glazing(4, -7.45, 55.63, 6.84, 2.17, 8, "aaxxoxoo")
for j in range(2):
    x = 2.32 + 3.33 * j
    plant(x, -7.48, 49.64, 2.89, 6.55, 17, "Flashing" if j == 0 else "RailSteel")
    for s in (-1, 1):
        block((x + s * 1.58, -7.86, 49.65), (0.19, 0.29, 8.72), "Steel")
    block((x, -7.9, 52.81), (2.92, 0.28, 0.22), "Cast")
    block((x, -8.056, 52.82), (1.39, 0.06, 0.086), "Ice" if j == 0 else "Window")
# The waste circuit crosses both bays, drops behind the stair, and feeds the chiller.
for i, r in enumerate((0.385, 0.21, 0.136)):
    x = 8.22 + i * 0.69
    y = -8.26 + i * 0.1
    z = 47.2 + i * 0.86
    pipe(
        [
            (x, y, 19),
            (x, y, z - 1.1),
            (x - 0.14, y, z - 0.49),
            (x - 0.52, y, z - 0.11),
            (x - 1.18, y, z),
            (-0.62, y, z),
            (-1.41, y + 0.16, z),
            (-2.05, -7.42, z),
            (-2.15, -6.51, z),
            (-2.15, -3.1, z),
        ],
        r,
        "Steel" if i != 1 else "Copper",
        20,
    )
    for h in (30, 37.5, 44.22):
        flange(x, y, h, r)
    for j in (0.21, 3.97, 6.83):
        cylinder((j, y, z), (j + 0.21, y, z), r + 0.092, "Zinc", 20)
for x in (0.05, 4.09, 7.13):
    block((x, -8.28, 48.07), (0.14, 1.22, 2.83), "Cast")
for z in (26, 34.61, 42, 50):
    block((8.76, -6.7, z), (2.76, 2.5, 0.237), "Steel")
    beam((9.76, -5.1, z - 2.5), (9.76, -7.43, z - 0.21), 0.205, 0.22, "Cast")
# Retain the pressure board itself. Cable tray and braces behind the mounting rails.
for x in (-2.54, 5.76):
    block((x, -9.71, 57.16), (0.23, 0.45, 6.81), "Steel")
    for z in (54.19, 59.44):
        beam((x, -9.65, z), (x + 0.73, -5.65, z - 1.2), 0.21, 0.21, "Cast")
    for i in range(3):
        pipe(
            [
                (x + i * 0.11, -9.67, 54.4),
                (x + i * 0.11, -9.13, 53.65),
                (x + i * 0.13, -8.3, 53.3),
                (x + i * 0.16, -5, 53.12),
            ],
            0.041,
            "Black",
            10,
        )
emit("Exchange", 0.007)
# Foreground tensioning station and insulator bank on the near wall.
# Edge is visible from above, from the bolt heads to the drip loop.
O = V((16.75, -44.5, 9.8))
for x in (0, 1.8):
    block(O + X * x, (0.58, 1.14, 506), "Cast")
    for y in [-0.57, 0.57]:
        block(O + X * x + Y * y, (0.94, 0.16, 506), "Steel")
    for z in range(-248, 19, 4):
        p = O + Z * z + X * x
        block(p, (1.03, 1.63, 0.32), "Steel")
        for i in (-0.25, 0.25):
            bolt(p.x + i, p.y - 0.81, p.z, 0.063)
        if x == 0:
            beam(p, p + Z * 3.94 + X * 1.8, 0.31, 0.34, "Teal")
for z in (1.1, 8.0, -6.9):
    p = O + Z * z
    block(p - X * 1.12, (4.21, 2.25, 0.18), "Teal")
    for y in [-0.81, 0.81]:
        u = p + Y * y
        beam(u - X * 3.05, u - X * 3.05 + Z * 1.5, 0.13, 0.13, "Cast")
        beam(u - X * 3.0, u - Z * 2.25, 0.20, 0.21, "Steel")
        cylinder(u - X * 3.05 + Z * 1.43, u + Z * 1.43, 0.065, "Ochre")
        cylinder(u - X * 3.05 + Z * 0.82, u + Z * 0.82, 0.044, "Steel")
    block(p - X * 0.78 + Z * 0.63, (1.12, 1.05, 1.18), "Cast")
    for i in range(7):
        block(
            p - X * 0.83 + Z * (0.26 + i * 0.12) + Y * 0.54,
            (0.88, 0.15, 0.065),
            "Steel",
        )
    block(p - X * 1.35 + Z * 0.88, (0.05, 0.22, 0.076), "Scarlet")
for j in range(3):
    p = O + V((-0.62 + j * 0.71, -1.15, 0))
    r = [0.325, 0.175, 0.24][j]
    cylinder(p - Z * 253, p + Z * 93, r, "Steel" if j != 1 else "Copper", 28)
    for z in range(-18, 20, 5):
        flange(*tuple(p + Z * (z + 0.22 * j)), r)
for j in range(4):
    start = O + V((-0.28, -0.34 + 0.22 * j, 4.25 + j * 0.36))
    end = V((-42.0, -26.0 + j * 0.32, 16.0 + j * 0.36))
    sag = 7.7 + 1.15 * j

    def at(t, start=start, end=end, sag=sag):
        return start.lerp(end, t) - Z * (4 * sag * t * (1 - t))

    pipe([at(i / 64) for i in range(65)], (0.102, 0.058, 0.053, 0.122)[j], "Black", 12)
    for k in range(13):
        a = at(k / 12)
        b = at(k / 12 + 0.0017)
        cylinder(a, b, 0.162, "Zinc", 16)
    for i in range(8):
        t = i * 0.00255
        cylinder(at(t), at(t + 0.0012), 0.205, "Cast", 16)
# Outboard aerial riser dipping past the left edge
for j in range(3):
    p = V((-20.2 - 0.43 * j, -26.0 - j * 0.67, 0))
    cylinder(p - Z * 267, p + Z * 110, 0.14 if j else 0.35, "Steel", 20)
    for z in range(-130, 110, 6):
        flange(*tuple(p + Z * z), 0.14 if j else 0.35)
for z in range(-265, 110, 5):
    beam((-20.0, -25.8, z), (-21.52, -28.35, z), 0.21, 0.21, "Cast")
    beam((-21.06, -28.0, z), (-20.2, -26.0, z + 5), 0.142, 0.15, "Steel")
# Three light messenger lines below the train, anchored at the shutter on the west return.
for i in range(3):
    a = V((29, -2.33, -6.6 + i * 0.20))
    b = V((-28.0, -14.0, -10.3 + i * 0.2))
    pipe(
        [
            a.lerp(b, t / 64) - Z * ((2.3 + 0.56 * i) * sin(pi * t / 64))
            for t in range(65)
        ],
        0.057 if i == 0 else 0.036,
        "Black",
        10,
    )
    for t in (0.21, 0.46, 0.71):
        v = a.lerp(b, t) - Z * ((2.3 + 0.56 * i) * sin(pi * t))
        cylinder(v - X * 0.11, v + X * 0.11, 0.115, "Cast")
# Near abutment ladder and recessed supply box.
for j in range(2):
    block(O + V((-1.66 + j * 0.54, 0, 0)), (0.1, 0.09, 15.9), "Ochre")
for j in range(48):
    block(O + V((-1.4, 0, j * 0.33 - 7.86)), (0.6, 0.09, 0.07), "Zinc")
# Drip caps, bench vents and conduit on the old arcade under the carrier.
p = V((0.8, 30.5, -6.16))
ca, sa = cos(math.radians(22)), sin(math.radians(22))


def arc_p(x, y, z):
    return p + V((ca * x + sa * y, -sa * x + ca * y, z))


for y in (-0.75, -0.35, 0.55, 1.45, 2.35, 3.5, 4.6):
    cylinder(arc_p(-16, y, 0.05), arc_p(16, y, 0.05), 0.064, "Steel", 10)
for x in [-15, -12, -9, -6, -3, 0, 3, 6, 9, 12, 15]:
    beam(arc_p(x, -1, 0.08), arc_p(x, 5, 0.08), 0.18, 0.24, "Cast")
    for y in (0.15,):
        cylinder(arc_p(x, y, -0.02), arc_p(x, y, 1.18), 0.058, "Zinc", 16)
for z in (0.63, 1.14):
    cylinder(arc_p(-15, 0.15, z), arc_p(15, 0.15, z), 0.042, "Ochre")
for x, w in [(-10, 3.9), (-5.5, 2.95), (6.2, 4.76), (12, 3.75)]:
    beam(arc_p(x - w * 0.5, 2, 0.47), arc_p(x + w * 0.5, 2, 0.47), 1.14, 3.02, "Teal")
    for j in range(13):
        a = x - w * 0.433 + j * w * 0.072
        beam(arc_p(a, 0.42, 1.11), arc_p(a, 3.55, 1.11), 0.13, 0.087, "Steel")
    beam(
        arc_p(x - w * 0.38, 0.49, 0.73),
        arc_p(x + w * 0.38, 0.49, 0.73),
        0.082,
        0.14,
        "Window",
    )
for i in range(3):
    pipe(
        [
            arc_p(x, -0.61 + i * 0.46, z)
            for x, z in (
                (-17, -5),
                (-17, 0.6),
                (-16.5, 1.27),
                (-15.9, 1.4),
                (-10, 1.4),
                (-9, 1.19),
                (-8, 0),
            )
        ],
        0.179,
        "Steel",
    )
emit("WideTension", 0.005)


# A cable-hauled freight return, in the slot this camera sees beyond the lower train.
# The top surface, inspection path, pipe and rails share the 33 m bend.
def turn(t, off=0, h=0):
    return V(
        (26 - (33 + off) * sin(t), -57.7 + (33 + off) * cos(t), -86.1 + 1.18 * t + h)
    )


for j in range(-30, 30):
    a = j * 0.066
    b = a + 0.066
    for lo, hi, d, w, mat in [
        (-1.59, 1.59, -0.7, -0.22, "DarkRoof"),
        (-1.55, -1.31, -1.33, -0.11, "RailSteel"),
        (1.31, 1.55, -1.33, -0.11, "AgedPaint"),
        (-0.74, -0.60, -0.22, 0.04, "Zinc"),
        (0.60, 0.74, -0.22, 0.04, "Zinc"),
    ]:
        fab.loft(
            [
                [
                    turn(t, offset, h)
                    for offset, h in [(lo, d), (hi, d), (hi, w), (lo, w)]
                ]
                for t in [a, b]
            ],
            mat,
        )
    for k in range(3):
        p = a + k * 0.022
        beam(turn(p, -1.29, -0.142), turn(p, 1.29, -0.142), 0.197, 0.145, "Steel")
    for s in (-1, 1):
        beam(turn(a, 1.47 * s, -1.21), turn(b, 1.47 * s, -0.39), 0.16, 0.18, "Steel")
        cylinder(
            turn(a, 1.6 * s, -0.23), turn(b, 1.6 * s, -0.23), 0.072, "Flashing", 10
        )
        if not (j + 2) % 4:
            beam(
                turn(a, s * 1.43, 0.03),
                turn(a + 0.035, s * 1.43, 0.03),
                0.144,
                0.119,
                "Ice" if s < 0 else "Window",
            )
    if j % 8 == 0:
        p = turn(a)
        block(p - Z * 1.59, (3.68, 3.6, 0.61), "RailSteel")
        block(p - Z * 66.83, (1.41, 1.91, 130), "Steel")
        for s in (-1, 1):
            beam(p - Z * 4.36, turn(a, s * 1.51, -1.77), 0.23, 0.36, "Cast")
        block(turn(a, 1.53, 0.51), (0.28, 0.31, 1.32), "Black")
        block(turn(a, 1.53, 1.24), (0.19, 0.23, 0.17), "Scarlet")
    if j % 7 == 0:
        cylinder(turn(a, 1.68, 0.64), turn(a, 1.68, -0.64), 0.073, "RailSteel", 10)
pipe([turn(j * 0.033, 1.68, 0.62) for j in range(-60, 61)], 0.062, "Steel", 8)
# Hooded surface distribution over the side of the extraction chamber.
for x in (33.38, 35.43, 37.75, 40.18, 42.65, 45.10):
    block((x, 4.11, 12.42), (0.2, 1.61, 0.28), "RailSteel")
    beam((x, 3.57, 12.31), (x, 5.03, 10.76), 0.15, 0.17, "Steel")
    block((x, 4.51, 16.19), (0.19, 1.16, 0.21), "Cast")
apron(33.28, 45.31, 4.66, 12.66, 1.02)
for j, r in enumerate([0.225, 0.153, 0.117]):
    zz = 17.52 + j * 0.51
    pipe(
        [
            (32.74, 7.05, zz),
            (32.74, 4.98, zz),
            (32.84, 4.52, zz),
            (33.25, 4.28, zz),
            (33.66, 4.25, zz),
            (42.03 + j * 0.61, 4.25, zz),
            (42.58 + j * 0.61, 4.23, zz - 0.21),
            (42.81 + j * 0.61, 4.23, zz - 0.55),
            (42.81 + j * 0.61, 4.23, zz - 1.1),
            (42.81 + j * 0.61, 4.23, 13.15),
            (42.81 + j * 0.61, 4.23, 12.65),
            (42.81 + j * 0.61, 4.23, -7),
        ],
        r,
        ["Flashing", "Copper", "Steel"][j],
    )
    for h in (4, 7.83, 11.32, 15.37):
        flange(42.81 + j * 0.61, 4.23, h, r)
    for x in (35.25, 37.68, 40.13):
        cylinder((x, 4.25, zz), (x + 0.15, 4.25, zz), r + 0.06, "Cast", 12)
for i in range(3):
    x = 34.28 + i * 2.435
    if i == 1:
        plant(x, 4.61, 14.97, 1.94, 3.5, 11, "Steel")
    else:
        block(
            (x, 4.72, 14.51), (2.1, 0.49, 3.59), "TankPlate" if i else "ReplacedPlate"
        )
        glazing(x, 4.31, 15.75, 1.89, 0.96, 3, "aba" if i else "oxo")
    block((x, 4.17, 16.62), (2.13, 1.16, 0.17), "Steel")
# A short flexible chase between the riser clamps and the old hoist.
for i in range(6):
    pipe(
        [
            (
                32.78 + t * 0.6,
                4.4 - i * 0.074,
                11.52
                - 0.024 * t
                - 1.74 * sin(pi * t / 16)
                - 0.17 * i
                - 0.048 * i * sin(pi * t / 16),
            )
            for t in range(17)
        ],
        0.048 + 0.01 * (i % 3),
        "Black",
        9,
    )
# Service conduits down the undersides of the two visible approach supports.
for x in (-7, 5):
    for i in range(2):
        y = -3.3 - i * 0.33
        pipe(
            [
                (x + 0.64, 0, -1.9),
                (x + 0.64, y + 0.5, -1.9),
                (x + 0.64, y, -2.4),
                (x + 0.64, y, -22),
                (x + 0.64, y, -67),
            ],
            0.125,
            "Steel" if i else "Copper",
            12,
        )
        for h in (5, 10, 14, 17, 25, 33, 42, 52):
            block((x + 0.64, -3.05, -h), (0.42, 1.77, 0.13), "RailSteel")
            flange(x + 0.64, y, -h, 0.125)
emit("Spillway", 0.006)
