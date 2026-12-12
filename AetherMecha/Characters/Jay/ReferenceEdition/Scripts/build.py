from pathlib import Path
import os, sys, math, json
import bpy, addon_utils, numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'Scripts'))
import atelier as a

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(root / 'Base/HairSample_Male.vrm')) == {'FINISHED'}
arm = a.ARM = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
face, body, hair = [bpy.data.objects[k] for k in ['Face', 'Body', 'Hair001']]


# Retain the head seam and apply the same continuous change to each expression basis.
def likeness(pt):
    x, y, z = pt
    s = x + .00051
    front = np.clip((-y - .025) / .049, 0, 1)
    orbital = np.exp(-((abs(s) - .041) / .038)**4 - ((z - 1.606) / .036)**4) * front
    jaw = np.exp(-((z - 1.537) / .034)**2) * front
    bridge = np.exp(-(s / .014)**2 - ((z - 1.584) / .031)**2) * front
    return Vector((x - s * .043 * jaw, y - .0042 * bridge - .0018 * jaw,
                   z + orbital * (-.28 * (z - 1.606) + .0033 * (abs(s) - .03) / .04)))


def shift(o, v):
    v.co = o.matrix_world.inverted() @ likeness(o.matrix_world @ v.co)


brow_verts = {i for p in face.data.polygons if p.material_index == 0 for i in p.vertices}
for k in face.data.shape_keys.key_blocks:
    for i, v in enumerate(k.data):
        shift(face, v)
        if i in brow_verts:
            pt = face.matrix_world @ v.co
            f = min(1., abs(pt.x) / .067)
            pt.z -= .0065 * (1 - f) + .0013
            v.co = face.matrix_world.inverted() @ pt
for v, k in zip(face.data.vertices, face.data.shape_keys.key_blocks[0].data):
    v.co = k.co
for v in body.data.vertices:
    if (body.matrix_world @ v.co).z > 1.46: shift(body, v)
for name, texture, r, m, cut in [
    ('Brows', 'Brow', .79, 0, True), ('Mouth', 'Mouth', .48, 0, False),
    ('Iris', 'Iris', .42, 0, True), ('Catchlight', 'EyeLight', .40, 0, True),
    ('Sclera', 'Sclera', .47, 0, False), ('Face', 'FaceAdult', .64, 0, False),
    ('Lashes', 'Lashes', .79, 0, True), ('Liner', 'Liner', .78, 0, True),
    ('EyeRim', 'EyeRim', .73, 0, True), ('Skin', 'Neck', .68, 0, False),
    ('Hair', 'Hair', .68, 0, False)
]:
    a.material(name, texture, r, m, cut)
a.material('Lock', 'Lock', .76, 0)
for name, r, m in [('Shell', .62, 0), ('Lapel', .58, 0), ('TrouserWeave', .82, 0),
                   ('BootHide', .45, 0), ('GloveHide', .55, 0), ('Webbing', .86, 0),
                   ('Knit', .93, 0), ('Scarf', .91, 0), ('Shirt', .88, 0), ('Sole', .84, 0),
                   ('Binding', .68, 0), ('Metal', .48, .56), ('Rivets', .32, .78)]:
    a.material(name, name, r, m)
for i, n in enumerate(
    ['Brows', 'Mouth', 'Iris', 'Catchlight', 'Sclera', 'Face', 'Lashes', 'Liner', 'EyeRim']):
    face.material_slots[i].material = a.MATERIALS[n]
hair.material_slots[0].material = a.MATERIALS['Hair']
# Tuck the volume up under the knitted crown. Retain the separate weighted fringe and nape locks.
for v in hair.data.vertices:
    p = hair.matrix_world @ v.co
    x, y, z = p
    f = np.clip((z - 1.627) / .075, 0, 1)
    r = (x * x / (.111**2) + (y + .002)**2 / .119**2)**.5
    if r > 1.0:
        p.x *= 1 - f * (1 - 1 / r)
        p.y = -.002 + (y + .002) * (1 - f * (1 - 1 / r))
    p.z -= f * .031
    if y < -.061 and z < 1.661:
        lift = np.clip((-.061 - y) / .05, 0, 1) * max(0., 1.661 - z)
        p.z += .78 * lift
        p.y += .009 * np.clip(lift / .035, 0, 1)
    if p.z > 1.685: p.z -= min(.016, (p.z - 1.685) * .27)
    v.co = hair.matrix_world.inverted() @ p


def keep_polys(o, predicate):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not predicate(f)], context='FACES')
    bm.to_mesh(o.data)
    bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.material_slot_remove_unused()


pants = body.copy()
pants.data = body.data.copy()
bpy.context.collection.objects.link(pants)
pants.name = 'Utility trousers • original tailored cut'
pants.material_slots[2].material = a.MATERIALS['TrouserWeave']
keep_polys(
    pants,
    lambda p: p.material_index == 2 and (pants.matrix_world @ p.calc_center_median()).z > .245)


# Make a fitted protective glove directly from the rigged hand, with interpolated cuts across each finger.
def glove(side, sgn):
    pts = []
    polys = []
    uvs = []
    weights = []
    cache = {}

    def sample(i):
        v = body.data.vertices[i]
        p = body.matrix_world @ v.co
        normal = (body.matrix_world.to_3x3() @ v.normal).normalized()
        w = {body.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > .0001}
        x = p.x * sgn
        thumb = w.get('J_Bip_' + side + '_Thumb1', 0) + w.get(
            'J_Bip_' + side + '_Thumb2', 0) + w.get('J_Bip_' + side + '_Thumb3', 0)
        end = .712 - .048 * min(1., thumb)
        return p + normal * .0026, w, min(x - .586, end - x)

    def add(p, w):
        key = tuple(round(c, 6) for c in p)
        if key not in cache:
            cache[key] = len(pts)
            pts.append(p)
            weights.append(w)
        return cache[key]

    for poly in body.data.polygons:
        if poly.material_index != 0: continue
        data = [sample(i) for i in poly.vertices]
        if max(r[2] for r in data) < 0: continue
        q = []
        for j, (p, w, d) in enumerate(data):
            other, ow, od = data[j - 1]
            if (d >= 0) != (od >= 0):
                t = od / (od - d)
                ww = {
                    k: ow.get(k, 0) * (1 - t) + w.get(k, 0) * t
                    for k in set(ow) | set(w)
                }
                q.append(add(other.lerp(p, t), ww))
            if d >= 0: q.append(add(p, w))
        if len(set(q)) < 3: continue
        polys.append(q)
        uvs.append([(pts[i].x * 8, pts[i].y * 8) for i in q])
    ob = a.mesh(side + ' • fingerless glove', pts, polys, uvs, 'GloveHide', 'Root')
    ob.vertex_groups.clear()
    groups = {}
    for i, ww in enumerate(weights):
        for k, val in ww.items():
            if val <= 0: continue
            if k not in groups: groups[k] = ob.vertex_groups.new(name=k)
            groups[k].add([i], val, 'REPLACE')
    # Close each cut edge with a slim leather lip.
    solid = ob.modifiers.new('Bound finger openings', 'SOLIDIFY')
    solid.thickness = .0012
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_up(modifier=solid.name)
    bpy.ops.object.modifier_apply(modifier=solid.name)


for side, sgn in [('L', 1), ('R', -1)]:
    glove(side, sgn)
body.material_slots[0].material = a.MATERIALS['Skin']
keep_polys(
    body, lambda f: f.material_index == 0 and (
        ((body.matrix_world @ f.calc_center_median()).z > 1.445 and abs(
            (body.matrix_world @ f.calc_center_median()).x) < .080) or
        (body.matrix_world @ f.calc_center_median()).z > 1.50 or
        (abs((body.matrix_world @ f.calc_center_median()).x) > .39 and
         (body.matrix_world @ f.calc_center_median()).z > 1.29)))
from wardrobe import head_layers, layered_hair

head_layers()
layered_hair()
if not os.getenv('JAY_LIKENESS'):
    from wardrobe import jacket, lower, hardware
    jacket()
    lower()
    hardware()
    from finish_design import finish
    finish()
# The CC0 declaration in the base describes the pixiv sample, not the supplied character design.
meta = arm.data.vrm_addon_extension.vrm0.meta
meta.license_name = 'Other'
meta.allowed_user_name = 'ExplicitlyLicensedPerson'
meta.other_license_url = ''
meta.other_permission_url = ''
meta.reference = 'AetherMecha character design. Base: VRoid Project / pixiv HairSample_Male (CC0).'
arm.data.vrm_addon_extension.vrm0.meta.title = 'Jay | AetherMecha'
arm.data.vrm_addon_extension.vrm0.meta.author = 'AetherMecha / adapted from VRoid Project'
(root / 'Textures/Materials.json').write_text(json.dumps(a.DESCRIPTORS, indent=2))
for img in bpy.data.images:
    if img.packed_file and img.filepath and Path(
            img.filepath).name in {p.name
                                   for p in (root / 'Textures').glob('*.png')}:
        img.filepath = '//Textures/' + Path(img.filepath).name
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.context.preferences.filepaths.save_version = 0
dest = Path(os.getenv('JAY_WORK', '/tmp/jay-reference')) / 'likeness.blend' if os.getenv(
    'JAY_LIKENESS') else root / 'Jay_Reference.blend'
from organize import organize

organize()
bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=False)
