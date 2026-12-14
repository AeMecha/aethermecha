# TRANSFER SIX / parcel 442. Build inverted so the positive stops on the
# crown are the ground datum and the self-righting display is readable.
plaque((0, 0, -0.026), X, Y, 0.435, 0.445, 0.058, 0.146, "Frame")
plaque((0, 0, -0.035), X, Y, 0.448, 0.455, 0.059, 0.102, "Porcelain")
band((0, 0, -0.058), X, Y, 0.451, 0.457, 0.061, 0.021, 0.008, "Teal")
plaque((0, 0, -0.111), X, Y, 0.348, 0.4, 0.048, 0.027, "Steel")
plaque((0, 0, -0.128), X, Y, 0.271, 0.334, 0.032, 0.014, "Teal")
for i in range(11):
    b((0, i * 0.021 - 0.105, -0.136), (0.151, 0.009, 0.004), "Black")
plaque((0, 0, 0.044), X, Y, 0.422, 0.435, 0.036, 0.014, "Rubber")
for x in [-1, 1]:
    # Front crash buffer, fold-back bail and rubber crown rub rail
    for y in [-1, 1]:
        o = V((x * 0.371, y * 0.198, -0.04))
        beam((x * 0.189, y * 0.117, -0.084), o - Z * 0.034, 0.017, 0.051, "Steel")
        beam(
            (x * 0.196, y * 0.183, -0.086),
            o + Y * y * 0.065 - Z * 0.034,
            0.016,
            0.034,
            "Teal",
        )
        c(o - Z * 0.048, o - Z * 0.013, 0.028, "Frame", 32)
        c(o - Z * 0.014, o + Z * 0.014, 0.009, "Steel", 24)
        c(o + Z * 0.013, o + Z * 0.047, 0.028, "Frame", 32)
        c(o + Z * 0.047, o + Z * 0.058, 0.021, "Zinc", 32)
        c(o + Z * 0.058, o + Z * 0.061, 0.011, "Black", 16)
        for j in range(4):
            radial = X * cos(tau * j / 4) + Y * sin(tau * j / 4)
            beam(o + Z * 0.037, o + radial * 0.147 + Z * 0.042, 0.012, 0.009, "Cast")
        for z, r, d, m in [
            (-0.041, 0.147, 0.011, "Rubber"),
            (-0.014, 0.142, 0.009, "Porcelain"),
            (0.038, 0.143, 0.007, "Teal"),
            (0.044, 0.147, 0.005, "Zinc"),
        ]:
            hoop(o + Z * z, X, Y, r, d, m)
        annulus(
            o,
            [
                (-0.039, 0.14),
                (-0.037, 0.15),
                (-0.026, 0.154),
                (0.029, 0.154),
                (0.04, 0.15),
                (0.042, 0.14),
                (0.036, 0.136),
                (-0.03, 0.136),
            ],
            "Porcelain",
            72,
        )
        for j in range(6):
            d = X * cos(j * pi / 3) + Y * sin(j * pi / 3)
            beam(
                o + d * 0.155 - Z * 0.034,
                o + d * 0.155 + Z * 0.035,
                0.015,
                0.008,
                "Cast",
            )
        wire(
            [
                o - Z * 0.06,
                V((x * 0.226, y * 0.15, -0.127)),
                (x * 0.148, y * 0.13, -0.095),
            ],
            0.007,
            "Black",
        )
        c(
            (x * 0.16, y * 0.141, -0.107),
            (x * 0.16, y * 0.141, -0.148),
            0.021,
            "BrushedMetal",
        )
        c((x * 0.16, y * 0.141, -0.148), (x * 0.16, y * 0.141, -0.16), 0.023, "Rubber")
        wire(
            [
                (x * 0.184, y * 0.17, -0.015),
                (x * 0.257, y * 0.351, -0.026),
                (x * 0.414, y * 0.37, -0.026),
                (x * 0.478, y * 0.29, -0.023),
            ],
            0.011,
            "Steel",
        )
        b((x * 0.347, y * 0.366, -0.024), (0.168, 0.038, 0.063), "Rubber")
        b((x * 0.347, y * 0.3865, -0.024), (0.118, 0.003, 0.018), "Ochre")
        for i in range(4):
            b(
                (x * (0.312 + 0.022 * i), y * 0.38825, -0.024),
                (0.011, 0.0005, 0.017),
                "Frame",
            )
        b((x * 0.195, y * 0.174, 0.103), (0.038, 0.032, 0.118), "Teal")
        b((x * 0.195, y * 0.174, 0.165), (0.032, 0.031, 0.01), "Rubber")
        c((x * 0.2, y * 0.132, 0.101), (x * 0.2, y * 0.132, 0.121), 0.01, "Steel", 8)
        c((x * 0.2, y * 0.132, 0.121), (x * 0.2, y * 0.132, 0.122), 0.006, "Ochre", 8)
    b((x * 0.198, 0, 0.073), (0.04, 0.34, 0.063), "Cast")
    for j in range(6):
        b((x * 0.218, 0.046 + j * 0.017, 0.074), (0.01, 0.008, 0.054), "Zinc")
    b((x * 0.159, 0, -0.144), (0.019, 0.27, 0.014), "BrushedMetal")
    for y in (-1, 1):
        b((x * 0.118, y * 0.19, 0.079), (0.095, 0.024, 0.056), "Steel")
        b((x * 0.118, y * 0.19, 0.107), (0.093, 0.016, 0.008), "Porcelain")
    # Side optical range sensor
    for r, l, m in [
        (0.024, 0.027, "Frame"),
        (0.018, 0.032, "BrushedMetal"),
        (0.014, 0.034, "Black"),
        (0.009, 0.036, "Bottle"),
        (0.004, 0.037, "Pilot"),
    ]:
        c((x * 0.181, -0.213, -0.019), (x * 0.181, -0.213 - l, -0.019), r, m, 28)
    for j in range(3):
        b(
            (x * 0.177, -0.232, 0.016 + j * 0.007),
            (0.024, 0.009, 0.003),
            "Mint" if j == 0 else "Cast",
        )
plaque((0, -0.232, -0.022), X, Z, 0.305, 0.124, 0.02, 0.035, "Teal")
plaque((0, -0.251, -0.022), X, Z, 0.288, 0.105, 0.015, 0.013, "Frame")
plaque((0, -0.259, -0.024), X, Z, 0.266, 0.086, 0.01, 0.006, "Black")
# Load spreader spans between guides under the outer edge of the lid.
for x in [-0.121, 0.121]:
    b((x, 0, 0.0511), (0.017, 0.322, 0.0005), "Rubber")
# The deformed ring shares the undamaged carrier, stops, display and socket.
from copy import deepcopy

buffers = (fab.verts, fab.faces, fab.ids, fab.smooth)
copy = deepcopy(buffers)
part("Fleet", 0.0005)
for old, arr in zip(copy, buffers):
    arr.extend(old)


# Cold-fold the front apron and kick up the outer edge of one duct.
def dent(x, y, z):
    if x > -0.224 or y > -0.045:
        return x, y, z
    # Tilt the hub, bracket and fan together. Buckle only the rim beyond the fan.
    q = min(1, (-x - 0.224) / 0.015) * min(1, (-y - 0.045) / 0.011)
    k = max(0, (-y - 0.33) / 0.059)
    fold = max(0, 1 - abs(x + 0.347) / 0.145)
    a = -0.19739556 * q
    return (
        -0.371 + (x + 0.371) * cos(a) - (z + 0.04) * sin(a) + 0.008 * q * k,
        y + 0.023 * q * k * fold,
        -0.04
        + (x + 0.371) * sin(a)
        + (z + 0.04) * cos(a)
        + q * (0.026 + 0.041 * k * fold),
    )


remap(0, dent)
o = V((-0.371, -0.198, -0.014))
# Scar at the breach and exposed loop on the damaged side.
wire(
    [
        (-0.265, -0.292, 0.003),
        (-0.278, -0.367, 0.044),
        (-0.305, -0.331, 0.097),
        (-0.411, -0.341, 0.05),
    ],
    0.0031,
    "Copper",
)
wire(
    [
        (-0.256, -0.246, 0.012),
        (-0.251, -0.356, 0.018),
        (-0.303, -0.301, 0.068),
        (-0.424, -0.339, 0.052),
    ],
    0.0026,
    "Black",
)
for j in range(7):
    a = -pi * 0.53 - 0.10 * j
    p = V(dent(-0.371 + 0.155 * cos(a), -0.198 + 0.155 * sin(a), -0.008))
    beam(
        p - Z * (0.012 + 0.006 * sin(j)),
        p + Z * 0.009 + X * 0.012,
        0.004 if j != 1 else 0.009,
        0.002,
        "Cast",
    )
part("Bruised", 0.0005)
letters("DELIVERY SUCCESSFUL.", (0, -0.264, -0.01), -X, 0.013, 0.238, "Mint")
letters("THANK YOU FOR CHOOSING US.", (0, -0.264, -0.042), -X, 0.009, 0.224, "Milk")
b((0, -0.263, -0.027), (0.233, 0.001, 0.001), "Mint")
part("Receipt", 0)
# Canted impeller blades. Shared origin per hub, reusable across all four pods.
for j in range(7):
    a = tau * j / 7
    rows = []
    for k in range(14):
        t = k / 13
        r = 0.028 + 0.097 * t
        angle = a - 0.36 * t * t
        d = X * cos(angle) + Y * sin(angle)
        across = Z.cross(d)
        rows.append(
            [
                d * r
                + (0.012 + 0.009 * sin(t * pi))
                * (
                    across * cos(i * pi / 5)
                    + Z * (0.33 * cos(i * pi / 5) + 0.09 * sin(i * pi / 5))
                )
                for i in range(10)
            ]
        )
    fab.loft(rows, "Cast", True)
annulus(
    (0, 0, 0),
    [(-0.012, 0.0094), (-0.012, 0.031), (0.012, 0.031), (0.012, 0.0094)],
    "Teal",
    32,
)
part("Impeller", 0)
for s, n in [(-1, "Left"), (1, "Right")]:
    for y in (-0.087, 0.087):
        b((s * 0.175, y, 0.113), (0.062, 0.034, 0.007), "Ochre")
        b((s * 0.156, y, 0.1081), (0.022, 0.032, 0.003), "Rubber")
        b((s * 0.191, y, 0.115), (0.012, 0.036, 0.01), "Black")
        c((s * 0.19, y, 0.12), (s * 0.19, y, 0.122), 0.004, "Steel", 6)
    b((s * 0.189, 0, 0.111), (0.029, 0.22, 0.008), "Steel")
    part(n + "Catch", 0.00065, (s * 0.189, 0, 0.108))
flat("FOLD   /   442", (0, -0.207, 0.059), 0.011, 0.163, "Spare")
flat("COLDCHAIN     +     R6", (0, 0.206, 0.059), 0.007, 0.143, "Spare")
part("Dispatch", 0)
