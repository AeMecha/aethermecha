"""Restore the VRoid's original facial shapes on the existing costumed atlas mesh."""
from pathlib import Path
import tempfile,shutil,json,struct,math
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
A=Path(__file__).resolve().parent;D=A.parent/'Source/Relief';base=A.parents[1]/'VRoidCast/Sample3'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(base/'SK_Sample3.fbx'),use_custom_normals=True)
cast=list(bpy.context.scene.objects);target=next(o for o in cast if o.type=='MESH')
file=base/'Sample3.vrm';data=file.read_bytes();j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'model.glb';shutil.copyfile(file,f);bpy.ops.import_scene.gltf(filepath=str(f))
source=next(o for o in bpy.context.selected_objects if o.type=='MESH' and o.name.startswith('Face') and o.data.shape_keys) if any(o.type=='MESH' and o.name.startswith('Face') and o.data.shape_keys for o in bpy.context.selected_objects) else next(o for o in bpy.context.scene.objects if o not in cast and o.type=='MESH' and o.name.startswith('Face') and o.data.shape_keys)
tree=KDTree(len(source.data.vertices))
for v in source.data.vertices:tree.insert(source.matrix_world@v.co,v.index)
tree.balance();import sys;sys.path.insert(0,str(A));from relief_keeper_shell import dress;dress(target,tree);pairs=[]
for v in target.data.vertices:
 _,idx,dist=tree.find(target.matrix_world@v.co)
 if dist<.00020:pairs.append((v.index,idx))
assert len(pairs)>900,len(pairs)
target.shape_key_add(name='Basis')
groups=j['extensions']['VRM']['blendShapeMaster']['blendShapeGroups'];basis=source.data.shape_keys.key_blocks[0]
to_local=target.matrix_world.to_3x3().inverted()@source.matrix_world.to_3x3()
for name in ['Surprised','Sorrow','A','Blink']:
 n=next(g for g in groups if g['name']==name)['binds'][0]['index'];key=source.data.shape_keys.key_blocks[n+1];shape=target.shape_key_add(name='Watch'+name);hits=0
 for ti,si in pairs:
  delta=to_local@(key.data[si].co-basis.data[si].co);shape.data[ti].co+=delta
  if delta.length>.0001:hits+=1
 assert hits>20,(name,hits)
bpy.ops.object.select_all(action='DESELECT')
for o in cast:o.select_set(o.type in ('MESH','ARMATURE'))
bpy.context.view_layer.objects.active=target
bpy.ops.export_scene.fbx(filepath=str(D/'SK_LockNine_Watch.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
print('VR FACE',len(pairs))

