"""Three-quarter character portrait with shaped light; all pigmentation stays in the asset."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
exec((root / 'Scripts/studio.py').read_text())
sc.cycles.samples = 48
rotate('J_Bip_C_Chest', (0, 0, 1), -10)
rotate('J_Bip_C_Head', (0, 0, 1), 15)
b = arm.pose.bones['J_Bip_C_Head']
r = (arm.matrix_world @ b.bone.matrix_local).to_quaternion()
b.rotation_quaternion = b.rotation_quaternion @ r.inverted() @ Quaternion(Vector(
    (0, 1, 0)), math.radians(-6)) @ r
face = bpy.data.objects['Face']
keys = face.data.shape_keys.key_blocks
for name, val in [('Fcl_MTH_A', .36), ('Fcl_MTH_Fun', .23), ('Fcl_EYE_Close', .20), ('Fcl_BRW_Fun', .12)]:
    next(k for k in keys if k.name.endswith(name)).value = val
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.054, .035, .056, 1)
for n, en, col in [('Softbox', 123, (1, .83, .78)), ('Fill', 37, (.73, .79, 1)),
                   ('Hair separation', 185, (1, .13, .31))]:
    l = bpy.data.objects[n].data
    l.energy = en
    l.color = col
sc.view_settings.look = 'AgX - Medium High Contrast'
shot('Lhaeira_Portrait', (0, -.012, 1.365), (.54, -1, -.035), .65, (940, 1100))
