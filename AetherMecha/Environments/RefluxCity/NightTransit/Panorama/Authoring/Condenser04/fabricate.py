"""Condenser 04 retrofit, in local metres. Fabricated members retain their assembly interfaces."""

from pathlib import Path
from math import sin, cos, pi, tau
import bpy, bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bmesh.new()
slots = [
    "Enamel",
    "Repair",
    "Flashing",
    "Cast",
    "Gasket",
    "Zinc",
    "Copper",
    "Pane",
    "ColdGlass",
    "WarmGlass",
    "Ceramic",
    "Legend",
    "Ochre",
]


def p(t):
    return Vector((t[0], -t[1], t[2]))


def block(center, size, material, bevel=0.018, angle=0):
    vs = bmesh.ops.create_cube(mesh, size=1)["verts"]
    a = angle * pi / 180
    for v in vs:
        x, y, z = (s * k for s, k in zip(size, v.co))
        v.co = p(
            (center[0] + x, center[1] + y * cos(a) - z * sin(a), center[2] + y * sin(a) + z * cos(a))
        )
    fs = {f for v in vs for f in v.link_faces}
    bmesh.ops.reverse_faces(mesh, faces=list(fs))
    for f in fs:
        f.material_index = slots.index(material)
    if bevel:
        es = {e for f in fs for e in f.edges}
        bmesh.ops.bevel(
            mesh,
            geom=list(es),
            offset=min(bevel, min(size) * 0.21),
            segments=2,
            affect="EDGES",
            material=slots.index(material),
        )


def member(a, b, width, depth, mat):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    cross = axis.cross(Vector((0, 1, 0)))
    if cross.length < 0.01:
        cross = axis.cross(Vector((0, 0, 1)))
    r = cross.normalized() * (width / 2)
    s = axis.cross(r).normalized() * depth / 2
    loft(
        [[tuple(q + r * u + s * v) for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for q in (a, b)],
        mat,
    )


def loft(rows, material, smooth=False, cap=True):
    rings = [[mesh.verts.new(p(v)) for v in row] for row in rows]
    faces = []
    for a, b in zip(rings, rings[1:]):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            f = mesh.faces.new([a[j], a[k], b[k], b[j]])
            f.smooth = smooth
            faces.append(f)
    if cap:
        faces.extend([mesh.faces.new(rings[0][::-1]), mesh.faces.new(rings[-1])])
    for f in faces:
        f.material_index = slots.index(material)
    return faces


def pipe(points, radii, mat, n=32):
    pts = list(map(Vector, points))
    rings = []
    prev = None
    for i, c in enumerate(pts):
        axis = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
        side = (
            (prev - axis * axis.dot(prev)).normalized()
            if prev is not None
            else axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.95 else (1, 0, 0))).normalized()
        )
        up = axis.cross(side)
        prev = side
        r = radii if isinstance(radii, (float, int)) else radii[i]
        rings.append([c + r * (side * cos(tau * j / n) + up * sin(tau * j / n)) for j in range(n)])
    loft(rings, mat, n > 8)


def face_rect(x, y, z, w, h, mat):
    # Thin steel-backed plates with exact front UVs.
    vs = [
        (x - w / 2, y, z - h / 2),
        (x + w / 2, y, z - h / 2),
        (x + w / 2, y, z + h / 2),
        (x - w / 2, y, z + h / 2),
    ]
    f = mesh.faces.new([mesh.verts.new(p(a)) for a in vs][::-1])
    f.material_index = slots.index(mat)


def flange_y(x, y, z, r, t=0.09):
    # Open ring lathed from a folded collar, exposing the fan throat.
    profile = [(y + t, r + 0.09), (y - t, r + 0.09), (y - t, r - 0.06), (y + t, r - 0.06)]
    rows = [
        [(x + rr * cos(j * tau / 64), yy, z + rr * sin(j * tau / 64)) for j in range(64)]
        for yy, rr in profile + [profile[0]]
    ]
    loft(rows, "Zinc", False, False)
    for j in range(12):
        a = (j + 0.5) * tau / 12
        xx = x + r * cos(a)
        zz = z + r * sin(a)
        pipe([(xx, y - t - 0.045, zz), (xx, y - t, zz)], 0.044, "Cast", 6)


# New glazed north-light strip built onto two existing roof openings. An opaque back and
# baffled interior give the glass depth at the three-quarter camera angle.
for ix, (x, w) in enumerate([(-4.6, 8.25), (4.2, 8.25)]):
    front, back = -2.9, 2.16
    lo, hi = 10.0, 14.5 - 0.32 * ix
    block((x, front + 0.14, (lo + hi) / 2), (w, 0.32, hi - lo), "Cast")
    for j in range(7):
        xx = x - w / 2 + (j + 0.5) * w / 7
        cw = w / 7 - 0.095
        block(
            (xx, front - 0.047, hi - 1.33),
            (cw, 0.055, 2.33),
            "WarmGlass" if (ix == 0 and j < 5) else "ColdGlass",
            0.007,
        )
        for zz in (hi - 2.45, hi - 1.05, hi - 0.22):
            block((xx, front - 0.17, zz), (cw + 0.07, 0.18, 0.055), "Zinc", 0.008)
        block((xx - cw / 2, front - 0.18, hi - 1.34), (0.072, 0.20, 2.45), "Enamel", 0.007)
        block((xx + cw / 2, front - 0.10, hi - 1.34), (0.044, 0.065, 2.40), "Gasket", 0.006)
        if j in (0, 4):
            member(
                (xx - cw * 0.46, front - 0.25, hi - 2.44),
                (xx + cw * 0.46, front - 0.25, hi - 0.24),
                0.064,
                0.08,
                "Enamel",
            )
    for side in (-1, 1):
        xx = x + side * (w / 2 - 0.06)
        rows = [
            [(xx + s, front, lo), (xx + s, back, lo), (xx + s, back, hi - 1.6), (xx + s, front, hi)]
            for s in (-0.06, 0.06)
        ]
        loft(rows, "Enamel")
    block((x, (back + front) / 2, hi - 0.76), (w + 0.37, 5.56, 0.16), "Flashing", 0.035, -17.5)
    for xx in [x - w / 2 + 0.04, x, x + w / 2 - 0.04]:
        member((xx, front - 0.17, hi + 0.125), (xx, back + 0.16, hi - 1.55), 0.075, 0.095, "Zinc")
    block((x, front - 0.23, hi + 0.015), (w + 0.36, 0.30, 0.19), "Repair")
    block((x, front - 0.26, hi - 2.70), (w + 0.2, 0.49, 0.19), "Flashing")
    block((x, front - 0.48, hi - 2.63), (w + 0.22, 0.075, 0.25), "Enamel")
    for j in range(5):
        block((x + (j - 2) * 1.91, front - 0.31, hi - 2.792), (0.11, 0.58, 0.085), "Zinc")
# West centrifugal fan. Internal wheel vanes sit behind three concentric wire guards;
# the cutoff and top outlet feed a radius elbow into the retained cylinder.
x, y, z = -12.05, -1.72, 14.48
for xx in (x - 1.28, x + 1.28):
    for yy in (y + 0.3, y + 1.87):
        block((xx, yy, 11.45), (0.84, 0.87, 1.35), "Cast")
        block((xx, yy, 12.18), (0.72, 0.79, 0.18), "Gasket")
    block((xx, y + 1.05, 12.39), (0.46, 2.85, 0.24), "Cast")
    for off in (-0.13, 0.13):
        pipe([(xx + off, y - 0.25, 12.49), (xx + off, y - 0.25, 12.57)], 0.06, "Zinc", 6)
for h in (-1, 1):
    member((x + h * 1.36, y + 0.48, 12.49), (x + h * 1.11, y + 0.48, z - 0.62), 0.24, 0.29, "Enamel")
profile = []
for j in range(129):
    a = tau * j / 128
    r = 1.57 + 0.72 * j / 128
    profile.append((x + r * sin(a), z + r * cos(a)))
# extruded spiral cheeks closed by tongue, with open iris modeled in front
shell = loft([[(xx, yy, zz) for xx, zz in profile] for yy in (y, y + 1.92)], "Enamel")
for f in shell[:-3]:
    f.smooth = True
# Rolled perimeter seam and replaceable scroll cheek, secured from the front.
for offset in (-0.016, 1.84):
    pipe([(px, y + offset, pz) for px, pz in profile], 0.037, "Cast", 10)
for j in range(27, 126, 6):
    a = tau * j / 128
    r = 1.47 + 0.72 * j / 128
    px, pz = x + r * sin(a), z + r * cos(a)
    pipe([(px, y - 0.015, pz), (px, y + 0.014, pz)], 0.058, "Gasket", 12)
    pipe([(px, y - 0.05, pz), (px, y - 0.012, pz)], 0.037, "Zinc", 6)
for off in (0.085, 1.74):
    for j in (48, 78, 94, 111):
        a = tau * j / 128
        r = 1.57 + 0.72 * j / 128
        member(
            (x + (r - 0.015) * sin(a), y + off, z + (r - 0.015) * cos(a)),
            (x + (r + 0.075) * sin(a), y + off, z + (r + 0.075) * cos(a)),
            0.12,
            0.14,
            "Cast",
        )
pipe([(x, y - 0.28, z), (x, y - 0.01, z)], 1.55, "Cast", 64)
pipe([(x, y - 0.34, z), (x, y - 0.27, z)], 1.41, "Gasket", 64)
flange_y(x, y - 0.37, z, 1.49)
housing = mesh
mesh = bmesh.new()
for j in range(14):
    a = j * tau / 14
    outline = [(0.25, a), (0.45, a + 0.33), (1.33, a + 0.50), (1.16, a + 0.69), (0.32, a + 0.47)]
    loft(
        [[(x + r * cos(o), yy, z + r * sin(o)) for r, o in outline] for yy in (y - 0.40, y - 0.46)],
        "Flashing",
    )
pipe([(x, y - 0.55, z), (x, y - 0.40, z)], 0.285, "Zinc")
wheel = mesh
mesh = housing
for rad in (0.57, 0.94, 1.28):
    points = [(x + rad * cos(tau * j / 64), y - 0.57, z + rad * sin(tau * j / 64)) for j in range(65)]
    pipe(points, 0.019, "Cast", 8)
for j in range(6):
    a = j * tau / 6
    member(
        (x + 0.24 * cos(a), y - 0.57, z + 0.24 * sin(a)),
        (x + 1.5 * cos(a), y - 0.57, z + 1.5 * sin(a)),
        0.047,
        0.047,
        "Cast",
    )
block((x + 1.14, y + 0.95, z + 1.95), (1.86, 1.84, 1.28), "Enamel", 0.1)
block((x + 1.14, y + 0.95, z + 2.51), (2.01, 2.0, 0.18), "Zinc")
block((x + 1.14, y + 0.95, z + 2.72), (1.7, 1.69, 0.32), "Gasket", 0.06)
# Flanged gores of a 90 degree discharge elbow and horizontal header into flue.
xx = x + 1.14
yy = y + 0.95
zz = z + 2.90
R = 1.72
bend = [(xx, yy + R * (1 - cos(t)), zz + R * sin(t)) for t in [i * pi / 2 / 16 for i in range(17)]]
route = bend + [(xx, 5, zz + R), (xx, 8.95, zz + R), (x - 0.05, 10.5, zz + R)]
pipe(route, 0.85, "Flashing", 56)
for idx in (1, 5, 9, 13, 15):
    q = Vector(bend[idx])
    a = (Vector(bend[idx + 1]) - Vector(bend[idx - 1])).normalized()
    pipe([q - a * 0.055, q + a * 0.055], 0.895, "Cast", 48)
for k in (2.6, 5.1, 7.72):
    pipe([(xx, k - 0.072, zz + R), (xx, k + 0.072, zz + R)], 0.935, "Zinc", 48)


# A removable belt guard bridges the exposed motor shaft and the axial pulley.
def belt(xa, xb, za, zb, ra, rb, y0, depth, mat):
    from math import atan2

    tilt = atan2(zb - za, xb - xa)
    outline = [
        (xb + rb * cos(tilt - pi / 2 + j * pi / 20), zb + rb * sin(tilt - pi / 2 + j * pi / 20))
        for j in range(21)
    ]
    outline.extend(
        [
            (xa + ra * cos(tilt + pi / 2 + j * pi / 20), za + ra * sin(tilt + pi / 2 + j * pi / 20))
            for j in range(21)
        ]
    )
    loft([[(px, yy, pz) for px, pz in outline] for yy in (y0, y0 - depth)], mat)


mx, mz = x + 2.58, z - 0.58
pipe([(x, y - 0.67, z), (x, y - 0.42, z)], 0.165, "Zinc")
pipe([(mx, y - 0.66, mz), (mx, y - 0.25, mz)], 0.15, "Zinc")
for yy0 in (y - 0.29, y + 1.35):
    block((x + 2.22, yy0, 12.09), (2.33, 0.27, 0.17), "Enamel")
    member((x + 1.24, yy0 + 0.45, 11.05), (x + 2.92, yy0, 12.06), 0.14, 0.16, "Cast")
    block((x + 1.28, yy0 + 0.45, 11.14), (0.49, 0.43, 0.31), "Cast")
block((mx, y + 0.54, 12.30), (1.54, 2.65, 0.28), "Cast")
for off in (-0.44, 0.44):
    block((mx + off, y + 0.46, 13.05), (0.23, 1.76, 1.40), "Enamel")
pipe([(mx, y - 0.30, mz), (mx, y + 1.51, mz)], 0.57, "Repair", 48)
for j in range(12):
    a = j * tau / 12
    pipe(
        [
            (mx + 0.57 * cos(a), y - 0.18, mz + 0.57 * sin(a)),
            (mx + 0.57 * cos(a), y + 1.39, mz + 0.57 * sin(a)),
        ],
        0.056,
        "Enamel",
        10,
    )
belt(x, mx, z, mz, 0.35, 0.52, y - 0.62, 0.18, "Zinc")
belt(x, mx, z, mz, 0.305, 0.47, y - 0.79, 0.065, "Ochre")
for px, pz, rad in [(x, z, 0.136), (mx, mz, 0.225)]:
    pipe([(px, y - 0.89, pz), (px, y - 0.83, pz)], rad, "Cast")
    pipe([(px, y - 0.915, pz), (px, y - 0.88, pz)], rad * 0.77, "Ochre")
for j in range(7):
    dx = 0.745 + j * 0.212
    h = 0.224 + 0.015 * j
    block((x + dx, y - 0.864, z - 0.58 * dx / 2.58), (0.059, 0.045, h), "Gasket")
    block((x + dx - 0.04, y - 0.892, z - 0.58 * dx / 2.58), (0.025, 0.063, h + 0.032), "Ochre")
# Direction arrow pressed into the removable cover.
for tip in (-1, 1):
    member(
        (x + 0.344, y - 0.87, z - 0.085),
        (x + 0.551, y - 0.87, z - 0.124 + tip * 0.09),
        0.039,
        0.035,
        "Gasket",
    )
for xx1, zz1, rr in ((mx, mz, 0.40), (x, z, 0.25)):
    for j in range(4):
        a = tau * (j + 0.5) / 4
        pipe(
            [
                (xx1 + rr * cos(a), y - 0.89, zz1 + rr * sin(a)),
                (xx1 + rr * cos(a), y - 0.84, zz1 + rr * sin(a)),
            ],
            0.036,
            "Zinc",
            6,
        )
block((mx + 0.35, y + 0.56, mz + 0.47), (0.58, 0.65, 0.41), "Cast")
pipe(
    [
        (mx + 0.55, y + 0.55, mz + 0.52),
        (mx + 0.85, y + 0.55, mz + 0.52),
        (mx + 0.97, y + 0.55, mz + 0.38),
        (mx + 1.0, y + 0.55, 12.86),
        (mx + 0.97, y + 0.45, 12.72),
        (mx + 0.97, y - 0.37, 12.72),
    ],
    0.075,
    "Gasket",
    16,
)
block((mx + 0.97, y - 0.63, 12.72), (0.48, 0.61, 0.57), "Cast")
block((mx + 0.97, y - 0.95, 12.72), (0.43, 0.06, 0.52), "Ochre")
pipe(
    [
        (mx + 0.97, y - 0.63, 12.61),
        (mx + 0.97, y - 0.63, 12.04),
        (mx + 0.97, y - 0.54, 11.89),
        (mx + 0.97, y + 0.29, 11.7),
    ],
    0.072,
    "Zinc",
    16,
)
# Hooded service strip on its arm extending from the scroll side. The practical rakes across the guard.
block((-14.08, -1.0, 14.97), (0.37, 0.51, 1.03), "Cast")
member((-14.08, -1.0, 15.25), (-14.50, -4.85, 16.50), 0.095, 0.13, "Enamel")
member((-14.00, -0.88, 14.65), (-14.40, -3.74, 16.16), 0.065, 0.08, "Cast")
block((-14.50, -4.89, 16.55), (1.18, 0.36, 0.21), "Enamel", 0.035, -18)
block((-14.50, -4.89, 16.43), (1.08, 0.26, 0.035), "ColdGlass", 0.008, -18)
# Side access from the gallery up the service end. A bolted landing bridges
# the old pitches and connects back to the existing rooftop catwalk.
for xx in (-17.16, -15.38):
    member((xx, -4.27, 12.32), (xx, 3.35, 12.32), 0.22, 0.165, "Cast")
    for yy in (-3.99, -1.12, 1.37):
        block((xx, yy, 11.38), (0.17, 0.18, 1.89), "Enamel")
        block((xx, yy, 12.095), (0.27, 0.30, 0.14), "Flashing")
    member((xx, -3.98, 10.12), (xx, -2.52, 12.29), 0.113, 0.109, "Cast")
for j in range(37):
    block((-16.27, -4.17 + 0.202 * j, 12.47), (1.95, 0.174, 0.09), "Flashing", 0.012)
for yy in (-4.18, -2.35, -0.52, 1.31, 3.14):
    block((-17.16, yy, 12.985), (0.132, 0.132, 1.29), "Enamel")
    block((-17.16, yy, 12.56), (0.195, 0.195, 0.15), "Zinc")
for zz0 in (13.04, 13.6):
    pipe(
        [(-17.16, 3.18, zz0), (-17.16, -4.09, zz0), (-17.07, -4.18, zz0), (-16.75, -4.18, zz0)],
        0.047,
        "Zinc",
        16,
    )
    pipe([(-15.79, -4.18, zz0), (-15.38, -4.18, zz0)], 0.047, "Zinc", 16)
for xx in (-16.74, -15.80):
    pipe(
        [(xx, -8.55, 2.06), (xx, -8.55, 9.07), (xx, -8.43, 9.49), (xx, -4.18, 13.63)],
        0.067,
        "Enamel",
        16,
    )
    for zz0 in (3.37, 5.68, 8.44):
        block((xx, -8.21, zz0), (0.117, 0.78, 0.102), "Cast")
    block((xx, -4.18, 13.01), (0.133, 0.13, 1.29), "Ochre")
block((-15.38, -4.18, 13.0), (0.132, 0.132, 1.29), "Enamel")
for j in range(21):
    zz0 = 2.37 + 0.333 * j
    pipe([(-16.74, -8.55, zz0), (-15.80, -8.55, zz0)], 0.039, "Zinc", 12)
for j in range(11):
    yy = -8.32 + 0.295 * j
    zz0 = 9.60 + 0.287 * j
    block((-16.27, yy, zz0), (0.94, 0.201, 0.068), "Cast")
    block((-16.27, yy - 0.11, zz0), (0.95, 0.041, 0.047), "Zinc")
for x0 in (-16.74, -15.8):
    for zz0 in (4.08, 6.61, 8.16):
        block((x0, -8.54, zz0), (0.16, 0.16, 0.14), "Ochre")
    member((x0, -8.43, 9.49), (x0, -5.23, 12.47), 0.098, 0.099, "Cast")
    member((x0, -5.23, 12.47), (x0, -4.18, 12.47), 0.113, 0.14, "Enamel")
for j in range(5):
    block((-16.27, -5.16 + j * 0.197, 12.47), (1.0, 0.17, 0.09), "Flashing")
# Door-size machine casings five metres behind the first glazing plane. Walkable gallery stays clear.
for bay, c in enumerate((-13.4, -4.6, 4.2, 13.0)):
    for j in range(5):
        xx = c + (j - 2) * 1.44
        block((xx, -2.18, 5.65), (1.37, 0.12, 4.22), "WarmGlass" if bay == 1 else "ColdGlass")
        if (j + bay) % 3 == 0:
            for side in (-1, 1):
                block((xx + side * 0.645, -2.39, 5.25), (0.063, 0.28, 2.95), "Cast")
            for k in range(6):
                block((xx, -2.46, 4.10 + k * 0.46), (1.32, 0.25, 0.12), "Enamel", 0.02, -22)
    for j in (-1, 1):
        xx = c + j * 2.38
        pipe(
            [(xx, -3.20, 3.21), (xx, -3.20, 4.65), (xx, -3.20, 6.60)],
            [0.64, 0.825, 0.66],
            "Repair" if bay == 1 else "Cast",
            36,
        )
        for zz1 in (3.61, 5.27, 6.17):
            pipe([(xx, -3.20, zz1 - 0.055), (xx, -3.20, zz1 + 0.055)], 0.82, "Zinc", 32)
        pipe(
            [(xx, -3.20, 6.6), (xx, -3.20, 7.38), (xx, -2.72, 7.64), (xx, -1.95, 7.64)],
            0.21,
            "Copper",
            24,
        )
    # Replaceable wired glazing, one opening left for purge in bays 2 and 4.
    cuts = (-3.87, -2.88, -1.44, 0, 1.44, 2.88, 3.87)
    for j, (left, right) in enumerate(zip(cuts, cuts[1:])):
        xx = c + (left + right) * 0.5
        span = right - left - 0.075
        if bay in (1, 3) and j in (1, 2):
            for k in range(4):
                block((xx, -6.92, 6.64 + k * 0.25), (span, 0.32, 0.075), "Flashing", 0.012, -24)
            block((xx, -6.74, 4.88), (span, 0.022, 3.03), "Pane", 0)
        else:
            block((xx, -6.74, 5.57), (span, 0.022, 4.43), "Pane", 0)
        for v in (3.9, 6.4):
            block((xx, -6.91, v), (span + 0.075, 0.22, 0.087), "Cast", 0.011)
    for dx in cuts:
        block((c + dx, -6.92, 5.54), (0.105, 0.19, 4.45), "Enamel", 0.013)
        for v in (3.9, 6.4):
            block((c + dx, -7.018, v), (0.14, 0.043, 0.15), "Flashing")
            pipe([(c + dx, -7.067, v), (c + dx, -7.03, v)], 0.028, "Cast", 6)
    block((c, -6.94, 3.32), (7.88, 0.49, 0.12), "Zinc", 0.018, -7)
    # Structural header: continuous flanges, diagonal web, riveted splice plates.
    for zz1 in (7.91, 8.66):
        block((c, -7.99, zz1), (8.77, 0.45, 0.135), "Repair" if bay == 2 else "Enamel")
    for j in range(8):
        x0 = c - 4.34 + j * 1.086
        member(
            (x0, -8.03, 8.02 if j % 2 == 0 else 8.55),
            (x0 + 1.086, -8.03, 8.55 if j % 2 == 0 else 8.02),
            0.10,
            0.12,
            "Zinc",
        )
    for j in (-1, 1):
        xx = c + j * 4.08
        block((xx, -7.94, 5.52), (0.26, 0.38, 4.60), "Enamel")
        block((xx, -8.14, 7.92), (0.51, 0.08, 0.48), "Flashing")
        for dx in (-0.16, 0.16):
            for dz in (-0.13, 0.13):
                pipe([(xx + dx, -8.21, 7.92 + dz), (xx + dx, -8.16, 7.92 + dz)], 0.039, "Zinc", 6)
# Gallery motor isolator and return lines. The handles and armoured cable glands face the walk.
cx = -0.2
block((cx, -8.046, 5.1), (0.79, 0.22, 2.05), "Cast", 0.04)
block((cx, -8.22, 5.04), (0.76, 0.36, 1.67), "Repair", 0.04)
block((cx, -8.405, 5.04), (0.712, 0.045, 1.59), "Gasket")
block((cx, -8.455, 5.04), (0.68, 0.085, 1.54), "Enamel", 0.03)
block((cx, -8.52, 5.3), (0.46, 0.06, 0.34), "Cast")
block((cx, -8.56, 5.3), (0.394, 0.03, 0.21), "ColdGlass")
block((cx - 0.252, -8.54, 4.87), (0.049, 0.10, 0.32), "Zinc")
for dz in (-0.61, 0.61):
    block((cx + 0.326, -8.49, 5.04 + dz), (0.095, 0.13, 0.21), "Zinc")
for j in range(5):
    block((cx, -8.516, 4.52 + 0.075 * j), (0.381, 0.072, 0.03), "Cast", 0.007, -23)
for j in range(3):
    u0 = cx + (j - 1) * 0.192
    pipe([(u0, -8.32, 5.76), (u0, -8.32, 6.18)], 0.069, "Zinc", 8)
    pipe(
        [
            (u0, -8.32, 6.11),
            (u0, -8.32, 7.32),
            (u0 + 0.07, -8.32, 7.47),
            (u0 + 0.15, -8.27, 7.51),
            (u0 + 0.15, -8.00, 7.51),
        ],
        0.043,
        "Copper" if j == 0 else "Gasket",
        16,
    )
    pipe([(u0, -8.32, 4.39), (u0, -8.32, 4.07)], 0.066, "Zinc", 8)
    pipe(
        [
            (u0, -8.32, 4.08),
            (u0, -8.32, 3.65),
            (u0, -8.29, 3.48),
            (u0, -8.16, 3.41),
            (u0, -7.71, 3.41),
        ],
        0.043,
        "Gasket",
        16,
    )
for z0 in (3.8, 6.53, 7.18):
    block((cx, -8.21, z0), (0.67, 0.22, 0.08), "Cast")
    block((cx, -8.375, z0), (0.67, 0.045, 0.075), "Zinc")
for j in range(2):
    pts = [
        (cx + 0.24 + 4.08 * t, -8.21 - 0.17 * sin(pi * t), 7.91 - (0.49 + 0.19 * j) * sin(pi * t))
        for t in (i / 24 for i in range(25))
    ]
    pipe(pts, 0.032 if j else 0.05, "Gasket", 12)
block((cx + 4.32, -8.09, 7.88), (0.59, 0.42, 0.41), "Cast")
# Drop from the gallery junction cassette into an existing lower return. Cleats and
# expansion shoes locate the two lines on the gallery columns.
for j, d in enumerate((0.14, 0.095)):
    xx = 17.52 + j * 0.36
    pipe(
        [
            (xx - 0.80, -8.28, 8.16),
            (xx - 0.22, -8.28, 8.16),
            (xx, -8.28, 7.93),
            (xx, -8.28, 1.1),
            (xx, -8.45, 0.78),
            (xx, -9.78, 0.16),
            (xx, -10.14, -0.2),
            (xx, -10.14, -1.77),
        ],
        d,
        "Copper" if j == 0 else "Gasket",
        24,
    )
    for zz1 in (1.40, 3.85, 6.58):
        block((xx, -8.08, zz1), (0.29, 0.41, 0.12), "Flashing")
        pipe([(xx, -8.28, zz1 - 0.055), (xx, -8.28, zz1 + 0.055)], d + 0.035, "Zinc", 24)
block((10.90, -9.08, 2.64), (6.52, 0.15, 1.115), "Enamel", 0.04)
face_rect(10.90, -9.17, 2.64, 6.4, 1.04, "Legend")
for xx in (7.79, 14.01):
    block((xx, -8.94, 2.64), (0.12, 0.21, 1.16), "Cast")
    for zz1 in (2.21, 3.07):
        pipe([(xx, -9.20, zz1), (xx, -9.15, zz1)], 0.033, "Zinc", 6)
# Two independent coordinate systems: metric grain and a complete elevation mask.
bmesh.ops.recalc_face_normals(
    mesh, faces=[f for f in mesh.faces if f.material_index != slots.index("Legend")]
)


def export(part, name, pivot):
    part.normal_update()
    uv = part.loops.layers.uv.new("MetricTile")
    atlas = part.loops.layers.uv.new("MaintenanceElevation")
    for f in part.faces:
        axis = max(range(3), key=lambda i: abs(f.normal[i]))
        for loop in f.loops:
            x, ny, z = loop.vert.co
            loop[uv].uv = ((x if axis != 0 else -ny), (z if axis != 2 else ny))
            if f.material_index == slots.index("Legend"):
                loop[uv].uv = (1.0 - (x - 7.7) / 6.4, (z - 2.12) / 1.04)
            loop[atlas].uv = ((x + 18.5) / 37, (z + 3) / 24)
    for v in part.verts:
        v.co -= p(pivot)
    me = bpy.data.meshes.new(name)
    part.to_mesh(me)
    part.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    for mat in slots:
        me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=str(HERE / "Source" / (name + ".fbx")),
        use_selection=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
    )
    print(name, len(me.polygons), "polygons")


export(mesh, "SM_C04_Retrofit", (0, 0, 0))
bmesh.ops.recalc_face_normals(wheel, faces=list(wheel.faces))
export(wheel, "SM_C04_Wheel", (-12.05, -1.72, 14.48))
