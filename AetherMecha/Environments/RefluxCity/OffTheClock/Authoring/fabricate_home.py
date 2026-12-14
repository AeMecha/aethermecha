"""Off the Clock, converted relay workshop. All sizes in metres, Unreal axes."""

import sys, json, random, math
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1] / "NightTransit/Panorama/Authoring/Hush"))
from forge import *

fab.D = root
rng = random.Random(713)
b = block
c = cylinder


def part(name, bevel=0.002, origin=(0, 0, 0)):
    emit(name, bevel, origin)
    fab.modules["SM_RM_" + name]["home_origin"] = origin


def wire(ps, r=0.01, m="Black", n=10):
    # curved conduit around a chain of anchor points
    pts = list(map(V, ps))
    path = [pts[0]]
    for a, p, q in zip(pts, pts[1:], pts[2:]):
        x, y = p.lerp(a, 0.27), p.lerp(q, 0.27)
        for k in range(8):
            t = k / 7
            path.append(x * (1 - t) ** 2 + 2 * t * (1 - t) * p + t * t * y)
    pipe(path + [pts[-1]], r, m, n)


def hoop(o, u, v, r, d, m):
    pipe(
        [V(o) + r * (u * cos(a * tau / 56) + v * sin(a * tau / 56)) for a in range(56)],
        d,
        m,
        10,
        True,
    )


def spindle(o, axis, s, m, n=48):
    u = axis.cross(Y if abs(axis.y) < 0.7 else Z).normalized()
    v = axis.cross(u)
    fab.loft(
        [
            [
                V(o) + axis * l + r * (u * cos(t * tau / n) + v * sin(t * tau / n))
                for t in range(n)
            ]
            for l, r in s
        ],
        m,
        True,
    )


def screen(o, u, w, h, name):
    # Registered, full-face UVs, backing belongs to its own removable housing.
    p = V(o)
    plaque(p, u, Z, w, h, 0.011, 0.002, name)
    part(name, 0, o)
    me = bpy.context.object.data
    # Only the display face samples the image. Keep metric side UVs on the edge.
    for face in me.polygons:
        if len(face.vertices) <= 4:
            continue
        for i in face.loop_indices:
            x, y, z = fab.point(me.vertices[me.loops[i].vertex_index].co)
            me.uv_layers[0].data[i].uv = (0.5 - (x * u.x + y * u.y) / w, 0.5 + z / h)
    loc = bpy.context.object.location.copy()
    bpy.context.object.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(
        filepath=str(root / "Source" / ("SM_RM_" + name + ".fbx")),
        use_selection=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
    )
    bpy.context.object.location = loc


def wallbox(p, u, w, h, m="Hull"):
    p = V(p)
    out = -u.cross(Z)
    w = w / 2
    plaque(p, u, Z, 2 * w, h, 0.028, 0.18, m)
    band(p + out * 0.093, u, Z, w * 2 - 0.03, h - 0.04, 0.02, 0.017, 0.011, "Gasket")
    for i in range(6):
        plaque(
            p + out * 0.105 + Z * (h * 0.24 + 0.019 * i - 0.06) - u * w * 0.26,
            u,
            Z,
            w * 0.88,
            0.011,
            0.004,
            0.012,
            "Black",
        )
    for j, mat in enumerate(["Ember", "Black", "Mint"]):
        c(
            p + out * 0.09 + u * (w * 0.63) + Z * (0.05 * j),
            p + out * 0.11 + u * (w * 0.63) + Z * (0.05 * j),
            0.011,
            mat,
        )
    b(p + out * 0.114 - u * w * 0.53 - Z * h * 0.23, (0.04, 0.04, 0.081), "Black")
    for j in [-1, 0, 1]:
        v = p + u * (j * 0.046)
        wire(
            [
                v,
                v + Z * (h * 0.5 + 0.18),
                v + Z * (h * 0.5 + 0.29) + u * 0.22,
                V((v.x, v.y, 3.15)) + u * 0.22,
            ],
            0.014,
            "Zinc" if j == 0 else "Black",
        )


def linefixture(x, y, z, w):
    b((x, y, z + 0.045), (w + 0.08, 0.24, 0.09), "Steel")
    for j in [-1, 1]:
        b((x, y + 0.064 * j, z), (w, 0.042, 0.023), "Milk")
        b((x + 0.37 * w * j, y, (z + 3.94) * 0.5), (0.015, 0.015, 3.94 - z), "Frame")
    for i in range(6):
        b((x + w * (i / 5 - 0.48), y, z - 0.012), (0.015, 0.241, 0.027), "Frame")


def build():
    # Open east workshop, small airlock off the south wall, rear service lane.
    b((1.3, 1.95, -0.16), (15, 11, 0.20), "Black")
    b((1.3, 1.95, 4.08), (15, 11, 0.30), "Concrete")
    for i in range(-4, 7):
        for j in range(-3, 6):
            b((i * 1.32, j * 1.32, -0.032), (1.312, 1.312, 0.064), "Concrete")
    for y in (-3.12, 6.8):
        b((1.4, y, 2), (16, 0.21, 4.1), "Concrete")
    for x in (-4.15, 7.45):
        b((x, 0.12, 2), (0.24, 6.8, 4.1), "SootBrick")
    for y0, y1 in [(-3, -0.74), (2.84, 3.42)]:
        b((1.60, (y0 + y1) * 0.5, 1.99), (0.23, y1 - y0, 4.0), "SootBrick")
    b((1.61, 1.04, 3.46), (0.29, 3.66, 0.98), "Concrete")
    for s in (-1, 1):
        b((s * 4.58, 3.44, 2), (7.24, 0.23, 4.1), "Concrete")
    b((0, 3.315, 3.269), (2, 0.08, 1.52), "Concrete")
    for s in (-1, 1):
        b((s * 0.938, 3.823, 3.556), (0.065, 0.909, 0.035), "Steel")
        b((s * 0.938, 4.158, 3.713), (0.035, 0.038, 0.371), "Steel")
    for x in [-3.9, -1.11, 1.56, 4.50, 7.19]:
        b((x, 0.18, 3.76), (0.13, 6.36, 0.36), "Steel")
        for z in [3.57, 3.91]:
            b((x, 0.18, z), (0.32, 6.36, 0.046), "Cast")
        for y in [-2.88, 3.19] + ([-0.71, 2.80] if x == 1.56 else []):
            b((x, y, 1.81), (0.24, 0.095, 3.61), "Steel")
            for i in (-1, 1):
                b((x + i * 0.12, y, 1.8), (0.032, 0.29, 3.6), "Cast")
                b((x + i * 0.136, y, 0.3), (0.044, 0.29, 0.56), "Teal")
            b((x, y, 0.062), (0.405, 0.425, 0.121), "Steel")
            for z in [0.19, 0.42, 2.88, 3.42]:
                for s in [-1, 1]:
                    c(
                        (x - 0.167, y + s * 0.09, z),
                        (x - 0.136, y + s * 0.09, z),
                        0.024,
                        "Zinc",
                        6,
                    )
    for z in [2.86, 3.06]:
        b((1.55, 1.05, z), (0.34, 3.62, 0.045), "Cast")
    b((1.55, 1.05, 2.96), (0.135, 3.62, 0.18), "Steel")
    for k in (-1, 1):
        beam(
            (1.56, 1.04 + k * 1.75, 2.28),
            (1.56, 1.04 + k * 1.01, 2.91),
            0.12,
            0.16,
            "Cast",
        )
    part("RelayHall", 0.006)
    for y, z, r, m in [
        (-2.58, 3.15, 0.186, "Cast"),
        (-2.31, 3.2, 0.094, "Zinc"),
        (-2.16, 3.20, 0.057, "Copper"),
        (2.94, 3.15, 0.136, "Teal"),
        (2.71, 3.16, 0.064, "Steel"),
        (0.05, 3.38, 0.075, "Cast"),
    ]:
        c((-4, y, z), (7.4, y, z), r, m, 40)
        for x in [-3.12, -0.5, 1.1, 3.33, 6.2]:
            for d in (-0.03, 0.03):
                c(
                    (x + d - 0.021, y, z),
                    (x + d + 0.021, y, z),
                    r * 1.19,
                    "Steel" if d > 0 else "BrushedMetal",
                    32,
                )
            b((x, y, (z + 3.92) * 0.5), (0.021, 0.026, 3.92 - z), "Steel")
    for x, y in [
        (1.24, -2.63),
        (1.28, -2.39),
        (-3.55, -2.75),
        (7, -2.11),
        (6.73, -2.12),
    ]:
        c((x, y, 0), (x, y, 3.2), 0.097, "Teal", 32)
        for z in [0.35, 2.15, 2.94]:
            flange(x, y, z, 0.099)
    for k in range(6):
        wire(
            [
                (-4, -2.79, 2.76 + k * 0.023),
                (-2.4, -2.73, 2.39 - 0.073 * k),
                (-1.18, -2.72, 2.83),
                (0.34, -2.56, 2.41 + 0.05 * k),
                (1.2, -2.49, 2.74),
                (1.2, -2.5, 0.3),
            ],
            0.011,
            "Black" if k != 4 else "Red",
        )
        wire(
            [
                (1.39, -0.62, 2.86),
                (1.36, 0.45, 2.64 - 0.075 * k),
                (1.37, 1.48, 2.87),
                (1.33, 2.04, 2.81 - 0.023 * k),
                (1.37, 2.67, 2.85),
            ],
            0.012,
        )
    for x, y, z, w in [
        (-1.56, -1.62, 2.91, 1.25),
        (0.35, -1.88, 2.29, 1.15),
        (3.17, 0.21, 2.91, 1.53),
        (5.65, 2.44, 3.09, 1.73),
        (-0.08, 4.53, 3.18, 1.41),
        (6.1, -2.22, 2.46, 1.36),
    ]:
        linefixture(x, y, z, w)
    wallbox((1.37, -1.34, 1.43), Y, 0.48, 0.83)
    wallbox((1.379, -1.84, 1.68), Y, 0.37, 0.55, "Spare")
    wallbox((3.36, 3.18, 1.63), -X, 0.6, 0.9)
    # Return plenum with recessed vanes and joints
    for x, w in [(-2.18, 2.20), (0, 1.83), (3.7, 2.38), (6, 1.92)]:
        b((x, -2.84, 2.38), (w, 0.28, 0.54), "Frame")
        for k in range(14):
            b(
                (x, -2.674, 2.19 + 0.032 * k),
                (w - 0.11, 0.072, 0.013),
                "Steel" if k % 5 else "Cast",
            )
        for s in [-1, 1]:
            b((x + s * (w / 2 - 0.04), -2.72, 2.4), (0.054, 0.23, 0.63), "Cast")
    part("Riser", 0.003)
    for s in [-1, 1]:
        for i in range(4):
            b(
                (s * (0.895 + i * 0.073), 3.33, 1.23),
                (0.073, 0.5 - 0.057 * i, 2.52),
                ["Black", "Steel", "Cast", "Frame"][i],
            )
        b((s * 0.89, 3.03, 1.25), (0.049, 0.032, 2.36), "Zinc")
        for z in [0.32, 2.24]:
            b((s * 0.95, 3.0, z), (0.16, 0.12, 0.38), "Ochre")
            for j in range(3):
                beam(
                    (s * 0.89, 2.93, z - 0.15 + j * 0.114),
                    (s * 1.015, 2.93, z - 0.06 + j * 0.114),
                    0.059,
                    0.019,
                    "Black",
                )
        for j in range(10):
            c(
                (s * 1.12, 3.12, 0.15 + 0.24 * j),
                (s * 1.12, 3.08, 0.15 + 0.24 * j),
                0.024,
                "Zinc",
                6,
            )
        for z in (1.6, 2.0):
            b((s * 0.975, 3.06, z), (0.029, 0.035, 0.22), "Mint")
    b((0, 3.30, 2.58), (2.43, 0.6, 0.36), "Steel")
    b((0, 2.97, 2.58), (2.19, 0.096, 0.286), "Teal")
    # Stencils are emitted separately to preserve their outlines.
    b((0, 3.12, 2.39), (1.63, 0.12, 0.03), "Milk")
    for j in range(7):
        b(
            (0, 3.13 + j * 0.088, 0.01),
            (1.84, 0.07, 0.021),
            "Cast" if j % 2 else "Steel",
        )
    # Retracted shutter, separate object with local pivot.
    part("Threshold", 0.004)
    # Upper slats turn onto the overhead return inside the lintel.
    for j in range(15):
        if j >= 10:
            b((0, 3.401 + 0.149 * (j - 9), 3.616), (1.85, 0.147, 0.132), "Frame")
            continue
        z = 2.238 + 0.149 * j
        b((0, 3.4, z), (1.85, 0.132, 0.147), "Frame")
        b((0, 3.321, z - 0.024), (1.81, 0.037, 0.078), "Steel")
    b((0, 3.401, 2.16), (1.85, 0.18, 0.052), "Black")
    part("Shutter", 0.004, (0, 3.4, 2.158))
    for z, r, m in [
        (2.67, 0.25, "Teal"),
        (2.23, 0.108, "Zinc"),
        (0.41, 0.082, "Steel"),
        (0.18, 0.069, "Copper"),
    ]:
        c((-5, 6.21, z), (8, 6.21, z), r, m, 32)
        for x in [-3, -1.7, 0.82, 2.4, 4.55, 6.88]:
            c((x - 0.052, 6.21, z), (x + 0.052, 6.21, z), r * 1.19, "Cast", 32)
            b((x, 6.43, z), (0.072, 0.56, 0.064), "Steel")
    for x in [-3.25, -1.63, 1.23, 3.76, 6.48]:
        b((x, 6.08, 1.94), (0.35, 0.39, 4), "Steel")
        for i in (-1, 1):
            b((x + i * 0.154, 6.17, 1.96), (0.065, 0.64, 3.94), "Cast")
        b((x, 5.872, 1.4), (0.18, 0.075, 0.92), "Black")
        b((x, 5.82, 1.4), (0.045, 0.031, 0.78), "Milk" if x != 1.23 else "Stop")
        beam((x, 5.99, 2.52), (x, 5.0, 3.99), 0.136, 0.18, "Steel")
        for j in range(6):
            b(
                (x + 0.54 + j * 0.30, 6.55, 1.27),
                (0.29, 0.11, 1.45),
                "Frame" if j % 3 else "Steel",
            )
        for j in range(3):
            wire(
                [
                    (x, 5.95, 3.44),
                    (x + 0.84, 5.99, 2.89 - 0.19 * j),
                    (x + 2.3, 5.99, 3.45),
                ],
                0.021,
            )
    b((-0.09, 6.432, 1.36), (1.186, 0.117, 1.168), "Bottle")
    band((-0.09, 6.363, 1.36), X, Z, 1.144, 1.134, 0.041, 0.025, 0.014, "Zinc")
    for y in [4.04, 5.56]:
        b((1.4, y, 0.006), (11.6, 0.05, 0.012), "Ochre")
    for i in range(16):
        x = 2.35 + i * 0.295
        b((x, 4.83, 3.76), (0.066, 3.42, 0.26), "Cast")
    wallbox((1.29, 3.21, 1.36), -X, 0.32, 0.48)
    part("Landing", 0.003)


build()


def pad(o, u, v, w, h, d, m, trim="Welt", soft=0.012):
    # Crown, rolled edge, worn seam. Local axis u cross v points out of cushion.
    p = V(o)
    z = u.cross(v)

    def arc(a):
        return copysign(abs(a) ** 0.54, a)

    outline = [
        (w * 0.5 * arc(cos(i * tau / 72)), h * 0.5 * arc(sin(i * tau / 72)))
        for i in range(72)
    ]

    def at(x, y, k, h):
        dr = soft * (
            0.28 * sin(25 * x + 3 * y)
            + 0.18 * sin(28 * y - 3 * x)
            + 0.43 * sin(11 * y - 10 * x)
        )
        return p + u * x * k + v * y * k + z * (h * d + dr * k * k)

    fab.loft(
        [
            [at(a, j, k, h) for a, j in outline]
            for k, h in [
                (0.58, -0.49),
                (0.88, -0.44),
                (0.98, -0.29),
                (1, 0),
                (0.975, 0.29),
                (0.92, 0.385),
                (0.77, 0.464),
                (0.42, 0.498),
                (0.08, 0.504),
            ]
        ],
        m,
        True,
    )
    pipe([at(a, j, 0.998, 0.035) for a, j in outline], 0.005, trim, 8, True)


def cup(o, m):
    p = V(o)
    spindle(
        p,
        Z,
        [
            (0, 0.038),
            (0.012, 0.04),
            (0.109, 0.046),
            (0.116, 0.045),
            (0.116, 0.039),
            (0.106, 0.038),
            (0.016, 0.033),
        ],
        m,
    )
    hoop(p + Z * 0.11, X, Y, 0.043, 0.003, "Zinc")
    pipe(
        [
            p
            + X * (0.039 + 0.034 * sin(t * pi / 18))
            + Z * (0.056 + 0.036 * cos(t * pi / 18))
            for t in range(19)
        ],
        0.008,
        m,
        12,
    )
    c(p + Z * 0.067, p + Z * 0.068, 0.037, "Wool")


def living():
    # Transverse ribs of a rail bench under two patched seat cushions.
    x = -1.82
    b((x, -2.15, 0.235), (2.37, 0.88, 0.19), "Welt")
    b((x, -2.51, 0.59), (2.4, 0.22, 0.81), "Wool")
    for s in [-1, 1]:
        for a in [-2.45, -1.83]:
            c((x + s, a, 0), (x + s, a, 0.21), 0.048, "Steel")
        pad((x + s * 0.50, -2.039, 0.4), X, Y, 0.99, 0.79, 0.24, "Wool", soft=0.019)
        pad(
            (x + s * 0.50, -2.36, 0.746),
            -X,
            V((0, -0.18, 0.984)),
            1.02,
            0.71,
            0.255,
            "Wool",
            soft=0.03,
        )
        pad((x + s * 1.113, -2.09, 0.53), Y, Z, 0.97, 0.54, 0.258, "Wool")
    pad(
        (-2.50, -2.11, 0.72),
        V((-0.91, 0.05, -0.36)),
        V((-0.35, -0.3, 0.91)),
        0.59,
        0.52,
        0.18,
        "Cloth",
        "Twine",
        0.037,
    )
    pad(
        (-1.12, -2.13, 0.715),
        V((-0.82, -0.47, 0.3)),
        V((0.35, -0.21, 0.915)),
        0.48,
        0.41,
        0.156,
        "Twine",
        "Welt",
        0.022,
    )
    # Throw follows the upright, folds at the seat, then hangs over the edge.
    rows = []
    for y, z in [
        (-2.63, 0.87),
        (-2.61, 1.04),
        (-2.49, 1.09),
        (-2.36, 1.115),
        (-2.29, 1.08),
        (-2.24, 1.01),
        (-2.205, 0.84),
        (-2.17, 0.68),
        (-2.13, 0.578),
        (-2.06, 0.55),
        (-1.9, 0.54),
        (-1.75, 0.539),
        (-1.68, 0.516),
        (-1.63, 0.47),
        (-1.624, 0.36),
        (-1.66, 0.288),
        (-1.68, 0.18),
    ]:
        rows.append(
            [
                (
                    -1.72 + 0.286 * a + 0.087 * sin(4 * y),
                    y + 0.022 * sin(12 * a + z),
                    z
                    + 0.014 * sin(13 * a + 4 * y)
                    + 0.008 * cos(26 * a)
                    + 0.02 * a * a,
                )
                for a in [i / 25 - 1 for i in range(51)]
            ]
        )
    for i in range(len(rows) - 1):
        for j in range(50):
            l = len(fab.verts)
            fab.verts.extend(
                fab.point(rows[i + a][j + t])
                for a, t in [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
            fab.face(
                [l, l + 1, l + 2, l + 3],
                "Twine" if i in [13, 15] or j in [1, 4, 45, 48] else "Cloth",
                True,
            )
    for a, y, z in rows[-1]:
        c(
            (a, y, z),
            (a + 0.003, y - 0.016, z - rng.uniform(0.045, 0.08)),
            0.003,
            "Twine",
            6,
        )
    part("RailSofa", 0)
    plaque((-1.85, -1.03, 0.365), X, Y, 1.38, 0.67, 0.058, 0.06, "Timber")
    for s in [-1, 1]:
        for y in [-1.26, -0.81]:
            c((-1.85 + s * 0.573, y, 0), (-1.85 + s * 0.57, y, 0.36), 0.027, "Frame")
    plaque((-1.85, -1.03, 0.102), X, Y, 1.25, 0.58, 0.046, 0.036, "Teal")
    for i in range(5):
        b(
            (-2.13, -0.99, 0.138 + 0.033 * i),
            (0.32, 0.247, 0.03),
            "Porcelain" if i % 2 else "Wool",
        )
    cup((-2.3, -0.96, 0.396), "Porcelain")
    cup((-1.58, -1.14, 0.396), "Red")
    plaque((-1.84, -1.02, 0.401), X, Y, 0.309, 0.192, 0.016, 0.011, "Porcelain")
    for i in range(3):
        b(
            (-1.933, -0.981 - i * 0.029, 0.408),
            (0.084 - 0.011 * i, 0.005, 0.002),
            "Frame",
        )
    c((-1.94, -1.13, 0.417), (-1.688, -1.058, 0.417), 0.005, "Red")
    for i in range(2):
        spindle(
            (-2.16, -1.22, 0.396 + 0.099 * i),
            Z,
            [(0, 0.053), (0.09, 0.071), (0.097, 0.072)],
            "Spare",
        )
        hoop((-2.16, -1.22, 0.484 + 0.099 * i), X, Y, 0.071, 0.004, "Red")
    b((-1.4, -0.86, 0.415), (0.115, 0.145, 0.037), "Frame")
    for i in range(4):
        b(
            (-1.4, -0.89 + i * 0.015, 0.436),
            (0.079, 0.006, 0.004),
            "Mint" if i == 2 else "Cast",
        )
    part("Supper", 0.001)
    # Books, bins, patch leads and a service receiver. Back wall storage.
    for x in [-3.16, -2.28, -1.44, -0.69]:
        b((x, -2.924, 1.512), (0.04, 0.064, 1.08), "Steel")
        for z in [1.22, 1.69]:
            beam((x, -2.87, z - 0.18), (x, -2.6, z - 0.025), 0.024, 0.028, "Steel")
    for z in [1.22, 1.69]:
        b((-1.94, -2.779, z), (2.75, 0.333, 0.038), "Timber")
        x = -3.21
        for j in range(10 if z < 1.6 else 21):
            w = rng.uniform(0.029, 0.071)
            h = rng.uniform(0.185, 0.298)
            y = rng.uniform(-2.80, -2.74)
            b(
                (x, y, z + 0.021 + h * 0.5),
                (w, 0.203, h),
                rng.choice(["Hull", "Teal", "Red", "Wool", "Ochre", "Bottle", "Spare"]),
            )
            for q in [h - 0.041, 0.037]:
                b((x, y + 0.102, z + 0.022 + q), (w * 0.7, 0.003, 0.011), "Porcelain")
            x += w + 0.004
        for i in range(2):
            b(
                (-0.97 - 0.449 * i, -2.766, z + 0.125),
                (0.422, 0.28, 0.207),
                "Spare" if i else "Lacquer",
            )
            b((-0.97 - 0.449 * i, -2.618, z + 0.125), (0.219, 0.023, 0.112), "Frame")
            b((-0.97 - 0.449 * i, -2.603, z + 0.14), (0.118, 0.009, 0.025), "Zinc")
    b((-2.26, -2.76, 1.393), (0.62, 0.268, 0.295), "Steel")
    for x in [-2.46, -2.05]:
        for r, m in [(0.088, "Black"), (0.026, "Zinc")]:
            c((x, -2.64, 1.402), (x, -2.59 + r * 0.15, 1.402), r, m, 32)
        hoop((x, -2.58, 1.402), X, Z, 0.092, 0.005, "Zinc")
    b((-2.26, -2.613, 1.437), (0.152, 0.032, 0.061), "Frit")
    for j in range(7):
        b(
            (-2.32 + 0.019 * j, -2.594, 1.44),
            (0.008, 0.004, 0.013 if j != 5 else 0.033),
            "Ember",
        )
    c((-2.33, -2.612, 1.315), (-2.33, -2.572, 1.315), 0.026, "Zinc")
    for i in range(4):
        wire(
            [
                (-2.01, -2.72, 1.44),
                (-1.93, -2.55, 1.39),
                (-1.84, -2.42, 1.13 - 0.037 * i),
                (-1.69, -2.64, 1.32),
            ],
            0.008,
        )
    part("HomeLibrary", 0.002)
    # Jay's salvaged drafting desk and vented remote service console.
    b((0.22, -1.473, 0.74), (1.51, 0.829, 0.062), "Timber")
    for x in [-0.446, 0.9]:
        for y in [-1.81, -1.14]:
            b((x, y, 0.361), (0.056, 0.056, 0.718), "Steel")
            b((x, y, 0.034), (0.096, 0.096, 0.06), "Black")
        b((x, -1.48, 0.678), (0.074, 0.75, 0.071), "Teal")
    b((0.22, -1.79, 0.52), (1.37, 0.069, 0.322), "Frame")
    b((0.209, -1.649, 0.803), (0.54, 0.316, 0.047), "Black")
    b((0.209, -1.714, 0.985), (0.121, 0.106, 0.343), "Cast")
    plaque((0.2, -1.693, 1.174), -X, Z, 0.976, 0.536, 0.051, 0.22, "Teal")
    band((0.2, -1.566, 1.174), -X, Z, 0.955, 0.524, 0.039, 0.051, 0.028, "Cast")
    band((0.2, -1.549, 1.174), -X, Z, 0.896, 0.473, 0.023, 0.023, 0.016, "Black")
    for i in range(11):
        b((-0.29, -1.77 + i * 0.015, 1.23), (0.009, 0.008, 0.227), "Black")
    for i in range(6):
        b(
            (0.551 - i * 0.037, -1.526, 0.93),
            (0.024, 0.019, 0.009),
            "Mint" if i == 0 else "Zinc",
        )
    for side in [-1, 1]:
        x = 0.2 + 0.574 * side
        b((x, -1.673, 0.952), (0.164, 0.204, 0.35), "Hull")
        for z in [0.878, 1.034]:
            c((x, -1.577, z), (x, -1.55, z), 0.059, "Black", 32)
            hoop((x, -1.542, z), X, Z, 0.055, 0.005, "Zinc")
    plaque((0.194, -1.246, 0.794), X, Y, 0.599, 0.178, 0.02, 0.043, "Frame")
    for i in range(5):
        for j in range(18):
            if not (i == 4 and 4 <= j < 10):
                b(
                    (-0.086 + j * 0.032, -1.31 + i * 0.032, 0.826),
                    (0.028, 0.025, 0.017),
                    "Spare" if 1 <= i <= 3 and j < 14 else "Zinc" if j % 3 else "Black",
                )
    b((0.122, -1.182, 0.826), (0.188, 0.024, 0.016), "Ochre")
    b((0.621, -1.24, 0.796), (0.146, 0.196, 0.052), "Frame")
    spindle(
        (0.622, -1.247, 0.82),
        Z,
        [(0, 0.045), (0.018, 0.046), (0.033, 0.03), (0.039, 0.012)],
        "Red",
    )
    cup((-0.362, -1.282, 0.772), "Hull")
    for j in range(6):
        wire(
            [
                (-0.05, -1.69, 1.06),
                (-0.34, -1.91, 0.87),
                (-0.57 - 0.036 * j, -1.907, 0.61),
                (-0.42, -1.79, 0.12),
                (0.75, -1.97, 0.049),
                (1.28, -1.83, 0.3 + j * 0.16),
            ],
            0.008,
            "Black" if j % 2 else "Copper",
        )
    part("RubyDesk", 0.0015)
    screen((0.2, -1.538, 1.174), -X, 0.871, 0.451, "Console")


living()
for script in ("fixtures.py", "garage.py", "finish_blend.py"):
    if (root / script).exists():
        exec(compile((root / script).read_text(), str(root / script), "exec"))
