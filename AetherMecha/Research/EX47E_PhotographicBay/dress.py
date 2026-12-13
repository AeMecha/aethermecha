"""One wall-mounted hydraulic service station and its grounded feeder, authored in bay coordinates (cm)."""

from pathlib import Path
from math import cos, sin, tau
import bpy, bmesh
from mathutils import Vector

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bmesh.new()
materials = [
    "Housing",
    "Rubber",
    "Galvanized",
    "Copper",
    "Ochre",
    "Ceramic",
    "Luminous",
    "Gauge",
    "Ink",
]


def world(p):
    return Vector((p[0], -p[1], p[2])) * 0.01


def assign(verts, mat):
    fs = {f for v in verts for f in v.link_faces}
    for f in fs:
        f.material_index = materials.index(mat)
    return fs


def box(p, s, mat, r=0.25):
    vs = bmesh.ops.create_cube(mesh, size=1)["verts"]
    for v in vs:
        v.co = world(tuple(a + b * c for a, b, c in zip(p, s, v.co)))
    fs = assign(vs, mat)
    bmesh.ops.reverse_faces(mesh, faces=list(fs))
    if r:
        bmesh.ops.bevel(
            mesh,
            geom=list({e for f in fs for e in f.edges}),
            offset=min(r, min(s) * 0.21) * 0.01,
            segments=3,
            affect="EDGES",
            clamp_overlap=True,
        )


def rod(a, b, r, mat, n=24):
    a, b = world(a), world(b)
    rot = (b - a).to_track_quat("Z", "Y")
    vs = bmesh.ops.create_cone(
        mesh,
        cap_ends=True,
        cap_tris=False,
        segments=n,
        radius1=r * 0.01,
        radius2=r * 0.01,
        depth=(b - a).length,
    )["verts"]
    for v in vs:
        v.co = rot @ v.co + (a + b) * 0.5
    for f in assign(vs, mat):
        f.smooth = len(f.verts) == 4


def ring(p, r, t, mat, segments=40):
    x, y, z = p
    for i in range(segments):
        a, b = tau * i / segments, tau * (i + 1) / segments
        rod((x + r * cos(a), y, z + r * sin(a)), (x + r * cos(b), y, z + r * sin(b)), t, mat, 10)


def hose(points, r, mat):
    # Continuous Catmull-Rom sweep, eliminating seams between the cable bends.
    ps = [world(p) for p in points]
    control = [ps[0]] + ps + [ps[-1]]
    pts = []
    for i in range(1, len(control) - 2):
        a, b, c, d = control[i - 1 : i + 3]
        for j in range(12):
            t = j / 12
            pts.append(
                0.5
                * (
                    2 * b
                    + (-a + c) * t
                    + (2 * a - 5 * b + 4 * c - d) * t * t
                    + (-a + 3 * b - 3 * c + d) * t**3
                )
            )
    pts.append(ps[-1])
    prev = None
    for i, p in enumerate(pts):
        axis = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
        side = axis.cross(Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 1, 0))).normalized()
        up = axis.cross(side)
        if prev:
            # Transport the previous radial direction to prevent twisting through vertical bends.
            side = (old - axis * old.dot(axis)).normalized()
            up = axis.cross(side)
        old = side
        rr = [
            mesh.verts.new(p + 0.01 * r * (cos(tau * j / 12) * side + sin(tau * j / 12) * up))
            for j in range(12)
        ]
        if prev:
            for j in range(12):
                f = mesh.faces.new([prev[j], prev[(j + 1) % 12], rr[(j + 1) % 12], rr[j]])
                f.material_index = materials.index(mat)
                f.smooth = True
        prev = rr


# A single bank of pressure controls below the old shop header.
box((35, 437, 58), (119, 24, 82), "Housing", 2.1)
box((35, 423, 60), (108, 4, 66), "Rubber", 1.5)
box((35, 420, 60), (105, 4, 63), "Housing", 1.4)
for x in (-13, 83):
    for z in (33, 86):
        rod((x, 416.8, z), (x, 419, z), 1.5, "Galvanized", 6)
for x in (-4, 20):
    rod((x, 417, 75), (x, 412, 75), 8.1, "Galvanized", 44)
    rod((x, 412.1, 75), (x, 411.5, 75), 6.8, "Gauge", 44)
    for j in range(9):
        t = (-0.18 + j * 0.17) * 3.14159
        rod(
            (x + 5 * cos(t), 411.2, 75 + 5 * sin(t)),
            (x + 6.2 * cos(t), 411.2, 75 + 6.2 * sin(t)),
            0.19,
            "Ink",
            6,
        )
    rod((x, 411, 75), (x + 3.1, 411, 78.7), 0.35, "Ink", 8)
for x in (2, 23, 44):
    rod((x, 420, 48), (x, 410, 48), 4.2, "Copper")
    rod((x, 410, 48), (x, 407, 48), 5.4, "Galvanized", 6)
    hose(
        [
            (x, 407, 48),
            (x, 400, 46),
            (x + 1, 398, 32),
            (x + 4, 396, 18),
            (x + 14, 401, 10),
            (x + 30, 415, 18),
            (x + 31, 421, 29),
        ],
        1.55,
        "Rubber",
    )
ring((68, 407, 67), 10, 1.05, "Ochre")
for j in range(3):
    t = tau * j / 3
    rod((68, 408, 67), (68 + 9.4 * cos(t), 407, 67 + 9.4 * sin(t)), 0.75, "Housing")
rod((68, 407, 67), (68, 422, 67), 2.2, "Galvanized")
for x in (-11, 79):
    box((x, 437, 12), (7, 11, 24), "Housing")
    box((x, 437, 1.25), (14, 18, 2.5), "Galvanized")
# Recessed worklight above the gauges, with a shallow hood and wire guard.
box((33, 425, 99), (93, 15, 9), "Housing", 1.25)
box((33, 417, 97.5), (80, 2.7, 3.5), "Luminous", 0.5)
for x in range(-5, 73, 12):
    box((x, 415.2, 98), (1.05, 1.8, 6.5), "Galvanized", 0.18)
# Supply trunk runs beneath the manifold. Flanges connect pipe to wall service.
for x in (-30, 99):
    rod((x, 426, 31), (x, 426, 121), 3.2, "Copper")
    for z in (32, 60, 105, 118):
        rod((x, 426, z), (x, 426, z + 2.8), 4.7, "Galvanized")
# A feeder following the existing floor drain. Keep the whole cable out of the sole's path.
hose(
    [
        (274, -195, 2.15),
        (261, -170, 2.15),
        (244, -144, 5.0),
        (228, -123, 2.15),
        (225, -97, 2.15),
        (233, -68, 2.15),
        (242, -41, 5.0),
        (266, -8, 2.15),
        (284, 51, 2.15),
    ],
    2.05,
    "Rubber",
)
hose(
    [
        (276, -194, 1.0),
        (265, -168, 1.0),
        (250, -141, 3.9),
        (237, -115, 1.0),
        (235, -97, 1.0),
        (243, -62, 3.9),
        (255, -42, 2.0),
        (271, -5, 1.0),
    ],
    0.85,
    "Rubber",
)
# Light breakup from the service lamp's existing overhead cable ladder.
for x in range(97, 169, 15):
    box((x, 257, 161), (4.5, 46, 4), "Housing")
for y in (233, 281):
    box((133, y, 161), (91, 3.2, 6), "Housing")
# Suspend the ladder from the existing overhead beam using threaded rod and bottom nuts.
for x in (95, 171):
    for y in (233, 281):
        rod((x, y, 158), (x, y, 541), 0.75, "Housing", 16)
        rod((x, y, 156), (x, y, 160), 1.65, "Galvanized", 6)
        rod((x, y, 540), (x, 160, 540), 1.8, "Housing", 16)
# Two lines lie in the overhead ladder, so its rungs belong to a utility run.
for j in range(3):
    hose(
        [
            (90, 465 + j * 3, 193 + j * 2),
            (108 + j * 5, 385, 181),
            (108 + j * 5, 278, 165 + j * 0.7),
            (108 + j * 5, 235, 165 + j * 0.7),
            (115 + j * 5, 215, 170),
            (122 + j * 5, 200, 199),
            (123 + j * 5, 197, 236),
        ],
        1.45,
        "Rubber",
    )
# Flush bolted inspection cover on the drain apron. One screw head catches the worklight.
box((207, -95, 0.22), (31, 48, 0.44), "Rubber", 0.18)
box((207, -95, 0.47), (29.8, 46.8, 0.40), "Housing", 0.22)
for x in (194.5, 219.5):
    for y in (-115, -75):
        rod((x, y, 0.615), (x, y, 0.70), 1.42, "Rubber")
        rod((x, y, 0.68), (x, y, 0.76), 0.91, "Galvanized", 16)
        box((x, y, 0.755), (0.25, 1.15, 0.055), "Ink", 0.016)
for y in (-105, -89):
    box((208, y, 0.70), (5.1, 1.55, 0.1), "Rubber", 0.023)
    box((208, y, 0.755), (4.0, 0.39, 0.14), "Galvanized", 0.04)
mesh.normal_update()
uv = mesh.loops.layers.uv.new("Service metal")
for f in mesh.faces:
    axis = max(range(3), key=lambda i: abs(f.normal[i]))
    a, b = [i for i in range(3) if i != axis]
    for l in f.loops:
        l[uv].uv = (l.vert.co[a] / 0.48, l.vert.co[b] / 0.48)
me = bpy.data.meshes.new("Service manifold and feeder")
mesh.to_mesh(me)
mesh.free()
obj = bpy.data.objects.new("Service manifold and feeder", me)
bpy.context.collection.objects.link(obj)
for m in materials:
    me.materials.append(bpy.data.materials.new(m))
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(
    filepath=str(root / "SM_ServiceManifold.fbx"),
    use_selection=True,
    bake_anim=False,
    axis_forward="-Y",
    axis_up="Z",
    mesh_smooth_type="FACE",
)
