"""Night Market. Lease recesses and circulation slung between the existing viaducts.
Work in metres, elevation space. The west returns use a quarter-turn about the plumb.
"""

import json
import math
import random
import sys
from math import cos, pi, sin
from pathlib import Path

here = Path(__file__).resolve().parent
prev = here.parent / "Undercurrent"
sys.path.insert(0, str(prev))
from sections import V, X, Z, beam, block, cylinder, emit, fab, flange, pipe

fab.D = here
out = here / "Source"
out.mkdir(exist_ok=True)
objects = []
rng = random.Random(93411)
ch = rng.choice
rnd = rng.random
# Recover the existing detailing from the compound foreground mesh. Keep the
# arcade and insulators but get the thick overhead trunk out of the sightline.
orig = (prev / "fabricate.py").read_text()


# Reuse identified parts of the local, versioned Undercurrent assembly only.
def reuse(start, stop):
    source = orig[orig.index(start) : orig.index(stop)]
    env = {
        "math": math,
        "V": V,
        "X": X,
        "Z": Z,
        "pi": pi,
        "sin": sin,
        "cos": cos,
        "cylinder": cylinder,
        "block": block,
        "beam": beam,
        "flange": flange,
        "pipe": pipe,
    }
    exec(compile(source, str(prev / "fabricate.py"), "exec"), env)  # noqa: S102
    return env


railway = reuse("def rail(", "def plant(")
apron = railway["apron"]
rail = railway["rail"]
reuse("# Outboard aerial", "# Near abutment")
reuse("# Drip caps", 'emit("WideTension"')
emit("MarketSills", 0.005)
objects.append(("MarketSills", 0, 0, 0, 0))


def begin(x, y, turn):
    global origin, side
    origin = (x, y)
    side = turn
    assert not fab.verts


def xy(x, y):
    a, b = origin
    return (a + y, b - x) if side else (a + x, b + y)


def fit(name, x, y, z):
    xx, yy = xy(x, y)
    objects.append([name, round(xx, 4), round(yy, 4), round(z, 4), 90 if side else 0])


def end(name, bevel=0):
    for i, (xx, yy, z) in enumerate(fab.verts):
        fab.verts[i] = fab.point((*xy(-xx, -yy), z))
    emit(name, bevel)
    objects.append([name, 0, 0, 0, 0])


def conduit(a, b, sag, r=0.053, n=18):
    pipe(
        [V(a).lerp(V(b), i / n) - Z * (sag * sin(pi * i / n)) for i in range(n + 1)],
        r,
        "Black",
        8,
    )


def passer(x, y, z, h):
    # Small figures behind bridge mesh / shop glass, lit by the units beyond.
    cylinder((x, y, z + 1.32 * h), (x + 0.04, y, z + 1.61 * h), 0.129 * h, "Black", 8)
    fab.loft(
        [
            [
                (x + rx * h * cos(i * pi / 4), y + ry * h * sin(i * pi / 4), z + dz * h)
                for i in range(8)
            ]
            for dz, rx, ry in [
                (0.60, 0.25, 0.17),
                (1.21, 0.265, 0.144),
                (1.34, 0.135, 0.11),
            ]
        ],
        "DarkPlate",
    )
    for s in [-1, 1]:
        beam(
            (x + 0.119 * s, y, z + 0.75 * h),
            (x + 0.177 * s, y + 0.065 * s, z),
            0.155,
            0.14,
            "Black",
        )


def balcony(a, b, y, z, width):
    apron(a, b, y, z, width)
    if rnd() < 0.54:
        cylinder(
            (a, y - width + 0.1, z - 0.45),
            (b, y - width + 0.1, z - 0.45),
            0.087,
            "Copper",
            9,
        )
    for x in [a, b]:
        cylinder((x, y, z + 1.1), (x, y - width, z + 1.1), 0.04, "Zinc", 8)


def room(x, y, z, kind, tone, skin):
    fit(kind, x, y, z)
    half = 1.053 if kind == "Single" else 1.302
    door = kind == "SashDoor"
    # Deep reveals above the lower slab, separate head flashing and blinds.
    block((x, y + 0.96, z + 1.25), (3.08, 0.37, 2.6), "Black")
    for s in [-1, 1]:
        block(
            (x + s * (half + 1.55) / 2, y + 0.35, z + 1.17),
            (1.55 - half, 1.06, 2.48),
            skin,
        )
    block((x, y + 0.22, z + 2.65), (3.105, 1.19, 0.718), skin)
    if kind in ["Single", "Sash"]:
        block((x, y + 0.1, z + 0.136), (2 * half, 0.87, 0.311), skin)
        block((x, y - 0.231, z + 0.297), (2 * half + 0.12, 0.31, 0.085), "Zinc")
    if tone != "Black":
        # Diffuse receding wall and lamp. Depth and blinds vary independently.
        lightY = y + rng.uniform(0.35, 0.62)
        block((x, lightY, z + 1.16), (2 * half, 0.034, 2.27), tone)
        if rnd() < 0.59:
            shade = rng.uniform(0.23, 1.32)
            block(
                (x, y + 0.215, z + 2.22 - shade / 2),
                (2 * half, 0.039, shade),
                "DarkRoof",
            )
            block(
                (x, y + 0.20, z + 2.20 - shade), (2 * half, 0.062, 0.063), "RailSteel"
            )
        if rnd() < 0.55:
            w = rng.uniform(0.16, 0.94)
            sx = x + ch([-1, 1]) * (half - w / 2)
            block(
                (sx, y + 0.279, z + 1.18),
                (w, 0.071, 2.2),
                ch(["Cast", "Steel", "Teal", "Frit"]),
            )
        if rnd() < 0.24:
            block((x - 0.12, y + 0.26, z + 0.689), (half, 0.113, 0.23), "RailSteel")
            block((x + 0.105, y + 0.26, z + 0.958), (0.27, 0.13, 0.37), "Black")
        if rnd() < 0.11 and lightY > y + 0.565:
            passer(x + 0.29, y + 0.32, z, 0.94)
    if rnd() < 0.26 and not door:
        fit("Cooling", x + half - 0.40, y - 0.378, z + 2.65)
        block((x + half - 0.40, y - 0.344, z + 2.29), (0.91, 0.61, 0.08), "Cast")
        pipe(
            [
                (x + half - 0.87, y - 0.37, z + 2.66),
                (x + half - 1.03, y - 0.37, z + 2.66),
                (x + half - 1.10, y - 0.37, z + 2.53),
                (x + half - 1.10, y - 0.37, z + 2.38),
                (x + half - 1.10, y + 0.07, z + 2.38),
            ],
            0.042,
            "Black",
            8,
        )


def commercial(x, y, z, w, light, sign):
    # A recessed lunch counter or a small glazed retail bay. Divided lower
    # panes frame the silhouettes of people at the same scale as the stairs.
    block((x, y + 0.68, z + 1.4), (w, 0.24, 2.94), light)
    block(
        (x, y + 0.30, z + 0.47),
        (w, 1.18, 0.94),
        ch(["Red", "Teal", "Steel", "Oxidized"]),
    )
    block((x, y - 0.15, z + 0.961), (w, 0.77, 0.084), "Zinc")
    block((x, y + 0.13, z + 2.68), (w, 1.24, 0.82), "RailSteel")
    n = max(3, round(w / 1.04))
    for i in range(n):
        xx = x - w / 2 + (i + 0.5) * w / n
        block((xx, y - 0.035, z + 1.61), (w / n - 0.042, 0.025, 1.21), "Glass")
        block((xx - w / (2 * n), y - 0.14, z + 1.57), (0.071, 0.24, 1.56), "Cast")
        if rnd() < 0.52:
            block(
                (xx, y + 0.285, z + 2.04),
                (w / n * 0.72, 0.105, 0.3),
                ch(["Black", "Steel", "Ochre"]),
            )
        if rnd() < 0.45:
            passer(xx, y + 0.43, z, rng.uniform(0.88, 1.12))
        elif rnd() < 0.37:
            for j in range(3):
                block(
                    (xx + j * 0.214, y + 0.30, z + 1.14),
                    (0.105, 0.16, rng.uniform(0.23, 0.54)),
                    "Black",
                )
    block(
        (x, y - 0.55, z + 2.384),
        (w + 0.06, 1.21, 0.10),
        ch(["Red", "Steel", "Oxidized"]),
    )
    block((x, y - 1.18, z + 2.46), (w + 0.06, 0.105, 0.38), "Black")
    block((x, y - 1.213, z + 2.31), (w * 0.96, 0.075, 0.048), sign)
    for i in range(3):
        beam(
            (x + (i - 1) * w * 0.45, y - 0.05, z + 2.93),
            (x + (i - 1) * w * 0.45, y - 1.09, z + 2.46),
            0.071,
            0.078,
            "Cast",
        )
    for i in range(round(w / 1.94)):
        xx = x - w / 2 + 0.81 + 1.92 * i
        cylinder((xx, y - 1.1, z + 1.67), (xx, y - 1.1, z + 2.21), 0.166, sign, 12)
        cylinder((xx, y - 1.1, z + 2.18), (xx, y - 1.1, z + 2.34), 0.09, "Cast", 10)


def houses(a, n, y, z, stories, skin, markets=(), decks=(), occupation=0.56):
    b = a + 3.1 * n
    colors = ch(
        [
            [
                "Kitchen",
                "Tube",
                "Reading",
                "Indigo",
                "Sleep",
                "Sleep",
                "Screen",
                "Reading",
            ],
            ["Tube", "Indigo", "Tube", "Screen", "Kitchen", "Sleep", "Screen"],
        ]
    )
    plan = [ch(["Sash", "SashTall", "Sash", "Single"]) for _ in range(n)]
    for i in range(stories):
        h = z + i * 3.15
        is_shop = i in markets
        block(((a + b) * 0.5, y + 2.93, h + 1.49), (b - a, 3.65, 3.15), "DarkPlate")
        block(((a + b) * 0.5, y + 1.65, h - 0.122), (b - a + 0.2, 4.15, 0.24), "Cast")
        if is_shop:
            split = (n // 2) * 3.1
            commercial(
                a + split / 2, y, h, split, ch(["Kitchen", "Tube", "Reading"]), "Shell"
            )
            commercial(
                a + split + (b - a - split) / 2,
                y,
                h,
                b - a - split,
                ch(["Reading", "Screen", "Tube"]),
                ch(["Aqua", "Ruby"]),
            )
        else:
            occupied = rnd() > 0.16
            for j in range(n):
                k = "SashDoor" if i in decks and j % 3 == 0 else plan[j]
                tone = (
                    ch(colors)
                    if rnd() < occupation * (1.16 if occupied else 0.32)
                    else "Black"
                )
                room(a + 3.1 * (j + 0.5), y, h, k, tone, skin)
        if is_shop or i in decks:
            balcony(a, b, y - 0.11, h, 2.14 if is_shop else 1.25)
            if is_shop:
                for j in range(n):
                    if rnd() < 0.52:
                        passer(
                            a + (j + 0.48) * 3.1, y - 1.69, h, rng.uniform(0.87, 1.10)
                        )
        elif rnd() < 0.45:
            start = a + rng.randrange(n - 1) * 3.1
            balcony(start, start + 6.2, y - 0.11, h, 0.78)
        if i % 3 == 0:
            block(
                ((a + b) / 2, y - 0.28, h - 0.16), (b - a + 0.38, 0.92, 0.34), "Steel"
            )
    top = z + 3.15 * stories
    block(((a + b) / 2, y + 2, top), (b - a + 0.43, 5.04, 0.31), "Flashing")
    for i in range(n // 2):
        cx = a + 1.17 + 6.2 * i
        block((cx, y + 1.31, top + 0.49), (1.56, 1.41, 0.72), "TankPlate")
        for j in range(7):
            block(
                (cx - 0.68 + 0.21 * j, y + 1.31, top + 0.89),
                (0.11, 1.29, 0.115),
                "RailSteel",
            )
    for x in [a, b]:
        block((x, y - 0.135, (z + top) / 2), (0.26, 0.59, top - z + 0.27), "Cast")
        cylinder(
            (x, y - 0.536, z - 0.1),
            (x, y - 0.536, top + 0.24),
            0.102,
            "Copper" if x == a else "Zinc",
            10,
        )
        for i in range(stories):
            block((x, y - 0.55, z + 0.6 + 3.15 * i), (0.34, 0.318, 0.14), "RailSteel")
    block(((a + b) / 2, y + 2.1, z - 0.49), (b - a + 0.3, 4.87, 0.72), "RailSteel")
    for i in range(n + 1):
        x = a + i * 3.1
        beam((x, y, z - 0.68), (x, y + 4.39, z - 4.41), 0.29, 0.445, "Cast")


def lift(x, y, z, top, landing):
    for dx in [-1.24, 1.24]:
        for dy in [-1.09, 1.09]:
            block((x + dx, y + dy, (z + top) / 2), (0.19, 0.18, top - z), "RailSteel")
        for dx2 in [-0.14, 0.14]:
            cylinder((x + dx + dx2, y, z), (x + dx + dx2, y, top), 0.048, "Zinc", 8)
    for level in range(int((top - z) / 3.15) + 1):
        h = z + level * 3.15
        for dy in [-1.08, 1.08]:
            block((x, y + dy, h), (2.68, 0.17, 0.18), "Cast")
        for dx in [-1.24, 1.24]:
            beam(
                (x + dx, y - 1.11, h),
                (x + dx, y + 1.11, h + 3.11),
                0.114,
                0.137,
                "Steel",
            )
        if level % 3 == 2:
            block((x + 1.22, y - 1.21, h + 0.36), (0.135, 0.085, 0.46), "Scarlet")
    block((x, y, landing + 1.2), (2.18, 1.98, 2.75), "Steel")
    for j in (-1, 0, 1):
        block(
            (x + j * 0.668, y - 1.001, landing + 1.39), (0.599, 0.052, 1.25), "Kitchen"
        )
        block((x + j * 0.668, y - 1.04, landing + 1.39), (0.599, 0.014, 1.25), "Glass")
    block((x, y, top), (3.18, 2.74, 0.54), "Cast")
    for dx in [-0.53, 0.53]:
        cylinder((x + dx, y, landing + 2.58), (x + dx, y, top), 0.064, "Black", 9)
        cylinder(
            (x + dx - 0.26, y, top + 0.43),
            (x + dx + 0.26, y, top + 0.43),
            0.494,
            "Teal",
            16,
        )
    for dx in [-0.85, 0, 0.85]:
        block((x + dx, y - 1.4, top - 0.03), (0.772, 0.14, 0.15), "Aqua")


def walk(a, b, y, z, intervals):
    # Deck channels and a hanging catenary with an underslung lighting rail.
    L = b - a
    for side_y in [-1.05, 1.05]:
        t = y + side_y
        for x in [a, b]:
            block((x, t, z + 2.75), (0.24, 0.24, 6.1), "Steel")
            beam(
                (x, t, z + 5.62),
                (x + (-1 if x == a else 1) * 1.2, t + 1.16, z + 7.24),
                0.144,
                0.165,
                "Cast",
            )
        h = lambda k: z + 5.6 - 3.35 * 4 * k * (1 - k)
        pipe([(a + L * i / 32, t, h(i / 32)) for i in range(33)], 0.107, "Steel", 9)
        for i in range(intervals + 1):
            x = a + L * i / intervals
            cylinder((x, t, z - 0.42), (x, t, h(i / intervals)), 0.046, "Zinc", 8)
            if i % 2 == 1:
                block((x, t, z + 0.84), (0.28, 0.23, 0.11), "Tube")
        block(((a + b) / 2, t, z - 0.28), (L, 0.21, 0.57), "RailSteel")
        rail(a, b, t, z)
    block(((a + b) / 2, y, z - 0.14), (L, 2.1, 0.28), "Steel")
    for i in range(intervals):
        x = a + L * (i + 0.5) / intervals
        block((x, y, z - 0.374), (0.16, 2.52, 0.29), "Cast")
        if i % 4 in (0, 1):
            block((x, y - 0.72, z + 0.06), (1.07, 0.079, 0.048), "Kitchen")
        if rnd() < 0.48:
            passer(x, y + rng.uniform(-0.4, 0.4), z, rng.uniform(0.88, 1.13))
    conduit((a, y - 1.1, z - 0.31), (b, y - 1.1, z - 0.32), 0.93, 0.092)


def sign(txt, x, y, z, w, h, color):
    block((x, y, z), (w + 0.53, 0.38, h + 0.62), "RailSteel")
    block((x, y - 0.21, z), (w + 0.38, 0.128, h + 0.43), "Black")
    fab.word(txt, x, y - 0.288, z, h, color, w)
    for dx in [-1, 1]:
        beam(
            (x + dx * w * 0.44, y + 0.10, z),
            (x + dx * w * 0.44, y + 1.49, z - 0.63),
            0.125,
            0.16,
            "Zinc",
        )


def blade(txt, x, y, z, color, w=1.4):
    height = (len(txt) + 0.16) * w * 1.22
    block((x, y, z), (1.52 * w, 0.61, height), "Cast")
    block((x, y - 0.34, z), (1.38 * w, 0.11, height - 0.21), "Black")
    for dx in [-0.693, 0.693]:
        block((x + dx * w, y - 0.406, z), (0.039, 0.052, height - 0.42), color)
    for i, c in enumerate(txt):
        fab.word(
            c,
            x,
            y - 0.439,
            z + (0.5 * (len(txt) - 1) - i) * w * 1.22,
            w * 0.875,
            color,
            w * 0.896 if c != "I" else w * 0.29,
        )
    for dz in [-1, 1]:
        block((x, y + 1.81, z + dz * height * 0.40), (0.27, 3.4, 0.17), "Steel")


# The Vesper return. Trades, one service court and the high workers' gallery.
begin(-40.6, 29.15, False)
houses(0, 5, 0, -23.25, 11, "TankPlate", (5,), (1, 4, 8), 0.71)
houses(16.2, 3, 1.42, -23.25, 8, "Oxidized", (2,), (5,), 0.56)
lift(15.95, -1.76, -32.70, 7.99, -7.5)
walk(14.02, 29.85, -1.48, -10.65, 9)
conduit((0.37, -0.53, 8.35), (16.05, -1.52, 4.32), 3.91, 0.086)
end("WestRooms")
begin(-40.6, 29.15, False)
blade("INN", 16.76, -4.34, 0.05, "Ruby", 1.51)
sign("SHIFT", 9.58, -1.96, -3.89, 6.07, 1.07, "Aqua")
end("WestMarquee")
# The deep bottom of the Pumping Stack faces the center of the well.
begin(-28.4, 4.31, False)
houses(0, 5, 0, -43.4, 8, "DarkPlate", (4,), (1, 6), 0.67)
houses(15.65, 4, 0.8, -46.55, 9, "Steel", (5,), (2, 7), 0.55)
lift(16, -1.3, -49.7, -16.74, -24.5)
end("Lockers")
begin(6.4, 4.46, False)
houses(0, 4, 0.93, -45.95, 7, "Steel", (), (3, 6), 0.62)
houses(13, 3, 1.88, -39.65, 5, "Teal", (2,), (0,), 0.62)
walk(-7.3, 3.10, -0.24, -33.35, 7)
conduit((-9, -0.44, -25.09), (10.56, -0.592, -29.37), 2.13)
end("Laundry")
# Two unequal returns, facing back into the spill arcade. A taller, recessed
# wing backs onto the incline. The lower gallery wraps the existing lift well.
begin(108.7, -2.45, True)
houses(0, 4, 1.39, -42.55, 16, "TankPlate", (6, 12), (2, 3, 8, 13), 0.53)
houses(12.61, 5, -1.69, -58.3, 21, "Steel", (7, 13, 18), (3, 6, 11, 15, 19), 0.67)
houses(29.13, 3, 0.95, -61.45, 16, "Oxidized", (8,), (3, 7, 10, 11), 0.54)
lift(28.11, -3.27, -64.6, 6.52, -17.35)
conduit((12.7, -2.13, 3.55), (28.14, -4.38, 1.87), 2.86, 0.08)
end("Incline")
begin(87.12, -5.42, True)
houses(0, 3, 0, -51.99, 14, "Steel", (5, 10), (1, 4, 8), 0.51)
houses(4.5, 4, 3, -42.54, 7, "DarkRoof", (4,), (0,), 0.42)
walk(7.5, 30.8, -1.39, -20.49, 12)
lift(9.61, -0.62, -51.99, -8.06, -20.49)
end("LiftRow")
begin(108.7, -2.45, True)
sign("BATHS", 20.5, -3.26, 1.51, 8.97, 1.29, "Aqua")
blade("HOTEL", 13.4, -4.84, -11.51, "Ruby", 1.73)
sign("STEAM", 19.44, -3.26, -14.28, 6.83, 0.81, "Shell")
end("HotSprings")
begin(87.12, -5.42, True)
sign("OPEN 24", 5.13, -1.70, -17.47, 7.67, 0.875, "Aqua")
end("DayShift")
# Attach dwellings to the other side of the shaft, between the galleries.
begin(87, -43.5, True)
houses(0, 5, 0, -71.31, 17, "Cast", (11, 14), (4, 9, 13), 0.63)
houses(15.88, 3, 2.41, -74.46, 13, "DarkPlate", (6,), (3, 7), 0.55)
lift(15.35, -1.32, -77.61, -16.33, -27.21)
end("PowerLeases")
# Historic bridge head. Occupied workshops stitched to the old viaduct piers
# on either side. A suspended walk is set forward of the columns.
begin(0, -5.18, False)
houses(-30.42, 3, 0, -21.1, 5, "Oxidized", (1,), (2, 4), 0.71)
houses(5.62, 3, 0.46, -24.25, 6, "TankPlate", (4,), (0, 2, 3), 0.49)
houses(15.03, 4, 0.02, -21.10, 4, "Steel", (), (1, 3), 0.67)
lift(-20.85, -0.59, -26.82, -5.86, -17.95)
walk(-24.72, 7.51, -1.88, -17.95, 17)
for x in [-15, -14.22, -1.22, 3.5]:
    passer(x, -2.07, -17.95, 1.08)
for a, b in [(-30.42, -21.12), (5.62, 27.43)]:
    for x in [a + 0.53, b - 0.53]:
        block((x, 1.68, -14.11), (0.46, 0.55, 18.9), "Steel")
        beam((x, 1.71, -5.21), (x, 6.18, -2.26), 0.424, 0.42, "Cast")
        beam((x, 0.29, -21.68), (x, 5.21, -27.44), 0.29, 0.36, "Cast")
    for i in range(3):
        x = a + (b - a) * (0.06 + 0.33 * i)
        block((x, 3.73, -5.28), (0.36, 5.14, 0.35), "Cast")
    for j in [0, 1]:
        cylinder(
            (a, -0.35, -5.12 + j * 0.49),
            (b, -0.35, -5.12 + j * 0.49),
            0.136,
            "Steel" if j else "Cast",
            12,
        )
for i in range(3):
    conduit(
        (-23, 0.39, -6 + i * 0.47), (13, 1.24, -6.52 + i * 0.15), 2.84 + i * 0.33, 0.061
    )
end("ShiftChange")
begin(0, -5.18, False)
sign("NOODLES", 10.09, -1.24, -8.56, 7.96, 0.84, "Shell")
blade("CAFE", -29.45, -2.42, -13.79, "Aqua", 1.2)
end("GantrySigns")

# The sheltered return faces the highest gallery across the service light well.
begin(0, 0, False)
houses(-19.8, 4, 40.16, -7.28, 8, "DarkRoof", (), (3, 4, 6), 0.47)
houses(-55.2, 5, 12.41, -30.56, 8, "Cast", (4,), (1, 3, 7), 0.53)
end("WestReturn")

# Covered arcade at the foot of the power building with an old lift extension.
begin(0, 0, True)
# Quarter turn along the left side of the deep tower.
houses(31.58, 3, 52.83, -86.3, 14, "DarkPlate", (8,), (3, 7, 10, 12), 0.53)
houses(18.73, 4, 54.39, -70.55, 10, "Steel", (7,), (3, 5, 9), 0.58)
end("LowerGallery")


# Compact ribbon glazing in the distant cuttings, interrupted by a service chase.
def far(a, y, z, s, stories):
    for i in range(stories):
        floor = z + i * 3.06
        block(
            (a + s * 1.17, y + 2.31, floor + 1.35), (s * 2.34, 4.20, 3.06), "DarkPlate"
        )
        block(
            (a + s * 1.17, y - 0.16, floor - 0.06),
            (s * 2.34 + 0.25, 1.15, 0.26),
            "RailSteel",
        )
        bright = ch(["Indigo", "Tube", "Sleep", "Screen", "Screen", "Reading"])
        run = rnd() * 0.6
        for j in range(s):
            x = a + j * 2.34 + 1.17
            k = ch([2, 3, 4])
            if j % 5 == 1:
                block((x, y - 0.18, floor + 1.45), (0.38, 1.84, 3.02), "Steel")
                continue
            if rnd() > run + 0.12:
                continue
            for p in range(k):
                if rnd() < 0.19:
                    continue
                xx = x - 0.95 + (p + 0.5) * 1.9 / k
                block(
                    (xx, y + 0.07, floor + 1.49),
                    (1.82 / k - 0.087, 0.06, rng.uniform(0.61, 1.46)),
                    bright if rnd() > 0.22 else "Indigo",
                )
                block(
                    (xx, y - 0.03, floor + 1.49),
                    (1.82 / k - 0.054, 0.042, 1.72),
                    "Glass",
                )
            block((x, y - 0.079, floor + 1.52), (0.058, 0.22, 1.83), "Cast")
            block((x, y - 0.092, floor + 1.72), (2.14, 0.24, 0.057), "Zinc")


begin(0, 0, True)
far(2.53, 138, -54.17, 13, 24)
far(29.47, 117.68, -41.19, 10, 12)
far(26.32, 103.16, -103.27, 8, 14)
end("RearLandings")
begin(0, 0, False)
far(29.91, 4.58, -45.15, 9, 10)
far(54.52, 2.27, -43.14, 12, 10)
far(-24.71, -5.62, -55.42, 7, 8)
far(-8.16, -26.57, -162.11, 7, 12)
end("Switchback")
# Slender leased frontages against the blank rows of the existing bridge
# approaches. Narrow kiosks below the platform screen the window rebates.
begin(0, 0, False)
houses(42.0, 3, -4.20, -26.92, 6, "TankPlate", (1,), (2,), 0.59)
houses(53.58, 3, -4.61, -23.77, 6, "DarkPlate", (4,), (0,), 0.63)
houses(64.6, 3, -3.71, -20.62, 4, "Steel", (), (2,), 0.73)
for x in [42.3, 50.93, 53.73, 62.68, 64.83, 73.81]:
    beam((x, -3.8, -5.95), (x, 0, -2.15), 0.31, 0.45, "Black")
conduit((43, -4.95, -7.47), (60, -5.28, -5.7), 3.61, 0.073)
walk(49.44, 66.37, -6.04, -20.62, 9)
end("DepotFront")
begin(0, 0, False)
# View through the left riser. Masonry, residential lights, then a service court.
houses(-47.13, 5, -5.2, -33.77, 9, "Steel", (3,), (1, 4, 6), 0.64)
houses(-21.37, 4, 19.92, -22.3, 5, "TankPlate", (2,), (4,), 0.63)
houses(-7.11, 3, 19.0, -24.71, 4, "DarkPlate", (), (1,), 0.70)
lift(-8.2, 18.7, -27.86, -9.04, -21.56)
end("WaitingRooms")
begin(0, 0, False)
# Small medical cross hung off the clinic ramp.
for dx in [0, 1]:
    block(
        (55.47, -6.50, -6.98),
        ((0.61 if dx else 2.12), 0.29, (2.12 if dx else 0.61)),
        "Aqua",
    )
block((55.47, -6.26, -6.98), (2.61, 0.23, 2.61), "Black")
for x in [54.42, 56.47]:
    block((x, -5.58, -6.98), (0.13, 1.49, 0.22), "Cast")
# Edge of the service deck closest to camera. One fine, slack span
# leaves an open interval above the blue mouth of the lower turn.
for i in range(3):
    a = V((-21.3, -26.1, 0.38 * i + 5.86))
    b = V((43.2, -60.5, 12.93 + 0.38 * i))

    def hanger(k, a=a, b=b, i=i):
        return a.lerp(b, k) - Z * ((7.51 + 0.69 * i) * sin(pi * k))

    pipe([hanger(j / 70) for j in range(71)], [0.081, 0.046, 0.031][i], "Black", 9)
    for j in range(15):
        cylinder(hanger(j / 15), hanger(j / 15 + 0.0026), 0.136, "Cast", 10)
for z in [-5, 10, 15, 20]:
    beam((43.2, -60.5, z), (47.6, -63, z), 0.50, 0.43, "Steel")
cylinder((43.2, -60.5, -134), (43.2, -60.5, 73), 0.285, "Steel", 12)
end("ReturnLines")

# Two visible roofs return light directly to the lens. Fit the old ledge to
# the inn as a utility landing and bridge the 1.5 m drop from the shop rail.
begin(0, 0, False)


def service_tray(a, b, y, z, depth):
    block(((a + b) * 0.5, y + depth / 2, z - 0.095), (b - a, depth, 0.19), "Cast")
    for i in range(8):
        x = a + (i + 0.5) * (b - a) / 8
        block(
            (x, y + depth * 0.5, z + 0.014),
            ((b - a) / 8 - 0.027, depth - 0.08, 0.027),
            "TankPlate" if i != 6 else "DarkPlate",
        )
    for s in [-1, 1]:
        yy = y + depth * 0.5 + s * depth * 0.46
        block(((a + b) * 0.5, yy, z + 0.069), (b - a, 0.065, 0.125), "Zinc")
    rail(a, b, y + 0.09, z)
    for x in [a + 0.58, b - 1.17]:
        block((x, y + depth * 0.57, z + 0.383), (1.45, 1.42, 0.73), "DarkRoof")
        block((x, y + depth * 0.57, z + 0.76), (1.51, 1.50, 0.093), "RailSteel")
        for j in range(9):
            block(
                (x - 0.62 + 0.155 * j, y + depth * 0.57, z + 0.862),
                (0.106, 1.37, 0.14),
                "Steel",
            )
        for j in range(5):
            block(
                (x, y + depth * 0.57 - 0.75, z + 0.157 + 0.11 * j),
                (1.37, 0.12, 0.054),
                "Zinc",
            )
    for i in range(2):
        yy = y + 0.33 + i * 0.285
        pipe(
            [
                (a - 0.23, yy, z - 0.94),
                (a - 0.23, yy, z + 0.17),
                (a - 0.04, yy, z + 0.36),
                (b - 0.15, yy, z + 0.36),
                (b, yy + 0.15, z + 0.36),
                (b, yy + depth, z + 0.36),
            ],
            0.095,
            "Copper" if i else "Steel",
            12,
        )


service_tray(-38.04, -33.21, 22.48, -5.91, 3.96)
service_tray(-40.27, -26.04, 28.67, 11.63, 2.51)
for j in range(8):
    block((-35.41, 26.24 + 0.31 * j, -6.03 - 0.19 * j), (1.11, 0.326, 0.157), "Zinc")
    block((-38.04 + 0.68 * j, 22.50, -6.4), (0.16, 0.23, 0.86), "RailSteel")
for s in [-1, 1]:
    beam(
        (-35.41 + 0.49 * s, 26.24, -6.19),
        (-35.41 + 0.49 * s, 28.65, -7.68),
        0.14,
        0.16,
        "Steel",
    )
for j in range(3):
    pipe(
        [
            (-38.14, 31.1, 11.46),
            (-38.14, 31.1, 11.88 + j * 0.35),
            (-37.71, 31.1, 12.28 + j * 0.35),
            (-32.27, 31.1, 12.28 + j * 0.35),
            (-32.1, 31.16, 11.89 + j * 0.35),
            (-32.1, 31.76, 11.29),
        ],
        0.143,
        "Steel",
        12,
    )
end("InnLanding", 0.005)
(out / "layout.json").write_text(json.dumps(objects, indent=1))
print("INSTANCES", len(objects))
