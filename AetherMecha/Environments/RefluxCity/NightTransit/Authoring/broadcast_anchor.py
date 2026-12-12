"""Export project Sample1 with the facial shapes retained for the night-desk camera."""
import bpy
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
import json,struct,tempfile,io
src=base.parent/'TheRuby/VRoidCast/Sample1/Sample1.vrm'
with src.open('rb') as fd:
    fd.read(12);size,typ=struct.unpack('<II',fd.read(8));j=json.loads(fd.read(size));size,typ=struct.unpack('<II',fd.read(8));blob=fd.read(size)
for m in j['meshes']:
    if m['primitives'][0].get('targets'):m['extras']=m['primitives'][0]['extras']
meta=[]
for i,m in enumerate(j['extensions']['VRM']['materialProperties']):
    tex=j['textures'][m['textureProperties']['_MainTex']]['source'];view=j['bufferViews'][j['images'][tex]['bufferView']];start=view.get('byteOffset',0)
    name='RCN_%02d'%i;(base/'Source'/('T_'+name+'.png')).write_bytes(blob[start:start+view['byteLength']])
    old=j['materials'][i];meta.append([name,m['vectorProperties']['_Color'][:3]])
    old['name']=name
(base/'Source/RCN_Materials.json').write_text(json.dumps(meta))
packed=json.dumps(j).encode();packed+=b' '*((-len(packed))%4)
with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'NightDesk.glb';file.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(packed)+len(blob))+struct.pack('<I4s',len(packed),b'JSON')+packed+struct.pack('<I4s',len(blob),b'BIN'+bytes(1))+blob)
    assert bpy.ops.import_scene.gltf(filepath=str(file))=={'FINISHED'}
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in meshes:
    if o.data.shape_keys:print('ANCHOR SHAPES',o.name,[k.name for k in o.data.shape_keys.key_blocks if 'MTH' in k.name])
print('ANCHOR MATS',sorted({s.name for o in meshes for s in o.material_slots}))
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True)
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=str(base/'Source/SK_RCN_Correspondent.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')

