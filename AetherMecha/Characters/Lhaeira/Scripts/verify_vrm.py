"""Round-trip the delivered binary and render deformation proofs using the imported materials."""
import bpy, addon_utils, os, json, struct, math, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
work.mkdir(exist_ok=True)
raw = (root / 'Exports/Lhaeira.vrm').read_bytes()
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
assert bpy.ops.import_scene.vrm(filepath=str(root / 'Exports/Lhaeira.vrm')) == {'FINISHED'}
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


skin_floor = float(posed(body)[verts_for(body, 'LH_Body'), 2].min())
assert .184 < skin_floor < .23, skin_floor
qa['dressed_leg_cut_height_cm'] = round(skin_floor * 100, 2)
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
# A front ray from each metal canine must meet the closed face before it reaches the tooth.
silver = verts_for(face, 'LH_DentalSilver')
qa['canine_front_occlusion_mm'] = []
for side in (-1, 1):
    ids = [ix for ix in silver if side * rest[ix, 0] > 0]
    i = min(ids, key=lambda ix: rest[ix, 2])
    p = Vector(rest[i])
    sf = [
        tuple(f.vertices) for f in face.data.polygons
        if face.data.materials[f.material_index].name == 'LH_Face'
    ]
    tree = BVHTree.FromPolygons([Vector(v) for v in rest], sf)
    hit = tree.ray_cast(p - Vector((0, .5, 0)), Vector((0, 1, 0)), .6)[0]
    qa['canine_front_occlusion_mm'].append(round(1000 * (p.y - hit.y), 2) if hit is not None else None)
assert all(d is not None and d > 0 for d in qa['canine_front_occlusion_mm'])
# In the A vowel, both tip surfaces should become first-visible from the front.
vowel = next(b for b in binds if b.preset_name == 'a').binds[0]
vk[vowel.index].value = .7
openmouth = posed(face)
tree = BVHTree.FromPolygons([Vector(v) for v in openmouth],
                            [tuple(f.vertices) for f in face.data.polygons])
for sign in (-1, 1):
    idx = min([i for i in silver if sign * openmouth[i, 0] > 0], key=lambda i: openmouth[i, 2])
    tip = Vector(openmouth[idx])
    hit, _, pi, _ = tree.ray_cast(tip + Vector((0, -.2, .0006)), Vector((0, 1, 0)), .4)
    assert hit is not None and face.data.materials[
        face.data.polygons[pi].material_index].name == 'LH_DentalSilver'
vk[vowel.index].value = 0
qa['exposed_canines_in_A_vowel'] = 2
silver = verts_for(body, 'LH_Silver')
nail_ids = {}
for side in ('L', 'R'):
    for digit in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
        b = 'J_Bip_' + side + '_' + digit + '3'
        idx = body.vertex_groups[b].index
        ids = [
            i for i in silver
            if any(w.group == idx and w.weight > .998 for w in body.data.vertices[i].groups)
        ]
        assert len(ids) > 20, (b, len(ids))
        nail_ids[b] = ids
restbody = posed(body)
qa['max_nail_drift_mm'] = 0
# Use the same studio cameras for the master and for round-trip tests.
exec((root / 'Scripts/studio.py').read_text())


def mini(n, focus, view, scale, size):
    global early
    early = True
    shot(n, focus, view, scale, size)


def reset():
    for b in arm.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def findpos(obj, inds):
    q = posed(obj)[inds]
    return Vector(q.mean(0))


mini('VRM_standing', (0, 0, .84), (.21, -1, .025), 1.78, (465, 620))
rotate('J_Bip_C_Head', (0, 0, 1), 28)
rotate('J_Bip_L_UpperArm', (0, 1, 0), -32)
rotate('J_Bip_L_LowerArm', (0, 0, 1), -28)
mini('VRM_arm_head', (0, 0, .99), (.15, -1, .055), 1.76, (465, 620))
reset()
upright()
rotate('J_Bip_C_Head', (0, 0, 1), -28)
rotate('J_Bip_L_UpperLeg', (1, 0, 0), -23)
rotate('J_Bip_L_LowerLeg', (1, 0, 0), 34)
rotate('J_Bip_R_UpperLeg', (1, 0, 0), 17)
rotate('J_Bip_R_LowerLeg', (1, 0, 0), 9)
mini('VRM_stride', (0, 0, .82), (.55, -1, .055), 1.79, (465, 620))
reset()
openp = posed(body)
for side, sg in [('L', 1), ('R', -1)]:
    for digit in ['Thumb', 'Index', 'Middle', 'Ring', 'Little']:
        for j in range(1, 4):
            rotate('J_Bip_' + side + '_' + digit + str(j), (0, 1, 0) if digit != 'Thumb' else
                   (0, .66, .75),
                   sg * ([34, 46, 28] if digit != 'Thumb' else [18, 20, 13])[j - 1])
grasp = posed(body)
for b, inds in nail_ids.items():
    bone = arm.pose.bones[b]
    mx = np.asarray(
        arm.matrix_world @ bone.matrix @ bone.bone.matrix_local.inverted() @ arm.matrix_world.inverted())
    expected = restbody[inds] @ mx[:3, :3].T + mx[:3, 3]
    drift = np.linalg.norm(grasp[inds] - expected, axis=1).max() * 1000
    qa['max_nail_drift_mm'] = max(qa['max_nail_drift_mm'], float(drift))
    assert drift < .03, (b, drift)
qa['nail_count'] = len(nail_ids)
qa['nail_extension_mm'] = 1.45
finger = nail_ids['J_Bip_L_Middle3']
assert np.linalg.norm((grasp - openp)[finger], axis=1).max() > .02
mini('VRM_grasp', (.595, -.03, 1.272), (.52, -.50, .85), .18, (460, 420))
reset()
upright()
for s in ('L', 'R'):
    rotate('J_Adj_' + s + '_FaceEye', (0, 0, 1), 12)
qa['eye_mesh_motion_mm'] = round(
    float(np.linalg.norm((posed(face) - rest)[verts_for(face, 'LH_Iris')], axis=1).max() * 1000), 3)
assert qa['eye_mesh_motion_mm'] > .1
b = next(b for b in binds if b.preset_name == 'blink').binds[0]
vk[b.index].value = 1
mini('VRM_blink', (0, -.01, 1.478), (.18, -1, .03), .33, (460, 420))
vk[b.index].value = 0
b = next(b for b in binds if b.preset_name == 'a').binds[0]
vk[b.index].value = .88
mini('VRM_vowel', (0, -.012, 1.453), (.12, -1, .03), .24, (460, 420))
(root / 'Renders' / 'VRM_checks.json').write_text(json.dumps(qa, indent=2))
print('LH_VRM_CHECKS', qa)
