"""The screen insert alone pivots about its panel centre, including the separator."""

import bpy
from pathlib import Path
from mathutils import Matrix
from math import pi

here = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(
    filepath=str(here.parent / "Meridian/Source/SM_RM_Receipt.fbx")
)
(o,) = bpy.context.scene.objects
# courier.py, black screen and bezel centre Z = -24 mm
q = Matrix.Translation((0, 0, -0.024))
turn = q @ Matrix.Rotation(pi, 4, "Y") @ q.inverted()
original = [v.co.copy() for v in o.data.vertices]
o.data.transform(turn)
assert (
    max((turn @ v.co - a).length for v, a in zip(o.data.vertices, original)) < 0.000001
)
assert all(abs(v.co.x) < 0.133 and abs(v.co.z + 0.024) < 0.043 for v in o.data.vertices)
o.data.update()
bpy.ops.export_scene.fbx(
    filepath=str(here / "SM_RM_Receipt.fbx"),
    use_selection=True,
    bake_anim=False,
    axis_forward="-Y",
    axis_up="Z",
    mesh_smooth_type="FACE",
)
