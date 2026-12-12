def group(n):
    c = bpy.data.collections.new(n)
    sc.collection.children.link(c)
    return c


cg = group('Neoma | sundress')
ca = group('Neoma | footwear and trims')
ch = group('Neoma | half-up hair')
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


def torso(a, z, off=.004):
    center = Vector((0, -.025, z))
    ray = Vector((sin(a), -cos(a), 0))
    q = tree.ray_cast(center, ray, .27)[0]
    if q is None: q = center + ray * .103
    return q + ray * off


def front(x, z, off=.004):
    p = tree.ray_cast(Vector((x, -.48, z)), Vector((0, 1, 0)), .9)[0]
    return Vector((x, (p.y if p else -.095) - off, z))


def lerp(a, b, t):
    return (1 - t) * a + t * b


def clip(x):
    return min(1., max(0., x))


head = 'J_Bip_C_Head'
chest = 'J_Bip_C_UpperChest'
hips = 'J_Bip_C_Hips'
