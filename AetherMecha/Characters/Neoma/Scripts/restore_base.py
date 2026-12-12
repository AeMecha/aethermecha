"""Recover the intact face, scalp, teeth and feet of the original VRoid mesh."""
import bpy, addon_utils, os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
work=Path(os.environ.get('NEOMA_WORK','/tmp/neoma-handoff'))
work.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(root.parent/'Lhaeira/Base/HairSample_Female.vrm'))=={'FINISHED'}
body=bpy.data.objects['Body']
for ob in (body,bpy.data.objects['Face']):
 print('SLOTS',ob.name,[s.name for s in ob.material_slots], ob.matrix_world)
for o in (body,):
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.select_all(action='DESELECT')
 bpy.ops.object.mode_set(mode='OBJECT')
 for p in o.data.polygons: p.select=p.material_index!=0
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.delete(type='FACE')
 bpy.ops.object.mode_set(mode='OBJECT')
 bpy.ops.object.material_slot_remove_unused()
for o in (body,bpy.data.objects['Face']):
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 for z in [0,.015,.035,.06,.08,.12,.15,.70,.8,1.14,1.2,1.23,1.28,1.42,1.48,1.52,1.55,1.59,1.62]:
  arr=[v for v in pts if abs(v.z-z)<.009 and v.x>0 and (v.x<.18 or z<1.25)]
  if arr: print('SECTION',o.name,z,*[tuple(round(f,4) for f in (min(v[i] for v in arr),max(v[i] for v in arr))) for i in (0,1)])
 print('RANGE',o.name,min(v.z for v in pts),max(v.z for v in pts))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
print('BONES',[(b.name,tuple(round(k,3) for k in arm.matrix_world@b.head_local)) for b in arm.data.bones if any(s in b.name for s in ('_Foot','_Toe','_UpperLeg','_Chest','_Neck'))])
bpy.ops.wm.save_as_mainfile(filepath=str(work/'clean-base.blend'))
