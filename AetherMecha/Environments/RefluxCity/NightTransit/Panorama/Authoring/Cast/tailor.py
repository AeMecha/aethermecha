import sys, bpy, numpy as np, math, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_cast import SOURCES, HERE, ROOT, audit
from faces import *

sys.path.insert(0, str(ROOT / "Characters/Jay/ReferenceEdition/Scripts"))
import atelier as sew
from mathutils.bvhtree import BVHTree
from math import sin, cos, pi

bpy.context.preferences.filepaths.save_version = 0


def prep(name):
    bpy.ops.wm.open_mainfile(filepath=str(SOURCES[name]))
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    sew.ARM = arm
    sew.MATERIALS = {m.name: m for m in bpy.data.materials}
    face = bpy.data.objects["Face"]
    ry = name == "Ryder"
    revise_face(face, ry)
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or o == face:
            continue
        vs = read(o, o.data.vertices)
        x, y, z = vs.T.copy()
        if o.name == "Body":
            vs = form(vs, ry)
            if ry:
                # Clear the hidden clavicles from the new yoke under shoulder rotation.
                tuck = (
                    ease(0.055, 0.092, abs(x))
                    * (1 - ease(0.122, 0.157, abs(x)))
                    * ease(1.41, 1.44, z)
                    * (1 - ease(1.471, 1.493, z))
                )
                vs[:, 2] -= 0.027 * tuck
                vs[:, 0] *= 1 - 0.12 * tuck
        elif o.name.startswith("Short brown"):
            vs = comb(vs, False)
        elif ry and (
            any(
                p in o.name
                for p in ("lens", "Brow rail", "temple", "hinge", "Hinge", "bridge")
            )
        ):
            vs[:, 0] -= np.sign(x) * 0.005 * ease(-0.047, 0.010, y)
            vs[:, 1] += 0.0032 * (1 - ease(-0.100, -0.053, y))
            vs[:, 2] += 0.0014 * ease(-0.040, 0.018, y)
            if "optical" in o.name:
                vs[:, 1] -= 0.0025 * np.clip(
                    1 - ((abs(x) - 0.046) / 0.039) ** 2 - ((z - 1.606) / 0.016) ** 2,
                    0,
                    1,
                )
        else:
            continue
        write(o, o.data.vertices, vs)
        o.data.update()
    if ry:
        from details import auricle

        d = face.data
        tree = BVHTree.FromPolygons(
            [face.matrix_world @ p.co for p in d.vertices],
            [list(p.vertices) for p in d.polygons if p.material_index == 5],
        )
        mat = sew.MATERIALS["Ryder_Skin"].copy()
        mat.name = "Ryder_Ear"
        sew.MATERIALS[mat.name] = mat
        for s in [-1, 1]:
            auricle(s, tree, sew)
    bpy.context.view_layer.update()
    return arm, face


def drape(vs, ry):
    x, y, z = vs.T.copy()
    r = abs(x)
    # Shallow biased compression pleats which originate at the front axilla, fade across the sternum.
    m = ease(0.043, 0.134, r) * (1 - ease(0.19, 0.255, r)) * ease(0.018, 0.057, -y)
    relief = np.zeros(len(x))
    for i, (level, slope, amp) in enumerate(
        [
            (1.32, 0.56, 0.0045),
            (1.274, 0.78, 0.004),
            (1.217, 0.90, 0.0027),
            (1.371, 0.31, 0.0027),
        ]
    ):
        a = (
            z
            - level
            - slope * (r - 0.123)
            - np.sign(x) * (0.008 + i * 0.002)
            + 0.004 * np.sin(51 * x + i)
        )
        relief += amp * (
            np.exp(-((a / 0.012) ** 2)) - 0.88 * np.exp(-(((a + 0.013) / 0.010) ** 2))
        )
    vs[:, 1] -= m * relief
    # Pull at the bent elbow and extra ease on the outside of each sleeve.
    t = np.arctan2(z - 1.397, -y - 0.008)
    w = ease(0.18, 0.255, r) * (1 - ease(0.408, 0.443, r))
    pleats = np.sin(
        125 * r + 1.54 * np.sin(t * 2.05) + 0.73 * np.sign(x)
    ) + 0.35 * np.sin(181 * r + t * 3)
    q = w * (0.0021 + 0.002 * ease(0.27, 0.36, r)) * pleats
    vs[:, 1] -= np.cos(t) * q
    vs[:, 2] += np.sin(t) * q
    return vs


def fabric_point_weights(p):
    r = abs(p.x)
    limb = sew.arm_weights(p)
    w = sew.torso(p)
    w = {w: 1.0} if isinstance(w, str) else w
    f = float(ease(0.112, 0.275, r) * ease(1.26, 1.384, p.z + 0.55 * max(0, r - 0.16)))
    return {
        k: v * (1 - f) + limb.get(k, 0) * f for k, v in {**limb, **w}.items() if k in w
    } | {k: v * f for k, v in limb.items() if k not in w}


def subdiv(o):
    bpy.context.view_layer.objects.active = o
    sub = o.modifiers.new("Ease stitch bed", "SUBSURF")
    sub.levels = 1
    bpy.ops.object.modifier_move_to_index(modifier=sub.name, index=0)
    bpy.ops.object.modifier_apply(modifier=sub.name)


def wardrobe(ry, arm):
    if ry:
        for o in list(bpy.context.scene.objects):
            if o.type != "MESH" or o.name in ["Face", "Body"]:
                continue
            if any(
                k in o.name.lower()
                for k in (
                    "jacket",
                    "shirt",
                    "sleeve",
                    "zip",
                    "cuff",
                    "lapel",
                    "collar",
                    "chest patch",
                    "pocket flap",
                    "flap stitching",
                    "pocket snap",
                    "attachment tab",
                    "service yoke",
                    "pocket welt",
                    "guild back badge",
                )
            ):
                bpy.data.objects.remove(o, do_unlink=True)
        with bpy.data.libraries.load(str(SOURCES["Jay"])) as (fr, to):
            to.objects = [k for k in fr.objects if "welded raglan" in k]
        shell = to.objects[0]
        bpy.context.collection.objects.link(shell)
        shell.parent = arm
        shell.modifiers[0].object = arm
        shell.name = "Mechanic | continuous armholes"
        for i, mat in enumerate(["Shell", "Lapel", "Binding", "Shell"]):
            shell.data.materials[i] = sew.MATERIALS["Ryder_" + mat]
        v = read(shell, shell.data.vertices)
        x, y, z = v.T.copy()
        r = abs(x)
        torso = 1 - ease(0.124, 0.245, r)
        v[:, 1] *= 1.20 + torso * (0.17 + 0.14 * (1 - ease(1.35, 1.452, z)))
        v[:, 1] -= 0.005 * torso
        v[:, 0] = np.sign(x) * np.interp(
            r,
            [0, 0.113, 0.165, 0.212, 0.260, 0.315, 0.37, 0.43, 0.50, 0.545],
            [0, 0.129, 0.189, 0.233, 0.272, 0.315, 0.343, 0.379, 0.41, 0.435],
        )
        v[:, 2] += (z - 1.397) * (0.20 - 0.16 * torso) * ease(0.119, 0.214, r)
        v[:, 2] -= 0.038 * (1 - ease(1.03, 1.21, z)) * torso
        v = drape(v, True)
        write(shell, shell.data.vertices, v)
        # Rebind the shortened rolled sleeve by position instead of compressing elbow weights.
        for vt in shell.data.vertices:
            if abs(vt.co.x) < 0.095:
                continue
            for g in list(vt.groups):
                shell.vertex_groups[g.group].remove([vt.index])
            for k, value in fabric_point_weights(vt.co).items():
                if value > 0.000001:
                    (shell.vertex_groups.get(k) or shell.vertex_groups.new(name=k)).add(
                        [vt.index], value, "REPLACE"
                    )
        shell.data.update()
    else:
        shell = next(o for o in bpy.context.scene.objects if "welded raglan" in o.name)
        for o in list(bpy.context.scene.objects):
            if o.type != "MESH":
                continue
            if o.name.startswith("Beanie"):
                subdiv(o)
            if not o.data.materials[0].name.startswith("JayFlight_"):
                continue
            v = read(o, o.data.vertices)
            write(o, o.data.vertices, drape(v, False))
            o.data.update()
            if o.name.startswith("Front panel"):
                # Recess the LED into the outer gasket while keeping the continuous luminous core.
                v = read(o, o.data.vertices)
                v[:, 1] += 0.0008
                write(o, o.data.vertices, v)
    tree = BVHTree.FromPolygons(
        [v.co.copy() for v in shell.data.vertices],
        [list(p.vertices) for p in shell.data.polygons],
    )

    def fit(x, z, d=0.0015):
        p, n, f, _ = tree.ray_cast((x, -0.45, z), (0, 1, 0), 0.51)
        assert p is not None, (x, z)
        return p + n * d

    def bind(p):
        # Transfer material-layer weights barycentrically from the local supporting shell.
        from mathutils.geometry import closest_point_on_tri, barycentric_transform

        hit, normal, k, _ = tree.find_nearest(p)
        vs = [shell.data.vertices[i] for i in shell.data.polygons[k].vertices]
        tr = min(
            [(vs[0], vs[j - 1], vs[j]) for j in range(2, len(vs))],
            key=lambda t: (closest_point_on_tri(hit, *[v.co for v in t]) - hit).length,
        )
        w = barycentric_transform(
            hit,
            *[v.co for v in tr],
            Vector((1, 0, 0)),
            Vector((0, 1, 0)),
            Vector((0, 0, 1)),
        )
        vals = {}
        for a, v in zip(w, tr):
            for g in v.groups:
                name = shell.vertex_groups[g.group].name
                vals[name] = vals.get(name, 0) + max(a, 0) * g.weight
        total = sum(vals.values())
        return {k: w / total for k, w in vals.items()}

    def stitched(path, r, mat, name, bind=bind, spacing=0.006):
        # Short raised saddle stitches with the same weight field as their panel.
        ds = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        rows = []
        faces = []
        uv = []

        def at(d):
            return Vector([np.interp(d, ds, v) for v in np.array(path).T])

        for t in np.arange(0, ds[-1] - spacing, spacing):
            p = at(t)
            q = at(t + spacing * 0.58)
            n = (q - p).normalized()
            u = n.cross(Vector((0, 1, 0))).normalized()
            v = u.cross(n)
            j = len(rows)
            for a in [p, q]:
                rows.extend(
                    a + r * (u * cos(t * pi / 2) + v * sin(t * pi / 2))
                    for t in range(4)
                )
            for i in range(4):
                k = (i + 1) % 4
                faces.append([j + i, j + k, j + k + 4, j + i + 4])
                uv.append([(0, 0), (1, 0), (1, 1), (0, 1)])
        sew.mesh(name, rows, faces, uv, mat, bind)

    if ry:
        # Upright double-return storm collar with rolled upper edge and two lines of binding.
        chest = "J_Bip_C_UpperChest"

        def stand(t, k, w=0):
            a = 0.575 + (0.24 * k) + (2 * pi - 1.15 - 0.48 * k) * t
            lift = (0.064 - 0.014 * cos(a)) * ease(0, 0.054, min(t, 1 - t)) ** 0.25
            return Vector(
                (
                    (0.103 + 0.014 * k + w) * sin(a),
                    -0.004 - (0.101 + 0.007 * k + w) * cos(a),
                    1.435 + k * (float(lift) + 0.008),
                )
            )

        rows = [
            [stand(i / 96, h, w) for i in range(97)]
            for h, w in [
                (0, -0.002),
                (0.09, 0),
                (0.35, 0.002),
                (0.84, 0.003),
                (0.98, 0.004),
                (1, 0.002),
                (0.99, -0.002),
                (0.86, -0.004),
                (0.22, -0.007),
                (0, -0.007),
            ]
        ]
        sew.surface(
            "High stand | turned edge", rows, "Ryder_Lapel", chest, repeat=(2, 0.45)
        )
        sew.tube("Collar welt", rows[5], 0.00145, "Ryder_Binding", chest)
        sew.tube(
            "Inset facing",
            [stand(i / 96, 0.84, 0.0036) for i in range(97)],
            0.00074,
            "Ryder_Shell",
            chest,
        )
        for s in (-1, 1):
            # The stripe now conforms to and bends with one continuous front.
            def band(u, v):
                return fit(
                    s * (0.054 + 0.176 * u),
                    1.367 + 0.013 * sin(u * pi * 0.85) + 0.019 * u + 0.017 * v,
                    0.0025,
                )

            rows = [[band(i / 56, j / 5) for i in range(57)] for j in range(6)]
            sew.surface(
                "Yoke | orange inset",
                rows,
                "Ryder_Enamel",
                bind,
                repeat=(0.8, 0.1),
                flip=s < 0,
            )
            for j in (0, 5):
                sew.tube("Yoke piping", rows[j], 0.0013, "Ryder_Binding", bind, n=6)
            stitched(
                [p + Vector((0, -0.0007, 0.002)) for p in rows[0]],
                0.00048,
                "Ryder_Binding",
                "Yoke lockstitch",
            )

            def lap(u, v):
                z = 1.013 + u * 0.427
                x = 0.016 + 0.052 * ease(1.293, 1.445, z) + 0.004 * sin(pi * u)
                return fit(s * (float(x) + v), z, 0.0028 + 0.0022 * ease(1.25, 1.38, z))

            line = [lap(i / 88, 0) for i in range(89)]
            sew.surface(
                "Folded storm placket",
                [
                    [lap(i / 88, x) for x in (-0.007, 0, 0.018, 0.023)]
                    for i in range(89)
                ],
                "Ryder_Lapel",
                bind,
                repeat=(0.2, 2),
                flip=s < 0,
            )
            sew.tube("Graphite zip tape", line, 0.0038, "Ryder_Binding", bind)
            stitched(
                [p + Vector((0, -0.0034, 0)) for p in line],
                0.0013,
                "Ryder_Bronze",
                "Antique brass coil",
                spacing=0.0041,
            )
            stitched(
                [lap(i / 88, 0.016) + Vector((0, -0.0007, 0)) for i in range(89)],
                0.00048,
                "Ryder_Shell",
                "Placket felled seam",
            )
            # Functional strapped seam with ribbing and a woven patch.
            strap = [
                [
                    fit(
                        s * (0.123 - 0.047 * j / 44 + 0.033 * i / 6),
                        1.219 + 0.234 * j / 44,
                        0.005 + 0.0014 * sin(pi * i / 6),
                    )
                    for i in range(7)
                ]
                for j in range(45)
            ]
            sew.surface(
                "Harness webbing",
                strap,
                "Ryder_Binding",
                bind,
                repeat=(0.34, 1.4),
                flip=s < 0,
            )
            for i in [1, 5]:
                stitched(
                    [r[i] + Vector((0, -0.0014, 0)) for r in strap],
                    0.00055,
                    "Ryder_Shell",
                    "Rig stitching",
                )
            badge = [
                [
                    fit(s * (0.081 + 0.077 * i / 16), 1.27 + 0.076 * j / 16, 0.010)
                    for i in range(17)
                ]
                for j in range(17)
            ]
            sew.surface(
                "Mechanic badge" if s > 0 else "Pen sleeve",
                badge,
                "Ryder_Insignia" if s > 0 else "Ryder_Lapel",
                bind,
                flip=s < 0,
            )
            for i in [0, 16]:
                sew.tube("Bound pocket", badge[i], 0.0016, "Ryder_Binding", bind)
                sew.tube(
                    "Bound pocket", [r[i] for r in badge], 0.0016, "Ryder_Binding", bind
                )
    else:
        for s in (-1, 1):
            rail = [fit(s * 0.009, z, 0.0013) for z in np.linspace(1.05, 1.45, 88)]
            sew.tube("Zip guard raised lip", rail, 0.0013, "JayFlight_BondedSeam", bind)
            stitched(
                [fit(s * 0.013, z, 0.00155) for z in np.linspace(1.052, 1.447, 88)],
                0.00049,
                "JayFlight_Graphite",
                "Ruby | front stitch",
                spacing=0.0051,
            )
            path = [
                fit(
                    s * (0.106 + 0.041 * math.sin(t * pi * 0.67)),
                    1.438 - 0.189 * t,
                    0.0017,
                )
                for t in np.linspace(0, 1, 64)
            ]
            sew.tube(
                "Raglan seam | shadow cord", path, 0.0014, "JayFlight_BondedSeam", bind
            )
            stitched(
                [p + Vector((s * 0.0026, -0.00075, 0)) for p in path],
                0.00058,
                "JayFlight_Graphite",
                "Raglan seam | top stitch",
            )
        collar = next(
            o for o in bpy.context.scene.objects if o.name.startswith("Split flight")
        )
        line = [p for p in read(collar, collar.data.vertices)[130:195]]
        sew.tube(
            "Collar | bound seam",
            line,
            0.00115,
            "JayFlight_BondedSeam",
            "J_Bip_C_UpperChest",
        )
        stitched(
            line,
            0.00056,
            "JayFlight_Graphite",
            "Collar | double lock",
            bind=lambda p: "J_Bip_C_UpperChest",
        )


def output(name, arm, face):
    path = HERE / ("SK_" + name + "_Cast")
    info = audit(name)
    (HERE / (name + "_revised.json")).write_text(json.dumps(info, indent=1))
    bpy.ops.wm.save_as_mainfile(filepath=str(path) + ".blend", compress=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        layers = o.data.uv_layers
        working = next((l for l in layers if l.active_render), None) or layers.active
        for l in list(layers):
            if l.name != working.name:
                layers.remove(l)
        working.name = "Surface"
        layers.active_index = 0
        working.active_render = True
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = face
    bpy.ops.object.join()
    face.name = face.data.name = "Ryder" if name == "Ryder" else "JayReference"
    arm.hide_set(False)
    arm.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=str(path) + ".fbx",
        use_selection=True,
        object_types={"MESH", "ARMATURE"},
        bake_anim=False,
        add_leaf_bones=False,
        use_mesh_modifiers=False,
        mesh_smooth_type="FACE",
        axis_forward="-Y",
        axis_up="Z",
        path_mode="STRIP",
    )


if __name__ == "__main__":
    for n in SOURCES:
        arm, face = prep(n)
        wardrobe(n == "Ryder", arm)
        output(n, arm, face)
