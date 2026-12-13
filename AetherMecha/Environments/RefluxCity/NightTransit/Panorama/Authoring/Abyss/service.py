"""Camera-side cable anchor, seat extensions and rail furniture. Blender, metres.
Reuse the Pressure House section, pipe and metric UV library without running its build.
"""

import math
from math import cos, pi, sin
from pathlib import Path
from types import ModuleType

here = Path(__file__).resolve().parent
lib = next(
    d / "Research/PressureHouse/fabricate.py"
    for d in here.parents
    if (d / "Research/PressureHouse/fabricate.py").exists()
)
prefix = lib.read_text().split("# A brick turbine hall")[0]
assert "def emit(" in prefix and "export_scene.fbx" in prefix
# Only the upstream function library, isolated from this shot and its exports.
fab = ModuleType("pressure_house_tools")
fab.__file__ = str(lib)
exec(compile(prefix, str(lib), "exec"), fab.__dict__)  # noqa: S102
fab.D = here
(here / "Source").mkdir(exist_ok=True)
V, X, Y, Z = fab.V, fab.X, fab.Y, fab.Z
block, beam, pipe, bolt, flange, cylinder, emit = (
    fab.block,
    fab.beam,
    fab.pipe,
    fab.bolt,
    fab.flange,
    fab.cylinder,
    fab.emit,
)
# Local X points towards decreasing world X. Axis at the main deck rail head.
for x in (-43, -31, -19, -7, 5, 29, 41, 53, 65, 77):
    for y in (-1.87, 1.87):
        block((x, y, -15.57), (2.12, 2.26, 0.55), "Cast")
        for h in (-0.91, 0.91):
            block((x + h, y, -42.5), (0.26, 2.02, 53.4), "Steel")
        block((x, y, -42.5), (1.82, 1.65, 53.4), "Teal")
        for z in range(-16, -65, -6):
            block((x, y, z), (2.23, 2.2, 0.32), "Cast")
            beam((x, y, z), (x, y - 2, z - 1.8), 0.22, 0.21, "Steel")
            beam((x, y - 2, z - 1.8), (x, y - 2, z - 5), 0.25, 0.25, "Cast")
            beam((x, y - 2, z - 5), (x, y, z - 5.6), 0.25, 0.21, "Steel")
        for h in (-0.55, 0.55):
            cylinder((x + h, y - 1.07, -68), (x + h, y - 1.07, -16), 0.135, "Copper")
    for z in (-18, -30, -42, -54):
        block((x, 0, z), (1.37, 5.7, 0.64), "Cast")
        beam((x, -1.69, z), (x, 1.69, z - 8), 0.36, 0.42, "Teal")
for y, z in [(-3.25, -17.5), (-3.2, -18.58), (-3.17, -19.3)]:
    cylinder((-47, y, z), (84, y, z), 0.24, "Steel")
    for x in (-43, -31, -19, -7, 5, 29, 41, 53, 65, 77):
        cylinder((x - 0.23, y, z), (x + 0.23, y, z), 0.36, "Zinc")
# The 24 m opening between paired deck ends uses raked underbraces.
for y in (-1.87, 1.87):
    for a, b in ((5, 14.4), (29, 19.6)):
        beam((a, y, -10.2), (b, y, -1.93), 0.44, 0.51, "Steel")
        beam((a, y, -1.97), (b, y, -1.97), 0.64, 0.27, "Teal")
        for j in range(1, 6):
            x = a + (b - a) * j / 6
            beam((x, y, -10.2 + 8.27 * j / 6), (x, y, -1.97), 0.18, 0.19, "Cast")
    block((17, y, -1.98), (6.1, 0.71, 0.21), "Steel")


# Curved return. Positions on the source mesh in ward.py including the 6 degree skew.
def road(q, dy=0, h=0):
    y = -24 + 2.5 * sin(q / 30) + 14 * sin(q / 64)
    z = -24.7 + 0.025 * q
    t = -pi / 30
    return V(
        (
            30 - q * cos(t) + (y + dy) * sin(t),
            6.4 + q * sin(t) + (y + dy) * cos(t),
            z + h,
        )
    )


for q in range(-48, 83, 24):
    at = road(q)
    block(at - Z * 44.4, (2.67, 3.75, 0.8), "Cast")
    for y in (-1.2, 1.2):
        block(at + Y * y - Z * 146.4, (1.98, 0.73, 204.0), "Teal")
    for i in range(32):
        block(at - Z * (44.8 + i * 6), (2.52, 3.97, 0.45), "Cast")
        beam(
            at - Y * 1.23 - Z * (44.8 + i * 6),
            at + Y * 1.23 - Z * (50.8 + i * 6),
            0.47,
            0.36,
            "Steel",
        )
        block(at - Z * (4 + i * 8), (2.16, 3.15, 0.43), "Steel")
    for y in [-0.76, 0.76]:
        cylinder(
            at + Y * y + X * 1.16 - Z * 236,
            at + Y * y + X * 1.16 - Z * 2,
            0.17,
            "Copper",
        )
    for i in (0, 1):
        x = at + X * ((i - 0.5) * 0.85) - Y * 1.63 - Z * 4.7
        block(x, (0.78, 0.38, 0.34), "Cast")
        block(x - Y * 0.21, (0.42, 0.16, 0.13), "Ice")
for q in range(-48, 57, 3):
    a = road(q, -2.76, -0.51)
    b = road(q + 3, -2.76, -0.51)
    beam(a, b, 0.83, 0.17, "Cast")
    beam(a + Z * 0.22, road(q, -1.99, -1.18), 0.11, 0.13, "Steel")
    for i in range(2):
        t = a.lerp(b, i * 0.5) - Y * 0.34
        beam(t, t + Z * 1.29, 0.071, 0.07, "Steel")
    for z in (1.25, 0.73):
        cylinder(a + Z * z - Y * 0.34, b + Z * z - Y * 0.34, 0.047, "Zinc")
    for y in (2.75, 3.2):
        cylinder(road(q, y, -0.88), road(q + 3, y, -0.88), 0.195, "Steel")
for q in (-48, -24, 0, 24, 48, 72):
    t = road(q, 2.51)
    block(t + Z * 2.6, (0.17, 0.20, 5.9), "Cast")
    beam(t + Z * 3.8, t - Y * 1.45 + Z * 5.45, 0.10, 0.11, "Steel")
    beam(t + Z * 5.42, t - Y * 4.36 + Z * 5.42, 0.15, 0.13, "Teal")
    block(t + Z * 4.34, (0.36, 0.38, 0.5), "Black")
    block(t - Y * 0.21 + Z * 4.33, (0.19, 0.075, 0.22), "Scarlet")
    if q < 72:
        for y in (-1, 1):
            pipe(
                [road(q + i * 2, y, 5.22 - 0.33 * sin(pi * i / 12)) for i in range(13)],
                0.046,
                "Black",
                8,
            )
emit("ShaftSeats", 0.008)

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
    cylinder(p - Z * 253, p + Z * 19, r, "Steel" if j != 1 else "Copper", 28)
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
    p = V((-13.8 - 0.43 * j, -26.0 - j * 0.67, 0))
    cylinder(p - Z * 267, p + Z * 49, 0.14 if j else 0.35, "Steel", 20)
    for z in range(-130, 38, 6):
        flange(*tuple(p + Z * z), 0.14 if j else 0.35)
for z in range(-265, 40, 5):
    beam((-13.6, -25.8, z), (-15.12, -28.35, z), 0.21, 0.21, "Cast")
    beam((-14.66, -28.0, z), (-13.8, -26.0, z + 5), 0.142, 0.15, "Steel")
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
# The overhead harness clips the lens at one corner.
for j in range(3):
    pts = [
        (
            -8.4 + 44 * t / 60,
            -23.12 - 1.89 * sin(pi * t / 60),
            37.67 + j * 0.49 + 5 * t / 60 - 2.94 * sin(pi * t / 60),
        )
        for t in range(61)
    ]
    pipe(pts, 0.12 if j else 0.22, "Black", 12)
    for i in (1, 4, 12, 19, 24, 34):
        cylinder(pts[i], V(pts[i]).lerp(pts[i + 1], 0.34), 0.27, "Cast")
emit("LineTension", 0.004)
