# Rooted layers radiate from the occiput, with two slimmer locks framing the cheeks.
chains = {}
arm.hide_set(False)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for key, a in [('Back', pi), ('Left', 2.12), ('Right', -2.12), ('FrontL', .80), ('FrontR', -.8)]:
    names = []
    prev = arm.data.edit_bones[head]
    isfront = 'Front' in key
    for k in range(4):
        z = 1.51 - k * .165
        b = arm.data.edit_bones.new('LH_Lock_' + key + '_' + str(k + 1))
        b.head = (.125 * sin(a), (-.099 if isfront else -.125 * cos(a)) + .03 * (not isfront), z)
        b.tail = (b.head.x, b.head.y, z - .165)
        b.parent = prev
        names.append(b.name)
        prev = b
    chains[key] = names
bpy.ops.object.mode_set(mode='OBJECT')
for key, names in chains.items():
    g = vr.secondary_animation.bone_groups.add()
    g.comment = 'Layered hair ' + key
    g.stiffiness = 1.4
    g.drag_force = .64
    g.gravity_power = .06
    g.hit_radius = .018
    g.bones.add().bone_name = names[0]


def hairweights(p, key):
    z = p[2]
    q = clip((1.55 - z) / .65) * 3.93
    i = min(3, int(q))
    t = q - i
    ns = [head] + chains[key]
    tie = (.40 if 'Front' in key else .16) * clip((1.41 - z) / .27)
    return {
        ns[i]: (1 - t) * (1 - tie),
        ns[i + 1]: t * (1 - tie),
        chest: tie
    }


for j in range(76):
    layer = j // 28
    i = j % 28
    count = min(28, 76 - layer * 28)
    base = 1.12 + (2 * pi - 2.24) * (i + .5) / count + rng.uniform(-.065, .065)
    L = (.71 + .16 * sin(base * .5)**2 + rng.uniform(-.075, .065)) * (1 - .16 * layer)
    key = 'Back' if abs(base - pi) < .52 else ('Left' if base < pi else 'Right')
    phase = rng.uniform(0, 2 * pi)
    wave = rng.uniform(.022, .050)

    def lock(u, v):
        ang = base + .11 * sin(phase + v * 5) * v + (.21 if base < pi else -.21) * math.exp(-(
            (v - .18) / .13)**2) * max(0, 1 - abs(abs(base - pi) - 1.9))
        rad = .032 + .090 * sin(min(1, v * 4.8) * pi / 2)**.80 + .038 * v + .004 * layer
        wid = (.018 + .006 * layer) * (.22 + .90 * sin(pi * v)**.44) * (1 - v**3.9) + .00023
        z = 1.633 - L * v - .003 * (2 * u - 1)**2
        x = (rad + .006 * sin(8 * v + phase) * v) * sin(ang) + cos(ang) * (u - .5) * 2 * wid
        y = -rad * cos(ang) + .009 + .060 * v + .034 * sin(
            pi * v) + .016 * layer + .006 * sin(11 * v + phase) * v + sin(ang) * (u - .5) * 2 * wid
        rr = .0038 * (1 - (2 * u - 1)**2)
        return (x + rr * sin(ang) + wave * sin(v * 8 + phase) * v * .82, y - rr * cos(ang), z)

    grid('Mantle lock %02d' % (j + 1),
         lock,
         4,
         20,
         'GarnetHair' if j % 7 == 1 or j % 11 == 3 else 'Hair',
         lambda p, k=key: hairweights(p, k),
         ch)
for side in [-1, 1]:
    for j in range(6):
        phase = rng.uniform(-2, 2)
        end = 1.01 + j * .044 + rng.uniform(-.04, .04)

        def tendril(u, v):
            z = 1.60 - (1.60 - end) * v
            x = side * (.061 + .035 * sin(v * pi * .75) + .036 * v + .008 * sin(7 * v + phase) + j * .002)
            y = np.interp(z, [1.00, 1.12, 1.20, 1.245, 1.32, 1.38, 1.46, 1.60],
                          [-.075, -.092, -.120, -.119, -.074, -.039, -.041, -.043])
            w = (.010 + .003 * sin(pi * v)) * (1 - v**2.4)
            return (x + (2 * u - 1) * w, y - .002 * sin(pi * u) - .001 * j, z)

        key = 'FrontL' if side > 0 else 'FrontR'
        grid('Face lock %s %d' % (key, j + 1),
             tendril,
             4,
             22,
             'GarnetHair' if j in (1, 4) else 'Hair',
             lambda p, k=key: hairweights(p, k),
             ch)

for j in range(17):
    side = (-1 if j % 2 else 1)
    endx = side * (.010 + .068 * ((j * 7) % 17) / 16)
    z0 = 1.625 - .012 * (j % 3)
    z1 = 1.466 + .031 * ((j * 11) % 17) / 16

    def fringe(u, v):
        x = lerp(-.009 + side * .013, endx, v**.78) + .005 * sin(v * pi * 1.5 + j) * v
        z = lerp(z0, z1, v)
        depth = math.sqrt(max(.02, 1 - (x / .113)**2 - ((z - 1.512) / .136)**2))
        y = -.001 - .111 * depth - .002
        w = (.0026 + .003 * sin(pi * v)) * (1 - v**2)
        return (x + (2 * u - 1) * w, y - .0015 * sin(pi * u), z)

    grid('Fine fringe %02d' % j, fringe, 3, 14, 'GarnetHair' if j % 4 == 0 else 'Hair', head, ch)

# Sweep the temple locks inside the exposed helix. This opens a tapered gap for
# the ear and its stud while preserving the long locks below the cheek.
for piece in [oldhair, *ch.objects]:
    mx = piece.matrix_world
    inv = mx.inverted()
    for v in piece.data.vertices:
        pt = mx @ v.co
        u = abs(pt.x)
        if u < .100 or pt.y > .067 or abs(pt.z - 1.488) > .078: continue
        phase = math.exp(-((pt.z - 1.488) / .039)**4) * clip((.065 - pt.y) / .030)
        xnew = .100 + (u - .100) * .22
        pt.x = math.copysign(lerp(u, xnew, phase), pt.x)
        pt.y += .011 * phase
        v.co = inv @ pt
