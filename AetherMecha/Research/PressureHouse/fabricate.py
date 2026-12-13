"""Pressure House 09. Blender fabrication in metres. +x screen right, +y into the hall."""

import bpy, bmesh, math, random, json
from math import sin, cos, tau, pi, sqrt
from mathutils import Vector as V
from pathlib import Path

D = Path(__file__).resolve().parent
pano = D.parents[1] / "Environments/RefluxCity/NightTransit/Panorama"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(90)
X, Y, Z = map(V, [(1, 0, 0), (0, 1, 0), (0, 0, 1)])
verts = []
faces = []
ids = []
smooth = []
modules = {}


def point(p):
    return (-p[0], -p[1], p[2])


def face(v, m, s=False):
    faces.append(v)
    ids.append(m)
    smooth.append(s)


def loft(rows, m, s=False, close=True, loop=False):
    a = len(verts)
    n = len(rows[0])
    for row in rows:
        verts.extend(map(point, row))
    for i in range(len(rows) - int(not loop)):
        for j in range(n):
            x = a + i * n
            y = a + (i + 1) % len(rows) * n
            k = (j + 1) % n
            face((x + j, x + k, y + k, y + j), m, s)
    if close and not loop:
        face(list(range(a, a + n))[::-1], m)
        face(list(range(len(verts) - n, len(verts))), m)


def block(c, d, m):
    x, y, z = c
    w, l, h = [a * 0.5 for a in d]
    loft(
        [
            [
                (x + i * w, y + j * l, z + q)
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            for q in (-h, h)
        ],
        m,
    )


def panel(points, y, depth, m):
    loft([[(x, u, z) for x, z in points] for u in [y - depth / 2, y + depth / 2]], m)


def section(points, x, width, m):
    loft([[(u, y, z) for y, z in points] for u in [x - width / 2, x + width / 2]], m)


def beam(a, b, w, d, m):
    a = V(a)
    b = V(b)
    v = (b - a).normalized()
    i = v.cross(Y if abs(v.y) < 0.99 else X).normalized() * w / 2
    j = v.cross(i).normalized() * d / 2
    loft([[p - i - j, p + i - j, p + i + j, p - i + j] for p in [a, b]], m)


def pipe(ps, r, m, n=16, loop=False):
    ps = list(map(V, ps))
    rows = []
    for i, v in enumerate(ps):
        tangent = (ps[(i + 1) % len(ps)] if (i + 1 < len(ps) or loop) else v) - (
            ps[i - 1] if (i or loop) else v
        )
        tangent.normalize()
        if i == 0:
            q = tangent.cross(X if abs(tangent.x) < 0.96 else Y).normalized()
        else:
            q = (q - tangent * q.dot(tangent)).normalized()
        k = tangent.cross(q)
        rows.append(
            [v + (q * cos(j * tau / n) + k * sin(j * tau / n)) * r for j in range(n)]
        )
    loft(rows, m, n > 8, True, loop)


def cylinder(a, b, r, m, n=16):
    pipe([a, b], r, m, n)


def dial(x, y, z, r, l, m, n=32):
    cylinder((x, y - l / 2, z), (x, y + l / 2, z), r, m, n)


def bolt(x, y, z, r=0.034):
    dial(x, y, z, 1.4 * r, 0.012, "Black", 12)
    dial(x, y - 0.021, z, r, 0.038, "Zinc", 6)


def circle(x, y, z, r, section_radius, m, n=64):
    pipe(
        [(x + r * cos(i * tau / n), y, z + r * sin(i * tau / n)) for i in range(n)],
        section_radius,
        m,
        10,
        True,
    )


def arc(x, z, ri, ro, a, b, y, depth, m, n=24):
    loft(
        [
            [
                (x + r * cos(t), y + d, z + r * sin(t))
                for r, d in [
                    (ri, -depth / 2),
                    (ro, -depth / 2),
                    (ro, depth / 2),
                    (ri, depth / 2),
                ]
            ]
            for t in [a + (b - a) * j / n for j in range(n + 1)]
        ],
        m,
    )


def flange(x, y, z, r):
    for dz in [-0.082, 0.082]:
        cylinder((x, y, z + dz - 0.069), (x, y, z + dz + 0.069), r * 1.34, "Cast", 40)
    cylinder((x, y, z - 0.02), (x, y, z + 0.02), r * 1.31, "Black", 40)
    for j in range(12):
        a = tau * j / 12
        xx = x + r * 1.16 * cos(a)
        yy = y + r * 1.16 * sin(a)
        cylinder((xx, yy, z - 0.19), (xx, yy, z + 0.2), r * 0.10, "Zinc", 6)


def word(txt, x, y, z, h, m, w=None):
    font = bpy.data.curves.new("plate", "FONT")
    font.body = txt
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.space_character = 1.12
    font.font = bold
    font.resolution_u = 5
    font.size = 1
    font.extrude = 0.002
    o = bpy.data.objects.new("scribe", font)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.to_mesh()
    v = me.vertices
    if len(v):
        hi = max(p.co.y for p in v)
        lo = min(p.co.y for p in v)
        sx = sy = h / (hi - lo)
        if w:
            sx = w / (max(p.co.x for p in v) - min(p.co.x for p in v))
        a = len(verts)
        verts.extend(
            [
                point((x + p.co.x * sx, y - p.co.z, z + (p.co.y - (hi + lo) / 2) * sy))
                for p in v
            ]
        )
        for f in me.polygons:
            face([a + i for i in f.vertices], m)
    o.to_mesh_clear()
    bpy.data.objects.remove(o, do_unlink=True)


bold = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def emit(name, bevel=0.012, pivot=(0, 0, 0)):
    name = "SM_PH_" + name
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    slots = list(dict.fromkeys(ids))
    for m in slots:
        mat = bpy.data.materials.get(m) or bpy.data.materials.new(m)
        mat.diffuse_color = (
            *{
                "Masonry": (0.3, 0.15, 0.1),
                "Mortar": (0.1, 0.1, 0.1),
                "Black": (0.02, 0.024, 0.026),
                "Steel": (0.08, 0.10, 0.123),
                "Red": (0.52, 0.08, 0.025),
                "Ochre": (0.77, 0.39, 0.05),
                "Glass": (0.13, 0.36, 0.42),
                "Porcelain": (0.73, 0.67, 0.54),
                "Teal": (0.05, 0.21, 0.215),
                "Window": (0.96, 0.58, 0.28),
                "Ice": (0.32, 0.87, 0.95),
                "Scarlet": (0.9, 0.025, 0.01),
            }.get(m, (0.32, 0.32, 0.32)),
            1,
        )
        me.materials.append(mat)
    for f, m, s in zip(me.polygons, ids, smooth):
        f.material_index = slots.index(m)
        f.use_smooth = s and len(f.vertices) == 4
    verts.clear()
    faces.clear()
    ids.clear()
    smooth.clear()
    bm = bmesh.new()
    bm.from_mesh(me)
    if not bevel:
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if bevel:
        md = obj.modifiers.new("Rolled edges", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
        md.angle_limit = math.radians(44)
        md.use_clamp_overlap = False
        md.harden_normals = True
        bpy.ops.object.modifier_apply(modifier=md.name)
        md = obj.modifiers.new("Face area weighting", "WEIGHTED_NORMAL")
        md.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=md.name)
    me = obj.data
    uv = me.uv_layers.new(name="Metric")
    wall = me.uv_layers.new(name="Water")
    for f in me.polygons:
        nx, ny, nz = map(abs, f.normal)
        for i in f.loop_indices:
            x, y, z = point(me.vertices[me.loops[i].vertex_index].co)
            uv.data[i].uv = (
                (x if ny >= nx else y) if nz < max(nx, ny) else x,
                z if nz < max(nx, ny) else y,
            )
            wall.data[i].uv = ((x + 24) / 48, (z + 12) / 32)
    obj.location = V(point(pivot))
    me.transform(__import__("mathutils").Matrix.Translation(-obj.location))
    modules[name] = dict(
        pivot=[-pivot[0], *pivot[1:]], triangles=len(me.loop_triangles), slots=slots
    )
    assert all(t.area > 1.0e-9 for t in me.loop_triangles), name
    save = obj.location.copy()
    obj.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(
        filepath=str(D / "Source" / (name + ".fbx")),
        use_selection=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
    )
    obj.location = save
    print("MADE", name, len(me.polygons), flush=True)


# A brick turbine hall, with true radial openings. No wall runs behind the glazing.
bays = [3.95, 12.75, 21.55]
for x in bays:
    block((x, 1.24, -5.28), (8.8, 1.1, 14.0), "Concrete")
    for s in (-1, 1):
        block((x + s * 3.95, 1.14, 5.13), (0.9, 0.95, 6.92), "Mortar")
        for i in range(24):
            a = i * pi / 48
            b = a + pi / 48
            v = [(x + s * 3.5 * cos(t), 8.5 + 3.5 * sin(t)) for t in [a, b]]
            panel(v + [(v[1][0], 12.83), (v[0][0], 12.83)], 1.2, 0.92, "Mortar")
    block((x, 1.22, 16.6), (8.78, 1.1, 7.65), "Concrete")
    for j in range(25):
        arc(
            x,
            8.5,
            3.42,
            3.96,
            j * pi / 25 + 0.001,
            (j + 1) * pi / 25 - 0.001,
            0.61 if j != 12 else 0.51,
            1.19,
            "Concrete" if j % 4 else "Porcelain",
            3,
        )
    for rad in (3.36, 4.04):
        arc(x, 8.5, rad, rad + 0.095, 0, pi, 0.19, 0.44, "Cast", 80)
    for s in [-1, 1]:
        for j in range(9):
            block(
                (x + s * 3.70, 0.62, 2.12 + 0.75 * j), (0.54, 1.19, 0.738), "Concrete"
            )
        block((x + s * 3.403, 0.29, 5.10), (0.09, 0.56, 6.8), "Cast")
    block((x, 0.58, 1.81), (7.48, 1.8, 0.29), "Porcelain")
    block((x, 1.91, 1.92), (7, 1.3, 0.18), "Black")
    for j in range(4):
        block((x, 1.88, 2.51 + j * 3.12), (7, 1.2, 0.09), "Cast")
    for h in [13.1, 13.36, 17.1]:
        block((x, 0.30, h), (8.8, 1.05, 0.16), "Cast")
    # A real interior, viewed obliquely through each steel light.
    block((x, 7.63, 7.2), (8.81, 0.6, 15), "Concrete")
    for z in [1.52, 6.06, 12.24]:
        block((x, 5.35, z), (8.8, 4.5, 0.31), "Steel")
    for j in [-3, -1, 1, 3]:
        block((x + j, 6.94, 6.9), (0.20, 0.59, 11), "Teal")
        for z in [3, 7.5, 9.9]:
            block((x + j + 0.74, 7.23, z), (1.36, 0.13, 1.93), "Cast")
    for i in range(4):
        block((x, 1.30, 14.05 + i * 0.80), (8.58, 1.56, 0.74), "Steel")
        block((x, 0.31, 14.0 + i * 0.80), (8.45, 0.11, 0.62), "Teal")
    for i in range(4):
        block((x, 0.50, -0.2 - i * 2.2), (8.35, 0.42, 2.16), "Steel")
for x in [-0.45, 8.35, 17.15, 25.95]:
    block((x, 1.1, 3.5), (0.8, 3, 32), "Concrete")
    for t in [-0.26, 0.26]:
        block((x + t, -0.56, 5.2), (0.154, 0.42, 17.9), "Cast")
    for z in [1.6, 8.5, 12.97, 17.14]:
        block((x, -0.18, z), (1.1, 1.66, 0.34), "Cast")
        block((x, -0.41, z + 0.19), (1.17, 1.54, 0.09), "Porcelain")
emit("ArchPiers", 0.014)
# Stretcher courses of brick infill ends at the extrados.
for x in bays:
    for j in range(30):
        z = 8.59 + j * 0.145
        inner = sqrt(max(0.0, 4.14**2 - max(0, z - 8.5 - 0.075) ** 2))
        for i in range(-11, 11):
            l = max(-3.96, i * 0.404 + (j % 2) * 0.202)
            r = min(3.96, (i + 1) * 0.404 + (j % 2) * 0.202)
            if r <= l:
                continue
            if l >= -inner and r <= inner:
                continue
            if l < 0 and inner:
                l, r = l, min(-inner, r)
            elif inner:
                l, r = max(inner, l), r
            if r - l > 0.07:
                block(
                    (x + (l + r) / 2, 0.643 + rng.uniform(-0.009, 0.009), z),
                    (r - l - 0.014, 0.18, 0.131),
                    rng.choice(["Masonry"] * 4 + ["SootBrick", "Repair"]),
                )
emit("ArchInfill", 0.005)
# Metal window assembly. Independent gasket, T bars, recessed glass and pivoting ventilators.
for x in bays:
    for h in [2.1, 3.15, 4.79, 6.24, 7.49, 8.48]:
        block((x, 0.93, h), (6.78, 0.22, 0.114), "Steel")
        block((x, 0.79, h), (6.78, 0.072, 0.058), "Zinc")
    for i in range(9):
        u = x - 3.38 + i * 0.845
        block((u, 0.89, 5.29), (0.07, 0.19, 6.47), "Steel")
        block((u, 0.775, 5.29), (0.035, 0.072, 6.47), "Cast")
        if i % 2 == 0:
            block((u, 0.69, 5.29), (0.074, 0.27, 6.45), "Teal")
            block((u, 0.51, 5.29), (0.145, 0.12, 6.49), "Cast")
            for z in (2.20, 6.22, 8.42):
                block((u, 0.54, z), (0.215, 0.36, 0.19), "Zinc")
        if i == 8:
            continue
        for j, (bottom, top) in enumerate(
            zip([2.1, 3.15, 4.79, 6.24, 7.49], [3.15, 4.79, 6.24, 7.49, 8.48])
        ):
            if j == 3 and i in (2, 3, 6):
                section(
                    [(0.98, top), (0.67, bottom), (0.69, bottom), (1.0, top)],
                    u + 0.423,
                    0.791,
                    "Glass",
                )
                block((u + 0.423, 0.66, bottom), (0.81, 0.12, 0.12), "Teal")
                for end in (0.043, 0.8):
                    beam(
                        (u + end, 0.99, top),
                        (u + end, 0.65, bottom),
                        0.052,
                        0.08,
                        "Steel",
                    )
            else:
                block(
                    (u + 0.423, 1.02, (top + bottom) / 2),
                    (0.802, 0.026, top - bottom - 0.062),
                    "Glass" if rng.random() < 0.88 else "Frit",
                )
    for r in [1.14, 2.38, 3.36]:
        arc(x, 8.5, r - 0.033, r + 0.033, 0, pi, 0.74, 0.25, "Cast", 60)
    for i in range(16):
        t = pi * i / 16
        beam(
            (x, 0.819, 8.5),
            (x + 3.37 * cos(t), 0.819, 8.5 + 3.37 * sin(t)),
            0.075 if i % 2 == 0 else 0.037,
            0.22,
            "Steel",
        )
        arc(x, 8.5, 0.09, 3.35, t, t + pi / 16, 1.02, 0.028, "Glass", 4)
    dial(x, 0.753, 8.5, 0.39, 0.43, "Teal", 48)
    dial(x, 0.50, 8.5, 0.24, 0.1, "Zinc")
    # Intake visible beyond the glazing, open rail + overhead line shaft
    for i in range(6):
        cylinder(
            (x - 3.21 + i * 1.29, 3.18, 6.2),
            (x - 3.21 + i * 1.29, 3.18, 7.33),
            0.029,
            "Steel",
        )
    for h in (6.76, 7.32):
        cylinder((x - 4.4, 3.18, h), (x + 4.4, 3.18, h), 0.03, "Ochre")
    for j in range(3):
        u = x - 2 + j * 2.0
        cylinder((u, 5.2, 1.67), (u, 5.2, 10.21), 0.37 if j else 0.77, "Teal", 40)
        for h in [2.45, 5.1, 7.55, 9.79]:
            cylinder((u, 5.2, h), (u, 5.2, h + 0.14), 0.445 if j else 0.855, "Cast", 40)
    for h in [4.8, 9.45]:
        block((x, 3.62, h + 0.092), (4.81, 0.34, 0.18), "Steel")
        block((x, 3.57, h - 0.016), (4.59, 0.31, 0.073), "Window")
        for k in (-2, 2):
            cylinder((x + k, 3.64, h), (x + k, 3.64, h + 2.8), 0.019, "Black")
emit("NorthLights", 0.004)
# Partially inset service flank, carrying a two-stage extraction rotor. Face y=-.75.
X0 = -5.08
H = 6.92
block((-10.35, 1.59, 3), (1.53, 7.43, 33), "Concrete")
for i in range(5):
    x = -11.3 - i * 2.44
    block((x, 1.4, 4), (2.41, 7.14, 32), "Concrete")
    for z in (-5, 1.24, 10.77, 14.4):
        block((x, -2.23, z), (2.38, 0.26, 0.27), "Black")
    for u in (x - 0.94, x + 0.94):
        block((u, -2.32, 4), (0.21, 0.52, 32), "Steel")
    for z in [2, 4.5, 7]:
        block((x, -2.26, z), (1.61, 0.18, 2.4), "Teal")
        for j in range(12):
            block((x, -2.42, z - 0.89 + j * 0.161), (1.4, 0.33, 0.07), "Cast")
for z, h in [(-5.23, 17.6), (15.71, 10.54)]:
    block((X0, 1.0, z), (9.09, 2.58, h), "Concrete")
for j in [-1, 1]:
    block((X0 + 4 * j, 1.31, H), (1.23, 3.04, 7.39), "Steel")
    for i in range(12):
        v = pi / 24
        a = i * v
        b = a + v
        for sign in [-1, 1]:
            p = [(X0 + j * 3.43 * cos(t), H + sign * 3.43 * sin(t)) for t in (a, b)]
            panel(
                p + [(p[1][0], H + sign * 3.7), (p[0][0], H + sign * 3.7)],
                0.942,
                2.27,
                "Steel",
            )
    for x in [X0 + 4.1 * j, X0 + 3.85 * j]:
        block((x, -0.45, H), (0.12, 0.61, 9.8), "Cast")
    for h in [2.42, 10.93, 16.88]:
        block((X0, -0.58, h), (9.17, 0.84, 0.36), "Steel")
        block((X0, -0.58, h + 0.2), (9.4, 1.08, 0.08), "Zinc")
# Return throat flares towards the grille. Reuse the C04 wheel behind the guide vanes.
for r, y, l, d, m in [
    (3.29, 0.14, 2.1, 0.17, "Steel"),
    (3.41, -0.38, 0.78, 0.15, "Cast"),
    (3.5, -0.82, 0.21, 0.09, "Zinc"),
    (3.09, -0.45, 0.82, 0.21, "Black"),
    (2.86, -0.40, 0.68, 0.16, "Teal"),
    (2.79, -0.63, 0.11, 0.06, "Zinc"),
    (2.76, 0.05, 0.12, 0.08, "Ochre"),
]:
    for t in [0, pi]:
        arc(X0, H, r - d, r, t, t + pi, y, l, m, 72)
for i in range(16):
    a = tau * i / 16
    arc(
        X0,
        H,
        2.99,
        3.446,
        a + 0.007,
        a + tau / 16 - 0.007,
        -0.901,
        0.221,
        ("Ochre" if i in (10, 11, 12) else "Porcelain" if i in (2, 3, 4) else "Teal"),
        10,
    )
    for j in (0.05, 0.33):
        t = a + j
        bolt(X0 + 3.25 * cos(t), -1.017, H + 3.25 * sin(t), 0.055)
    t = a + 0.19
    beam(
        (X0 + 2.01 * cos(t), -0.798, H + 2.01 * sin(t)),
        (X0 + 2.91 * cos(t), -0.798, H + 2.91 * sin(t)),
        0.074,
        0.123,
        "Cast",
    )
for r in (2.18, 2.45, 2.69):
    circle(X0, -0.89, H, r, 0.029, "Zinc", 96)
for j in range(4):
    t = pi * 0.25 + j * pi * 0.5
    p = lambda r, a: (X0 + r * cos(t + a), H + r * sin(t + a))
    panel(
        [p(0.58, -0.25), p(2.90, -0.035), p(2.94, 0.05), p(0.61, 0.29)],
        -0.974,
        0.18,
        "Teal",
    )
    beam(
        (*p(0.72, 0)[:1], -1.075, p(0.72, 0)[1]),
        (p(2.76, 0)[0], -1.075, p(2.76, 0)[1]),
        0.091,
        0.087,
        "Zinc",
    )
for r, y, d, m in [
    (0.84, -0.55, 1.21, "Cast"),
    (0.75, -1.19, 0.164, "Black"),
    (0.69, -1.33, 0.14, "Ochre"),
    (0.49, -1.427, 0.08, "Cast"),
    (0.33, -1.5, 0.12, "Steel"),
    (0.175, -1.58, 0.037, "Zinc"),
]:
    dial(X0, y, H, r, d, m, 64)
for i in range(12):
    a = tau * i / 12
    bolt(X0 + 0.582 * cos(a), -1.409, H + 0.582 * sin(a))
dial(X0, 3.68, H, 3.812, 0.28, "Black", 96)
for j in range(12):
    a = tau * j / 12
    arc(X0, H, 2.45, 2.60, a + 0.09, a + 0.46, 0.68, 0.071, "Ice", 12)
for i in range(30):
    z = 11.6 + i * 0.172
    block((X0, -0.46, z), (7.8, 0.46, 0.1), "Cast")
for u in (-3.81, -1.91, 0, 1.91, 3.81):
    block((X0 + u, -0.66, 14.01), (0.17, 0.49, 5.44), "Steel")
emit("ExtractionBell", 0.012)
# Utility drops, reducer spools, support shoes. Bends at base discharging back into the sub-bay.
for j, (x, y, r, m) in enumerate(
    [
        (-10.72, -3.32, 0.546, "Teal"),
        (-9.46, -2.34, 0.38, "Red"),
        (-8.73, -1.85, 0.157, "Copper"),
        (8.26, -1.19, 0.261, "Teal"),
        (8.96, -1.09, 0.106, "Copper"),
        (17.18, -1.27, 0.53, "Teal"),
    ]
):
    h = -3.71 - j * 0.55
    pipe(
        [(x, y, 21), (x, y, h + 1)]
        + [
            (x, y + 1 - cos(i * pi / 36), h + 1 - sin(i * pi / 36))
            for i in range(1, 19)
        ]
        + [(x, 3, h)],
        r,
        m,
        48,
    )
    for z in [-1.27, 4.33, 9.45, 14.12]:
        flange(x, y, z + r * (j % 2), r)
        for v in [0.42, 0.55]:
            cylinder(
                (x, y, z + v + r * (j % 2)),
                (x, y, z + v + 0.05 + r * (j % 2)),
                r + 0.01,
                "Ochre" if j != 1 else "Porcelain",
                40,
            )
    for z in [-2.4, 3.13, 7.97, 12.93, 17.3]:
        cylinder((x, y, z - 0.097), (x, y, z + 0.097), r + 0.046, "Zinc", 40)
        for u in (-r - 0.078, r + 0.078):
            block((x + u, y, z), (0.153, 0.13, 0.18), "Cast")
        back = -2.20 if j == 0 else -0.17
        block(
            (x, (back + y + r) / 2, z),
            (r * 1.14, abs(back - y - r) + 0.09, 0.25),
            "Cast",
        )
        block((x, back, z), (r * 1.66, 0.21, 0.46), "Steel")
for j in range(3):
    y = -1.87 - j * 0.51
    pipe(
        [(-21, y, -3.24 - j * 0.79), (-7.6, y, -3.24 - j * 0.79)]
        + [
            (-7.6 + 1.25 * sin(t), y, -1.99 - j * 0.79 - 1.25 * cos(t))
            for t in [pi * k / 32 for k in range(1, 17)]
        ]
        + [(-6.35, y, 2.09)],
        0.218,
        "Copper" if j == 1 else "Teal",
        32,
    )
    flange(-6.35, y, 0.038, 0.218)
emit("Risers", 0.005)


# Main service access at 1.6. The turnout comes down to the line walk.
def fence(a, b, y, z, step=1.38):
    n = math.ceil((b - a) / step)
    for t in [0.61, 1.14]:
        cylinder(
            (a, y, z + t),
            (b, y, z + t),
            0.032 if t > 0.8 else 0.017,
            "Ochre" if t > 0.8 else "Cast",
            12,
        )
    block(((a + b) / 2, y, z + 0.088), (b - a, 0.05, 0.175), "Teal")
    for j in range(n + 1):
        x = a + (b - a) * j / n
        block((x, y, z + 0.545), (0.054, 0.055, 1.136), "Cast")
        block((x, y, z - 0.035), (0.163, 0.115, 0.29), "Steel")
        bolt(x, y - 0.065, z + 0.013, 0.027)


for a, b, y in [(-8.1, 4.80, -3.4), (6.20, 25.5, -3.4)]:
    fence(a, b, y, 1.61)
for i in range(17):
    x = -7.23 + i * 1.98
    block((x, -1.38, 1.354), (1.97, 4.42, 0.41), "Steel")
    block((x, -1.35, 1.58), (1.95, 4.33, 0.051), "Cast")
    block((x, -3.61, 1.36), (1.96, 0.062, 0.283), "Teal")
    for s in (-0.88, 0.88):
        bolt(x + s, -3.65, 1.337, 0.043)
    for j in range(6):
        block((x + j * 0.167 - 0.45, -3.605, 1.549), (0.093, 0.134, 0.095), "Ochre")
    if i not in (0, 1, 4, 8, 13):
        section(
            [(-3.45, 1.18), (0.24, 1.18), (0.24, -1.65), (-0.36, -1.65), (-3.45, 0.85)],
            x,
            0.19,
            "Cast",
        )
        beam((x, -3.44, 0.91), (x, -0.25, -1.7), 0.14, 0.38, "Teal")
        block((x, 0.232, -0.12), (0.52, 0.34, 3.14), "Steel")
        for s in (-0.192, 0.192):
            for z in (-1.43, 0.97):
                bolt(x + s, 0.037, z, 0.041)
for j in range(2):
    y = -3.34 + j * 0.54
    z = 0.81 - j * 0.32
    cylinder((-5.2, y, z), (25.7, y, z), 0.141, "Copper" if j else "Cast", 28)
    for x in range(-4, 26, 2):
        cylinder((x, y, z), (x + 0.12, y, z), 0.167, "Zinc", 24)
        block((x + 0.06, y, (z + 1.26) * 0.5), (0.06, 0.06, 1.26 - z), "Steel")
block((5.50, -4.15, 1.49), (1.46, 1.35, 0.22), "Steel")
for i in range(9):
    x = 4.64 - 0.34 * i
    z = 1.54 - 0.18 * (i + 1)
    block((x, -4.15, z), (0.35, 1.31, 0.076), "Cast")
    block((x - 0.142, -4.15, z + 0.03), (0.046, 1.32, 0.054), "Ochre")
    for y in (-4.8, -3.54):
        if i % 4 == 0:
            cylinder((x, y, z - 0.12), (x, y, z + 1.169), 0.035, "Cast")
for y in (-4.8, -3.54):
    beam((4.92, y, 1.413), (1.7, y, -0.29), 0.21, 0.084, "Steel")
    for h in (0.59, 1.15):
        pipe(
            [
                (5.85, y, 1.61 + h),
                (4.98, y, 1.61 + h),
                (4.64, y, 1.36 + h),
                (1.92, y, -0.08 + h),
                (1.67, y, -0.08 + h),
            ],
            0.033,
            "Ochre",
        )
block((-1.78, -4.41, -0.184), (7.26, 1.69, 0.24), "Cast")
for x in (-5.12, -2.99, -0.86, 1.27):
    beam((x, -3.48, -2.12), (x, -5.16, -0.31), 0.18, 0.16, "Steel")
for a, b in [(-8, 0.19), (1.68, 24.5)]:
    fence(a, b, -5.31, -0.058, 1.74)
for j in range(3):
    # service hatch cassettes with inset doors and slide rail
    x = 12.73 + (j - 1) * 2.51
    block((x, -0.081, 3.14), (2.48, 1.64, 3.06), "Steel")
    for u in [-0.6, 0.6]:
        block((x + u, -0.923, 3.13), (1.13, 0.105, 2.8), "Teal" if j != 2 else "Steel")
        for k in range(4):
            block((x + u, -0.99, 2.13 + k * 0.11), (0.75, 0.055, 0.064), "Cast")
        block(
            (x + u, -0.986, 4.268),
            (0.36, 0.051, 0.117),
            "Ochre" if j == 1 else "Porcelain",
        )
        block((x + u, -1.012, 3.61), (0.79, 0.091, 0.72), "Black")
        block((x + u, -1.071, 3.61), (0.688, 0.062, 0.60), "Glass")
        block((x + 0.35 * u, -1.053, 2.79), (0.04, 0.18, 0.38), "Zinc")
    block((x, -1.04, 4.69), (2.49, 0.43, 0.23), "Cast")
    block((x, -1.25, 4.652), (1.63, 0.071, 0.038), "Ice")
# Guard returns at the crossover, heel plates and rail access gate
for x in [1.68, 5.85]:
    zz = -0.08 if x < 3 else 1.61
    for y in (-4.8, -3.54):
        cylinder((x, y, zz - 0.04), (x, y, zz + 1.15), 0.034, "Cast")
        block((x, y, zz + 0.021), (0.146, 0.169, 0.13), "Steel")
    for h in (0.59, 1.15):
        if x > 3:
            pipe(
                [(x, -4.8, zz + h), (6.19, -4.8, zz + h), (6.19, -3.42, zz + h)],
                0.033,
                "Ochre",
            )
        else:
            pipe([(x, -4.8, zz + h), (x, -5.31, zz + h)], 0.033, "Ochre")
    section(
        [(-4.76, zz - 0.16), (-3.35, zz - 0.16), (-3.35, zz - 0.85)], x, 0.12, "Cast"
    )
# Replacement metal hatch facing the line. Real latches and drip edges along the cable duct.
for j in range(7):
    x = -7.91 + 0.966 * j
    block((x, -0.55, 2.49), (0.94, 0.35, 1.55), "Cast")
    block((x, -0.739, 2.49), (0.86, 0.042, 1.42), "Teal" if j != 2 else "Steel")
    block((x, -0.766, 3.14), (0.92, 0.12, 0.044), "Zinc")
    for k in range(6):
        block((x, -0.786, 2.88 - 0.068 * k), (0.64, 0.092, 0.038), "Steel")
    for u in (-0.355, 0.355):
        bolt(x + u, -0.779, 2.144, 0.023)
for y in [-1.91, -2.45, -2.89]:
    cylinder((-6.35, y, 1.71), (-6.35, y, 2.32), 0.231, "Teal", 32)
    cylinder((-6.35, y, 2.32), (-6.35, y, 2.44), 0.278, "Cast", 40)
    dial(-6.35, y, 2.47, 0.095, 0.51, "Copper")
cylinder((-6.35, -3.12, 2.47), (-6.35, -0.69, 2.47), 0.105, "Copper", 24)
for x in [-8.1, -3.6, -0.56, 5.84, 10.75]:
    block((x, -1.82, 1.49), (0.24, 3.93, 0.175), "Cast")
# Pressure controls extracted from the existing Mech Bay source, without the detached floor dressing.
emit("Gallery", 0.004)
bpy.ops.wm.fbx_import(
    filepath=str(D.parent / "EX47E_PhotographicBay/SM_ServiceManifold.fbx")
)
o = bpy.context.selected_objects[0]
mapping = {
    "Housing": "Steel",
    "Rubber": "Black",
    "Galvanized": "Zinc",
    "Ink": "Black",
    "Luminous": "Ice",
    "Gauge": "Porcelain",
    "Ceramic": "Porcelain",
}
for f in o.data.polygons:
    vs = [o.matrix_world @ o.data.vertices[i].co for i in f.vertices]
    if (
        min(-v.y for v in vs) < 3.91
        or max(v.x for v in vs) > 1.09
        or max(v.z for v in vs) > 1.24
    ):
        continue
    mat = o.material_slots[f.material_index].name.split(".")[0]
    a = len(verts)
    verts.extend(point((-3.79 - v.x, -1.86 - v.y - 4.37, 1.61 + v.z)) for v in vs)
    face(list(range(a, len(verts))), mapping.get(mat, mat), f.use_smooth)
bpy.data.objects.remove(o, do_unlink=True)
for x in [-3.49, -4.78]:
    cylinder((x, -1.97, 2.71), (x, -1.97, 3.04), 0.035, "Copper")
    cylinder((x, -1.97, 3.04), (x, -0.75, 3.04), 0.035, "Copper")
    dial(x, -0.856, 3.04, 0.084, 0.1, "Cast")
emit("ControlStand", 0, (-4.14, -1.86, 1.61))
# Through bolted plate girders spanning between remote concrete pile heads.
for i in range(-2, 3):
    x = i * 12 - 2
    for y in (-9.16, -5.42):
        block((x, y, -8.87), (1.52, 1.71, 12.86), "Concrete")
        section(
            [(y - 1.68, -2.37), (y + 1.68, -2.37), (y + 0.82, -4.1), (y - 0.82, -4.1)],
            x,
            1.54,
            "Concrete",
        )
        block((x, y, -2.415), (2.21, 3.23, 0.354), "Concrete")
        for j in range(4):
            block(
                (x, y, -2.24 + j * 0.091),
                (1.34 - j * 0.065, 1.1, 0.073),
                "Black" if j % 2 else "Zinc",
            )
        block((x, y, -1.88), (1.49, 1.23, 0.21), "Steel")
    block((x, -7.23, -2.642), (1.41, 5.69, 0.67), "Concrete")
    block((x, -7.21, -8.02), (0.64, 5.18, 0.94), "Concrete")
    beam((x, -8.65, -7.48), (x, -6, -2.65), 0.31, 0.31, "Cast")
for j in range(6):
    x = -32 + j * 12
    for y in (-9.16, -5.42):
        block((x, y, -1.1), (11.96, 0.13, 1.42), "Teal")
        for z in (-0.368, -1.78):
            block((x, y, z), (11.984, 0.59, 0.102), "Cast")
        for i in range(8):
            xx = x - 5.25 + i * 1.5
            block((xx, y, -1.071), (0.092, 0.485, 1.35), "Cast")
            block((xx, y - 0.261, -1.07), (0.17, 0.061, 1.35), "Steel")
            for z in (-0.53, -1.56):
                bolt(xx, y - 0.302, z, 0.035)
            if y < -8:
                for v in (-0.28, 0.28):
                    for z in (-0.56, -1.56):
                        bolt(xx + v, y - 0.08, z, 0.036)
        block((x, y - 0.094, -1.078), (0.90, 0.068, 1.28), "Steel")
        for u in (-0.31, -0.132, 0.132, 0.31):
            for k in range(6):
                bolt(x + u, y - 0.133, -0.588 - 0.19 * k)
    for i in range(8):
        xx = x - 5.25 + i * 1.5
        block((xx, -7.29, -0.846), (0.139, 3.77, 0.747), "Steel")
        block((xx, -7.29, -1.205), (0.3, 3.77, 0.119), "Cast")
        beam(
            (xx - 0.74, -9.08, -0.899), (xx + 0.74, -5.56, -0.899), 0.112, 0.124, "Cast"
        )
        block((xx, -5.02, -0.226), (1.493, 1.48, 0.199), "Steel")
        block((xx, -5.02, -0.074), (1.493, 1.42, 0.088), "Cast")
        if i % 2:
            block((xx, -9.51, -0.409), (0.86, 0.22, 0.26), "Steel")
            block((xx, -9.642, -0.415), (0.62, 0.042, 0.103), "Ice")
        for k in [-0.375, 0.375]:
            block((xx + k, -7.29, -0.213), (0.264, 4.16, 0.19), "Concrete")
            for y in [-8.07, -6.51]:
                block((xx + k, y, -0.301), (0.256, 0.44, 0.026), "Black")
                for p in [-0.147, 0.147]:
                    cylinder(
                        (xx + k, y + p, 0.001), (xx + k, y + p, 0.048), 0.043, "Zinc", 6
                    )
                block((xx + k, y, -0.085), (0.27, 0.423, 0.073), "Black")
                for p in [-0.152, 0.152]:
                    block((xx + k, y + p, -0.035), (0.12, 0.084, 0.085), "Cast")
# Longitudinal stringers carrying sleepers into the crossheads
for y in [-8.07, -6.51]:
    block((-2, y, -0.588), (72, 0.12, 0.532), "Steel")
    for z in (-0.34, -0.84):
        block((-2, y, z), (72, 0.424, 0.068), "Cast")
    for z, h, w, m in [
        (-0.037, 0.037, 0.219, "Steel"),
        (0.036, 0.116, 0.048, "Cast"),
        (0.12, 0.059, 0.084, "Zinc"),
    ]:
        block((-2, y, z), (72, w, h), m)
for j in range(3):
    y = -9.66
    z = -1.46 + 0.164 * j
    cylinder((-38, y, z), (34, y, z), 0.063, "Black" if j != 2 else "Copper")
for x in range(-36, 34, 3):
    block((x, -9.571, -1.318), (0.17, 0.51, 0.069), "Cast")
    block((x, -9.76, -1.34), (0.13, 0.084, 0.558), "Zinc")
    block((x, -9.46, -1.675), (0.143, 0.63, 0.105), "Steel")
for x in [-3.9, -1.71, 1.1, 5.6, 8.1, 11.1, 14.1]:
    block((x, -9.758, -0.356), (0.87, 0.076, 0.141), "Black")
    for j in range(5):
        beam(
            (x - 0.399 + j * 0.165, -9.826, -0.415),
            (x - 0.33 + j * 0.165, -9.826, -0.302),
            0.069,
            0.023,
            "Ochre",
        )
    block((x, -9.492, -0.37), (0.93, 0.486, 0.15), "Cast")
emit("LineGirders", 0.004)
# Cast name fascia and cable tray, readable from the line.
block((-0.48, -1.42, 9.65), (1.54, 1.18, 8.81), "Steel")
block((-0.48, -2.038, 9.65), (1.425, 0.11, 8.62), "Black")
for dx in (-0.631, 0.631):
    block((-0.48 + dx, -2.128, 9.65), (0.027, 0.044, 8.29), "Porcelain")
for i in range(5):
    z = 5.08 + i * 2.23
    block((-0.48, -0.731, z), (1.79, 1.74, 0.19), "Cast")
    for u in (-1.287, 0.327):
        bolt(u, -1.64, z, 0.063)
block((-0.48, -2.131, 12.89), (1.244, 0.052, 1.118), "Red")
block((-0.48, -2.131, 6.98), (1.244, 0.062, 0.052), "Scarlet")
block((-0.48, -2.142, 6.252), (0.89, 0.054, 0.177), "Scarlet")
for i in range(4):
    u = 3.34 + i * 0.178
    pipe(
        [
            (-0.46, -1.48, 14.007),
            (-0.46, -1.48, 14.41 + i * 0.162),
            (u, -1.48, 14.41 + i * 0.162),
            (u, -0.11, 14.41 + i * 0.162),
        ],
        0.059,
        "Black",
    )
for j in range(4):
    block((3.94, -0.664, 13.945 + j * 0.191), (6.59, 0.23, 0.114), "Cast")
for k in (1, 2.66, 4.49, 6.22):
    block((k, -0.83, 14.236), (0.108, 0.184, 0.804), "Zinc")
for i in range(3):
    pipe(
        [
            (
                -10.13 + 25 * v,
                -3.723 - 0.25 * sin(pi * v) - i * 0.124,
                16.26 - 1.5 * v - (1.79 + 0.293 * i) * sin(pi * v),
            )
            for v in [j / 56 for j in range(57)]
        ],
        0.037 if i else 0.062,
        "Black",
    )
for x, h in [(-10.13, 16.26), (14.87, 14.76)]:
    block((x, -2.12, h), (0.236, 4.22, 0.241), "Cast")
    block((x, -3.81, h), (0.43, 0.84, 0.42), "Steel")
    beam((x, -0.43, h - 2.42), (x, -3.661, h - 0.15), 0.17, 0.151, "Steel")
for j in range(3):
    u = 1.38 + j * 0.207
    cylinder((u, -0.98, 1.61), (u, -0.98, 7.18), 0.060, "Copper")
    for z in [2.22, 3.91, 6.33, 7.18]:
        block((1.59, -0.26, z), (0.82, 1.33, 0.093), "Steel")
        block((1.59, -1.052, z), (0.82, 0.109, 0.081), "Zinc")
block((1.59, -1.182, 3.024), (0.875, 0.57, 1.41), "Cast")
block((1.59, -1.491, 3.024), (0.77, 0.073, 1.34), "Teal")
for i in range(6):
    block((1.59, -1.539, 2.629 + 0.05 * i), (0.585, 0.07, 0.022), "Zinc")
for i in range(2):
    dial(1.41 + i * 0.318, -1.57, 3.37, 0.12, 0.108, "Black")
    dial(1.41 + i * 0.318, -1.636, 3.37, 0.084, 0.035, "Scarlet" if i else "Ice")
for x in [-7.66, -2.33, 3.92, 10.69, 16.18]:
    block((x, -3, 4.49), (0.43, 0.53, 0.18), "Cast")
    block((x, -3, 4.36), (0.4, 0.455, 0.068), "Window")
    for k in range(6):
        block((x - 0.18 + k * 0.072, -3, 4.327), (0.009, 0.52, 0.041), "Black")
    block((x, -3.26, 4.377), (0.403, 0.018, 0.049), "Window")
    block((x, -3, 4.72), (0.153, 0.24, 0.28), "Steel")
    cylinder((x, -3.057, 4.78), (x, -0.224, 4.78), 0.023, "Black")
    block((x, -1.351, 4.623), (0.105, 3.48, 0.136), "Steel")
    beam((x, -2.9, 4.68), (x, -0.22, 5.45), 0.079, 0.079, "Steel")
    block((x, -0.07, 5), (0.195, 0.29, 0.95), "Steel")
# Drops into the isolator with two flexible service loops and fastened vertical trunk
for j in range(2):
    pipe(
        [
            (1.29 + j * 0.32, -1.29, 3.65),
            (1.29 + j * 0.32, -1.29, 3.96),
            (1.38 + j * 0.177, -0.98, 4.056),
        ],
        0.036,
        "Black",
    )
    pipe(
        [
            (1.49 + 0.24 * cos(t) + 0.173 * j, -1.306, 2.52 - 0.571 * sin(t))
            for t in [k * pi / 24 for k in range(25)]
        ],
        0.028,
        "Black",
    )
for x in [-1.93, -7.48]:
    for i in [0, 1, 2]:
        cylinder(
            (x + i * 0.074, -0.929, 1.6), (x + i * 0.074, -0.929, 4.49), 0.025, "Copper"
        )
    for z in [2.03, 3.14, 4.426]:
        block((x + 0.074, -0.691, z), (0.293, 0.571, 0.075), "Cast")
# Lower machinery header sits above a half-round drain. Bolted cover straps span the intake joints.
for j in range(2):
    cylinder(
        (-8.64, -0.941 - j * 0.071, 3.44 + j * 0.143),
        (-1.12, -0.941 - j * 0.071, 3.44 + j * 0.143),
        0.066,
        "Copper" if j else "Cast",
    )
for x in [-8.25, -7, -5.96, -4.29, -3.31, -2.31, -1.43]:
    block((x, -0.765, 3.514), (0.07, 0.71, 0.291), "Cast")
    bolt(x, -1.14, 3.514, 0.031)
for z in [6, 8.7, 11.2, 12.83]:
    for s in [-1, 1]:
        bolt(-0.48 + s * 0.706, -2.118, z, 0.028)
# Conduit runs behind the access landing
for j in range(2):
    pipe(
        [
            (
                x,
                -3.692,
                1.21 - 0.194 * j - (0.241 + j * 0.083) * sin(pi * (x + 7.5) / 5.93),
            )
            for x in [-7.5 + k * 5.93 / 42 for k in range(43)]
        ],
        0.031,
        "Black",
    )
for x in [-7.5, -1.57]:
    block((x, -3.64, 1.26), (0.38, 0.33, 0.64), "Steel")
    block((x, -3.82, 1.26), (0.301, 0.054, 0.557), "Teal")
    for z in [1.07, 1.45]:
        bolt(x, -3.86, z, 0.028)
# Suspended feeds between the two bearing access boxes. The supports repeat every other arch.
for u in [-7.86, -2.24]:
    block((u, -0.92, 3.666), (0.44, 0.398, 0.49), "Steel")
    block((u, -1.161, 3.666), (0.379, 0.106, 0.424), "Teal")
    for dx in [-0.14, 0.14]:
        for dz in [-0.14, 0.14]:
            bolt(u + dx, -1.22, 3.666 + dz, 0.018)
for j in range(3):
    pipe(
        [
            (
                -7.84 + 5.6 * t,
                -1.016 - 0.226 * sin(pi * t),
                3.46 - (0.475 + j * 0.14) * sin(pi * t),
            )
            for t in [k / 54 for k in range(55)]
        ],
        0.039 if j else 0.062,
        "Black",
    )
for x in [-8.1, -6.33, -4.02, -2.71, 1.13, 3.62, 6.6, 9.57]:
    block((x, -3.45, 1.426), (0.26, 0.56, 0.41), "Cast")
    for y in [1.311, 1.565]:
        bolt(x, -3.772, y, 0.038)
for i in range(5):
    x = -7.9 + 1.19 * i
    for j in range(3):
        block((x + j * 0.178, -3.64, 1.35), (0.082, 0.034, 0.223), "Ochre")
# Hinge ears, cutline, keeper and tether below the removable service quadrant
for a in (pi * 0.215, pi * 0.79, pi * 1.21, pi * 1.79):
    x = X0 + 3.52 * cos(a)
    z = H + 3.52 * sin(a)
    block((x, -0.76, z), (0.34, 0.7, 0.51), "Cast")
    block((x, -1.148, z), (0.264, 0.156, 0.347), "Steel")
    for o in [-0.116, 0.116]:
        bolt(x, -1.244, z + o, 0.044)
for x, z in [(-5.08, 6.92)]:
    for i in range(24):
        t = tau * i / 24
        pipe(
            [(x + r * cos(t), -1.20, z + r * sin(t)) for r in (2.7, 2.92)],
            0.012,
            "Zinc",
        )
    for radius in (2.72, 2.90):
        circle(x, -1.20, z, radius, 0.021, "Cast", 96)
    for i in range(4):
        t = pi * 0.25 + i * pi / 2
        dial(x + 2.81 * cos(t), -1.118, z + 2.81 * sin(t), 0.067, 0.218, "Steel", 12)
# Staggered return manifolds and restrictor wheels below the gallery.
for x in [1, 3.77, 9.6, 17.8]:
    block((x, -0.17, -2.06), (1.91, 1.31, 3.47), "Cast")
    for i in range(3):
        p = x - 0.58 + 0.58 * i
        cylinder((p, -1.16, -6), (p, -1.16, 0.88), 0.216, "Teal", 24)
        flange(p, -1.16, -1.72, 0.216)
        dial(p, -1.451, -0.747, 0.137, 0.61, "Copper", 24)
        circle(p, -1.78, -0.747, 0.224, 0.022, "Red", 32)
        for j in range(3):
            t = tau * j / 3
            cylinder(
                (p, -1.78, -0.747),
                (p + 0.226 * cos(t), -1.78, -0.747 + 0.226 * sin(t)),
                0.013,
                "Red",
            )
        for h in (-4.19, 0.87):
            block((p, -0.48, h), (0.38, 1.28, 0.18), "Steel")
            cylinder((p, -1.16, h - 0.09), (p, -1.16, h + 0.09), 0.26, "Cast", 24)
for x in [1, 3.77, 9.6, 17.8]:
    for z in [-6.15, 0.919]:
        block((x, -1.14, z), (1.98, 0.70, 0.36), "Cast")
        for u in (-0.58, 0, 0.58):
            for w in (-0.12, 0.12):
                bolt(x + u + w, -1.502, z, 0.035)
        block((x, -1.56, z), (0.42, 0.068, 0.205), "Teal")
emit("Trunking", 0.005)
# Signal cabinet on its own small cantilever platform at the near rail.
u = -10.01
y = -10.05
block((u, -9.771, -0.383), (1.44, 1.59, 0.178), "Steel")
for dx in [-0.566, 0.566]:
    beam((u + dx, -9.352, -1.625), (u + dx, -10.41, -0.464), 0.12, 0.121, "Cast")
    block((u + dx, -9.437, -1.4), (0.224, 0.227, 0.498), "Cast")
    for z in [-1.54, -1.29]:
        bolt(u + dx, -9.592, z, 0.049)
block((u, y, -0.219), (0.74, 0.61, 0.159), "Teal")
cylinder((u, y, -0.154), (u, y, 2.43), 0.111, "Cast", 32)
for z in [0.051, 0.79, 1.84, 2.24]:
    cylinder((u, y, z), (u, y, z + 0.082), 0.143, "Zinc", 28)
for dx in [-0.25, 0.25]:
    for dy in [-0.20, 0.20]:
        cylinder((u + dx, y + dy, -0.18), (u + dx, y + dy, -0.069), 0.047, "Zinc", 6)
block((u, y, 2.167), (0.859, 0.554, 1.447), "Cast")
block((u, y - 0.285, 2.167), (0.761, 0.061, 1.372), "Black")
for i in range(2):
    z = 1.862 + i * 0.593
    dial(u, y - 0.347, z, 0.258, 0.154, "Steel")
    dial(u, y - 0.438, z, 0.212, 0.051, "RubyLens" if i else "Black")
    circle(u, y - 0.47, z, 0.231, 0.012, "Zinc", 48)
    for k in range(-6, 7):
        dz = k * 0.031
        width = 2 * sqrt(0.207**2 - dz**2)
        block((u, y - 0.47, z + dz), (width, 0.011, 0.007), "Black")
    if i:
        circle(u, y - 0.476, z, 0.203, 0.011, "Scarlet", 48)
    arc(u, z, 0.245, 0.271, -0.14, pi + 0.14, y - 0.562, 0.399, "Steel", 32)
    for dx in [-0.305, 0.305]:
        bolt(u + dx, y - 0.334, z, 0.027)
for k in range(2):
    pipe(
        [
            (u - 0.174 - k * 0.10, y, 1.49),
            (u - 0.174 - k * 0.10, y, 1.16),
            (u - 0.131, y, 0.984),
            (u - 0.129, y, -0.22),
        ],
        0.025,
        "Black",
    )
emit("StopSignal", 0.007, (u, y, -0.383))
word("09", -0.48, -2.168, 12.89, 0.647, "Porcelain", 1.033)
for j, l in enumerate("INTAKE"):
    word(l, -0.48, -2.207, 11.62 - j * 0.789, 0.567, "Ice")
word(
    "REFLUX    /    PRESSURE   HOUSE", -4.826, -1.016, 10.903, 0.209, "Porcelain", 6.59
)
word("B     07", 1.59, -1.536, 3.077, 0.067, "Porcelain")
for j in range(-2, 3):
    word(
        "R C     /    N - " + str(18 + j),
        -5 + j * 12,
        -9.237,
        -1.05,
        0.24,
        "Porcelain",
        1.08,
    )
for j in range(3):
    word(
        "S    " + str(8 + j), 10.22 + j * 2.51, -1.021, 2.758, 0.133, "Porcelain", 0.50
    )
emit("Signs", 0)
(D / "Assembly.json").write_text(json.dumps(modules, indent=2))
bpy.ops.wm.fbx_import(
    filepath=str(pano / "Authoring/Condenser04/Source/SM_C04_Wheel.fbx")
)
wheel = bpy.context.selected_objects[0]
wheel.location = point((X0, 0.444, H))
wheel.scale *= 1.925
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(D / "PressureHouse.blend"), compress=True)
