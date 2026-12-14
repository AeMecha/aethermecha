# Double-wall kraft traveller. Base sits on Z=0. Crease folds around the X axis.
edge = 0.164
plaque((0, 0, 0.0016), X, Y, 0.328, 0.328, 0.006, 0.0032, "Kraft")
for s in (-1, 1):
    b((s * 0.161, 0, 0.027), (0.006, 0.318, 0.048), "Kraft")
    b((0, s * 0.161, 0.027), (0.318, 0.006, 0.048), "Kraft")
    b((s * 0.1575, 0, 0.025), (0.001, 0.306, 0.043), "Pulp")
    for j in range(5):
        b((s * 0.1645, 0.055 + j * 0.012, 0.025), (0.0006, 0.005, 0.021), "Brick")
    for y in (-1, 1):
        b((s * 0.148, 0.157 * y, 0.027), (0.02, 0.002, 0.04), "Pulp")
        b((s * 0.154, 0.145 * y, 0.024), (0.005, 0.026, 0.033), "Kraft")
for s in (-1, 1):
    b((s * 0.102, -0.164, 0.022), (0.095, 0.001, 0.007), "Brick")
b((0, -0.164, 0.028), (0.055, 0.001, 0.024), "Brick")
letters("06", (0, -0.1641, 0.028), -X, 0.014, 0.021, "Pulp")
for j in range(7):
    a = j * 2.399
    r = 0.132 + rng.random() * 0.01
    c(
        (r * cos(a), r * sin(a), 0.0031),
        (r * cos(a), r * sin(a), 0.00345),
        rng.uniform(0.009, 0.016),
        "Grease",
        18,
    )
# Batch stamp and vents on the base of the overturned carton.
for j in range(29):
    b(
        (0.064 + j * 0.0025, -0.124, -0.00004),
        (0.0008 if j % 3 else 0.0018, 0.018, 0.00008),
        "Brick",
    )
i0 = len(fab.verts)
flat("NIGHT SHIFT    /    06", (0, 0, 0.00022), 0.013, 0.165, "Brick")
remap(i0, lambda x, y, z: (-x, y, -0.16 * z))
part("Carton", 0)
hinge = (0, 0.164, 0.051)
plaque((0, 0, 0.0525), X, Y, 0.328, 0.328, 0.005, 0.003, "Kraft")
plaque((0, 0, 0.0507), X, Y, 0.302, 0.303, 0.008, 0.00055, "Pulp")
for s in (-1, 1):
    b((s * 0.155, 0, 0.041), (0.002, 0.243, 0.019), "Kraft")
    b((s * 0.126, 0, 0.0542), (0.006, 0.289, 0.00045), "Brick")
    for j in range(10):
        b((s * 0.116, 0.125 - j * 0.014, 0.0542), (0.008, 0.005, 0.0005), "Brick")
for s in (-1, 1):
    b((0.087 * s, -0.155, 0.04), (0.062, 0.002, 0.022), "Kraft")
flat("NIGHT SHIFT", (0, 0.05, 0.05455), 0.025, 0.205, "Brick")
flat("S L I C E   W O R K S", (0, 0.016, 0.05455), 0.009, 0.172, "Brick")
flat("06    /    LOCAL   LINE", (0, -0.105, 0.05455), 0.009, 0.146, "Brick")
for r in [0.039, 0.034]:
    hoop((0, -0.043, 0.05455), X, Y, r, 0.00073, "Brick")
for j in range(8):
    a = j * pi / 4
    beam(
        (0, -0.043, 0.05455),
        (0.034 * cos(a), -0.043 + 0.034 * sin(a), 0.05455),
        0.001,
        0.001,
        "Brick",
    )
for j in range(21):
    a = rng.uniform(-1.3, 1.3)
    r = rng.uniform(0.035, 0.11)
    p = V((r * cos(a), r * sin(a), 0.0505))
    rr = rng.uniform(0.009, 0.023)
    fab.loft(
        [
            [
                p + V((rr * cos(a) * (1 + 0.2 * sin(5 * a + j)), rr * sin(a) * 0.82, z))
                for a in [k * tau / 35 for k in range(35)]
            ]
            for z in [-0.00032 - 0.000003 * j, 0]
        ],
        "Grease",
        True,
    )
part("Crease", 0, hinge)


# Sector cross sections. Lift one cut and remove the tip on a later bite.
def disk(p, rx, ry, h, m, w=0.08):
    ph = rng.random() * tau
    fab.loft(
        [
            [
                V(p)
                + V((rx * r * cos(a), ry * r * sin(a), z + h * 0.09 * sin(3 * a + ph)))
                * (1 + w * sin(5 * a + ph))
                for a in [tau * j / 19 for j in range(19)]
            ]
            for z, r in [(0, 0.84), (h * 0.3, 1), (h * 0.85, 0.95), (h, 0.69)]
        ],
        m,
        True,
    )


def pt(a, r, z):
    return V((cos(a) * r, sin(a) * r, z))


def crust(a):
    for j in range(34):
        p = pt(a + rng.uniform(-0.35, 0.35), rng.uniform(0.127, 0.142), 0.0242)
        d = rng.uniform(0.00075, 0.003)
        disk(p, d, d * 0.8, 0.0016, rng.choice(["Char", "Toast", "Dough"]))


def wedge(a, radius=0.004):
    def arc(z, r):
        return [
            pt(
                t,
                r + 0.0013 * sin(12 * t) + 0.00096 * cos(31 * t),
                z + 0.0007 * cos(t * 16) + 0.0005 * sin(t * 49),
            )
            for t in [a - 0.372 + 0.744 * j / 30 for j in range(31)]
        ]

    for m, h0, h1, r in [
        ("Dough", 0.00445, 0.012, 0.141),
        ("Tomato", 0.012, 0.015, 0.131),
        ("Mozza", 0.015, 0.018, 0.128),
    ]:
        fab.loft(
            [
                [pt(a - 0.367, radius, h), *arc(h, r), pt(a + 0.367, radius, h)]
                for h in [h0, h1]
            ],
            m,
            False,
        )
    rows = []
    for j in range(33):
        t = a - 0.379 + 0.758 * j / 32
        r = 0.135 + 0.0018 * sin(34 * t)
        rows.append(
            [
                pt(
                    t,
                    r + 0.012 * cos(q),
                    0.015
                    + (0.010 + 0.0016 * cos(24 * t) + 0.0009 * sin(44 * t)) * sin(q),
                )
                for q in [i * tau / 14 for i in range(14)]
            ]
        )
    fab.loft(rows, "Toast", True)
    crust(a)
    for j in range(33):
        t = a + rng.uniform(-0.335, 0.335)
        r = rng.uniform(max(0.045, radius + 0.002), 0.122)
        d = rng.uniform(0.0015, 0.008)
        disk(
            pt(t, r, 0.0168),
            d,
            d * 0.72,
            0.0027,
            rng.choice(["Butter", "Melt", "Melt", "Toast", "Mozza", "Tomato"]),
        )


def toppings(a, z):
    for i in range(3):
        t = (
            a
            + (0.173 if i == 0 else -0.18 if i == 1 else 0)
            + rng.uniform(-0.035, 0.035)
        )
        r = [0.094, 0.101, 0.059][i] + rng.uniform(-0.003, 0.003)
        p = pt(t, r, z)
        disk(p, 0.0145, 0.0147, 0.0029, "Salami", 0.055)
        for j in range(13):
            d = rng.uniform(0.00045, 0.0011)
            disk(
                p + pt(rng.random() * tau, rng.random() * 0.011, 0.00272),
                d,
                d,
                0.00064,
                rng.choice(["Toast", "RedFat", "Char"]),
            )
    for j in range(5):
        t = a + rng.uniform(-0.27, 0.27)
        p = pt(t, rng.uniform(0.066, 0.115), z + 0.0022)
        if j < 2:
            hoop(p, X, Y, 0.0052, 0.0018, "Olive")
        else:
            pipe(
                [p + pt(0.38 * i + t, 0.008, 0.0003 * sin(i)) for i in range(8)],
                0.0017,
                "Pepper" if j == 3 else "Onion",
                7,
            )


# The four bare wedges stay on the right. One contiguous topping mat sticks, then slides back.
for j in [0, 1, 6, 7]:
    wedge((j + 0.5) * pi / 4)
for j in [2, 3, 4]:
    a = (j + 0.5) * pi / 4
    wedge(a)
    toppings(a, 0.0187)
part("Seven", 0)
a = 5.5 * pi / 4
wedge(a)
toppings(a, 0.0187)
part("Slice", 0)
for j in range(7):
    t = pi * (j - 3) * 0.139
    for k in range(2):
        disk(
            pt(t, 0.056 + 0.039 * k, 0.018),
            0.027,
            0.03,
            0.0036,
            rng.choice(["Melt", "Melt", "Mozza"]),
            0.106,
        )
        for m in range(3):
            p = pt(t + rng.uniform(-0.16, 0.16), rng.uniform(0.027, 0.116), 0.020)
            disk(p, 0.007, 0.005, 0.0022, rng.choice(["Butter", "Toast"]), 0.19)
for j in [0, 1, 6, 7]:
    toppings((j + 0.5) * pi / 4, 0.0206)
for j in range(17):
    p = pt(rng.uniform(-1.17, 1.17), rng.uniform(0.05, 0.093), 0.021)
    wire(
        [p, p + V((-0.012, 0.022, 0.0001)), p + V((-0.019, 0.029, 0.0005))],
        0.0013,
        "Butter",
    )
# Some cured slices tore free with the cheese and show through where
# the soft underside pulled apart. Distinct shadows during the reveal.
for j in range(6):
    p = pt(-0.983 + j * 0.393, 0.09 + 0.014 * cos(5 * j), 0.0161)
    disk(p, 0.012, 0.013, 0.0025, "Salami")
    for k in range(8):
        disk(p + pt(k, 0.008 * cos(k), -0.00024), 0.0009, 0.00095, 0.00058, "RedFat")
for j in range(11):
    a = -1.08 + j * 0.2
    p = pt(a, 0.098, 0.0175)
    wire(
        [
            p,
            p + V((0.004, -0.009, -0.0002)),
            p + V((-0.004, 0.017, -0.0011)),
            p + V((-0.002, 0.032, -0.0013)),
        ],
        0.00092,
        "Butter",
    )
part("Spill", 0)
