"""Keep the carton hinge, sector cuts and plate datum. Two peel lobes and a torn eighth."""

from pathlib import Path

common = Path(__file__).resolve().parents[1] / "Contacts"
exec((common / "fabricate.py").read_text().split("for script in [")[0])
pastry = (common / "supper.py").read_text()
utility = pastry[pastry.index("def disk") : pastry.index("# The four bare")]
utility = (
    utility.replace(
        "0.012 * cos(q)", "(.0116+.0011*sin(t*44)+.00072*sin(t*103))*cos(q)"
    )
    .replace("tau / 14 for i in range(14)", "tau / 22 for i in range(22)")
    .replace("range(33)", "range(49)")
    .replace("0.758 * j / 32", "0.758 * j / 48")
)
utility = utility.replace(
    "pt(a - 0.367, radius, h), *arc(h, r), pt(a + 0.367, radius, h)",
    "*arc(h,r),*[pt(a+.367-.734*j/20,radius+(.009*sin(j*pi/20)+.0011*sin(j*3) if radius>.01 else 0),h) for j in range(21)]",
)
utility = utility.replace("0.0145, 0.0147, 0.0029", "0.0155, 0.0147, 0.0032")
exec(utility)


def bubbles(a, lo=0.016):
    # Caramelised blisters, tiny pools of oil, uneven exposed sauce.
    for j in range(62):
        r = rng.uniform(lo, 0.122)
        theta = a + rng.uniform(-0.31, 0.31)
        d = rng.uniform(0.0009, min(0.006, r * 0.095))
        p = pt(theta, r, 0.01785)
        disk(
            p,
            d,
            d * rng.uniform(0.64, 1.13),
            rng.uniform(0.0006, 0.0019),
            rng.choice(["Melt", "AmberOil", "Melt", "Butter", "Mozza", "Butter"]),
            0.18,
        )
        if j % 5 == 0:
            disk(
                p + Z * 0.00118,
                d * 0.62,
                d * 0.48,
                0.001,
                "Char" if j % 30 == 0 else "Toast",
                0.12,
            )
    for j in range(49):
        theta = a + rng.uniform(-0.36, 0.36)
        r = rng.uniform(0.127, 0.142)
        h = 0.015 + (
            0.01 + 0.0016 * cos(24 * theta) + 0.0009 * sin(44 * theta)
        ) * math.sqrt(
            max(0, 1 - ((r - 0.135 - 0.0018 * sin(34 * theta)) / 0.0118) ** 2)
        )
        d = rng.uniform(0.00085, 0.0039)
        disk(
            pt(theta, r, h - 0.00046),
            d,
            d * 0.79,
            d * 0.52,
            rng.choice(["Dough", "Toast", "Char", "Crumb", "Toast"]),
            0.25,
        )


for j in range(8):
    if j == 5:
        continue
    a = (j + 0.5) * pi / 4
    wedge(a)
    bubbles(a)
    if 2 <= j <= 4:
        toppings(a, 0.0185)
part("Stonebaked", 0)
a = 5.5 * pi / 4
state = rng.getstate()
for bite in [False, True]:
    rng.setstate(state)
    wedge(a, 0.031 if bite else 0.004)
    bubbles(a, 0.043 if bite else 0.016)
    toppings(a, 0.0185)
    if bite:
        for j in range(22):
            ang = j * pi / 21
            disk(
                pt(a + 0.34 * cos(ang), 0.032 + 0.009 * sin(ang), 0.010),
                0.0016,
                0.0017,
                0.0025,
                "Crumb",
            )
    part("Bitten" if bite else "Eighth", 0)
for side in (-1, 1):
    # Half a curved, puckered cheese sheet, with lobes and little folded strands
    # touching the inner face of the lid. Tear on either side of the centre seam.
    rows = []
    for j in range(71):
        q = j / 70
        theta = side * (0.017 + 1.48 * q)
        r = 0.116 + 0.005 * cos(29 * q) + 0.004 * sin(47 * q)
        inner = 0.011 + 0.007 * sin(4 * q) ** 2
        pts = []
        for i in range(28):
            v = i / 27
            h = (
                0.0205
                + 0.0012 * sin(34 * q + 13 * v)
                + 0.0013 * cos(31 * v - 6 * q)
                + 0.00049 * sin(127 * q)
            )
            pts.append(pt(theta, inner + v * (r - inner), h))
        rows.append(pts + [p - Z * 0.0039 for p in reversed(pts)])
    fab.loft(rows, "Melt", True)
    for j in range(51):
        theta = side * rng.uniform(0.1, 1.4)
        p = pt(theta, rng.uniform(0.027, 0.106), 0.0199)
        disk(
            p,
            0.0058,
            0.006,
            0.0023,
            rng.choice(["Butter", "Toast", "AmberOil", "Mozza"]),
            0.26,
        )
    for j in range(7):
        theta = side * (0.16 + 0.19 * j)
        p = pt(theta, 0.096 + 0.008 * sin(6 * j), 0.019)
        wire(
            [
                p,
                p + V((0.012, 0.004 * side, 0.003)),
                p + V((0.018, 0.011 * side, 0.0004)),
                p + V((0.025, 0.022 * side, -0.002)),
            ],
            0.0015,
            "Butter",
        )
    for j in [0, 1]:
        toppings(side * (j + 0.5) * pi / 4, 0.021)
    for j in range(3):
        p = pt(side * (0.29 + j * 0.395), 0.091 + 0.008 * sin(j), 0.0141)
        disk(p, 0.013, 0.015, 0.004, "Salami")
        for k in range(10):
            disk(p + pt(k, 0.008 * cos(k), -0.00034), 0.001, 0.001, 0.0008, "RedFat")
    part("Stretch" if side == 1 else "Peel", 0)
(root / "Bake.json").write_text(json.dumps(fab.modules, indent=2))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Traveller.blend"), compress=True)
