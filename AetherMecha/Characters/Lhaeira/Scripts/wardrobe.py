# Bodice and abdomen. Trace the wearer's surface at each vertex so the open skin stays visible.
def neckline(a):
    a = math.atan2(sin(a), cos(a))
    t = abs(a)
    return 1.196 + .063 * math.exp(-(
        (t - .62) / .48)**2) + .011 * math.exp(-(t / 1.2)**2) + .012 * (1 - cos(a)) * .5


def busthem(a):
    return 1.147 + .013 * (abs(sin(a))**.65) - .012 * math.exp(-(math.atan2(sin(a), cos(a)) / .28)**2)


def cup(u, v):
    a = (u - .5) * 2 * pi
    return torso(a, lerp(busthem(a), neckline(a), v), .0047 + .002 * sin(v * pi))


grid('Heartline bodice', cup, 112, 14, 'Brocade', weights)
for label, zfn, mat_, rad in [('upper piping', neckline, 'Binding', .0037),
                              ('underbust binding', busthem, 'Leather', .0047)]:
    coords = [torso(a, zfn(a), .0062) for a in np.linspace(-pi, pi, 136, endpoint=False)]
    cord('Bodice ' + label, coords, rad, mat_, weights, closed=True)
for i in range(50):
    a = 2 * pi * (i + .5) / 50
    p = torso(a, neckline(a) + .0015, .0075)
    if i % 2 == 0: bead('Bodice seed %02d' % i, p, (.0019, .0018, .0024), 'Bronze', weights, 8, 4)
for side in (-1, 1):
    for j in range(2):

        def slash(u, v):
            z = lerp(1.154 + j * .002, .954 + j * .001, v)
            a = side * (.04 + 1.04 * v + j * .44 * sin(pi * v)) + (u - .5) * (.13 + .03 * sin(pi * v))
            return torso(a, z, .0065 + j * .0015)

        grid('Oblique leather stay %d %d' % (side, j), slash, 4, 24, 'Leather' if j == 0 else 'Silk',
             weights)
    for j in range(3):
        path = [
            torso(side * (.19 + j * .22 + .52 * t),
                  lerp(busthem(side * .4) + .005,
                       neckline(side * (.71 + j * .22)) - .005, t), .009) for t in np.linspace(0, 1, 18)
        ]
        cord('Cup welt %d %d' % (side, j), path, .00115, 'Bronze' if j == 1 else 'Binding', weights)


# Inner hip yoke follows the actual hip volume; three overlapping angled sashes provide the belt line.
def pelvic(u, v):
    a = (u - .5) * 2 * pi
    z = lerp(.836 + .026 * abs(sin(a)), .968 + .008 * cos(a), v)
    return ((.159 - .018 * v) * sin(a), .003 - (.092 + .005 * v) * cos(a), z)


grid('Fitted hip yoke', pelvic, 96, 10, 'Leather', weights)
for k in range(3):

    def sash(u, v):
        a = (u - .5) * 2 * pi
        z = .911 + .018 * k + .027 * sin(a + .7 * k) + .006 * cos(
            2 * a) + (v - .5) * (.026 if k != 1 else .032)
        return torso(a, z, .013 + k * .005)

    grid('Crossed sash %02d' % (k + 1), sash, 96, 6, 'Brocade' if k == 0 else
         ('Leather' if k == 1 else 'Silk'), weights)
    for v in [.09, .91]:
        cord('Sash selvedge %d %.1f' % (k, v), [sash(i / 100, v) for i in range(100)],
             .00115,
             'Bronze' if k == 1 else 'Binding',
             weights,
             closed=True)
# Long split panels with irregular spear hems. The near leg carries each side of the split.
arm.hide_set(False)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for side, sg in [('L', 1), ('R', -1)]:
    parent = arm.data.edit_bones['J_Bip_' + side + '_UpperLeg']
    for i, z in enumerate((.83, .62)):
        bone = arm.data.edit_bones.new('LH_Mantle_' + side + '_' + str(i + 1))
        bone.head = (sg * .15, .02, z)
        bone.tail = (sg * .18, .03, z - .21)
        bone.parent = parent
        parent = bone
bpy.ops.object.mode_set(mode='OBJECT')
for side in ('L', 'R'):
    sg = vr.secondary_animation.bone_groups.add()
    sg.comment = 'Split overskirt ' + side
    sg.stiffiness = 1.65
    sg.drag_force = .78
    sg.gravity_power = .04
    sg.hit_radius = .012
    sg.bones.add().bone_name = 'LH_Mantle_' + side + '_1'


def skbind(p):
    x, y, z = p
    side = 'L' if x >= 0 else 'R'
    t = clip((.943 - z) / .20)
    k = clip((.63 - z) / .23)
    trail = .24 * t
    hinge = clip((.71 - z) / .18)
    return {
        hips: 1 - t,
        'J_Bip_' + side + '_UpperLeg': (t - trail) * (1 - k),
        'J_Bip_' + side + '_LowerLeg': (t - trail) * k,
        'LH_Mantle_' + side + '_1': trail * (1 - hinge),
        'LH_Mantle_' + side + '_2': trail * hinge
    }


for side in [-1, 1]:
    for k, (a0, a1, low) in enumerate([(.35, 1.17, .29), (.91, 1.76, .21), (1.55, 2.42, .15),
                                       (2.21, 3.14, .21)]):

        def panel(u, v):
            a = side * lerp(a0, a1, u)
            tip = .24 + .12 * ((k + int(side > 0)) % 3)
            bottom = low + (.17 if k < 2 else .14) * abs(u - tip) + (.09 * (1 - u) if k == 0 else 0)
            z = lerp(.927 + .018 * sin(a + .7), bottom, v)
            radd = .013 * sin(pi * u) * sin(pi * v) + .010 * sin(3 * pi * u + .7 * k) * v
            rx = .160 + .073 * v + .025 * sin(pi * v) + .006 * k + radd
            ry = .124 + .055 * v + .014 * sin(pi * v) + .009 * k + radd
            return (rx * sin(a), -.004 - ry * cos(a) + .014 * v, z)

        grid('Split mantle %s %02d' % ('L' if side > 0 else 'R', k + 1), panel, 15, 26, 'Brocade', skbind)
        for edge in [0, 1]:
            cord('Mantle border %d %d %d' % (side, k, edge),
                 [panel(edge, t) for t in np.linspace(0, 1, 30)], .00165, 'Silk', skbind)
        for j in range(2):

            def over(u, v):
                a = side * lerp(a0 - .012, a1 + .012, u)
                z = lerp(.927 + .02 * sin(a), .70 - .10 * k + .19 * abs(u - (.25 + .47 * j)), v)
                rx = .171 + .033 * v + .008 * k + .007 * j + .009 * sin(2 * pi * u) * v
                ry = .140 + .034 * v + .006 * k + .004 * j
                return (rx * sin(a), -.005 - ry * cos(a), z)

            if j == 0: grid('Brocade overskirt %d %d' % (side, k), over, 14, 11, 'Brocade', skbind)
# Short bias-cut apron leaves the knee movement free. Additional skirt tails break the stepped hem.
for side in [-1, 1]:
    for k in range(3):

        def tail(u, v):
            a = side * (.39 + .54 * k + .54 * u + .17 * v + .06 * sin(pi * v))
            base = .923 + .018 * sin(a)
            end = .44 + .066 * k + (.28 if u > .38 else .12) * abs(u - .38)
            fold = (.014 * cos(2 * pi * u + .4 * k) + .006 * sin(3 * pi * v)) * v
            return ((.173 + .076 * v + fold) * sin(a), -.011 - (.142 + .065 * v + fold) * cos(a),
                    lerp(base, end, v))

        grid('Pointed skirt fall %d %d' % (side, k), tail, 12, 18, 'Brocade', skbind)
        for e in (0, 1):
            cord('Fall edge %d %d %d' % (side, k, e), [tail(e, t) for t in np.linspace(0, 1, 24)], .00125,
                 'Binding', skbind)

    def apron(u, v):
        a = side * (-.27 + .81 * u + .15 * v)
        low = .729 + .045 * side + .081 * abs(u - .64)
        return ((.158 + .025 * v) * sin(a),
                -.005 - (.105 + .041 * v + .005 * sin(2 * pi * u) * v) * cos(a),
                lerp(.925 + .012 * sin(a), low, v))

    grid('Overlapping bias apron %d' % side, apron, 17, 15, 'Brocade', skbind)
    for k in range(3):

        def garter(u, v):
            a = 2 * pi * u
            z = .746 - .041 * k + .028 * cos(a + k * 1.95) + (v - .5) * (.010 if k != 1 else .014)
            cen = (side * np.interp(z, [.61, .82], [.064, .079]), -.002, z)
            return limb('z', cen, (sin(a), -cos(a), 0), .0033)

        grid('Diagonal thigh strap %d %d' % (side, k), garter, 48, 4, 'Binding', weights)
        pin = garter(.06 if side > 0 else .94, .5)
        bead('Thigh strap rivet %d %d' % (side, k), pin, (.002, .0014, .002), 'Bronze', weights)
bc = front(0, 1.156, .013)
gemstone('Centre bodice garnet', bc, (.008, .005, .011), 'Gem', weights)
cord('Bodice garnet bezel',
     [bc + Vector((x, -.001, z)) for x, z in [(0, .013), (.010, 0), (0, -.013), (-.010, 0)]],
     .0016,
     'Bronze',
     weights,
     closed=True)
# Hip jewelry, sash buckle, chains and pale stitched leaf-shaped streamers.
for side in [-1, 1]:
    for k in range(2):

        def cha(t):
            a = side * lerp(.10 + .18 * k, 1.82 - .2 * k, t)
            p = torso(a, .926 + .012 * k, .028)
            p.z -= .063 * sin(pi * t) + .016 * k
            return p

        path = [cha(t) for t in np.linspace(0, 1, 36)]
        cord('Hip chain %d %d' % (side, k), path, .00135, 'Bronze', skbind)
        for j in range(8):
            p = cha((j + .5) / 8)
            bead('Hammered chain link %d %d %d' % (side, k, j), p, (.0024, .0019, .0022), 'Bronze',
                 skbind, 7, 4)
    for j in range(5):
        a = side * (.65 + j * .17)
        p = torso(a, .942, .031)
        length = .068 + .012 * (j % 3)

        def plume(u, v):
            width = .0095 * (sin(pi * v)**.62)
            return (p.x + side * .032 * v + (u - .5) * 2 * width,
                    p.y - .013 * sin(pi * v) - .002 * sin(pi * u), p.z - length * v)

        grid('Pale woven tassel %d %d' % (side, j), plume, 4, 13, 'Feather', skbind, ca)
        cord('Tassel quill %d %d' % (side, j), [plume(.5, v) for v in np.linspace(.03, .96, 12)], .00075,
             'Bronze', skbind)
        for h in range(3):
            for e in (0, 1):
                cord('Tassel stitch %d %d %d %d' % (side, j, h, e),
                     [plume(.5 + (e - .5) * t, .28 + h * .17 + t * .10) for t in (0, .4, .8)],
                     .0004,
                     'Binding',
                     skbind,
                     sides=4)
bc = torso(.43, .947, .031)
gemstone('Hip clasp garnet', bc, (.013, .006, .018), 'Gem', hips)
cord('Hip clasp bezel',
     [bc + Vector((x, -.002, z)) for x, z in [(-.016, 0), (0, .021), (.016, 0), (0, -.021)]],
     .0022,
     'Bronze',
     hips,
     closed=True)
# Arm bands, sleeve falls and layered forearm gear.
for side, sg in [('L', 1), ('R', -1)]:
    upper = 'J_Bip_' + side + '_UpperArm'
    lower = 'J_Bip_' + side + '_LowerArm'

    def armring(x, a, off):
        c = Vector((sg * x, np.interp(x, [.11, .327, .54], [.006, .004, -.014]),
                    np.interp(x, [.11, .327, .54], [1.307, 1.297, 1.297])))
        return limb('x', c, (0, -cos(a), sin(a)), off)

    for j in range(3):
        # The shoulder straps form a catenary between the cup and the upper-arm band.
        start = torso(sg * (.94 + .13 * j), neckline(sg * (.94 + .13 * j)) - .006, .0075)
        end = armring(.179 + .005 * j, .38 + .28 * j, .0055)
        coords = []
        for tt in np.linspace(0, 1, 30):
            q = start.lerp(end, tt)
            q.z += .015 * sin(pi * tt)
            q.y -= .008 * sin(pi * tt)
            coords.append(q)
        cord('Off shoulder braid %s %d' % (side, j), coords, .0023 if j != 1 else .0034,
             'Bronze' if j == 2 else 'Binding', weights)
    for j, (x, wid) in enumerate([(.173, .019), (.217, .015), (.254, .026), (.371, .020), (.409, .028),
                                  (.46, .043), (.508, .022)]):

        def band(u, v):
            a = 2 * pi * u
            return armring(x + (v - .5) * wid + .006 * sin(a + .7 * j), a, .0035 + (j % 3) * .0012)

        grid('Arm band %s %02d' % (side, j + 1), band, 40, 4, 'Brocade' if j in (0, 2, 4) else 'Leather',
             weights)
        for v in (.05, .95):
            cord('Arm edging %s %d %.1f' % (side, j, v), [band(i / 40, v) for i in range(40)],
                 .0013,
                 'Bronze' if j % 2 == 0 else 'Binding',
                 weights,
                 closed=True)
    for j in range(2):

        def wrap(u, v):
            a = 2 * pi * (u * 1.20 + .43 * j)
            return armring(.385 + .12 * u + (v - .5) * .009, a, .010)

        grid('Spiral bracer %s %d' % (side, j), wrap, 65, 3, 'Silk' if j == 0 else 'Bronze', weights)
    for j in (0, 1):

        def sleeve(u, v):
            a = 1.3 + 3.68 * u
            start = armring(.243, a, .009)
            end = armring(.355 + .042 * sin(pi * u), a, .013)
            p = start.lerp(end, v)
            p.y += .027 * sin(pi * u) * v
            p.z -= .075 * (.22 + .78 * sin(pi * u)) * v**1.4
            p.x += sg * .014 * sin(pi * u) * v
            return p

        if j == 0:
            grid(
                'Detached draped sleeve ' + side, sleeve, 24, 13, 'Brocade', lambda p: {
                    upper: clip((.402 - abs(p[0])) / .112),
                    lower: clip((abs(p[0]) - .29) / .112)
                })
            cord('Sleeve lining ' + side, [sleeve(u, 1) for u in np.linspace(0, 1, 37)], .0023, 'Silk',
                 weights)
    for j in range(4):
        p = armring(.24, (j + .5) * pi / 4, .011)
        q = p + Vector((sg * .008, .001, -.017 - .005 * (j % 2)))
        cord('Sleeve fine drop %s %d' % (side, j), [p, q], .001, 'Bronze', upper)
        gemstone('Sleeve drop %s %d' % (side, j), q, (.0025, .002, .004), 'Bronze', upper)
    for x in (.19, .439, .503):
        p = armring(x, .10, .011)
        bone = upper if x < .3 else lower
        gemstone('Cuff stone ' + side + str(x), p, (.009, .005, .009), 'Gem', bone)
# Dark fitted boots with pointed toes, separate welt, heel, straps and instep buckles.
for side, sg in [('L', 1), ('R', -1)]:
    shin = 'J_Bip_' + side + '_LowerLeg'
    foot = 'J_Bip_' + side + '_Foot'

    def bootshaft(u, v):
        a = 2 * pi * u
        z = lerp(.088, .301 + .020 * cos(a), v)
        center = (sg * np.interp(z, [.085, .17, .32], [.050, .049, .057]),
                  np.interp(z, [.085, .13, .19, .32], [.016, .024, .032, .040]), z)
        return limb('z', center, (sin(a), -cos(a), 0), .0035 + .006 * (1 - v))

    grid('Leather gaiter ' + side, bootshaft, 44, 15, 'Leather', lambda p: {
        shin: clip((p[2] - .12) / .055),
        foot: 1 - clip((p[2] - .12) / .055)
    })
    for j, z in enumerate([.141, .193, .261, .292]):
        t = (z - .088) / .214

        def bs(u, v):
            a = 2 * pi * u
            local = t + .035 * (2 * v - 1) + .018 * sin(a)
            p = bootshaft(u, local)
            return p + Vector((sin(a), -cos(a), 0)) * .0037

        grid('Boot strap %s %d' % (side, j), bs, 44, 4, 'Binding' if j % 2 == 0 else 'Silk', shin)
        b = bs(.11 if sg > 0 else .89, .5)
        cord('Boot buckle %s %d' % (side, j), [
            b + Vector((x, -.002, zz))
            for x, zz in [(-.007, -.005), (.007, -.005), (.007, .005), (-.007, .005)]
        ],
             .0014,
             'Bronze',
             shin,
             closed=True)
    cx = sg * .047

    def upperboot(u, v):
        a = 2 * pi * u
        z = .033 + .102 * v
        ry = .102 * (1 - v**1.3) + .041 * v**1.3
        rx = .045 - .008 * v
        return (cx + rx * math.copysign(abs(sin(a))**.72, sin(a)),
                lerp(-.032, .022, v) - ry * math.copysign(abs(cos(a))**.76, cos(a)),
                z + .021 * v * sin(pi * v))

    grid('Boot vamp ' + side, upperboot, 48, 13, 'Leather', foot)

    def sole(u, v):
        a = 2 * pi * u
        return (cx + .047 * math.copysign(abs(sin(a))**.72, sin(a)),
                -.032 - .105 * math.copysign(abs(cos(a))**.76, cos(a)),
                .027 + .014 * v + .004 * (1 - cos(a)) / 2)

    grid('Boot welt ' + side, sole, 48, 3, 'Binding', foot)
    for under in (0, 1):
        grid(
            'Sole cap %s %d' % (side, under), lambda u, v:
            (cx + .047 * sin(2 * pi * u) * v, -.032 - .105 * cos(2 * pi * u) * v, .027 + .011 * under +
             .005 * (1 - cos(2 * pi * u) * v)), 48, 2, 'Binding', foot)
    bead('Stacked boot heel ' + side, (cx, .039, .031), (.031, .029, .022), 'Leather', foot, 14, 6, cg)
    bead('Toe sole ' + side, (cx, -.066, .028), (.040, .064, .003), 'Binding', foot, 20, 5, cg)

# This dressed mesh keeps only the portion of the original leg visible above the boots.
# The cut sits inside the solid gaiter, ten centimetres below its lowest rim.
import bmesh
boot_cut = bmesh.new()
boot_cut.from_mesh(body.data)
hidden = [v for v in boot_cut.verts if (body.matrix_world @ v.co).z < .185]
assert len(hidden) > 1000
bmesh.ops.delete(boot_cut, geom=hidden, context='VERTS')
boot_cut.to_mesh(body.data)
boot_cut.free()
body.data.update()
