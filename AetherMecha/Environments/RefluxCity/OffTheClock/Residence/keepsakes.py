# Deep asymmetric folds across the rail bench. Open Catmull-Rom profile.
def spline(points, n=5):
    p = list(map(V, points))
    w = [p[0]] + p + [p[-1]]
    for i in range(1, len(w) - 2):
        a, b, c, d = w[i - 1 : i + 3]
        for j in range(n):
            t = j / n
            yield (
                2 * b
                + (c - a) * t
                + (2 * a - 5 * b + 4 * c - d) * t * t
                + (3 * b - 3 * c + d - a) * t**3
            ) * 0.5
    yield p[-1]


def quilt(rows, colour):
    off = len(fab.verts)
    width = len(rows[0])
    for row in rows:
        fab.verts.extend(map(fab.point, row))
    for i in range(len(rows) - 1):
        for j in range(width - 1):
            k = off + i * width + j
            fab.face((k, k + width, k + width + 1, k + 1), colour(i, j), True)


def drape(profile, width, jitter, pattern, fur=False):
    rows = []
    curve = list(spline(profile, 4))
    for i, p in enumerate(curve):
        t = i / (len(curve) - 1)
        normal = X.cross(
            curve[min(i + 1, len(curve) - 1)] - curve[max(i - 1, 0)]
        ).normalized()
        row = []
        for j in range(81):
            v = j / 40 - 1
            f = v + jitter * 0.3 * (cos(4 * t + v * 3) + 0.63 * sin(6 * t + 0.4)) * t
            crease = (
                sin(12 * f + 5 * t)
                + 0.47 * sin(21 * f - 3 * t)
                + 0.31 * sin(42 * f + 9 * t)
            )
            fall = max(0, 4 * t - 3)
            row.append(
                p
                + X
                * width
                * v
                * (0.5 + 0.064 * sin(12 * t + v) + 0.033 * sin(3 * v + t))
                + normal
                * (
                    0.019
                    + 0.014 * crease
                    + 0.022 * cos(f * 7 - 4 * t) * sin(t * pi) ** 2
                )
                + Z * (0.029 * sin(v * 4 + 3 * t) * t + 0.073 * v * fall)
            )
        rows.append(row)
    quilt(rows, pattern)
    for k in (0, -1):
        pipe([r[k] for r in rows], 0.003, "Twine" if fur else "Welt", 7)
    if fur:
        for i, p in enumerate(rows[-1]):
            if i % 2:
                continue
            wire(
                [
                    p,
                    p - Z * 0.018,
                    p + V((0.007 * sin(i), -0.006, -rng.uniform(0.042, 0.073))),
                ],
                0.0025,
                "Twine",
                6,
            )


drape(
    [
        (-1.77, -2.615, 0.82),
        (-1.76, -2.573, 1.044),
        (-1.71, -2.394, 1.122),
        (-1.695, -2.249, 1.07),
        (-1.77, -2.179, 0.89),
        (-1.85, -2.149, 0.694),
        (-1.825, -2.08, 0.565),
        (-1.79, -1.795, 0.55),
        (-1.72, -1.638, 0.5),
        (-1.745, -1.60, 0.382),
        (-1.70, -1.633, 0.21),
    ],
    0.69,
    1,
    lambda i, j: (
        "Twine"
        if j in (3, 7, 72, 77) or i in (31, 33, 37)
        else "Ink"
        if i in (30, 36) or j in (6, 71)
        else "Cloth"
    ),
    True,
)
# A crumpled sweatshirt left over the other arm. One cuff hangs past the apron.
drape(
    [
        (-0.74, -2.33, 0.56),
        (-0.737, -2.22, 0.8),
        (-0.774, -2.06, 0.823),
        (-0.741, -1.84, 0.814),
        (-0.70, -1.68, 0.76),
        (-0.714, -1.56, 0.59),
        (-0.724, -1.565, 0.50),
    ],
    0.332,
    1.65,
    lambda i, j: "Welt" if i > 21 else "Berry",
)


def sleeve():
    rows = []
    for i, p in enumerate(
        spline(
            [
                (-0.82, -2.132, 0.866),
                (-0.713, -1.989, 0.907),
                (-0.692, -1.789, 0.879),
                (-0.596, -1.712, 0.774),
                (-0.567, -1.685, 0.601),
                (-0.623, -1.653, 0.387),
                (-0.625, -1.656, 0.307),
            ]
        )
    ):
        t = i / 30
        d = pi * 0.5 * min(1, max(0, (t - 0.282) * 2.89))
        rad = Y * sin(d) + Z * cos(d)
        rows.append(
            [
                p
                + (
                    0.089
                    - 0.029 * t
                    + 0.01 * sin(2.3 * i + 3 * a)
                    + 0.005 * cos(1.15 * i - 4 * a)
                )
                * (X * cos(a) + rad * sin(a) * 0.63)
                for a in [tau * j / 32 for j in range(33)]
            ]
        )
    quilt(
        rows, lambda i, j: "Welt" if i >= 26 else "Twine" if i in (15, 17) else "Berry"
    )
    pipe(rows[-1], 0.004, "Welt", 8)


sleeve()
part("Bedding", 0)
# Shelf ends have been cleared to make a place for their prints.
for x in [-3.16, -2.32, -1.84, -0.69]:
    b((x, -2.924, 1.512), (0.04, 0.064, 1.08), "Steel")
    for z in (1.22, 1.69):
        if x > -1.9 and z > 1.6:
            continue
        beam((x, -2.87, z - 0.18), (x, -2.60, z - 0.025), 0.024, 0.028, "Steel")
b((-1.94, -2.779, 1.22), (2.75, 0.333, 0.038), "Timber")
b((-2.643, -2.779, 1.69), (1.344, 0.333, 0.038), "Timber")


# Grouped manuals with irregular spines, leaning notebooks and tape cases
def books(x, n, z):
    for j in range(n):
        w = rng.uniform(0.026, 0.061)
        h = rng.uniform(0.181, 0.288)
        m = rng.choice(["Wool", "Teal", "Red", "Ochre", "Lacquer", "Bottle", "Ink"])
        y = rng.uniform(-2.81, -2.735)
        lean = 0 if j < n - 3 else 0.021 + (j - n + 3) * 0.016
        up = V((lean, 0, h))
        p = V((x + w * 0.5, y, z))
        fab.loft(
            [
                [
                    p + X * w * i * 0.5 + Y * 0.102 * k + up * d
                    for i, k in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ]
                for d in [0, 1]
            ],
            m,
        )
        for h0 in [0.156, 0.19, 0.8] if j % 3 else [0.1, 0.85, 0.91]:
            b(
                p + Y * 0.103 + up * h0,
                (w * 0.7, 0.004, 0.005 if h0 < 0.8 else 0.013),
                "Twine",
            )
        b(p + up + Z * 0.001, (w * 0.88, 0.182, 0.002), "Spare")
        x += w + 0.002 + max(0, lean * 0.48)


books(-3.17, 10, 1.239)
books(-3.2, 13, 1.709)
books(-1.248, 8, 1.239)
for i in range(4):
    for j in range(2):
        x = -2.331 + 0.038 * j + 0.026 * sin(i)
        z = 1.722 + 0.035 * i + 0.12 * j
        if j == 1:
            x += 0.722
            z -= 0.59
        b((x, -2.751, z), (0.273, 0.2, 0.032), "Red" if i == 1 else "Welt")
        b((x, -2.648, z), (0.232, 0.009, 0.023), "Twine")
for j in range(7):
    b(
        (-2.069 + 0.022 * j, -2.745, 1.783),
        (0.018, 0.119, 0.149),
        "Bottle" if j % 2 else "Spare",
    )
# Receiver and one pair of wired headphones over it.
stereo = module_src(
    src,
    "    b((-2.26, -2.76",
    "    for i in range(4):\n        wire(\n            [\n                (-2.01",
)
exec("if True:\n" + stereo, globals())
# The headphones rest over the projecting hook below the picture
c((-1.775, -2.94, 1.536), (-1.775, -2.532, 1.536), 0.009, "Cast")
c((-1.775, -2.532, 1.536), (-1.775, -2.532, 1.571), 0.009, "Cast")
for r in [0.12, 0.131]:
    pipe(
        [
            (-1.775 + r * cos(k * pi / 28), -2.562, 1.394 + 0.158 * sin(k * pi / 28))
            for k in range(29)
        ],
        0.007,
        "Black",
        9,
    )
for x in [-1.896, -1.655]:
    spindle(
        (x, -2.559, 1.377),
        X,
        [(-0.033, 0.052), (-0.019, 0.061), (0.015, 0.061), (0.03, 0.045)],
        "Welt",
        32,
    )
    hoop((x, -2.559, 1.377), Y, Z, 0.06, 0.004, "Copper")
wire(
    [
        (-1.897, -2.561, 1.34),
        (-1.859, -2.527, 1.12),
        (-2.13, -2.498, 1.117),
        (-2.24, -2.555, 1.339),
        (-2.24, -2.611, 1.339),
    ],
    0.003,
    "Black",
)
for k in range(3):
    b(
        (-1.421, -2.765, 1.259 + k * 0.042),
        (0.243, 0.206, 0.04),
        ["Wool", "Ochre", "Bottle"][k],
    )
part("HomeLibrary", 0.0015)
# Tea station at the end of the low shelf by the curtained bunks
b((-0.859, -2.658, 1.254), (0.41, 0.278, 0.03), "Frame")
spindle(
    (-0.811, -2.66, 1.268),
    Z,
    [
        (0, 0.08),
        (0.019, 0.088),
        (0.067, 0.096),
        (0.155, 0.078),
        (0.179, 0.061),
        (0.193, 0.065),
    ],
    "Spare",
)
hoop((-0.811, -2.66, 1.455), X, Y, 0.064, 0.003, "Copper")
c((-0.811, -2.66, 1.457), (-0.811, -2.66, 1.48), 0.021, "Black")
wire(
    [
        (-0.74, -2.66, 1.31),
        (-0.664, -2.656, 1.31),
        (-0.666, -2.657, 1.421),
        (-0.74, -2.66, 1.423),
    ],
    0.011,
    "Black",
)
wire(
    [(-0.896, -2.66, 1.352), (-0.938, -2.623, 1.414), (-0.963, -2.62, 1.428)],
    0.019,
    "BrushedMetal",
)
for i in range(2):
    spindle(
        (-0.995, -2.632, 1.272 + i * 0.057),
        Z,
        [(0, 0.03), (0.016, 0.036), (0.060, 0.044)],
        "Bottle" if not i else "Porcelain",
        24,
    )
wire([(-0.69, -2.652, 1.25), (-0.58, -2.84, 1.235), (-0.594, -2.972, 1.133)], 0.005)
table_start = len(fab.verts)
# Supper table. Tin of cards, scattered hand, two utensils and a forgotten cable.
for j in range(5):
    a = 0.18 * j - 0.53
    u = X * cos(a) + Y * sin(a)
    v = -X * sin(a) + Y * cos(a)
    p = V((-2.377 + 0.037 * j, -0.816 + 0.027 * cos(1.13 * j), 0.3968 + 0.0019 * j))
    plaque(p, u, v, 0.062, 0.097, 0.004, 0.0017, "Twine")
    plaque(
        p + 0.001 * Z, u, v, 0.053, 0.089, 0.004, 0.001, "Berry" if j < 4 else "Bottle"
    )
    hoop(p + 0.0018 * Z, u, v, 0.016, 0.001, "Twine")
for k in range(2):
    a = V((-2.177 + 0.037 * k, -1.214, 0.581))
    c(a, a + V((-0.083 + 0.024 * k, 0.023, 0.187)), 0.004, "Timber", 9)
for i in range(3):
    c(
        (-1.52 - 0.036 * i, -0.877, 0.397),
        (-1.52 - 0.036 * i, -0.877, 0.406),
        0.013,
        "Zinc",
        18,
    )
hoop((-1.346, -1.104, 0.397), X, Y, 0.048, 0.002, "Timber")
shift_table(table_start)
part("Tea", 0.00038)
# Slim cantilevered shelf under the desk, plugged into the radio console.
plaque((0.184, -0.975, 0.734), X, Y, 0.889, 0.291, 0.033, 0.022, "Frame")
for i in [-1, 1]:
    b((0.17 + 0.405 * i, -1.066, 0.711), (0.036, 0.434, 0.027), "Cast")
    b((0.17 + 0.405 * i, -1.234, 0.691), (0.04, 0.162, 0.038), "Steel")
plaque((0.119, -0.962, 0.758), X, Y, 0.558, 0.175, 0.016, 0.023, "Black")
for i in range(5):
    for j in range(18):
        if i == 4 and 4 <= j < 10:
            continue
        b(
            (-0.134 + j * 0.0296, -1.025 + i * 0.031, 0.776),
            (0.026, 0.025, 0.014),
            "Spare" if 1 <= i <= 3 and j < 14 else "Zinc" if j % 3 else "Black",
        )
b((0.059, -0.901, 0.776), (0.174, 0.022, 0.014), "Ochre")
p = V((0.499, -0.954, 0.761))
plaque(p, X, Y, 0.135, 0.172, 0.03, 0.028, "Cast")
spindle(
    p + Z * 0.012,
    Z,
    [(0, 0.042), (0.014, 0.043), (0.033, 0.033), (0.043, 0.015)],
    "Red",
)
for x in (0.42, 0.505):
    wire(
        [
            (x - 0.07, -1.013, 0.755),
            (x, -1.087, 0.754),
            (x + 0.019, -1.185, 0.798),
            (x, -1.53, 0.78),
            (x, -1.66, 0.914),
        ],
        0.0037,
        "Welt",
    )
# A bench repair of the receiver, foam tray, tin and pry tool
plaque((0.099, -1.236, 0.775), X, Y, 0.412, 0.226, 0.014, 0.006, "Teal")
b((0.009, -1.232, 0.787), (0.153, 0.094, 0.013), "Bottle")
for j in range(6):
    b((-0.04 + 0.019 * j, -1.254, 0.799), (0.014, 0.023, 0.012), "Black")
    c(
        (-0.037 + 0.018 * j, -1.21, 0.792),
        (-0.037 + 0.018 * j, -1.21, 0.815),
        0.006,
        "Copper",
    )
for k, m in enumerate(["Red", "Black"]):
    wire(
        [
            (-0.05, -1.209 + k * 0.009, 0.794),
            (-0.121, -1.21 + k * 0.019, 0.835),
            (-0.148, -1.274, 0.783),
            (-0.239, -1.328 + k * 0.008, 0.788),
        ],
        0.002,
        m,
    )
c((0.143, -1.294, 0.789), (0.297, -1.186, 0.789), 0.004, "Zinc")
c((0.217, -1.243, 0.79), (0.302, -1.184, 0.79), 0.012, "Ochre")
for i in range(5):
    hoop((-0.194, -1.164 + 0.007 * i, 0.773), X, Y, 0.009, 0.0016, "Zinc")
# pencil cup, fold of a memo, clipped ticket stubs
spindle(
    (0.737, -1.315, 0.772),
    Z,
    [(0, 0.041), (0.119, 0.051), (0.121, 0.045), (0.015, 0.037)],
    "Teal",
)
for j in range(7):
    o = V((0.737, -1.315, 0.848))
    c(
        o,
        o + V((0.055 * cos(j), 0.056 * sin(j), 0.096 + 0.056 * cos(4 * j))),
        0.005,
        "Ochre" if j % 3 else "Red",
    )
for j in range(2):
    p = V((-0.24 + 0.073 * j, -1.513, 0.93 - 0.013 * j))
    u = X * cos(0.07 + j * 0.13) + Z * sin(0.07 + j * 0.13)
    v = Z * cos(0.07 + j * 0.13) - X * sin(0.07 + j * 0.13)
    plaque(p, u, v, 0.064, 0.086, 0.002, 0.002, "Twine" if j == 0 else "Ochre")
    b(p + Z * 0.042, (0.041, 0.009, 0.01), "Spare")
    for i in range(4):
        v0 = p + Y * 0.0016 + v * (0.022 - 0.009 * i) - u * 0.024
        pipe(
            [
                v0 + u * (0.003 * q) + v * (0.0016 * sin(4 * q + i))
                for q in range(14 - i)
            ],
            0.0007,
            "Black",
            5,
        )
part("DeskLife", 0.0006)
