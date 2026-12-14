"""Transfer the actual doubled cuff and crown from KiKi to the tabletop, preserving UVs."""

from pathlib import Path
import bpy, math
from mathutils import Vector as V
from math import sin, cos

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(
    str(root.parents[1] / "NightTransit/Panorama/Authoring/KiKi/SK_Jay_KiKi.blend"),
    link=False,
) as (ref, out):
    out.objects = [n for n in ref.objects if n.startswith("Beanie")]
parts = list(out.objects)
assert len(parts) == 2
for o in parts:
    bpy.context.collection.objects.link(o)
    o.parent = None
    o.modifiers.clear()
    o.vertex_groups.clear()
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
bpy.ops.object.join()
cap = bpy.context.object
cap.name = "SM_RM_OffDuty"
for v in cap.data.vertices:
    x, y, z = v.co
    h = z - 1.617
    # The hat slumps on its folded brim. The back lies flatter.
    t = max(0, min(1, h / 0.172))
    r = math.atan2(y, x)
    v.co = V(
        (
            x * 0.94 + 0.028 * t * t + 0.003 * sin(6 * r) * t,
            y * 0.84 - 0.025 * t * t,
            max(
                0.0,
                0.61 * h
                - 0.022 * y / 0.134
                + 0.006 * sin(4 * r + 3 * t) * t
                - 0.025 * math.exp(-((x - 0.016) ** 2 + y * y) / 0.002) * t
                - 0.012,
            ),
        )
    )
cap.data.update()
bpy.ops.export_scene.fbx(
    filepath=str(root / "Source/SM_RM_OffDuty.fbx"),
    use_selection=True,
    bake_anim=False,
    axis_forward="-Y",
    axis_up="Z",
    mesh_smooth_type="FACE",
)
cap.location = (-1.302, 1.045, 0.4125)
cap.rotation_euler.z = -0.09
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "OffDuty.blend"), compress=True)
