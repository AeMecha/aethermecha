# Diagnostic leads now stop at a clip rail on the rig side of the mast.
for j in range(3):
    x = 3.47 + j * 0.118
    d = j * 0.031
    wire(
        [
            (x, -0.638, 1.36),
            (x - 0.065, -0.685, 1.303),
            (3.307 + d, -0.61, 0.899),
            (3.29 + d, -0.39, 0.692 - d),
            (3.29 + d, -0.093, 0.593 - d),
            (3.39, 0.162, 0.63 + j * 0.066),
            (3.395, 0.216, 0.896 + j * 0.051),
            (3.388, 0.29, 0.99 + j * 0.052),
        ],
        0.012,
        "Copper" if j == 0 else "Black",
    )
    c(
        (3.37, 0.288, 0.99 + j * 0.052),
        (3.419, 0.288, 0.99 + j * 0.052),
        0.019,
        "Zinc",
        12,
    )
    c((3.291 + d, -0.391, 0.675 - d), (3.291 + d, -0.391, 0.72 - d), 0.016, "Zinc")
beam((3.312, -0.403, 0.669), (3.756, -0.403, 0.813), 0.034, 0.051, "Steel")
# A removable coupling test jig on a swing-out tray, clear of the knees.
c((3.335, 0.442, 0.663), (3.335, 0.443, 0.775), 0.049, "Cast", 32)
beam((3.332, 0.443, 0.746), (3.066, 0.246, 0.745), 0.034, 0.042, "BrushedMetal")
c((3.07, 0.238, 0.717), (3.07, 0.238, 0.814), 0.046, "Frame", 24)
plaque((3.071, 0.264, 0.813), X, Y, 0.349, 0.455, 0.024, 0.026, "Steel")
plaque((3.071, 0.264, 0.833), X, Y, 0.325, 0.43, 0.022, 0.014, "Rubber")
for y in [0.152, 0.263]:
    spindle(
        (3.059, y, 0.84),
        Z,
        [(0, 0.047), (0.018, 0.047), (0.019, 0.035), (0.058, 0.035), (0.064, 0.043)],
        "Zinc",
        24,
    )
    c((3.059, y, 0.898), (3.059, y, 0.91), 0.029, "Ink", 20)
    hoop((3.059, y, 0.904), X, Y, 0.043, 0.004, "Copper")
for j in range(4):
    x = 2.937
    y = 0.151 + j * 0.072
    c((x, y, 0.841), (x, y, 0.863), 0.021, "Ochre" if j == 2 else "Spare", 12)
for k in range(3):
    x = 3.16 + 0.017 * k
    c((x, 0.075, 0.861), (x, 0.311, 0.861), 0.005, "Zinc")
    c((x, 0.086, 0.861), (x, 0.186, 0.861), 0.008, "Red" if k == 1 else "Frame")
for j in range(2):
    wire(
        [
            (3.086, 0.147 + j * 0.115, 0.878),
            (3.233, 0.138 + j * 0.084, 0.955),
            (3.324, 0.175, 0.797),
            (3.416, 0.399, 0.791 + j * 0.049),
            (3.348, 0.399, 0.981),
        ],
        0.004,
        "Red" if j == 0 else "Black",
    )
part("SwingTray", 0.001)
# Sheet taken off the cooling pack, propped in a low panel stand.
p = V((3.51, -2.185, 0.468))
u = V((-0.55, 0.835, 0)).normalized()
v = V((0.115, 0.076, 0.991)).normalized()
w = -u.cross(v)
for s in [-1, 1]:
    foot = p - v * 0.4495 + u * 0.228 * s
    centre = foot - Z * foot.z
    axis = V((0.835, 0.55, 0)).normalized()
    plaque(centre + Z * 0.01, u, axis, 0.092, 0.346, 0.009, 0.020, "Frame")
    for j in [-1, 1]:
        bottom = centre + axis * (0.044 * j) + 0.021 * Z
        beam(bottom, bottom + 0.122 * v, 0.025, 0.046, "Cast")
    beam(
        centre + 0.115 * axis + 0.011 * Z,
        centre + 0.04 * axis + 0.152 * v,
        0.018,
        0.027,
        "Steel",
    )

plaque(p, u, v, 0.593, 0.899, 0.071, 0.045, "Teal")
band(p + w * 0.026, u, v, 0.551, 0.856, 0.053, 0.016, 0.012, "Steel")
for j in range(8):
    plaque(
        p + w * 0.028 + v * (0.278 - 0.041 * j),
        u,
        v,
        0.398,
        0.022,
        0.009,
        0.018,
        "Black",
    )
    b0 = p + w * 0.041 + v * (0.29 - 0.041 * j)
    beam(b0 - 0.192 * u, b0 + 0.192 * u, 0.009, 0.019, "Zinc")
for s in [-1, 1]:
    for j in [-1, 1]:
        d = p + 0.231 * u * s + 0.376 * v * j + w * 0.026
        c(d, d + w * 0.018, 0.017, "Cast", 8)
        c(d + w * 0.019, d + w * 0.021, 0.01, "Black")
# A pair of salvaged part markings which also orient the cover.
for i in range(5):
    plaque(
        p + w * 0.024 + v * 0.357 + u * (-0.213 + 0.058 * i),
        u,
        v,
        0.047,
        0.023,
        0.003,
        0.003,
        "Ochre" if i < 2 else "Frame",
    )
for i in range(2):
    plaque(
        p + w * 0.024 - v * (0.165 + i * 0.022) - u * 0.148,
        u,
        v,
        0.141,
        0.009,
        0.002,
        0.003,
        "Spare",
    )
# Temporary service tags and wrapped rear wiring. Match an old harness reference on the bench.
for j in range(3):
    x = 3.47 + 0.118 * j
    link = V((x, -0.611, 1.464))
    wire(
        [link, link + V((-0.018, -0.094, -0.039)), link + V((-0.035, -0.105, -0.097))],
        0.003,
        "Copper",
    )
    plaque(
        link + V((-0.033, -0.11, -0.141)),
        X,
        Z,
        0.052,
        0.093,
        0.005,
        0.004,
        "Twine" if j else "Ochre",
    )
    for k in range(3):
        b(link + V((-0.033, -0.114, -0.121 - 0.01 * k)), (0.029, 0.003, 0.003), "Black")
for j in range(5):
    z = 1.642 + 0.021 * j
    wire(
        [
            (4.012, 0.891, z),
            (3.89, 0.93, z + 0.035),
            (3.857, 0.647, z - 0.083),
            (3.817, 0.24, z - 0.508),
            (3.732, 0.203, z - 0.745),
            (3.627, 0.368, z - 0.853),
        ],
        0.008,
        ["Red", "Black", "Teal", "Copper", "Black"][j],
    )
    c((3.625, 0.369, z - 0.858), (3.625, 0.415, z - 0.863), 0.015, "Zinc", 12)
part("Stripped", 0.0012)

# Trial bracket on the exposed loom, harness ties and spare ring terminals.
for x in [3.415, 3.929]:
    p = V((x, -0.635, 1.523))
    plaque(p, X, Z, 0.104, 0.113, 0.02, 0.052, "Patch")
    for dx in [-0.023, 0.023]:
        c(p + dx * X - Y * 0.024, p + dx * X - Y * 0.034, 0.012, "Zinc", 6)
    c(p + Z * 0.036, p + Z * 0.065, 0.026, "BrushedMetal")
    c(p + Z * 0.065, p + Z * 0.079, 0.02, "Frame", 6)
for j in range(4):
    p = V((3.427, -0.626, 1.593))
    wire(
        [
            p,
            p + V((0.054 * j, -0.056, 0.102 + 0.028 * j)),
            (3.814, -0.625, 0.047 * j + 1.72),
            (3.891, -0.524, 1.524),
        ],
        0.008,
        ["Copper", "Frame", "Red", "Black"][j],
    )
for j in range(2):
    p = V((3.907 + 0.058 * j, -0.602, 1.393))
    wire(
        [p, p + V((-0.01, -0.069, -0.101)), p + V((0.016, -0.076, -0.171 - j * 0.043))],
        0.004,
        "Teal",
    )
    hoop(p + V((0.016, -0.076, -0.19 - j * 0.043)), X, Z, 0.017, 0.004, "Copper")
part("TrialFit", 0.001)
