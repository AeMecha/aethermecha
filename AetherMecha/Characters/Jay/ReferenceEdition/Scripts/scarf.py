"""Jay's draped wool scarf, patterned in metres and attached to his existing rig."""
from math import cos, exp, floor, pi, sin
from mathutils import Vector
from atelier import blend, mesh, tube

CHEST = 'J_Bip_C_UpperChest'
NECK = 'J_Bip_C_Neck'


def wrap_point(angle, across, inside=False):
    """Section of a folded wrap. The fabric gathers at the nape and hangs over the sternum."""
    front = ((1 + cos(angle)) * .5)**1.32
    side = sin(angle)
    top = 1.487 - .021 * front + .0045 * sin(angle - .4)
    hem = 1.459 - .105 * front + .0065 * sin(angle + .6)
    z = top + (hem - top) * across
    # Changing the pitch and depth at each shoulder keeps the two ridges from
    # tracking one another all the way around the cloth.
    fold = across + .082 * side * sin(pi * across) + .047 * sin(2 * angle + .7) * sin(
        2 * pi * across)
    ridge = (.0130 * exp(-((fold - .175) / .145)**2) - .0090 * exp(-((fold - .345) / .063)**2) +
             .0105 * exp(-((fold - .50) / .135)**2) - .0080 * exp(-((fold - .665) / .056)**2) +
             .0080 * exp(-((fold - .83) / .124)**2))
    gather = (.0035 * sin(5 * angle + 3 * across) + .0022 * sin(9 * angle - 4 * across))
    gather *= .28 + .72 * (1 - front)
    # Round the selvedges back toward the neck and give the fabric a closed return.
    edge = .005 * (exp(-(across / .067)**2) + exp(-((1 - across) / .063)**2))
    loft = (.73 + .27 * front) * ridge + gather - edge
    # Fabric passes over the raised zip tape where the field collar turns forward.
    # Fan it outward at the shoulders while keeping the opening close to the throat.
    shoulder = exp(-((cos(angle) - .50) / .40)**2)
    loft += .022 * shoulder * sin(pi * across)**.62
    if inside:
        loft -= .0054
    rx = .078 + .037 * sin(.68 * pi * across) + loft
    ry = .075 + front * (.015 + .055 * across) + loft
    return Vector((rx * side + .0024 * across, .0005 - ry * cos(angle), z))


def make_wrap():
    count = 100
    # Traverse the exterior from neck to hem, then return on the inside. Shared
    # seams at the rear and across the two selvedges keep a clean silhouette.
    steps = 38
    cross = [(i / steps, False) for i in range(steps + 1)]
    cross.extend((i / steps, True) for i in range(steps, -1, -1))
    verts, faces, uv_faces = [], [], []
    coords = []
    for across, inside in cross:
        row = []
        for i in range(count):
            angle = pi + 2 * pi * i / count
            verts.append(wrap_point(angle, across, inside))
            row.append((.68 * across + .018 * sin(angle),
                        4 * i / count + .31 + .14 * sin(angle + 3.7 * across) + .20 * across))
        coords.append(row)
    for j in range(len(cross)):
        after = (j + 1) % len(cross)
        for i in range(count):
            other = (i + 1) % count
            faces.append(
                [j * count + i, after * count + i, after * count + other, j * count + other])
            corners = [coords[j][i], coords[after][i], coords[after][other], coords[j][other]]
            if other == 0:
                corners[2:] = [(u, v + 4) for u, v in corners[2:]]
            uv_faces.append(corners)
    # The opening follows a share of the neck turn. The lower drape belongs to the chest.
    def bind(p):
        amount = max(0., min(1., (p.z - 1.411) / .059))
        return {CHEST: 1 - .22 * amount, NECK: .22 * amount}

    return mesh('Scarf • bias-folded wrap', verts, faces, uv_faces, 'Scarf', bind)


def make_end(side, sign):
    # The ends emerge from within opposite folds. A gentle twist lets one edge
    # catch the light and the lower selvage hangs at a slight angle.
    end_z = 1.025 if sign == 1 else 1.076
    start_z = 1.403

    def bind(p):
        f = (start_z - p.z) / (start_z - end_z)
        first = 'J_Sec_' + side + '_HoodString1'
        if f < .36:
            return blend(f / .36, CHEST, first)
        return blend((f - .36) / .53, first, 'J_Sec_' + side + '_HoodString2')

    def point(f, u, back=0.):
        width = .042 + .004 * sin(pi * f) + .003 * f
        x = sign * (.035 + .014 * sin(pi * f * .91) + .012 * f)
        x += .0045 * sin(5 * f + sign) + u * width
        y = -.082 - .056 * sin(min(1., f * 2.6) * pi / 2) - .003 * f
        y += .007 * sin(5 * f + sign + 4 * u) + .007 * u * sin(5.2 * f + sign)
        z = start_z + f * (end_z - start_z) + .008 * u * sin(2.2 * f + sign)
        z += f**4 * .002 * cos(7 * u + sign)
        return Vector((x, y + back, z))

    nx, nz = 16, 30
    perimeter = [(i / nx - .5, 0.) for i in range(nx + 1)]
    perimeter += [(i / nx - .5, .0024) for i in range(nx, -1, -1)]
    vertices, faces, uvs = [], [], []
    for j in range(nz + 1):
        vertices.extend(point(j / nz, u, depth) for u, depth in perimeter)
    for j in range(nz):
        for i, (u, depth) in enumerate(perimeter):
            k = (i + 1) % len(perimeter)
            v = perimeter[k][0]
            ids = [
                j * len(perimeter) + i, (j + 1) * len(perimeter) + i, (j + 1) * len(perimeter) + k,
                j * len(perimeter) + k
            ]
            faces.append(ids)
            phase = .12 if sign == 1 else .68
            advance = (start_z - end_z) / .126
            uvs.append([((t + .5) * .43, phase + f * advance + .07 * t)
                        for t, f in [(u, j / nz), (u, (j + 1) / nz), (v, (j + 1) / nz), (v, j / nz)]
                        ])
    # Each end is closed, including the narrow fringe hem.
    for j in (0, nz):
        for i in range(nx):
            opposite = len(perimeter) - 1 - i
            rim = [
                j * len(perimeter) + i, j * len(perimeter) + i + 1,
                j * len(perimeter) + opposite - 1, j * len(perimeter) + opposite
            ]
            faces.append(rim if j == 0 else rim[::-1])
            uvs.append([(i / nx, 0), ((i + 1) / nx, 0), ((i + 1) / nx, .017), (i / nx, .017)])
    mesh(side + ' • woven scarf tail', vertices, faces, uvs, 'Scarf', bind)
    for i in range(14):
        u = -.465 + i * .93 / 13
        root = point(1., u, .001)
        lean = .0021 * sin(i * 2.6 + sign)
        length = .011 + .006 * (.5 + .5 * cos(i * 1.8 + sign))
        tube(side + ' • scarf fringe ' + str(i + 1), [
            root, root + Vector((lean * .4, -.0007, -length * .46)), root + Vector(
                (lean, .0017 * sin(i), -length))
        ], .00076, 'Scarf', bind, 5)


def build_scarf():
    make_wrap()
    make_end('L', 1)
    make_end('R', -1)


def settle_ends():
    """Keep the selvages above the actual open lapels, zip chain and pocket geometry."""
    import bpy
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache

    garment = [
        o for o in bpy.context.scene.objects if o.type == 'MESH' and any(
            k in o.name.lower()
            for k in ['jacket', 'lapel', 'zip', 'pocket', 'shirt', 'welt', 'belt'])
    ]
    points, polygons = [], []
    for ob in garment:
        offset = len(points)
        points.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
        polygons.extend(tuple(offset + i for i in p.vertices) for p in ob.data.polygons)
    if not polygons:
        return
    fabric = BVHTree.FromPolygons(points, polygons)

    @lru_cache(None)
    def garment_front(ix, iz):
        x, z = ix * .004, iz * .004
        hit = fabric.ray_cast(Vector((x, -.48, z)), Vector((0, 1, 0)), .50)[0]
        return hit.y if hit is not None else -.09

    @lru_cache(None)
    def drape(ix, iz):
        # A loose scarf bridges a few millimetres across raised seam tape.
        return min(
            garment_front(ix + dx, iz + dz) + .00058 * (dx * dx + dz * dz) for dx in range(-3, 4)
            for dz in range(-3, 4))

    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH' or not ('woven scarf tail' in ob.name or 'scarf fringe' in ob.name):
            continue
        for v in ob.data.vertices:
            x, y, z = v.co
            if z > 1.373:
                continue
            ix, iz = x / .004, z / .004
            gx, gz = floor(ix), floor(iz)
            px, pz = ix - gx, iz - gz
            depth = sum(
                drape(gx + sx, gz + sz) * (px if sx else 1 - px) * (pz if sz else 1 - pz)
                for sx in range(2) for sz in range(2))
            influence = min(1., (1.373 - z) / .028)
            # A smooth minimum preserves the warp undulations at the contact line.
            limit = depth - .005
            distance = y - limit
            v.co.y -= influence * .5 * (distance + (distance * distance + .003**2)**.5)
