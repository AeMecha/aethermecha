"""Extract only five fittings, with local coordinates matching Pressure House metric exports."""

import math
from pathlib import Path

import bpy
from mathutils import Matrix

base = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
for file, items in [
    (
        "modular_urban_apartments_facade",
        {
            "window_centered_double_01": "SashTall",
            "window_centered_double_02": "Sash",
            "window_centered_large_02": "Single",
            "door_window_small_01": "SashDoor",
        },
    ),
    ("exterior_aircon_unit", {"exterior_aircon_unit": "Cooling"}),
]:
    with bpy.data.libraries.load(
        str(base / "Sources" / (file + ".blend")), link=False
    ) as (src, dest):
        assert all(k in src.objects for k in items)
        dest.objects = list(items)
    for obj, name in zip(dest.objects, items.values()):
        bpy.context.collection.objects.link(obj)
        obj.matrix_world = Matrix.Identity(4)
        obj.modifiers.clear()
        obj.name = "SM_PH_" + name
        mesh = obj.data
        bds = [
            (min(v.co[i] for v in mesh.vertices), max(v.co[i] for v in mesh.vertices))
            for i in range(3)
        ]
        print(name, bds, [(m.name) for m in mesh.materials], mesh.uv_layers.keys())
        mesh.transform(
            Matrix.Rotation(math.pi, 4, "Z")
            @ Matrix.Translation((-sum(bds[0]) / 2, 0, 0))
        )
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.export_scene.fbx(
            filepath=str(base / "Source" / (obj.name + ".fbx")),
            use_selection=True,
            bake_anim=False,
            axis_forward="-Y",
            axis_up="Z",
            mesh_smooth_type="FACE",
        )
        obj.select_set(False)
