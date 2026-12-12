"""Recover the original rigged skin and complete trouser pattern that the expedition kit masked."""
from pathlib import Path
import os,bpy,addon_utils,numpy as np
root=Path(__file__).resolve().parents[1]
work=Path(os.getenv('JAY_PRE_WORK','/tmp/jay-pre-build'));work.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(root.parent/'ReferenceEdition/Base/HairSample_Male.vrm'))=={'FINISHED'}
b=bpy.data.objects['Body']; b.name='SourceTailoring'
h=bpy.data.objects['Hair001'];h.name='SourceHair'
for ob in [b,h]:
 vs=np.array([list(ob.matrix_world@v.co) for v in ob.data.vertices])
 for i,slot in enumerate(ob.material_slots):
  take={j for p in ob.data.polygons if p.material_index==i for j in p.vertices}
  arr=vs[list(take)]
  print('SLOT',slot.name,len(take),arr.min(0).round(3),arr.max(0).round(3))
  if ob==b and i in (0,2):
   for z in [.035,.05,.08,.1,.15,.22,.4,.65,.88,.96,1.,1.07,1.2,1.31,1.36,1.39,1.42,1.44,1.46,1.50,1.56,1.595,1.65,1.70]:
    ar=arr[(abs(arr[:,2]-z)<.012)&(arr[:,0]>=0)]
    if len(ar): print('SEC',i,z,len(ar),ar.min(0)[:2].round(3),ar.max(0)[:2].round(3))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
print('BONES',[(b.name,tuple(round(k,3) for k in arm.matrix_world@b.head_local)) for b in arm.data.bones if ('Hair' in b.name or any(x in b.name for x in ['_ToeBase','_Foot','_Neck','_UpperArm','_Head','_UpperLeg']))][:60])
bpy.ops.wm.save_as_mainfile(filepath=str(work/'source.blend'))
