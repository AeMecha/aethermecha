"""Rebuild the removable knee cover and the cooler in the approved starboard joint frame, in metres."""

from pathlib import Path
from math import sin, cos, tau, pi
import bpy, bmesh, mathutils, numpy as np, json
from mathutils import Vector

root = Path(__file__).resolve().parent
out = root.parents[1] / "Renders/Research/EX47E_ServiceCasting"
bpy.ops.wm.open_mainfile(filepath=str(root.parent / "EX47E_Shin/Starboard_Shin.blend"))
leg = bpy.data.objects["EX47E_ShinStarboard"]
bpy.ops.object.select_all(action="DESELECT")
leg.select_set(True)
bpy.context.view_layer.objects.active = leg
m = leg.data
bm = bmesh.new()
bm.from_mesh(m)
faces = set(bm.faces)
removed = []
verts = set()
while faces:
    first = faces.pop()
    queue = [first]
    group = [first]
    while queue:
        for edge in queue.pop().edges:
            for f in edge.link_faces:
                if f in faces:
                    faces.remove(f)
                    queue.append(f)
                    group.append(f)
    pts = np.array([v.co[:] for f in group for v in f.verts])
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2
    cover = len(group) == 90 and abs(c[1] - 0.201) < 0.001 and c[2] > -0.075
    bolt = len(group) == 590 and abs(c[1] - 0.22745) < 0.001 and abs(c[2] + 0.057) < 0.001
    fin = len(group) == 54 and abs(c[1] - 0.3246) < 0.001 and abs(c[0] + 0.1241) < 0.001
    if cover or bolt or fin:
        removed.append([len(group), c.tolist()])
        verts.update(v.index for f in group for v in f.verts)
bm.free()
assert len(removed) == 9, removed
bpy.context.tool_settings.mesh_select_mode = (True, False, False)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
edit = bmesh.from_edit_mesh(m)
edit.verts.index_update()
for v in edit.verts:
    if v.index in verts:
        v.select_set(True)
bmesh.update_edit_mesh(m)
bpy.ops.mesh.delete(type="VERT")
bpy.ops.object.mode_set(mode="OBJECT")
assert len(m.vertices) > 10000, len(m.vertices)


def material(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgba, 1)
    return mat


paint = material("CrownEnamel", (0.41, 0.39, 0.32))
gasket = material("CompressedSeal", (0.018, 0.022, 0.023))
turned = material("MachinedSeat", (0.36, 0.39, 0.38))
black = material("OxideBolt", (0.06, 0.065, 0.07))
al = material("CoolerAlloy", (0.31, 0.34, 0.35))
sealpaint = material("WitnessLacquer", (0.53, 0.26, 0.053))
things = []


def object_mesh(name, v, f, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], f)
    mesh.materials.append(mat)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    things.append(ob)
    return ob


def active(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def machining(ob, r):
    active(ob)
    mod = ob.modifiers.new("Tool edge radius", "BEVEL")
    mod.width = r
    mod.segments = 3
    mod.limit_method = "ANGLE"
    mod.angle_limit = 0.45
    mod.harden_normals = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in ob.data.polygons:
        p.use_smooth = True
    wn = ob.modifiers.new("Manufacturing normals", "WEIGHTED_NORMAL")
    wn.weight = 45
    wn.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier=wn.name)


def rings(name, rings, mat, close=False):
    n = len(rings[0])
    k = len(rings)
    faces = [
        (i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j)
        for i in range(k if close else k - 1)
        for j in range(n)
    ]
    if not close:
        faces += [tuple(reversed(range(n))), tuple((k - 1) * n + j for j in range(n))]
    return object_mesh(name, [v for ring in rings for v in ring], faces, mat)


outline = [
    (-0.218, -0.083),
    (-0.184, -0.004),
    (-0.095, 0.032),
    (0.118, 0.028),
    (0.204, -0.007),
    (0.223, -0.086),
    (0.135, -0.161),
    (-0.116, -0.170),
]


def contour(profile):
    cx, cz = 0.002, -0.069
    path = []
    for i, pt in enumerate(outline):
        a = np.array(outline[i - 1])
        b = np.array(pt)
        c = np.array(outline[(i + 1) % len(outline)])
        a = b + (0.008 / np.linalg.norm(a - b)) * (a - b)
        c = b + (0.008 / np.linalg.norm(c - b)) * (c - b)
        for t in np.linspace(0, 1, 7):
            path.append((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)
    return [[(cx + (x - cx) * s, y, cz + (z - cz) * s) for x, z in path] for s, y in profile]


def cap(name, profile, mat):
    return rings(name, contour(profile), mat)


back = cap(
    "Knee cover / rear flange",
    [(0.968, 0.178), (0.995, 0.18), (1, 0.183), (1, 0.194), (0.995, 0.196)],
    paint,
)
seal = cap(
    "Knee cover / compressed joint",
    [(0.982, 0.194), (0.993, 0.196), (0.993, 0.199), (0.983, 0.2)],
    gasket,
)
cover = cap(
    "Knee cover / drafted die and crown",
    [
        (0.975, 0.198),
        (0.992, 0.199),
        (0.997, 0.201),
        (0.995, 0.204),
        (0.984, 0.207),
        (0.93, 0.210),
        (0.916, 0.212),
        (0.909, 0.216),
        (0.897, 0.218),
        (0.86, 0.221),
        (0.72, 0.2245),
        (0.53, 0.2265),
        (0.36, 0.2275),
        (0.18, 0.228),
    ],
    paint,
)


def axial(cx, cz, profile, n=64, phase=0):
    return [
        [
            (cx + r * cos(tau * i / n + phase), y, cz + r * sin(tau * i / n + phase))
            for i in range(n)
        ]
        for r, y in profile
    ]


def bore(ob, x, z, r):
    tool = rings("Counterbore tool", axial(x, z, [(r, 0.210), (r, 0.244)]), turned)
    active(ob)
    op = ob.modifiers.new("Milled bolt counterbore", "BOOLEAN")
    op.operation = "DIFFERENCE"
    op.object = tool
    bpy.ops.object.modifier_apply(modifier=op.name)
    things.remove(tool)
    bpy.data.objects.remove(tool, do_unlink=True)


for x in [-0.125, 0.125]:
    bore(cover, x, -0.057, 0.0152)
    # Recess is slightly deeper than the steel seating washer and bolt head.
    boss = rings(
        "Drawn boss / filleted land",
        axial(
            x,
            -0.057,
            [
                (0.0245, 0.219),
                (0.0245, 0.223),
                (0.0237, 0.2239),
                (0.0212, 0.2247),
                (0.0198, 0.2258),
                (0.0188, 0.2276),
                (0.0184, 0.230),
                (0.0177, 0.2308),
                (0.015, 0.2308),
                (0.015, 0.219),
            ],
        ),
        paint,
        True,
    )
    machining(boss, 0.00018)
    washer = rings(
        "Machined counterbore and annular seat",
        axial(
            x,
            -0.057,
            [
                (0.0149, 0.212),
                (0.015, 0.2308),
                (0.0144, 0.231),
                (0.0115, 0.231),
                (0.0112, 0.226),
                (0.009, 0.2258),
                (0.0087, 0.2152),
                (0.0087, 0.212),
            ],
        ),
        turned,
        True,
    )
    # Turned circular crown with a real six-sided blind socket, bridged at matched angular samples.
    socket = axial(
        x, -0.057, [(0.009, 0.222), (0.0105, 0.2259), (0.0105, 0.2297), (0.0096, 0.2303)], 60
    )

    def hex_ring(r, y):
        pts = []
        for j in range(60):
            idx, t = divmod(j, 10)
            t /= 10
            a, b = idx * tau / 6, (idx + 1) * tau / 6
            pts.append(
                (
                    x + r * ((1 - t) * cos(a) + t * cos(b)),
                    y,
                    -0.057 + r * ((1 - t) * sin(a) + t * sin(b)),
                )
            )
        return pts

    screw = rings(
        "Recessed M12 socket head",
        socket + [hex_ring(0.00555, 0.2303), hex_ring(0.005, 0.2297), hex_ring(0.005, 0.2248)],
        black,
    )
    machining(screw, 0.00013)
# A protected flush plug gives access to the greased joint without lifting the whole cover.
px, pz = -0.072, -0.023
bore(cover, px, pz, 0.0114)
plug_seat = rings(
    "Grease port / faced shoulder",
    axial(
        px,
        pz,
        [
            (0.01135, 0.2104),
            (0.01135, 0.2273),
            (0.0106, 0.2279),
            (0.0063, 0.2279),
            (0.0063, 0.2104),
        ],
    ),
    turned,
    True,
)
plug = rings(
    "Grease port / flush hex plug",
    axial(px, pz, [(0.0074, 0.221), (0.0085, 0.2257), (0.0085, 0.2280), (0.0077, 0.2287)], 6, 0.26),
    turned,
)
machining(plug, 0.0003)
# Two separate lacquer dabs mark the last torqued socket across the rotating/fixed interface.
for a, b, y in [(0.0062, 0.0090, 0.23032), (0.0118, 0.0145, 0.23102)]:
    ob = object_mesh(
        "Torque witness / return inspection",
        [
            (0.125 + d, y, -0.057 + h + d * 0.22)
            for d, h in [(a, -0.0007), (b, -0.0006), (b, 0.00065), (a, 0.00072)]
        ],
        [(0, 1, 2, 3)],
        sealpaint,
    )
machining(cover, 0.00065)
# Evaluate the crown normal continuously across the boolean triangulation.
# The rolled perimeter and the vertical walls of the counterbores keep their own normals.
mesh = cover.data
custom = [e.vector.copy() for e in mesh.corner_normals]
for face in mesh.polygons:
    if face.normal.y < 0.88:
        continue
    for i in face.loop_indices:
        co = mesh.vertices[mesh.loops[i].vertex_index].co
        if co.y < 0.219:
            continue
        x, z = (co.x - 0.002) / 0.22, (co.z + 0.069) / 0.10
        r = (x * x + z * z) ** 0.5
        weight = max(0, min(1, (co.y - 0.219) / 0.0025))
        target = Vector((0.058 * x * r, 1, 0.117 * z * r)).normalized()
        custom[i] = custom[i].lerp(target, weight).normalized()
mesh.normals_split_custom_set(custom)
machining(back, 0.00055)
# Eleven tapered fins bridge a common header. Both rails grip their roots, clear of airflow.
for i in range(11):
    z = -0.354 - 0.018 * i
    x = -0.1241

    def section(y, halfwidth, th):
        return [
            (x - halfwidth, y, z - th),
            (x + halfwidth, y, z - th),
            (x + halfwidth, y, z + th),
            (x - halfwidth, y, z + th),
        ]

    fin = rings(
        "Cooler leaf %02d" % (i + 1),
        [
            section(0.3005, 0.0885, 0.0032),
            section(0.3115, 0.0885, 0.0027),
            section(0.343, 0.086, 0.00185),
            section(0.349, 0.0835, 0.00165),
        ],
        al,
    )
    machining(fin, 0.00075)
for x in [-0.207, -0.041]:
    w = 0.0034
    z0 = -0.537
    z1 = -0.348
    strip = rings(
        "Brazed cooler root rail",
        [[(x - w, y, z0), (x + w, y, z0), (x + w, y, z1), (x - w, y, z1)] for y in [0.299, 0.306]],
        turned,
    )
    machining(strip, 0.0008)
# Project both newly made UV sets in the local joint frame. Curved and machined fittings use local projections in Unreal.
for ob in things:
    for name in ("ShadingUV", "BakedAtlas"):
        layer = ob.data.uv_layers.new(name=name)
        for poly in ob.data.polygons:
            axis = max(range(3), key=lambda a: abs(poly.normal[a]))
            for i in poly.loop_indices:
                x, y, z = ob.data.vertices[ob.data.loops[i].vertex_index].co
                if axis == 1:
                    uv = ((x + 0.23) / 0.46, (z + 0.192) / 0.24)
                elif axis == 0:
                    uv = ((y - 0.14) / 0.46, (z + 0.192) / 0.24)
                else:
                    uv = ((x + 0.23) / 0.46, (y - 0.158) / 0.24)
                layer.data[i].uv = uv
    ob.data.uv_layers.active_index = 0
    ob.data.uv_layers[0].active_render = True
# Preserve separately editable manufactured pieces in the blend. FBX imports as one module.
for ob in things:
    if ob.data.materials[0] == paint:
        mat = paint
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        if not nodes.get("Cover paint and ink"):
            bs = nodes.get("Principled BSDF")
            n = nodes.new("ShaderNodeTexImage")
            n.name = "Cover paint and ink"
            n.image = bpy.data.images.load(str(root / "Textures/T_Cap_Color.png"))
            n.image.pack()
            mat.node_tree.links.new(n.outputs["Color"], bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value = 0.33
newv = []
newt = []
for ob in things:
    off = len(newv)
    newv.extend(v.co[:] for v in ob.data.vertices)
    ob.data.calc_loop_triangles()
    newt.extend(tuple(off + j for j in t.vertices) for t in ob.data.loop_triangles)
np.savez_compressed(
    root / "CastingClearance.npz", vertices=np.array(newv), triangles=np.array(newt)
)
bpy.ops.object.select_all(action="DESELECT")
for ob in [leg] + things:
    ob.select_set(True)
bpy.context.view_layer.objects.active = leg
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "EX47E_ServiceCasting.blend"))
bpy.ops.export_scene.fbx(
    filepath=str(root / "SM_EX47E_ServiceCasting.fbx"),
    use_selection=True,
    object_types={"MESH"},
    bake_anim=False,
    axis_forward="-Y",
    axis_up="Z",
    mesh_smooth_type="FACE",
)
(out / "Construction.json").write_text(
    json.dumps(
        {
            "removed_islands": removed,
            "new_parts": [ob.name for ob in things],
            "new_triangles": len(newt),
            "parts_local_bounds_m": np.array([np.min(newv, 0), np.max(newv, 0)]).tolist(),
        },
        indent=2,
    )
)
print("CASTING_EXPORTED", len(leg.data.vertices), len(newt))
