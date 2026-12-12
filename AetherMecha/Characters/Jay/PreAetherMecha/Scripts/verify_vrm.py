"""Reopen the delivered VRM in an empty process and exercise its skin, expressions and attachments."""
from pathlib import Path
import sys, struct, json
sys.dont_write_bytecode=True
from mathutils import Vector, Matrix
import numpy as np
import bpy, addon_utils

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'Scripts'))
file = root / 'Exports/Jay_Pre_AetherMecha.vrm'
buf = file.read_bytes()
length = struct.unpack_from('<I', buf, 12)[0]
g = json.loads(buf[20:20 + length])
vr = g['extensions']['VRM']
doc = json.loads((root / 'Textures/Materials.json').read_text())
primitives = [p for mesh in g['meshes'] for p in mesh['primitives']]
qa = dict(triangles=sum(g['accessors'][p['indices']]['count'] // 3 for p in primitives),
          position_vertices=sum(g['accessors'][i]['count']
                                for i in {p['attributes']['POSITION']
                                          for p in primitives}),
          materials=len(g['materials']),
          primitives=len(primitives),
          embedded_images=len(g['images']),
          bones_mapped=len(vr['humanoid']['humanBones']),
          spring_chains=len(vr['secondaryAnimation']['boneGroups']),
          expression_groups=len(vr['blendShapeMaster']['blendShapeGroups']))
assert len({b['bone'] for b in vr['humanoid']['humanBones']}) == qa['bones_mapped'] == 54
assert all('bufferView' in im for im in g['images'])


def array(accessor, channels=1):
    a = g['accessors'][accessor]
    v = g['bufferViews'][a['bufferView']]
    dtype = {5121: '<u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
    return np.frombuffer(buf,
                         dtype=dtype,
                         count=a['count'] * channels,
                         offset=28 + length + v.get('byteOffset', 0) +
                         a.get('byteOffset', 0)).reshape((-1, channels))


qa['uv_extents'] = {}
for p in primitives:
    name = g['materials'][p['material']]['name']
    indices = array(p['indices']).ravel()
    uv = array(p['attributes']['TEXCOORD_0'], 2)[indices]
    ext = np.ptp(uv, axis=0)
    assert min(ext) > .02, (name, ext)
    qa['uv_extents'][name] = [round(float(e), 3) for e in ext]
for m in g['materials']:
    d = doc[m['name'].removeprefix('JayPre_')]
    p = m['pbrMetallicRoughness']
    assert abs(p['roughnessFactor'] - d['rough']) < 1e-5 and abs(p['metallicFactor'] -
                                                                 d['metal']) < 1e-5
    assert g['images'][g['textures'][p['baseColorTexture']['index']]['source']]['name'].endswith(
        d['texture'])
    if d['normal']:
        assert g['images'][g['textures'][m['normalTexture']['index']]['source']]['name'].endswith(
            d['normal'])
    assert m.get('emissiveFactor', [0, 0, 0]) == [0, 0, 0]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(file)) == {'FINISHED'}
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
face = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.shape_keys)
body = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.data.shape_keys)
for entry in vr['humanoid']['humanBones']:
    assert g['nodes'][entry['node']]['name'] in arm.data.bones
qa['bones'] = len(arm.data.bones)
qa['shape_keys'] = len(face.data.shape_keys.key_blocks) - 1
assert qa['shape_keys'] == 54


def posed(o):
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p = np.empty(len(ev.data.vertices) * 3, dtype='f')
    ev.data.vertices.foreach_get('co', p)
    m = np.asarray(ev.matrix_world)
    a = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    assert np.isfinite(a).all()
    return a


def material_verts(o, name):
    return np.array(
        sorted({
            i
            for p in o.data.polygons if p.material_index < len(o.material_slots)
            and o.material_slots[p.material_index].name == 'JayPre_' + name for i in p.vertices
        }))


def rigid_verts(o, mat, bn):
    idx = o.vertex_groups[bn].index
    return np.array([
        i for i in material_verts(o, mat)
        if any(w.group == idx and w.weight > .999 for w in o.data.vertices[int(i)].groups)
    ])


def reset():
    for p in arm.pose.bones:
        p.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


rest_face = posed(face)
rest_body = posed(body)
qa['bind_height_m'] = round(
    float(max(rest_body[:, 2].max(), rest_face[:, 2].max()) - rest_body[:, 2].min()), 4)
qa['sole_height_mm'] = round(float(rest_body[material_verts(body, 'Rubber'), 2].min() * 1000), 3)
assert abs(qa['sole_height_mm']) < 2.5
qa['expressions_mm'] = {}
keys = face.data.shape_keys.key_blocks
groups = arm.data.vrm_addon_extension.vrm0.blend_shape_master.blend_shape_groups
for preset in ['blink', 'blink_l', 'blink_r', 'a', 'i', 'u', 'e', 'o', 'angry', 'joy', 'sorrow']:
    group = next(b for b in groups if b.preset_name == preset)
    for b in group.binds:
        keys[b.index].value = b.weight
    mag = float(np.linalg.norm(posed(face) - rest_face, axis=1).max() * 1000)
    assert mag > .2, (preset, mag)
    qa['expressions_mm'][preset] = round(mag, 3)
    for b in group.binds:
        keys[b.index].value = 0
from studio import rotate, upright, shot


def close_test(name, look, view, scale, size=(560, 620)):
    shot('Pose_' + name, look, view, scale, size)


def proof_attachment(mat, bn):
    ids = rigid_verts(body, mat, bn)
    assert len(ids) > 4, (mat, bn)
    current = posed(body)
    bone = arm.pose.bones[bn]
    m = np.asarray(arm.matrix_world @ bone.matrix @ bone.bone.matrix_local.inverted()
                   @ arm.matrix_world.inverted())
    expected = rest_body[ids] @ m[:3, :3].T + m[:3, 3]
    error = float(np.linalg.norm(expected - current[ids], axis=1).max() * 1000)
    assert error < .12, (mat, bn, error)
    qa.setdefault('rigid_follow_max_error_mm', {})[mat + ' / ' + bn] = round(error, 5)


qa['vrm_version']=vr['specVersion']
reset()
for side in ('L','R'):rotate('J_Adj_'+side+'_FaceEye',(0,0,1),13)
qa['gaze_motion_mm']=round(float(np.linalg.norm((posed(face)-rest_face)[material_verts(face,'Iris')],axis=1).max()*1000),3)
assert qa['gaze_motion_mm']>.2
reset();upright()
for preset,n,val in [('blink','Blink',1.),('a','Speaking_A',.8),('o','Speaking_O',.76)]:
 group=next(b for b in groups if b.preset_name==preset)
 for b in group.binds:keys[b.index].value=b.weight*val
 close_test(n,(0,-.021,1.603),(.16,-1,.034),.352,(600,640))
 for b in group.binds:keys[b.index].value=0
reset();upright()
rotate('J_Bip_C_Head',(0,0,1),27);rotate('J_Bip_C_Neck',(1,0,0),-9)
rotate('J_Bip_C_Chest',(0,0,1),12)
rotate('J_Bip_L_UpperArm',(0,1,0),-28);rotate('J_Bip_L_LowerArm',(0,0,1),-51)
rotate('J_Bip_R_UpperArm',(0,0,1),56);rotate('J_Bip_R_LowerArm',(0,0,1),28)
close_test('Reach',(0,-.02,1.25),(.29,-1,.065),1.37)
reset();upright()
rotate('J_Bip_L_UpperLeg',(1,0,0),-30);rotate('J_Bip_L_LowerLeg',(1,0,0),47)
rotate('J_Bip_R_UpperLeg',(1,0,0),19);rotate('J_Bip_R_LowerLeg',(1,0,0),12)
proof_attachment('Rubber','J_Bip_L_Foot')
close_test('Stride',(0,-.02,.90),(.60,-1,.06),1.96)
reset();upright()
for side,s in [('L',1),('R',-1)]:
 rotate('J_Bip_'+side+'_UpperLeg',(1,0,0),-80);rotate('J_Bip_'+side+'_LowerLeg',(1,0,0),91)
 rotate('J_Bip_'+side+'_UpperArm',(0,1,0),s*56);rotate('J_Bip_'+side+'_LowerArm',(0,0,1),-s*35)
close_test('Seated',(0,-.14,1.11),(.72,-1,.13),1.65)
(root/'Renders/VRM_checks.json').write_text(json.dumps(qa,indent=2))
print('JAY_PRE_ROUNDTRIP',qa)
