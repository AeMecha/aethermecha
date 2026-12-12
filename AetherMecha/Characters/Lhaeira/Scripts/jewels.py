# The native upper-canine morph moves one tip per side. Integrate it into all expression bases
# and give only the crown faces incident to those two tips the silver material.
keys = face.data.shape_keys.key_blocks
basis = keys[0]
fang = next(k for k in keys if k.name.endswith('Fcl_HA_Fung1_Up'))
delta = [1.04 * (b.co - a.co) for a, b in zip(basis.data, fang.data)]
tips = {i for i, dv in enumerate(delta) if (face.matrix_world.to_3x3() @ dv).z < -.0035}
assert len(tips) >= 2
face.data.materials.append(M['DentalSilver'])
silver_index = len(face.data.materials) - 1
for p in face.data.polygons:
    if p.material_index == 0 and any(i in tips for i in p.vertices): p.material_index = silver_index
crown = set(i for p in face.data.polygons if p.material_index == silver_index for i in p.vertices)
inv = face.matrix_world.to_3x3().inverted()
for i in crown:
    point = face.matrix_world @ basis.data[i].co
    center = .0123 if point.x > 0 else -.0129
    # Bring the polished crowns forward under the lip, with a broader shoulder and tapered tip.
    delta[i] += inv @ Vector((.22 * (point.x - center), -.0056 - .00055 * (i in tips),
                              -.0014 * (i in tips)))
for key in keys:
    for i, dv in enumerate(delta):
        if dv.length_squared > 0: key.data[i].co += dv
for v, k in zip(face.data.vertices, basis.data):
    v.co = k.co
# A tiny silver stud on each actual lower lobe.
face_tree = BVHTree.FromPolygons([face.matrix_world @ v.co for v in face.data.vertices],
                                 [tuple(p.vertices) for p in face.data.polygons])
for side in [-1, 1]:
    p = face_tree.ray_cast(Vector((side * .122, -.20, 1.479)), Vector((0, 1, 0)), .5)[0]
    if p is None: p = Vector((side * .116, .018, 1.476))
    p.y -= .002
    bead('Silver lobe stud ' + str(side), p, (.0031, .0032, .0031), 'Silver', head)
# Necklace links alternately tilt around the chain tangent. One editable mesh contains the links.
chain = []
for sign in [-1, 1]:
    points = []
    for t in np.linspace(0, 1, 44):
        x = sign * lerp(.044, 0, t)
        z = lerp(1.350, 1.279, t) - .003 * sin(pi * t)
        points.append(front(x, z, .0028))
    if sign < 0: chain.extend(points)
    else: chain.extend(reversed(points[:-1]))
back = []
for a in np.linspace(0, pi, 42)[1:-1]:
    t = a / pi
    y = lerp(chain[-1].y, chain[0].y, t)
    back.append(Vector((.044 * cos(a), y + (.058 - y) * sin(a), 1.350 + .028 * sin(a))))
chain = chain + back


def chainmail(n, curve):
    q = [Vector(p) for p in curve]
    q.append(q[0])
    lengths = np.cumsum([0] + [(b - a).length for a, b in zip(q, q[1:])])
    count = int(lengths[-1] / .0031)
    pts = []
    faces = []
    for i, t in enumerate(np.linspace(0, lengths[-1], count, endpoint=False)):
        j = min(len(q) - 2, np.searchsorted(lengths, t, side='right') - 1)
        tang = (q[j + 1] - q[j]).normalized()
        c = q[j].lerp(q[j + 1], (t - lengths[j]) / (lengths[j + 1] - lengths[j]))
        lat = tang.cross(Vector((0, 1, 0))).normalized()
        if lat.length < .5: lat = Vector((1, 0, 0))
        lat = Quaternion(tang, (-.50 if i % 2 else .65)) @ lat
        orth = tang.cross(lat)
        start = len(pts)
        for a in range(10):
            ang = 2 * pi * a / 10
            line = c + .0022 * cos(ang) * tang + .00115 * sin(ang) * lat
            normal = (cos(ang) * tang + sin(ang) * lat).normalized()
            for b in range(5):
                pts.append(
                    tuple(line + .00040 * (cos(2 * pi * b / 5) * normal + sin(2 * pi * b / 5) * orth)))
        for a in range(10):
            for b in range(5):
                faces.append(
                    tuple(start + aa * 5 + bb
                          for aa, bb in [(a, b), (a, (b + 1) % 5), ((a + 1) % 10,
                                                                    (b + 1) % 5), ((a + 1) % 10, b)]))
    return mesh(n, pts, faces, 'Bronze', weights, collection=ca)


chainmail('Antique bronze cable chain', chain)
p = front(0, 1.279, .0039)
bead('Pendant | round suspension bead', p, (.0032, .0031, .0034), 'Bronze', chest)
center = front(0, 1.253, .008)
center.y = min(center.y, p.y - .002)
cord('Pendant | bail', [p, p + Vector((0, -.0005, -.0039)), center + Vector((-.001, 0, .019))], .0008,
     'Bronze', chest)
for i, (a, b, dx, dz) in enumerate([(72, 289, -.001, .002), (50, -124, .001, -.0018)]):

    def cres(u, v):
        t = math.radians(lerp(a, b, v))
        th = .00018 + .0022 * sin(pi * v)**.68
        bias = .0006 * sin(pi * v)
        rad = (2 * u - 1) * th
        return (center.x + dx + (.0154 + rad) * cos(t),
                center.y - .0018 * sin(pi * u) - bias + i * .00025, center.z + dz + (.019 + rad) * sin(t))

    grid('Pendant | offset crescent ' + str(i + 1), cres, 5, 43, 'Bronze', chest, ca)
gemstone('Pendant | pale-pink long diamond', center + Vector((0, -.001, 0)), (.0056, .0036, .012),
         'PaleGem', chest)
cord('Pendant | fine diamond setting',
     [center + Vector((x, -.0017, z)) for x, z in [(0, .0134), (.0065, 0), (0, -.0134), (-.0065, 0)]],
     .00072,
     'Bronze',
     chest,
     closed=True)
for z in [-.0146, .0146]:
    cord('Pendant | jewel pin ' + str(z),
         [center + Vector((0, 0, z * .88)), center + Vector((0, 0, z * 1.27))], .0005, 'Bronze', chest)
gemstone('Pendant | pointed bronze drop', center + Vector((0, 0, -.022)), (.0021, .0017, .0057), 'Bronze',
         chest)
# Short convex nail plates follow each distal bone, using actual fingertip projections and dorsal rays.
nailqa = {}
for side, sg in [('L', 1), ('R', -1)]:
    for digit in ['Thumb', 'Index', 'Middle', 'Ring', 'Little']:
        bone = 'J_Bip_' + side + '_' + digit + '3'
        axis = (bonepos(bone + '_end') - bonepos(bone)).normalized()
        origin = bonepos(bone)
        up = Vector((0, 0, 1))
        if digit == 'Thumb': up = Vector((sg * .48, -.26, .83)).normalized()
        lat = axis.cross(up).normalized()
        up = lat.cross(axis).normalized()
        idx = body.vertex_groups[bone].index
        vv = [
            body.matrix_world @ v.co for v in body.data.vertices
            if any(g.group == idx and g.weight > .19 for g in v.groups)
        ]
        end = max((p - origin).dot(axis) for p in vv)
        over = .00145
        # Three dorsal centre samples define a smooth plate without hitting adjacent fingers.
        levels = [end - .010, end - .006, end - .003]
        heights = []
        for d in levels:
            pt = origin + axis * d
            h = tree.ray_cast(pt + .016 * up, -up, .033)[0]
            heights.append((h - pt).dot(up) if h is not None else .003)
        wid = {'Thumb': .0045, 'Index': .00345, 'Middle': .00360, 'Ring': .0033, 'Little': .0028}[digit]
        length = .0115 if digit != 'Little' else .009

        def nail(u, v):
            dist = end + over - length * (1 - v)
            w = wid * (.63 + .37 * sin(pi * v)**.5) * (1 - max(0, (v - .62) / .38)**1.5)
            axispt = origin + axis * min(dist, end - .0025) + (2 * u - 1) * w * lat
            ht = np.interp(dist, levels, heights) - .00058 * (2 * u - 1)**2
            return origin + axis * dist + lat * (2 * u - 1) * w + up * (ht + .00047 +
                                                                        .0007 * sin(pi * u) * (1 - v))

        grid('Silver nail | ' + side + ' ' + digit, nail, 7, 9, 'Silver', bone, ca)
        nailqa[bone] = over
(work / 'nails.json').write_text(json.dumps(nailqa))
