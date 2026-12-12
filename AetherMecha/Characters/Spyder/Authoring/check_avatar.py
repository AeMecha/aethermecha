"""Round-trip the deliverable and exercise the facial controls after VRM import."""
from pathlib import Path
import struct,json,addon_utils,bpy
root=Path(__file__).resolve().parents[1]
vrm=root/'Exports/Spyder.vrm'
with vrm.open('rb') as stream:
    header=stream.read(20)
    assert header[:4]==b'glTF'
    doc=json.loads(stream.read(struct.unpack_from('<I',header,12)[0]))
spec=doc['extensions']['VRM']
bones=spec['humanoid']['humanBones']
assert len(bones)>=54 and all('node' in b for b in bones)
assert all('bufferView' in img for img in doc['images'])
assert all(mat['name'].startswith('Spyder_') for mat in doc['materials'])
assert spec['meta']['title'].startswith('Spyder')
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(vrm))=={'FINISHED'}
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
assignments={b.bone:b.node.bone_name for b in rig.data.vrm_addon_extension.vrm0.humanoid.human_bones if b.node.bone_name}
assert len(assignments)==len(bones) and len(set(assignments.values()))==len(bones)
assert set(assignments.values())<=set(rig.data.bones.keys())
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert all(o.data.uv_layers and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers) for o in meshes)
face=next(o for o in meshes if o.data.shape_keys and len(o.data.shape_keys.key_blocks)>20)
keys=face.data.shape_keys.key_blocks
expressions={g['presetName']:g['binds'] for g in spec['blendShapeMaster']['blendShapeGroups']}
max_delta={}
for name in ('a','i','u','e','o','blink'):
    [bind]=expressions[name]
    labels=doc['meshes'][bind['mesh']]['extras']['targetNames']
    target=keys[labels[bind['index']]]
    target.value=1.
    bpy.context.view_layer.update()
    max_delta[name]=round(max((a.co-b.co).length for a,b in zip(target.data,keys[0].data)),5)
    target.value=0.
    assert max_delta[name]>.001
report={'humanoid_assignments':len(bones),'reimported_bones':len(rig.data.bones),'facial_controls':len(keys)-1,'embedded_images':len(doc['images']),'expression_peak_local_delta':max_delta}
print('VERIFIED SPYDER VRM',json.dumps(report))

