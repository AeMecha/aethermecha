# Customs portal. Four bolts and a metal sign hung clear of the wall panels.
for x in [-0.61, 0.435]:
    for z in [0.862, 1.855]:
        c((x, 6.328, z), (x, 6.398, z), 0.018, "Cast", 6)
for i in [-1, 1]:
    b((i * 1.268, 3.28, 1.37), (0.035, 0.033, 2.6), "Steel")
    for j in range(7):
        b((i * 1.269, 3.24, 0.274 + j * 0.368), (0.073, 0.075, 0.041), "Cast")
b((0.014, 3.813, 0.003), (3.36, 0.361, 0.008), "Black")
for i in range(74):
    b((-1.613 + 0.0446 * i, 3.813, 0.011), (0.022, 0.348, 0.012), "Steel")
for s in [-1, 1]:
    b((0, 3.813 + s * 0.165, 0.015), (3.36, 0.019, 0.021), "Cast")
for x in [-2.10, 1.95]:
    for y in (4.09, 5.51):
        for j in range(5):
            b((x + 0.24 * j, y, 0.007), (0.13, 0.021, 0.011), "Spare")
for i in range(3):
    wire(
        [
            (2.905, 3.188, 3.125),
            (2.641, 3.104, 2.174 + i * 0.04),
            (2.197, 3.103, 2.102 + i * 0.04),
            (1.366 + i * 0.042, 3.109, 2.103 + i * 0.04),
            (1.284 + i * 0.042, 3.126, 1.446),
        ],
        0.013,
        "Black" if i else "Copper",
    )
# Small wardrobe and berth curtain recessed below the existing return air grille.
for s in [-1, 1]:
    b((0.048 + 0.499 * s, -2.918, 1.009), (0.084, 0.182, 2.018), "Steel")
b((0.049, -2.968, 0.957), (0.94, 0.069, 1.896), "Black")
b((0.049, -2.879, 1.968), (1.058, 0.16, 0.198), "Frame")
c((-0.476, -2.818, 1.822), (0.577, -2.818, 1.822), 0.019, "Zinc")
for k in range(10):
    x = -0.429 + k * 0.082
    hoop((x, -2.818, 1.81), Y, Z, 0.03, 0.004, "Zinc")
    rows = []
    for n in range(23):
        t = n / 22
        rows.append(
            [
                (
                    x + 0.082 * i / 10 + 0.026 * t * sin(4 * t) + 0.009 * t * cos(k),
                    -2.825
                    + 0.032 * cos(tau * i / 10 + 0.75 * t)
                    + 0.027 * sin(11 * t + 2 * k) * t,
                    1.79 - 1.733 * t + 0.011 * t * t * cos(i),
                )
                for i in range(11)
            ]
        )
    for n in range(len(rows) - 1):
        for i in range(10):
            j = len(fab.verts)
            fab.verts.extend(
                fab.point(rows[n + r][i + q])
                for r, q in [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
            fab.face([j, j + 1, j + 2, j + 3], "Cloth" if k == 4 else "Wool", True)
b((0.457, -2.924, 1.492), (0.018, 0.033, 0.657), "Mint")
part("TransferDetails", 0)
letters("TRANSFER    /    06", (0, 2.919, 2.59), -X, 0.111, 1.38, "Spare")
letters("06", (-0.09, 6.371, 1.42), -X, 0.532, 0.85, "Spare")
letters("LOWER  LINE", (-0.09, 6.37, 0.991), -X, 0.087, 0.816, "Spare")
letters("B E R T H S", (0.048, -2.794, 1.974), X, 0.047, 0.48, "Spare")
part("Wayfinding", 0)
# Bearings and a worn hub sketch on the supper table, pen, spare couplers, edge reinforcement
p = V((-1.766, -1.046, 0.409))
for l in [0.027, 0.05, 0.063]:
    hoop(p, X, Y, l, 0.00087, "Frame")
for a in range(6):
    hoop(
        p + 0.038 * (X * cos(a * pi / 3) + Y * sin(a * pi / 3)),
        X,
        Y,
        0.0032,
        0.001,
        "Frame",
    )
for i in [-1, 1]:
    for j in [-1, 1]:
        x, y = -1.85 + i * 0.61, -1.03 + j * 0.256
        c((x, y, 0.386), (x, y, 0.397), 0.008, "Cast", 6)
        b((x, y, 0.341), (0.123, 0.122, 0.033), "Steel")
        beam((x, y, 0.316), (x - i * 0.132, y, 0.122), 0.025, 0.023, "Cast")
for x, y in [(-2.033, -1.066), (-2.113, -0.978), (-1.988, -0.927)]:
    for r, m in ((0.044, "Cast"), (0.035, "Zinc"), (0.018, "Cast")):
        hoop((x, y, 0.406), X, Y, r, 0.006, m)
    for a in range(10):
        o = V((x, y, 0.398)) + 0.026 * (X * cos(a * tau / 10) + Y * sin(a * tau / 10))
        c(o, o + 0.017 * Z, 0.005, "Zinc", 12)
for x in (-0.97, -1.419):
    for z in (1.22, 1.69):
        b((x, -2.759, z + 0.229), (0.436, 0.305, 0.021), "Frame")
        for s in (-1, 1):
            b((x + 0.199 * s, -2.621, z + 0.124), (0.017, 0.018, 0.197), "Cast")
        for j in range(4):
            b(
                (x - 0.064 + 0.013 * j, -2.603, z + 0.094),
                (0.007, 0.012, 0.023),
                "Twine",
            )
for i in range(4):
    x = -1.916 + i * 0.043
    b(
        (x, -2.777, 1.365),
        (0.039, 0.196, 0.241 + i * 0.021),
        "Lacquer" if i == 3 else "Teal",
    )
    b((x, -2.673, 1.386), (0.027, 0.011, 0.072), "Twine")
# keyed dispensing meters below the panel switches
for x, y, z in [(1.247, -1.34, 1.43), (1.256, -1.84, 1.68)]:
    b((x, y, z - 0.043), (0.012, 0.146, 0.033), "Frame")
    for j in range(12):
        b(
            (x - 0.007, y - 0.065 + 0.011 * j, z - 0.043),
            (0.003, 0.004, 0.02),
            "Zinc" if j % 4 else "Twine",
        )
# Cut steel and a painted lip hugging the desk
b((0.22, -1.059, 0.737), (1.52, 0.009, 0.042), "Cast")
for i in range(8):
    c(
        (-0.452 + 0.183 * i, -1.063, 0.737),
        (-0.452 + 0.183 * i, -1.047, 0.737),
        0.007,
        "Zinc",
        6,
    )
for i in [0, 1]:
    wire(
        [
            (0.3 + i * 0.1, -1.267, 0.804),
            (0.427 + i * 0.093, -1.397, 0.781),
            (0.476 + i * 0.087, -1.563, 0.785),
            (0.43, -1.73, 0.851),
        ],
        0.005,
    )
part("BenchRepairs", 0.00045)
# Door tensioner and manual chain on the service side.
for x in [-1.534, -1.777]:
    c((x, 3.197, 0.04), (x, 3.197, 3.77), 0.081, "Teal", 32)
    for z in [0.24, 0.29, 1.413, 2.048, 2.155, 2.948]:
        c((x, 3.197, z), (x, 3.197, z + 0.038), 0.1, "Cast", 32)
        b((x, 3.277, z + 0.018), (0.242, 0.074, 0.045), "Steel")
wallbox((-1.89, 3.048, 1.20), -X, 0.424, 0.72, "Patch")
for i in range(2):
    y = 3.099
    x = -1.284 - 0.086 * i
    for j in range(31):
        hoop((x, y, 2.308 - 0.044 * j), X if j % 2 == 0 else Y, Z, 0.024, 0.004, "Cast")
    c((x, y, 0.794), (x, y, 1.014), 0.013, "Black")
    c((x, y, 0.794), (x, y, 0.82), 0.015, "Ochre")
    b((x, y, 2.386), (0.074, 0.201, 0.164), "Cast")
# A salvaged runner with sewn-in edge binding separates the sofa from the shop.
plaque((-1.87, -1.051, 0.008), X, Y, 1.986, 1.804, 0.034, 0.014, "Welt")
for s in [-1, 1]:
    for j in range(3):
        b(
            (-1.87, -1.051 + (0.807 + 0.022 * j) * s, 0.016),
            (1.952, 0.011, 0.003),
            "Cloth",
        )
        b(
            (-1.87 + (0.913 + 0.022 * j) * s, -1.051, 0.016),
            (0.011, 1.78, 0.003),
            "Cloth",
        )
part("ServiceDrop", 0.001)
