"""Reopen the shipping avatar and exercise its expressions and humanoid skin."""
import json, math, struct
from pathlib import Path
import addon_utils, bpy
from mathutils import Vector, Quaternion

root = Path(__file__).resolve().parents[1]
asset = root / 'Exports/Chuck.vrm'
with asset.open('rb') as f:
    assert f.read(4) == b'glTF'
    f.seek(12)
    count, kind = struct.unpack('<II', f.read(8))
    doc = json.loads(f.read(count))
vrm = doc['extensions']['VRM']
meshes = doc['meshes']
triangles = sum(doc['accessors'][p['indices']]['count']//3 for m in meshes for p in m['primitives'])
assert all('bufferView' in i for i in doc['images'])
emissive = [m['name'] for m in doc['materials'] if any(m.get('emissiveFactor', []))]
assert set(emissive) == {'Chuck_Cyan', 'Chuck_Amber'}
groups = {g['presetName']: g for g in vrm['blendShapeMaster']['blendShapeGroups']}
for k in ['a','i','u','e','o','blink','blink_l','blink_r','joy','fun']:
    assert groups[k]['binds'], k
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(asset)) == {'FINISHED'}
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
face = next(o for o in objects if o.data.shape_keys and len(o.data.shape_keys.key_blocks)>10)
def vertices(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
def refresh():
    bpy.context.view_layer.update()
def dist(a,b):
    return max((v-w).length for v,w in zip(a,b))
def assigned_vertices(obj, slot_name):
    slots={i for i,m in enumerate(obj.data.materials) if m and slot_name in m.name}
    return sorted({v for poly in obj.data.polygons if poly.material_index in slots for v in poly.vertices})

beard_ids=assigned_vertices(face,'Chuck_BeardFiber')
assert len(beard_ids)>3000, 'Beard geometry missing from the expressive face'
baseline = vertices(face)
beard_motion = {}
changes = {}
for suffix in ['Fcl_EYE_Close','Fcl_MTH_A','Fcl_MTH_I','Fcl_MTH_Fun']:
    key = next(k for k in face.data.shape_keys.key_blocks if k.name.endswith(suffix))
    key.value = 1.;refresh()
    changes[suffix] = round(1000*dist(baseline,vertices(face)),2)
    assert 0.08 < changes[suffix] < 85
    evaluated=vertices(face)
    beard_motion[suffix]=round(1000*max((evaluated[i]-baseline[i]).length for i in beard_ids),2)
    if suffix=='Fcl_MTH_A':assert beard_motion[suffix]>2.,beard_motion
    key.value = 0.;refresh()
body = next(o for o in objects if o!=face)
base = vertices(body)
crop_ids=assigned_vertices(body,'Chuck_CropFiber')
assert len(crop_ids)>5000, 'Crop geometry missing from the head'
angles=[(math.atan2(base[i].x,-base[i].y-.006),base[i].z) for i in crop_ids]
forelock=min(z for a,z in angles if abs(a)<.10)
temples=[min(z for a,z in angles if .63<a*side<.76) for side in (-1,1)]
assert min(temples)-forelock>.019,(forelock,temples)
assert max(z for a,z in angles)>1.75
def turn(name,axis,deg):
    p=arm.pose.bones[name];p.rotation_mode='QUATERNION'
    # Apply rotations in the rest armature's axes, independent of each bone roll.
    ref=p.bone.matrix_local.to_quaternion()
    p.rotation_quaternion=ref.inverted()@Quaternion(axis,math.radians(deg))@ref
cases={
    'seated hip and knee flexion':[(side+joint,(1,0,0),a) for side in ['J_Bip_L_','J_Bip_R_'] for joint,a in [('UpperLeg',-80),('LowerLeg',84)]],
    'forward bend and torso turn':[('J_Bip_C_Spine',(1,0,0),18),('J_Bip_C_Chest',(0,0,1),22)],
    'raised forearm and shoulder':[('J_Bip_R_UpperArm',(0,1,0),-39),('J_Bip_R_LowerArm',(0,0,1),66)]}
deformations={}
for name,pose in cases.items():
    for b,axis,deg in pose: turn(b,axis,deg)
    refresh();pts=vertices(body)
    assert all(math.isfinite(x) for v in pts for x in v)
    maximum=dist(base,pts)
    assert .04<maximum<1.8,(name,maximum)
    deformations[name]=round(100*maximum,1)
    for b,*_ in pose: arm.pose.bones[b].rotation_quaternion=Quaternion()
    refresh()
assert dist(base,vertices(body))<.0001
stats={'triangles':triangles,'materials':len(doc['materials']),'embedded_images':len(doc['images']),'humanoid_assignments':len(vrm['humanoid']['humanBones']),'imported_armature_bones':len(arm.data.bones),'non_basis_face_targets':len(face.data.shape_keys.key_blocks)-1,'expression_maximum_displacement_mm':changes,'pose_max_displacement_cm':deformations,'emissive_slots':emissive,'beard_expression_displacement_mm':beard_motion,'temple_recession_above_forelock_mm':[round(1000*(v-forelock),1) for v in temples]}
(root/'Exports/Chuck_validation.json').write_text(json.dumps(stats,indent=2)+'\n')
print('AVATAR_CHECKS',stats)
