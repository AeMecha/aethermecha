"""Bent receipt, foil and dust clusters. Centred in metres. No texture dependencies."""

import bpy, random, math
from pathlib import Path
from math import cos, sin

home = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(64)


def export(name, v, faces, slots, idx):
    m = bpy.data.meshes.new(name)
    m.from_pydata(v, [], faces)
    for s in slots:
        m.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
    for p, k in zip(m.polygons, idx):
        p.material_index = k
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(
        filepath=str(home / ("SM_RM_" + name + ".fbx")),
        use_selection=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
    )
    o.select_set(False)


for name, w, h in [
    ("Stub", 0.058, 0.127),
    ("Foil", 0.043, 0.056),
    ("Scrap", 0.076, 0.086),
]:
    v = []
    faces = []
    idx = []
    for i in range(13):
        for j in range(5):
            x, y = j / 4 - 0.5, i / 12 - 0.5
            v.append(
                (
                    x * w,
                    (y + rng.uniform(-0.026, 0.024) * (i in (0, 12))) * h,
                    0.001
                    + 0.033 * y * y
                    + 0.018 * x * x
                    + 0.013 * x * y
                    + 0.003 * sin(19 * y) * x
                    + (rng.uniform(-0.001, 0.002) if name != "Stub" else 0),
                )
            )
            a = len(v) - 1
            if i * j:
                poly = (a - 6, a - 5, a, a - 1)
                faces.extend([poly, poly[::-1]])
                idx.extend([int((i in (3, 4, 6, 8, 10) and j in (2, 3)) or i == 11), 0])
    export(name, v, faces, ["Stock", "Ink"], idx)
v = []
faces = []
idx = []
for i in range(190):
    x, y, z = [rng.gauss(0, s) for s in (0.59, 0.22, 0.42)]
    s = rng.uniform(0.0005, 0.0022)
    a = len(v)
    v.extend([(x + s, y, z), (x - s, y, z), (x, y + s, z + s), (x, y - s, z - s * 0.6)])
    faces.extend(
        [
            tuple(a + k for k in tri)
            for tri in [(0, 1, 2), (1, 0, 3), (0, 2, 3), (1, 3, 2)]
        ]
    )
    idx.extend([i % 3] * 4)
export("Silt", v, faces, ["Stock", "Ink", "Dust"], idx)
