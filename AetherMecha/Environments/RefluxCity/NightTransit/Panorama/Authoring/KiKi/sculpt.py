"""Cast-compatible shot correctives, with the original skeleton and expression deltas."""

from pathlib import Path
import sys, json, bpy
import numpy as np

HERE = Path(__file__).resolve().parent
CAST = HERE.parent / "Cast"
sys.path.insert(0, str(CAST))
from faces import read, write, ease


def sculpt(o, ry):
    keys = o.data.shape_keys.key_blocks
    m = np.zeros(len(o.data.vertices), int)
    uv = np.zeros((len(m), 2))
    for face in o.data.polygons:
        for i, j in zip(face.vertices, face.loop_indices):
            m[i] = face.material_index
            uv[i] = o.data.uv_layers.active.data[j].uv
    orig = read(o, keys[0].data)
    x, y, z = (orig * 1000.0).T
    x = x + (0.68 if ry else 0.51)
    r = abs(x)
    l = z - (1545.62 if ry else 1535.98)
    front = ease(59, 99, -y)
    brow = m == 0
    ocular = ((m >= 2) & (m <= 4)) | ((m >= 6) & (m <= 8))

    def bell(a, b):
        return np.exp(-((a / b) ** 2))

    base = orig * 1000.0
    # Release the acute V under the glasses. Carry the lid contour and waterline together.
    base[:, 2] += brow * (
        (6.5 if ry else 3.2) * ease(54, 14, r) - 1.1 * ease(42, 74, r)
    )
    if ry:
        orbit = bell(z - 1604, 19) * bell(r - 49, 31) * ease(49, 83, -y)
        base[:, 2] += np.where(
            ocular | ((m == 5) & (z > 1580)), orbit * (1.8 + 0.10 * (z - 1605)), 0.0
        )
        # A small bridge and malar adjustment retains his longer nose and the mature jaw.
        base[:, 1] += front * (
            1.9 * bell(x, 17) * bell(z - 1580, 15)
            - 1.7 * bell(r - 52, 23) * bell(z - 1575, 18)
        )
    # Tuck the dental arc into the mouth. Do not move the inner lip edge.
    tooth = (m == 1) & (uv[:, 0] < 0.5) & (uv[:, 1] > 0.5)
    base[:, 1] += tooth * 2.35
    base[:, 2] += tooth * 0.56 * ease(-3, 2, l)
    delta = base / 1000 - orig
    for k in list(keys):
        write(o, k.data, read(o, k.data) + delta)
    write(o, o.data.vertices, base / 1000.0)
    # Displacements in mm. Shape fields include the lip seam, moustache, cheeks and the jaw tufts.
    controls = {}

    def shape(key, dx=0, dy=0, dz=0):
        d = np.zeros_like(base)
        d[:, 0] = dx
        d[:, 1] = dy
        d[:, 2] = dz
        if ry:
            # Keep each fiber's tangent by carrying the tuft at its shared root.
            hair = d[m == 9].reshape((-1, 6, 3))
            d[m == 9] = np.repeat(hair[:, :2].mean(1), 6, axis=0)
        assert np.isfinite(d).all()
        controls[key] = d
        k = o.shape_key_add(name="Face.M_F00_000_00_Fcl_Act_" + key, from_mix=False)
        write(o, k.data, (base + d) / 1000.0)

    cheek = front * bell(r - 45, 24) * bell(l - 23, 19)
    for sign, side in [(1, "L"), (-1, "R")]:
        w = ease(-6, 17, x * sign)
        corner = front * bell(r - (32 if ry else 25), 17) * bell(l, 12)
        shape(
            "Corner" + side,
            sign * 3.9 * corner * w,
            (2.6 * corner - 1.1 * cheek) * w,
            (7.2 * corner + 1.24 * cheek) * w,
        )
        shape(
            "Cheek" + side, sign * 0.82 * cheek * w, -2.35 * cheek * w, 3.6 * cheek * w
        )
        shape("Arch" + side, dz=w * brow * (4.5 + 4.6 * bell(r - 36, 26)))
    lips = front * bell(x, 22) * bell(l, 8.5)
    shape(
        "Purse",
        -4.8 * front * np.tanh(x / 17) * bell(x, 35) * bell(l, 12),
        -3.6 * lips,
        0.24 * lips,
    )
    shape("Press", dy=-0.76 * lips, dz=-1.35 * lips * np.tanh(l / 3.5))
    shape("Labial", dy=1.45 * lips * ease(1, -4, l), dz=1.8 * lips * ease(1, -3, l))
    jaw = ease(0, -26, l) * ease(22, 92, -y) * ease(96, 48, r)
    shape("Jaw", dy=1.26 * jaw, dz=-3.1 * jaw)
    return {k: float(np.linalg.norm(d, axis=1).max()) for k, d in controls.items()}


def output(name, arm, face):
    path = HERE / ("SK_" + name + "_KiKi")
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
    rec = {}
    bpy.context.preferences.filepaths.save_version = 0
    for n in ["Jay", "Ryder"]:
        bpy.ops.wm.open_mainfile(filepath=str(CAST / ("SK_" + n + "_Cast.blend")))
        arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
        face = bpy.data.objects["Face"]
        rec[n] = sculpt(face, n == "Ryder")
        assert len(face.data.shape_keys.key_blocks) == 65
        output(n, arm, face)
    (HERE / "Sculpt.json").write_text(json.dumps(rec, indent=2))
