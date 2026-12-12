"""Build in the imported bind pose. Use LHAEIRA_STAGE=likeness for an early proof."""
import bpy, math, mathutils, random, numpy as np, os, json
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from pathlib import Path
from math import pi, sin, cos

ROOT = Path(__file__).resolve().parents[1]
work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
bpy.ops.wm.open_mainfile(filepath=str(work / 'prepared.blend'))
arm = bpy.data.objects['Armature']
face = bpy.data.objects['Face']
body = bpy.data.objects['Body']
oldhair = bpy.data.objects['Hair001']
vr = arm.data.vrm_addon_extension.vrm0
vr.meta.title = 'Lhaeira'
vr.meta.author = 'AetherMecha'
vr.meta.version = '1'
vr.meta.license_name = 'Other'
vr.meta.allowed_user_name = 'ExplicitlyLicensedPerson'
vr.meta.texture = None
vr.meta.other_license_url = ''
vr.meta.other_permission_url = ''
vr.meta.reference = 'Based on HairSample_Female by pixiv, distributed as CC0. Character design supplied by AetherMecha.'
sc = bpy.context.scene
palette = {}


def mat(n, color=(1, 1, 1), rough=.55, metal=0, texture=None, alpha=False, em=None):
    m = bpy.data.materials.new('LH_' + n)
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough

    def img(f):
        nt = m.node_tree.nodes.new('ShaderNodeTexImage')
        nt.image = bpy.data.images.load(str(ROOT / 'Textures' / (f + '.png')), check_existing=True)
        nt.image.pack()
        return nt

    if texture:
        t = img(texture)
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        if alpha: m.node_tree.links.new(t.outputs['Alpha'], bs.inputs['Alpha'])
    if em:
        t = img(em)
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = .13
    palette[n] = dict(color=list(color), rough=rough, metal=metal, texture=texture, alpha=alpha, em=em)
    return m


M = {}
for s, tex in [('Mouth', 'Mouth'), ('Sclera', 'Sclera'), ('Eyeliner', 'Eyeliner'), ('Lashes', 'Lashes'),
               ('Brows', 'Brows'), ('Iris', 'Iris'), ('EyeLight', 'EyeLight'), ('Face', 'Face'),
               ('EyeExtra', 'EyeExtra')]:
    M[s] = mat(s,
               texture=tex,
               alpha=s not in ('Face', ),
               rough=.38 if s in ('Iris', 'EyeLight', 'Mouth') else .65,
               em='FaceVeins' if s == 'Face' else None)
for slot, s in zip(
        face.material_slots,
    ['Mouth', 'Sclera', 'Eyeliner', 'Lashes', 'Brows', 'Iris', 'EyeLight', 'Face', 'EyeExtra']):
    slot.material = M[s]
for s, tex, rough in [('Body', 'Body', .63), ('Hair', 'Hair', .34), ('GarnetHair', 'BurgundyLock', .33),
                      ('Brocade', 'OxbloodBrocade', .68), ('Leather', 'Leather', .47)]:
    M[s] = mat(s, texture=tex, rough=rough, em='BodyVeins' if s == 'Body' else None)
for name in ('Hair', 'GarnetHair'):
    bs = M[name].node_tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .52
    bs.inputs['Specular IOR Level'].default_value = .065
    palette[name]['rough'] = .52
body.material_slots[0].material = M['Body']
for s in oldhair.material_slots:
    s.material = M['Hair']
for n, c, r, m in [('Bronze', (.27, .13, .052), .32, .81), ('Silver', (.86, .89, .93), .23, .85),
                   ('Gem', (.46, .026, .135), .18, .35), ('PaleGem', (.94, .42, .55), .17, .21),
                   ('Binding', (.031, .011, .020), .51, 0), ('Silk', (.175, .020, .052), .54, .05),
                   ('Feather', (.59, .43, .38), .66, 0), ('Iron', (.055, .037, .043), .35, .73)]:
    M[n] = mat(n, c, r, m)
# The mouth recess sees very little environment light. A low localized
# reflection fill keeps the polished upper crowns readable in neutral speech.
M['DentalSilver'] = mat('DentalSilver', (.86, .89, .93), .21, .86)
fill = (.23, .25, .28)
bs = M['DentalSilver'].node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = (*fill, 1)
bs.inputs['Emission Strength'].default_value = 1
palette['DentalSilver']['fill'] = list(fill)
for n in ('Gem', 'PaleGem'):
    bs = M[n].node_tree.nodes['Principled BSDF']
    bs.inputs['Coat Weight'].default_value = .45
rng = random.Random(711)


def group(n):
    c = bpy.data.collections.new(n)
    sc.collection.children.link(c)
    return c


cg = group('Lhaeira | clothing')
ca = group('Lhaeira | ornaments')
ch = group('Lhaeira | layered hair')
verts = [body.matrix_world @ v.co for v in body.data.vertices]
polys = [tuple(p.vertices) for p in body.data.polygons]
tree = BVHTree.FromPolygons(verts, polys)


def weights(p):
    hit, no, idx, dist = tree.find_nearest(Vector(p))
    v = list(polys[idx])
    w = barycentric_transform(hit, *[verts[i] for i in v[:3]], Vector((1, 0, 0)), Vector((0, 1, 0)),
                              Vector((0, 0, 1)))
    out = {}
    for i, wt in zip(v, w):
        for g in body.data.vertices[i].groups:
            n = body.vertex_groups[g.group].name
            out[n] = out.get(n, 0) + max(0, wt) * g.weight
    return out


def mesh(n, points, faces, material, binding, uv=None, collection=None, smooth=True):
    me = bpy.data.meshes.new(n)
    me.from_pydata(points, [], faces)
    me.update()
    o = bpy.data.objects.new(n, me)
    (collection or cg).objects.link(o)
    me.materials.append(M[material])
    o.parent = arm
    o.matrix_parent_inverse = arm.matrix_world.inverted()
    mod = o.modifiers.new('Native humanoid', 'ARMATURE')
    mod.object = arm
    fixed = isinstance(binding, str)
    if fixed: o.vertex_groups.new(name=binding).add(list(range(len(points))), 1, 'REPLACE')
    else:
        groups = {}
        for i, p in enumerate(points):
            ws = binding[i] if isinstance(binding, list) else binding(p)
            ws = sorted(((n, float(w)) for n, w in ws.items() if w > 1.e-5), key=lambda k: -k[1])[:4]
            total = sum(w for _, w in ws)
            for n, w in ws:
                if n not in groups: groups[n] = o.vertex_groups.new(name=n)
                groups[n].add([i], w / total, 'REPLACE')
    for f in me.polygons:
        f.use_smooth = smooth
    layer = me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        for li in f.loop_indices:
            vi = me.loops[li].vertex_index
            v = points[vi]
            layer.data[li].uv = uv[vi] if uv is not None else ((v[0] * 3 + v[1] * 1.9) % 1,
                                                               (v[2] * 3) % 1)
    return o


def grid(n, fn, cols, rows, material, bind, collection=None):
    pts = []
    uv = []
    fs = []
    for j in range(rows + 1):
        for i in range(cols + 1):
            u = i / cols
            v = j / rows
            pts.append(tuple(fn(u, v)))
            uv.append((u, v))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            fs.append((a, a + 1, a + cols + 2, a + cols + 1))
    return mesh(n, pts, fs, material, bind, uv, collection)


def cord(n, coords, r, material, binding, collection=None, closed=False, sides=7):
    points = [Vector(x) for x in coords]
    pts = []
    uv = []
    fs = []
    axis = None
    for j, p in enumerate(points):
        k = len(points)
        t = (points[(j + 1) % k if closed else min(j + 1, k - 1)] -
             points[(j - 1) % k if closed else max(j - 1, 0)]).normalized()
        ax = axis if axis is not None else Vector((0, 1, 0))
        if abs(ax.dot(t)) > .94: ax = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
        a = (ax - t * ax.dot(t)).normalized()
        axis = a
        b = t.cross(a).normalized()
        rad = r(j / (k - 1)) if callable(r) else r
        for i in range(sides):
            pts.append(tuple(p + rad * (a * cos(2 * pi * i / sides) + b * sin(2 * pi * i / sides))))
            uv.append((i / sides, j / max(k - 1, 1)))
    for j in range(len(points) if closed else len(points) - 1):
        for i in range(sides):
            h = (i + 1) % sides
            k = (j + 1) % len(points)
            fs.append((j * sides + i, j * sides + h, k * sides + h, k * sides + i))
    return mesh(n, pts, fs, material, binding, uv, collection or ca)


def bead(n, center, scale, material, bone, seg=10, rings=7, collection=None):
    x, y, z = center
    rx, ry, rz = scale
    return grid(
        n, lambda u, v: (x + rx * sin(pi * v) * cos(2 * pi * u), y + ry * sin(pi * v) * sin(2 * pi * u), z
                         - rz * cos(pi * v)), seg, rings, material, bone, collection or ca)


def gemstone(n, pos, sz, material, bone):
    x, y, z = pos
    w, dep, h = sz
    pts = [(x - w, y, z), (x, y, z + h), (x + w, y, z), (x, y, z - h), (x, y - dep, z + .05 * h),
           (x, y + .5 * dep, z)]
    return mesh(n,
                pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5),
                      (0, 3, 5)],
                material,
                bone,
                collection=ca,
                smooth=False)


def torso(a, z, off=.004):
    center = Vector((0, -.025, z))
    ray = Vector((sin(a), -cos(a), 0))
    q = tree.ray_cast(center, ray, .27)[0]
    if q is None: q = center + ray * .103
    return q + ray * off


def front(x, z, off=.004):
    p = tree.ray_cast(Vector((x, -.48, z)), Vector((0, 1, 0)), .9)[0]
    return Vector((x, (p.y if p else -.095) - off, z))


def limb(axis, center, rim, off):
    # Find the closest actual skin along a ray directed in from beyond the limb.
    direction = Vector(rim).normalized()
    c = Vector(center)
    p = tree.ray_cast(c + direction * .0001, direction, .10)[0]
    return (p if p is not None else c + .04 * direction) + direction * off


def lerp(a, b, t):
    return (1 - t) * a + t * b


def clip(x):
    return min(1., max(0., x))


def bonepos(name):
    return arm.matrix_world @ arm.data.bones[name].head_local


head = 'J_Bip_C_Head'
chest = 'J_Bip_C_UpperChest'
hips = 'J_Bip_C_Hips'
exec((ROOT / 'Scripts/hair.py').read_text())
if os.environ.get('LHAEIRA_STAGE') != 'likeness':
    exec((ROOT / 'Scripts/wardrobe.py').read_text())
    exec((ROOT / 'Scripts/jewels.py').read_text())
(ROOT / 'Textures/Materials.json').write_text(json.dumps(palette, indent=2))
arm.show_in_front = False
arm.hide_set(True)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type == 'VIEW_3D':
            vs = a.spaces.active
            vs.shading.color_type = 'TEXTURE'
            vs.shading.type = 'MATERIAL'
            vs.overlay.show_overlays = False
            vs.region_3d.view_rotation = Vector((0, 1, -.07)).to_track_quat('-Z', 'Y')
            vs.region_3d.view_location = (0, 0, .95)
            vs.region_3d.view_distance = 2.65
bpy.context.preferences.filepaths.save_version = 0
path = work / 'likeness.blend' if os.environ.get(
    'LHAEIRA_STAGE') == 'likeness' else ROOT / 'Lhaeira.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path))
