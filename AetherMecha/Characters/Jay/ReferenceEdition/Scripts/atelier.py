"""Skinned panels, rolled seams and fittings. Measurements are Blender metres in VRM bind space."""
import bpy, math, json
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = {}
DESCRIPTORS = {}
ARM = None


def material(name, texture=None, rough=.65, metal=0., cut=False):
    m = bpy.data.materials.new('JayRef_' + name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if name == 'Hair': bs.inputs['Specular IOR Level'].default_value = .18
    if texture:
        img = bpy.data.images.load(str(ROOT / 'Textures' / (texture + '.png')), check_existing=True)
        img.pack()
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = img
        m.node_tree.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
        if cut: m.node_tree.links.new(tex.outputs['Alpha'], bs.inputs['Alpha'])
    spec = .18 if name in ('Knit', 'Shirt', 'Scarf', 'Webbing', 'Hair', 'Lock',
                           'TrouserWeave') else (.31 if name in ('Face', 'Skin', 'Shell',
                                                                 'Lapel') else .5)
    bs.inputs['Specular IOR Level'].default_value = spec
    normal = ROOT / 'Textures' / (str(texture) + '_Normal.png')
    if normal.exists():
        data = bpy.data.images.load(str(normal), check_existing=True)
        data.colorspace_settings.name = 'Non-Color'
        data.pack()
        node = m.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = data
        bump = m.node_tree.nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value = .62
        m.node_tree.links.new(node.outputs['Color'], bump.inputs['Color'])
        m.node_tree.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    MATERIALS[name] = m
    DESCRIPTORS[name] = dict(texture=texture,
                             rough=rough,
                             metal=metal,
                             alpha=cut,
                             spec=spec,
                             normal=normal.stem if normal.exists() else None,
                             em=None,
                             color=[1., 1., 1.])
    return m


def mesh(name, verts, faces, uvs, mat, bind, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = ARM
    me.materials.append(MATERIALS[mat])
    uv = me.uv_layers.new(name='Surface UV')
    groups = {}
    for v in me.vertices:
        w = bind(v.co) if callable(bind) else bind
        if isinstance(w, str): w = {w: 1.}
        for bone, value in w.items():
            if value <= 0: continue
            if bone not in groups: groups[bone] = ob.vertex_groups.new(name=bone)
            groups[bone].add([v.index], float(value), 'REPLACE')
    for poly, coords in zip(me.polygons, uvs):
        poly.use_smooth = smooth
        for loop, pt in zip(poly.loop_indices, coords):
            uv.data[loop].uv = pt
    mod = ob.modifiers.new('Jay skeleton', 'ARMATURE')
    mod.object = ARM
    return ob


def surface(name, rows, mat, bind, closed=False, repeat=(1., 1.), vcoords=None, flip=False):
    n = len(rows[0])
    verts = [p for row in rows for p in row]
    faces = []
    uv = []
    for j in range(len(rows) - 1):
        low, high = (vcoords[j:j + 2] if vcoords else
                     (j / (len(rows) - 1), (j + 1) / (len(rows) - 1)))
        count = n if closed else n - 1
        for i in range(count):
            k = (i + 1) % n
            ids = [j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i]
            co = [(i / count * repeat[0], low * repeat[1]),
                  ((i + 1) / count * repeat[0], low * repeat[1]),
                  ((i + 1) / count * repeat[0], high * repeat[1]),
                  (i / count * repeat[0], high * repeat[1])]
            faces.append(ids[::-1] if flip else ids)
            uv.append(co[::-1] if flip else co)
    return mesh(name, verts, faces, uv, mat, bind)


def tube(name, path, r, mat, bind, n=7, loop=False):
    points = [Vector(v) for v in path]
    if loop: points.append(points[0])
    rows = []
    old = None
    for i, p in enumerate(points):
        axis = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        if old is None:
            old = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < .85 else Vector((1, 0,
                                                                                 0))).normalized()
        tangent = (old - axis * axis.dot(old)).normalized()
        side = axis.cross(tangent)
        old = tangent
        rows.append([
            p + r * (tangent * cos(2 * pi * k / n) + side * sin(2 * pi * k / n)) for k in range(n)
        ])
    return surface(name, rows, mat, bind, True)


def box(name, center, size, mat, bind, bevel=.003):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        v.co = Vector([a * b for a, b in zip(v.co, size)])
    if bevel:
        b = o.modifiers.new('Rounded edges', 'BEVEL')
        b.width = bevel
        b.segments = 3
        bpy.ops.object.modifier_apply(modifier=b.name)
    offset = o.location.copy()
    for v in o.data.vertices:
        v.co += offset
    o.location = (0, 0, 0)
    o.parent = ARM
    o.data.materials.append(MATERIALS[mat])
    g = o.vertex_groups.new(name=bind)
    g.add(list(range(len(o.data.vertices))), 1, 'REPLACE')
    b = o.modifiers.new('Jay skeleton', 'ARMATURE')
    b.object = ARM
    return o


def rivet(name, p, r, mat, bone, depth=1):
    x, y, z = p
    rows = [[(x + r * sin(phi) * cos(t * 2 * pi / 12),
              y + r * depth * sin(phi) * sin(t * 2 * pi / 12), z + r * cos(phi)) for t in range(12)]
            for phi in [pi - .02, 2.5, 1.9, 1.25, .65, .02]]
    return surface(name, rows, mat, bone, True)


def buckle(name, c, w, h, plane, bone):
    c = Vector(c)
    u = Vector(plane).normalized()
    v = Vector((0, 0, 1))
    r = min(w, h) * .16
    path = []
    for dx, dz, start in [(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]:
        for j in range(5):
            a = math.radians(start + j * 22.5)
            path.append(c + u * (dx * (w / 2 - r) + r * cos(a)) + v * (dz *
                                                                       (h / 2 - r) + r * sin(a)))
    tube(name, path, max(.0011, min(w, h) * .10), 'Rivets', bone, 8, True)
    tube(name + ' tongue', [c - u * w * .30, c + u * w * .28], .0012, 'Metal', bone)


def band(name, z0, z1, cx, cy, rx, ry, mat, bind):
    return surface(name, [[(cx + rx * sin(2 * pi * i / 48), cy - ry * cos(2 * pi * i / 48), z)
                           for i in range(48)] for z in [z0, z1]], mat, bind, True, (2, .3))


def blend(t, a, b):
    t = max(0., min(1., t))
    t = t * t * (3 - 2 * t)
    return {a: 1 - t, b: t}


def torso(v):
    z = v.z
    bones = ['Hips', 'Spine', 'Chest', 'UpperChest']
    levels = [1.045, 1.175, 1.27, 1.385]
    for i in range(3):
        if z < levels[i + 1]:
            return blend((z - levels[i]) / (levels[i + 1] - levels[i]), 'J_Bip_C_' + bones[i],
                         'J_Bip_C_' + bones[i + 1])
    return 'J_Bip_C_UpperChest'


def arm_weights(v):
    side = 'L' if v.x > 0 else 'R'
    x = abs(v.x)
    prefix = 'J_Bip_' + side + '_'
    if x < .147: return blend((x - .080) / .067, 'J_Bip_C_UpperChest', prefix + 'Shoulder')
    if x < .205: return blend((x - .147) / .058, prefix + 'Shoulder', prefix + 'UpperArm')
    return blend((x - .325) / .090, prefix + 'UpperArm', prefix + 'LowerArm')
