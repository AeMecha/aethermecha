"""Author just the starboard shin from the production casting recipes and their local pickup points."""

import ast, json, math, sys
from math import sin, cos, pi, tau
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from inspect_blender import inspection

project = root.parents[1] / "Environments/RefluxCity"
author = project / "OpeningDream/Authoring/EX47E_Industrial"
bpy.ops.wm.read_factory_settings(use_empty=True)
PASS = 5
DESIGN = 4
# Reuse the original joint positions, tube paths and folded-plate outlines, without invoking the full mech build.
for path in [
    project / "DreamsTunnel/Authoring/tunnel.py",
    author / "model.py",
    *[author / (x + ".py") for x in ("castings", "machinery", "cockpit", "industrial")],
]:
    tree = ast.parse(path.read_text())
    tree.body = [
        n
        for n in tree.body
        if isinstance(n, (ast.FunctionDef, ast.ClassDef))
        and (path.name != "tunnel.py" or n.name in ("Batch", "tube", "box"))
    ]
    exec(compile(tree, str(path), "exec"))
g = Batch()
original_cowl = cowl


def cowl(rows, mat="Porcelain", wall=0.024, segments=9):
    original_cowl(rows, mat, wall, max(26, segments * 3))


original_bearing = bearing_plate


def bearing_plate(x, cy, cz, ry, rz, hole, outward, mat):
    # Ten straight forging edges on the exterior, sixty samples on the machined bore.
    outline = [
        (-1, -0.26),
        (-0.94, -0.62),
        (-0.53, -0.94),
        (0.40, -1),
        (0.78, -0.69),
        (0.91, -0.24),
        (0.85, 0.48),
        (0.50, 0.94),
        (-0.37, 1),
        (-0.83, 0.74),
    ]
    outer = []
    bore = []
    for i, (y, z) in enumerate(outline):
        ny, nz = outline[(i + 1) % len(outline)]
        a = math.atan2(z, y)
        sweep_angle = (math.atan2(nz, ny) - a + pi) % tau - pi
        for j in range(6):
            t = j / 6
            theta = a + t * sweep_angle
            outer.append(V((x, cy + ry * (y + (ny - y) * t), cz + rz * (z + (nz - z) * t))))
            bore.append(V((x, cy + hole * cos(theta), cz + hole * sin(theta))))
    travel = V((-outward * 0.031, 0, 0))
    for i in range(len(outer)):
        a, b = outer[i - 1], outer[i]
        c, d = bore[i], bore[i - 1]
        for ring, m in (
            ([a, b, c, d], mat),
            ([p + travel for p in (d, c, b, a)], "Graphite"),
            ([a, a + travel, b + travel, b], "Steel"),
            ([d, c, c + travel, d + travel], "Chrome"),
        ):
            g.face(ring, m)
    for a in (0.28, 2.2, 3.73, 5.12):
        bolt(
            (x + outward * 0.003, cy + ry * 0.70 * cos(a), cz + rz * 0.68 * sin(a)),
            (outward, 0, 0),
            0.013,
        )


def socket(p, axis=(0, -1, 0), r=0.014):
    """Closed head with a true blind hex recess, tapering mouth and load-spreading washer."""
    p = V(p)
    axis = V(axis).normalized()
    u = axis.cross(V((0, 0, 1)) if abs(axis.z) < 0.88 else V((0, 1, 0))).normalized()
    v = axis.cross(u)

    def loop(rad, h, hexagon=False):
        pts = []
        for j in range(24):
            angle = tau * j / 24
            rr = rad * cos(pi / 6) / cos((angle % (pi / 3)) - pi / 6) if hexagon else rad
            pts.append(p + axis * h + rr * (cos(angle) * u + sin(angle) * v))
        return pts

    rings = [
        loop(rad * r, h * r, hexed)
        for rad, h, hexed in [
            (1.06, -0.20, 0),
            (1.06, 0.04, 0),
            (0.95, 0.10, 0),
            (0.88, 0.23, 0),
            (0.84, 0.27, 0),
            (0.47, 0.27, 1),
            (0.40, 0.19, 1),
            (0.40, -0.065, 1),
        ]
    ]
    for j, (aa, bb) in enumerate(zip(rings, rings[1:])):
        band(aa, bb, "Gasket" if j < 2 else "Fitting" if j < 6 else "JointDark")
    g.face(rings[0][::-1], "Gasket")
    g.face(rings[-1], "JointDark")


bolt = socket


def conduit_detail(pts, r, spacing=0.2):
    conduit(pts, r, spacing)
    path = smooth_path(pts, 16)
    for i, j in ((0, 1), (-1, -2)):
        p = path[i]
        axis = (path[j] - p).normalized()
        for h in (0.032, 0.040, 0.048):
            gland(p + axis * h, axis, r * 1.12, r * 0.97, 0.004, "Fitting")
        gland(p + axis * 0.055, axis, r * 1.055, r * 0.975, 0.006, "Gasket")


fluid = conduit_detail
limb("Shin", 1, 0.282, 0.273)
final_leg("Shin", 1, 0.282, 0.273)
leg_structure("Shin", 1)
drive_guard("Shin", 1, 0.282, 0.273)
# Removable conformal inspection lid on the leading enamel casting. Stay inside the original outer fittings.
stations = [
    (-0.095, 0.282 * 0.76, 0.273 * 0.70, 0.024),
    (-0.185, 0.282 * 1.03, 0.273 * 0.99, 0.020),
    (-0.325, 0.282 * 1.015, 0.273 * 0.98, 0.010),
    (-0.418, 0.282 * 0.94, 0.273 * 0.93, 0.005),
]


def outer(a, z, offset):
    lo = next(i for i in range(3) if stations[i][0] >= z >= stations[i + 1][0])
    z0, rx, ry, cy = stations[lo]
    z1, ex, ey, ec = stations[lo + 1]
    t = (z - z0) / (z1 - z0)
    rx += t * (ex - rx)
    ry += t * (ey - ry)
    cy += t * (ec - cy)
    return V(((rx + offset) * sin(a), cy - (ry + offset) * cos(a), z))


def patch_point(u, v, scale, offset):
    # Corner chamfers and plan-view taper track the curvature of the parent pressing.
    reach = 0.57 - 0.07 * abs(2 * v - 1) - 0.08 * max(0, (abs(2 * v - 1) - 0.84) / 0.16)
    return outer(u * reach * scale, -0.258 + (v - 0.5) * 0.168 * scale, offset)


def lid(scale, offset, thick, material, n, m):
    shells = []
    for h in (offset - thick, offset):
        rows = [
            [patch_point(2 * j / n - 1, i / m, scale, h) for j in range(n + 1)]
            for i in range(m + 1)
        ]
        shells.append(rows)
        for i in range(m):
            for j in range(n):
                pts = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
                g.face(pts if h == offset else pts[::-1], material)

    def border(grid):
        return (
            grid[0][:-1]
            + [row[-1] for row in grid[:-1]]
            + grid[-1][:0:-1]
            + [row[0] for row in grid[:0:-1]]
        )

    a, b = map(border, shells)
    band(a, b, material)


lid(1.045, 0.0045, 0.007, "Gasket", 20, 8)
lid(1.0, 0.0125, 0.008, "ServiceLid", 24, 8)
for a in (-0.395, 0.395):
    for z in (-0.320, -0.196):
        normal = V((sin(a), -cos(a), 0.01)).normalized()
        socket(outer(a, z, 0.012), normal, 0.010)
# Twin cable glands and a retainer at the fixed end of both existing ram barrels.
for sign in (-1, 1):
    a = V(
        (
            sign * 0.282 * (0.68 if sign < 0 else 0.55),
            0.117 if sign < 0 else 0.148,
            -0.185 if sign < 0 else -0.302,
        )
    )
    b = V(
        (
            sign * 0.282 * (0.65 if sign < 0 else 0.53),
            0.104 if sign < 0 else 0.124,
            -0.89 if sign < 0 else -0.917,
        )
    )
    axis = (b - a).normalized()
    r = 0.065 if sign < 0 else 0.052
    for t, rad, width, mat in (
        (0.60, 1.11, 0.011, "Fitting"),
        (0.625, 0.90, 0.010, "Gasket"),
        (0.645, 0.72, 0.007, "Fitting"),
    ):
        gland(a + (b - a) * t, axis, r * rad, r * 0.545, width, mat)
colors = {
    "Porcelain": (0.54, 0.52, 0.45),
    "ServiceLid": (0.43, 0.45, 0.42),
    "Steel": (0.16, 0.17, 0.18),
    "Chrome": (0.56, 0.60, 0.62),
    "Fitting": (0.36, 0.34, 0.29),
    "Graphite": (0.046, 0.054, 0.058),
    "Rubber": (0.017, 0.02, 0.02),
    "Gasket": (0.024, 0.025, 0.024),
    "JointDark": (0.047, 0.05, 0.048),
    "Amber": (1, 0.19, 0.013),
    "Coolant": (1, 0.14, 0.002),
    "Sleeve": (0.70, 0.28, 0.04),
}
mesh = bpy.data.meshes.new("Shin cage")
mesh.from_pydata(g.v, [], g.faces)
mesh.update()
for name in g.materials:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colors[name], 1)
    mesh.materials.append(mat)
mesh.polygons.foreach_set("material_index", g.mi)
uv = mesh.uv_layers.new(name="OriginalDetail")
uv.data.foreach_set("uv", [c for pair in g.uv for c in pair])
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000009)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
for face in bm.faces:
    face.smooth = True
for e in bm.edges:
    e.smooth = e.is_manifold and e.calc_face_angle(0) < 0.49
bm.to_mesh(mesh)
bm.free()
mesh.update()
ob = bpy.data.objects.new("EX47E_ShinStarboard", mesh)
bpy.context.collection.objects.link(ob)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bevel = ob.modifiers.new("Edge finishing radius 1.4 mm", "BEVEL")
bevel.width = 0.0014
bevel.segments = 2
bevel.limit_method = "ANGLE"
bevel.angle_limit = 0.49
bevel.harden_normals = True
normal = ob.modifiers.new("Face weighted casting normals", "WEIGHTED_NORMAL")
normal.keep_sharp = True
normal.weight = 35
# Unique baked coordinates use the editable cage. Bevel faces are unwrapped together with the final geometry.
basecopy = ob.copy()
basecopy.data = ob.data.copy()
archive = bpy.data.collections.new("Editable source")
bpy.context.scene.collection.children.link(archive)
archive.objects.link(basecopy)
archive.hide_render = True
archive.hide_viewport = True
for m in list(ob.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)
mesh = ob.data
mesh.uv_layers.new(name="BakedAtlas")
mesh.uv_layers.active_index = 1
# Reserve the most density for the service opening and enamel. Peel each material group
# independently so its charts can be scaled without tearing a shared island.
bpy.context.tool_settings.mesh_select_mode = (False, False, True)
for group, detail in [
    (("ServiceLid",), 3.6),
    (("Porcelain",), 2.15),
    (tuple(n for n in g.materials if n not in ("ServiceLid", "Porcelain")), 1.0),
]:
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    faces = [f for f in mesh.polygons if g.materials[f.material_index] in group]
    for f in faces:
        f.select = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(61), island_margin=0.0007, area_weight=0.35)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.calc_loop_triangles()
    layer = mesh.uv_layers[1].data
    area = 0
    for tr in mesh.loop_triangles:
        if g.materials[tr.material_index] in group:
            a, b, c = [layer[i].uv for i in tr.loops]
            area += abs((b - a).cross(c - a)) * 0.5
    gain = detail * math.sqrt(sum(f.area for f in faces) / area)
    for f in faces:
        for i in f.loop_indices:
            layer[i].uv *= gain
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(
    rotate=True, scale=True, margin_method="FRACTION", margin=0.00085, shape_method="AABB"
)
bpy.ops.object.mode_set(mode="OBJECT")
mesh.uv_layers[0].active_render = True
# Unreal computes tangent vectors from UV0. Keep the legacy animated plumbing coordinates
# on the optical slots and give all baked opaque slots the atlas tangent frame.
uv0, atlas = mesh.uv_layers
for face in mesh.polygons:
    if g.materials[face.material_index] not in ("Coolant", "Sleeve", "Amber"):
        for i in face.loop_indices:
            uv0.data[i].uv = atlas.data[i].uv
uv0.name = "ShadingUV"
# Preserve the evaluated corner normals in the export and in the surface baker.
mesh.calc_loop_triangles()
verts = np.array([v.co[:] for v in mesh.vertices], np.float32)
tri = np.array([t.vertices[:] for t in mesh.loop_triangles], np.int32)
loops = np.array([t.loops[:] for t in mesh.loop_triangles], np.int32)
uvs = np.array([l.uv[:] for l in mesh.uv_layers[1].data], np.float32)
norms = np.array([n.vector[:] for n in mesh.corner_normals], np.float32)
np.savez_compressed(
    root / "BakeMesh.npz",
    vertices=verts,
    triangles=tri,
    uv=uvs[loops],
    normals=norms[loops],
    material=np.array([t.material_index for t in mesh.loop_triangles], np.uint8),
    names=np.array(g.materials),
)
# Manufacturing relief master, high-only. Soft stamping dies and a coined border on the inspection lid.
hi = Batch()
prev = g
g = hi
N, M = 128, 80
high = []


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


for i in range(M + 1):
    row = []
    for j in range(N + 1):
        u = j / N * 2 - 1
        v = i / M
        lands = sum(
            0.0027
            * (1 - smooth(0.023, 0.067, abs(v - h - 0.016 * u)))
            * (1 - smooth(0.49, 0.76, abs(u)))
            for h in (0.32, 0.49, 0.66)
        )
        rim = 0.0015 * (1 - smooth(0.009, 0.044, abs(max(abs(u), abs(2 * v - 1)) - 0.86)))
        row.append(patch_point(u, v, 1.0, 0.0125 + lands + rim))
    high.append(row)
for i in range(M):
    for j in range(N):
        g.face([high[i][j], high[i][j + 1], high[i + 1][j + 1], high[i + 1][j]], "ServiceLid")
hmesh = bpy.data.meshes.new("Stamping die surface")
hmesh.from_pydata(g.v, [], g.faces)
hmesh.update()
bm = bmesh.new()
bm.from_mesh(hmesh)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
bm.to_mesh(hmesh)
bm.free()
high_ob = bpy.data.objects.new("High - embossed service lid", hmesh)
archive.objects.link(high_ob)
hmesh.calc_loop_triangles()
np.savez_compressed(
    root / "Die.npz",
    vertices=np.array([v.co[:] for v in hmesh.vertices], np.float32),
    triangles=np.array([p.vertices[:] for p in hmesh.loop_triangles], np.int32),
)
g = prev
bpy.context.scene.render.engine = "CYCLES"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Starboard_Shin.blend"))
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(
    filepath=str(root / "SM_EX47E_ShinService.fbx"),
    use_selection=True,
    object_types={"MESH"},
    bake_anim=False,
    axis_forward="-Y",
    axis_up="Z",
    mesh_smooth_type="FACE",
)
inspection(ob, "Refined", wire_source=basecopy.data)
