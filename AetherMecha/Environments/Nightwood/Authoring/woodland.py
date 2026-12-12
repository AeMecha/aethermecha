"""Build reusable gnarled canopy trees and conifers and normalize the scanned woodland props."""
import bpy, math, random, json
from mathutils import Vector
from math import sin, cos, pi
from pathlib import Path

D = Path(__file__).resolve().parents[1]
W = D / 'Source/Woodland'
out = D / 'Source/Meshes'
out.mkdir(exist_ok=True)


def export(o, name):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    o.name = name
    bpy.ops.export_scene.fbx(filepath=str(out / (name + '.fbx')),
                             use_selection=True,
                             object_types={'MESH'},
                             add_leaf_bones=False,
                             bake_anim=False,
                             axis_forward='-Y',
                             axis_up='Z',
                             mesh_smooth_type='FACE')


class Geometry:

    def __init__(self):
        self.v = []
        self.f = []
        self.m = []
        self.uv = []

    def polygon(self, idx, mat, uv):
        self.f.append(tuple(idx))
        self.m.append(mat)
        self.uv.append(uv)

    def tube(self, points, rads, mat='Bark', sides=7, phase=0):
        points = [Vector(p) for p in points]
        last = None
        rings = []
        dist = [0]
        for i, p in enumerate(points):
            d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            e = last or Vector((1, 0, 0))
            e = e - d * e.dot(d)
            if e.length < .02: e = d.cross(Vector((0, 1, 0)))
            e.normalize()
            last = e
            h = d.cross(e).normalized()
            ring = []
            if i: dist.append(dist[-1] + (p - points[i - 1]).length)
            for j in range(sides):
                a = j * 2 * pi / sides
                rad = rads[i] * (1 + .088 * cos(3 * a + phase + .22 * i) +
                                 .061 * sin(5 * a + phase))
                ring.append(len(self.v))
                self.v.append(tuple(p + rad * (e * cos(a) + h * sin(a))))
            rings.append(ring)
        repeats = max(1, round(2 * pi * rads[0] / 1.6))
        for i in range(len(points) - 1):
            for j in range(sides):
                k = (j + 1) % sides
                u0 = j / sides * repeats
                u1 = (j + 1) / sides * repeats
                self.polygon((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]), mat,
                             [(u0, dist[i] / 1.9), (u1, dist[i] / 1.9), (u1, dist[i + 1] / 1.9),
                              (u0, dist[i + 1] / 1.9)])

    def leaf(self, p, d, size, mat):
        # A cupped blade with a folded midrib. Sample one whole scanned leaf inside
        # its own atlas island. The mask supplies the fine irregular margin.
        d = Vector(d).normalized()
        e = d.cross(Vector((.15, .11, 1))).normalized()
        normal = e.cross(d).normalized()
        variants = [(.149, .344, .595, .990), (.358, .494, .620, .978),
                    (.504, .657, .628, .985), (.667, .831, .576, .981)]
        idx = len(self.f) % len(variants)
        u0, u1, v0, v1 = variants[idx]
        width = size * (u1 - u0) / (v1 - v0)
        rings = []
        for t in (0., .28, .66, 1.):
            center = p + size * (d*t + normal*(.11*sin(pi*t) - .17*t*t))
            ring = []
            for cross in (-1., 0., 1.):
                ring.append(len(self.v))
                self.v.append(tuple(center + .5*width*cross*e
                                    - abs(cross)*width*.12*sin(pi*t)*normal))
            rings.append(ring)
        for j, (a, b) in enumerate(zip((0., .28, .66), (.28, .66, 1.))):
            ya, yb = v0+(v1-v0)*a, v0+(v1-v0)*b
            for k in range(2):
                xa, xb = u0+(u1-u0)*k*.5, u0+(u1-u0)*(k+1)*.5
                self.polygon((rings[j][k], rings[j][k+1], rings[j+1][k+1], rings[j+1][k]),
                             mat, [(xa,ya),(xb,ya),(xb,yb),(xa,yb)])

    def frond(self, p, end, w):
        # Correct stem-to-tip UVs, on a cambered spray with a drooping tip.
        d = end - p
        e = d.cross(Vector((.1, .13, 1))).normalized()
        # Atlas bounds in the unflipped 420 px preview, each surrounding an entire sprig.
        rects = [(75, 19, 185, 136), (267, 21, 407, 157), (125, 164, 272, 327),
                 (259, 210, 400, 351)]
        x0,y0,x1,y1 = rects[(len(self.f)//4) % len(rects)]
        u0,u1 = x0/420., x1/420.
        v0,v1 = 1-y1/420., 1-y0/420.
        rings = []
        for t in (0., .50, 1.):
            center = p + t*d + Vector((0,0,(.12*sin(pi*t)-.07*t*t)*d.length))
            ring = []
            for cross in (-1,0,1):
                ring.append(len(self.v))
                self.v.append(tuple(center + cross*w*e - Vector((0,0,abs(cross)*w*.18))))
            rings.append(ring)
        for j in range(2):
            for k in range(2):
                xa, xb = u0+(u1-u0)*k*.5, u0+(u1-u0)*(k+1)*.5
                ya, yb = v0+(v1-v0)*j*.5, v0+(v1-v0)*(j+1)*.5
                self.polygon((rings[j][k], rings[j][k+1], rings[j+1][k+1], rings[j+1][k]),
                             'FirSpray', [(xa,ya),(xb,ya),(xb,yb),(xa,yb)])

    def write(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        mats = list(dict.fromkeys(self.m))
        for m in mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        layer = me.uv_layers.new(name='UVMap')
        for face, mat, uv in zip(me.polygons, self.m, self.uv):
            face.material_index = mats.index(mat)
            face.use_smooth = True
            for j, k in zip(face.loop_indices, uv):
                layer.data[j].uv = k
        export(o, name)
        bpy.data.objects.remove(o, do_unlink=True)


def axis(a, z=0):
    return Vector((cos(a), sin(a), z))


def oak(seed):
    r = random.Random(seed)
    g = Geometry()
    h = r.uniform(10, 14.5)
    rad = r.uniform(.45, .66)
    phase = r.random() * 6
    hand = r.choice([-1, 1])
    spine = [
        Vector((sin(i * .51 + phase) * .11 * i, cos(i * .39 + phase) * .09 * i, h * (i / 9)**1.02))
        for i in range(10)
    ]
    g.tube(spine, [
        rad * 1.62, rad, rad * .86, rad * .74, rad * .63, rad * .49, rad * .36, rad * .25,
        rad * .13, .035
    ],
           sides=17,
           phase=phase)
    for j in range(11):
        a = j * 2 * pi / 11 + r.uniform(-.19, .19)
        size = r.uniform(.95, 2.5)
        start = spine[0]
        pts = [
            start + axis(a + .36 * (1 - t)) * size * t + Vector((0, 0, .65 * (1 - t)**2 + .02))
            for t in [0, .19, .39, .62, .86, 1]
        ]
        g.tube(pts, [rad * .61, rad * .55, rad * .34, rad * .17, .055, .012], sides=8)
    for j in range(21):
        k = 1 + j % 8
        if k == 1 and j > 3: k = 4
        a = 2.39996 * j + phase
        L = (1.7 + 2.9 * (1 - k / 11)) * r.uniform(.73, 1.17)
        start = spine[k]
        P = [start]
        for i in range(1, 6):
            t = i / 5
            P.append(start + axis(a + hand * .26 * sin(t * pi) + .15 * t) * L * t +
                     Vector((0, 0, L *
                             (.84 * t - .37 * sin(pi * t)) + .18 * sin(3 * pi * t + phase) * t)))
        g.tube(P, [rad * (1 - k * .065) * f for f in [.59, .48, .37, .25, .13, .024]],
               sides=9,
               phase=a)
        for b in range(2, 10):
            ind = (b % 4) + 1
            sg = -1 if b % 2 else 1
            start = P[ind]
            bdir = a + sg * r.uniform(.48, 1.14)
            sz = L * r.uniform(.37, .67)
            twig = [
                start, start + axis(bdir + .17, .28) * sz * .38, start + axis(bdir, .49) * sz * .70,
                start + axis(bdir - .17, .74) * sz
            ]
            g.tube(twig, [.095, .055, .031, .009], sides=6)
            for c in range(2, 6):
                base = twig[min(2, c // 2)]
                cdir = bdir + (-1 if c % 2 else 1) * r.uniform(.52, 1.2)
                lng = r.uniform(.55, 1.45)
                tip = base + axis(cdir, .25) * lng
                g.tube([base, base.lerp(tip, .57) + Vector((0, 0, .08)), tip], [.029, .016, .004],
                       sides=4)
                for n in range(8):
                    t = (n + .7) / 8.7
                    org = base.lerp(tip, t)
                    side = cdir + (1 if n % 2 else -1) * .94
                    leafdir = axis(side, r.uniform(-.4, .36))
                    for m in range(2):
                        g.leaf(org + leafdir * m * .037,
                               axis(side + (-1 if m % 2 else 1) * .46, r.uniform(-.35, .18)),
                               r.uniform(.12, .24),
                               r.choice(['GladeDeep', 'GladeDeep', 'GladeJade', 'GladeSilver']))
    return g


def pine(seed):
    r = random.Random(seed)
    g = Geometry()
    h = r.uniform(11, 15)
    g.tube([(0, 0, h * t) for t in [0, .04, .3, .6, .85, 1]], [.47, .34, .25, .16, .07, .013],
           sides=12)
    for j in range(16):
        z = h * (.16 + .05 * j)
        size = (1 - z / h)**.75 * 3.9
        for k in range(7):
            a = 2 * pi * k / 7 + j * 2.3999 + r.uniform(-.12, .12)
            d = axis(a)
            p = Vector((0, 0, z))
            tip = p + d * size + Vector((0, 0, -.10 * size))
            mid = p + d * size * .48 + Vector((0, 0, -.22 * size))
            g.tube([p, mid, tip], [.048, .03, .008], sides=5)
            for t in range(1, 10):
                q = p.lerp(tip, t / 10) + Vector((0, 0, -sin(t / 10 * pi) * size * .13))
                length = (1 - t / 11) * size * .40 + .23
                for sg in (-1, 1):
                    end = q + axis(a + .76 * sg, -.25) * length
                    g.frond(q, end, max(.09, length * .43))
    return g


def height(x, y):
    rr = math.hypot(x, y)
    return min(1, max(0, (rr - 2.2) / 5)) * (
        .26 * sin(.53 * x + .27 * y) + .21 * cos(.48 * y - .17 * x) + .09 * sin(x * 1.13 - .32 * y))


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for s in range(3):
        oak(811 + s).write('SM_GladeCrown' + str(s + 1))
    for s in range(2):
        pine(118 + s).write('SM_GladeFir' + str(s + 1))

    g = Geometry()
    cells = 104
    step = .8
    for j in range(cells + 1):
        for i in range(cells + 1):
            x = (i - cells / 2) * step
            y = (j - cells / 2) * step
            g.v.append((x, y, height(x, y)))
    for j in range(cells):
        for i in range(cells):
            k = j * (cells + 1) + i
            ids = [k, k + 1, k + cells + 2, k + cells + 1]
            g.polygon(ids, 'Litter', [(g.v[n][0] / 2.7, g.v[n][1] / 2.7) for n in ids])
    g.write('SM_ForestFloor')
    for source, prefix, label, nmax in [('fern_02', 'SM_Fern', 'Ferns', 3),
                                        ('rock_moss_set_01', 'SM_MossStone', 'Stone', 3),
                                        ('dead_tree_trunk_02', 'SM_FallenTrunk', 'Deadwood', 1)]:
        bpy.ops.import_scene.gltf(filepath=str(W / source / (source + '.gltf')))
        objs = sorted([o for o in bpy.context.selected_objects if o.type == 'MESH'],
                      key=lambda o: o.name)
        for i, o in enumerate(objs[:nmax]):
            o.location = (0, 0, 0)
            for m in o.data.materials:
                m.name = label
            export(o, prefix + str(i + 1))
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
