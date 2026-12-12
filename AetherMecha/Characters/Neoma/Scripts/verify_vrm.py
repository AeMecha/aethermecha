"""Round-trip the delivered binary and render deformation proofs using the imported materials."""
import bpy, addon_utils, os, json, struct, math, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
work = Path(os.environ.get('NEOMA_WORK', '/tmp/neoma-handoff'))
work.mkdir(exist_ok=True)
raw = (root / 'Exports/Neoma.vrm').read_bytes()
nl = struct.unpack_from('<I', raw, 12)[0]
g = json.loads(raw[20:20 + nl])
vr = g['extensions']['VRM']
prims = [p for m in g['meshes'] for p in m['primitives']]
qa = dict(triangles=sum(g['accessors'][p['indices']]['count'] // 3 for p in prims),
          primitives=len(prims),
          materials=len(g['materials']),
          humanoid=len(vr['humanoid']['humanBones']),
          blend_groups=len(vr['blendShapeMaster']['blendShapeGroups']),
          images=len(g['images']))
assert len(set(b['bone'] for b in vr['humanoid']['humanBones'])) == qa['humanoid']
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(root / 'Exports/Neoma.vrm')) == {'FINISHED'}
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
face = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.shape_keys)
body = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.data.shape_keys)
qa['bones'] = len(arm.data.bones)
qa['shape_keys'] = len(face.data.shape_keys.key_blocks) - 1
spr = [
    s['comment'] for s in vr['secondaryAnimation']['boneGroups']
    if s['comment'].startswith(('Layered hair', 'Split overskirt'))
]
qa['custom_springs'] = spr
assert len(spr) == 7
for b in vr['humanoid']['humanBones']:
    assert arm.data.bones.get(g['nodes'][b['node']]['name'])
for m in g['materials']:
    p = m['pbrMetallicRoughness']
    mat = bpy.data.materials[m['name']]
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    assert abs(bs.inputs['Metallic'].default_value - p['metallicFactor']) < .001
    if p.get('baseColorTexture'): assert bs.inputs['Base Color'].links
    if m.get('emissiveTexture'):
        assert bs.inputs['Emission Color'].links
        assert m['emissiveFactor'] == [.13, .13, .13]


def posed(o):
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    arr = np.empty(len(ev.data.vertices) * 3, dtype=np.float32)
    ev.data.vertices.foreach_get('co', arr)
    arr = arr.reshape(-1, 3)
    mw = np.asarray(ev.matrix_world)
    result = arr @ mw[:3, :3].T + mw[:3, 3]
    assert np.isfinite(result).all()
    return result


def verts_for(o, material):
    return sorted({
        vi
        for p in o.data.polygons if o.data.materials[p.material_index].name == material
        for vi in p.vertices
    })


rest = posed(face)
qa['expression_displacement_mm'] = {}
vk = face.data.shape_keys.key_blocks
binds = arm.data.vrm_addon_extension.vrm0.blend_shape_master.blend_shape_groups
for preset in ('blink', 'blink_l', 'blink_r', 'a', 'i', 'u', 'e', 'o', 'joy', 'angry', 'sorrow'):
    group = next(b for b in binds if b.preset_name == preset)
    for b in group.binds:
        vk[b.index].value = b.weight
    disp = np.linalg.norm(posed(face) - rest, axis=1).max() * 1000
    qa['expression_displacement_mm'][preset] = round(float(disp), 3)
    assert disp > .2, (preset, disp)
    for b in group.binds:
        vk[b.index].value = 0

restbody=posed(body)
qa['sole_min_mm']=round(float(restbody[verts_for(body,'NM_Sole'),2].min())*1000,3)
assert abs(qa['sole_min_mm'])<.2
qa['spring_colliders']=len(vr['secondaryAnimation']['colliderGroups'])
qa['runtime_form']='VRM '+vr['specVersion']
for m in g['materials']:
    assert not any(m.get('emissiveFactor',[])) and 'emissiveTexture' not in m
    if m['name'] in ['NM_Linen','NM_Crochet','NM_Body','NM_Face','NM_Hair']:
        assert m.get('alphaMode','OPAQUE')=='OPAQUE'
for b in vr['blendShapeMaster']['blendShapeGroups']:
    for bind in b['binds']:
        assert g['meshes'][bind['mesh']]['name'].startswith('Face')
assert all(i.get('bufferView') is not None for i in g['images'])
exec((root/'Scripts/studio.py').read_text())
def reset():
    for b in arm.pose.bones: b.matrix_basis=Matrix.Identity(4)
    upright()
def proof(name,view=(.42,-1,.065),focus=(0,0,.82),scale=1.76):
    assert np.isfinite(posed(body)).all()
    shot(name,focus,view,scale,(480,580))
reset()
rotate('J_Bip_C_Head',(0,0,1),28)
rotate('J_Bip_C_Neck',(1,0,0),8)
rotate('J_Bip_L_UpperArm',(0,1,0),-32)
rotate('J_Bip_L_LowerArm',(0,0,1),-28)
rotate('J_Bip_R_UpperArm',(0,0,1),66)
rotate('J_Bip_C_Chest',(1,0,0),7)
proof('Pose_reach')
reset()
rotate('J_Bip_L_UpperLeg',(1,0,0),-23)
rotate('J_Bip_L_LowerLeg',(1,0,0),34)
rotate('J_Bip_R_UpperLeg',(1,0,0),17)
rotate('J_Bip_R_LowerLeg',(1,0,0),9)
proof('Pose_walk')
reset()
for side in ('L','R'):
    rotate('J_Bip_'+side+'_UpperLeg',(1,0,0),-80)
    rotate('J_Bip_'+side+'_LowerLeg',(1,0,0),85)
proof('Pose_seated',(.85,-1,.21),(0,-.055,1.09),1.24)
reset()
for side in ('L','R'): rotate('J_Adj_'+side+'_FaceEye',(0,0,1),12)
qa['gaze_mm']=round(float(np.linalg.norm((posed(face)-rest)[verts_for(face,'NM_Iris')],axis=1).max()*1000),3)
assert qa['gaze_mm']>.1
for preset,n in [('blink','Blink'),('a','Vowel')]:
    b=next(g for g in binds if g.preset_name==preset).binds[0]
    vk[b.index].value=.92
    proof(n,(.15,-1,.02),(0,0,1.486),.36)
    vk[b.index].value=0
reset()
for o in sc.objects:
    if o.type=='LIGHT': o.data.energy*=.09
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.055
proof('Dim_light')
(root/'Renders/VRM_checks.json').write_text(json.dumps(qa,indent=2))
print('NEOMA_VRM_CHECKS',qa)
