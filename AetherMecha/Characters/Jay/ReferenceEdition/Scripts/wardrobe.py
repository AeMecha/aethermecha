"""Pattern pieces and hard gear fitted to the male VRoid rest body."""
from atelier import *
import numpy as np

head = 'J_Bip_C_Head'
chest = 'J_Bip_C_UpperChest'
hips = 'J_Bip_C_Hips'


def ring(rx, ry, z, cy=0, n=72):
    return [(rx * sin(t * 2 * pi / n), cy - ry * cos(t * 2 * pi / n), z) for t in range(n)]


def head_layers():
    # A lean crown, folded ribbed cuff and four subtle decreases meet at the top.
    crown = []
    for z, rx, ry in [(1.641, .112, .118), (1.66, .119, .126), (1.686, .124, .131),
                      (1.715, .125, .133), (1.748, .121, .129), (1.775, .110, .120),
                      (1.794, .095, .105), (1.809, .069, .081), (1.822, .041, .055),
                      (1.828, .015, .020), (1.829, .0008, .0010)]:
        row = []
        for i in range(96):
            t = i * 2 * pi / 96
            w = (z - 1.64) / .19
            fold = 1 - .025 * w * max(0, cos(6 * t + .5 * w))**9
            row.append((rx * sin(t) * fold, -.002 - ry * cos(t) * fold + .018 * w,
                        z + .010 * cos(t) * (1 - w)))
        crown.append([(x, y, z - max(0., z - 1.69) * .245 - .0055) for x, y, z in row])
    surface('Beanie • shaped crown', crown, 'Knit', head, True, (4, 2.1))
    cuff = []
    for dz, rx, ry in [(0, .114, .120), (.002, .121, .129), (.007, .125, .133),
                       (.026, .1265, .1345), (.046, .127, .135), (.051, .124, .132),
                       (.052, .121, .129)]:
        row = []
        for i in range(192):
            t = 2 * pi * i / 192
            z = 1.636 + dz + .018 * cos(t) + .004 * sin(2 * t + .4)
            rib = .0011 * max(0, cos(80 * t))
            row.append(((rx + rib) * sin(t), -.003 - (ry + rib) * cos(t), z))
        cuff.append(row)
    surface('Beanie • doubled rib cuff', cuff, 'Knit', head, True, (5, .55))
    from scarf import build_scarf
    build_scarf()


def shell_row(z, rx, ry, cy, gap, n=69):
    row = []
    for i in range(n):
        t = gap + (2 * pi - 2 * gap) * i / (n - 1)
        p = (z - .94) / .53
        wave = .0027 * sin(7 * t + 5 * p) + .0015 * sin(14 * t - 3 * p)
        row.append(
            ((rx + wave) * sin(t), cy - (ry + wave) * cos(t), z + .0024 * sin(3 * t + 2 * p)))
    return row


def jacket():
    levels = [(.947, .164, .124, -.015, .37), (.953, .167, .126, -.015, .37),
              (.967, .167, .126, -.015, .37), (1.005, .159, .126, -.016, .36),
              (1.055, .150, .124, -.020, .35), (1.105, .145, .122, -.019, .34),
              (1.165, .145, .121, -.022, .31), (1.213, .151, .119, -.023, .29),
              (1.269, .162, .118, -.021, .30), (1.318, .174, .114, -.018, .32),
              (1.36, .187, .102, -.014, .37), (1.395, .187, .089, -.012, .44),
              (1.423, .169, .081, -.009, .52), (1.447, .131, .072, -.006, .59),
              (1.459, .083, .062, -.002, .64)]
    rows = [shell_row(*l) for l in levels]
    shell_rows = rows

    # At shoulder height skin only the sleeve-facing flank with clavicle movement.
    def coat(v):
        if v.z > 1.339 and abs(v.x) > .128: return arm_weights(v)
        return torso(v)

    surface('Jacket • open field shell', rows, 'Shell', coat, repeat=(3.8, 2.6))
    for s, idx, side in [(1, 0, 'L'), (-1, -1, 'R')]:
        edge = [r[idx] for r in rows]
        tube(side + ' • zipper tape', edge, .0034, 'Binding', coat)
        tube(side + ' • gunmetal zip chain', [(x, y - .0018, z) for x, y, z in edge], .00115,
             'Rivets', coat)
        for k, angle in enumerate([.98, 2.35]):
            seam = []
            for z, rx, ry, cy, g in levels[1:]:
                seam.append((s * (rx + .0012) * sin(angle), cy - (ry + .0012) * cos(angle), z))
            tube(side + ' • jacket felled seam ' + str(k), seam, .00125, 'Binding', coat)
        # Standing collar that rolls down into an angular lapel.
        panel = [[(s * .077, -.104, 1.432), (s * .133, -.083, 1.415), (s * .155, -.071, 1.397)],
                 [(s * .069, -.119, 1.385), (s * .096, -.121, 1.385), (s * .122, -.110, 1.390)],
                 [(s * .053, -.129, 1.314), (s * .069, -.132, 1.336), (s * .083, -.129, 1.35)]]
        surface(side + ' • notched lapel', panel, 'Lapel', coat, flip=s < 0)
        rivet(side + ' • lapel snap', (s * .088, -.127, 1.367), .0031, 'Rivets', chest, .45)
    tube('Jacket • turned hem', rows[1], .0027, 'Binding', coat)
    # The shirt sits inside the open shell and closes the throat-to-belt line.
    shirt = []
    for z, rx, ry, cy in [(1.058, .138, .109, -.019), (1.092, .135, .107, -.021),
                          (1.15, .119, .101, -.027), (1.20, .122, .099, -.029),
                          (1.28, .139, .10, -.023), (1.36, .154, .097, -.014),
                          (1.41, .137, .083, -.009), (1.445, .073, .059, -.004),
                          (1.451, .060, .052, .0)]:
        shirt.append(ring(rx, ry, z, cy))
    surface('Plain work shirt', shirt, 'Shirt', torso, True, (3, 2))
    # The hood has an outer drape, stitched spine, actual opening and a recessed inner lining.
    hood = []
    for z, w, back, front in [(1.274, .007, .109, .102), (1.295, .054, .128, .090),
                              (1.33, .091, .143, .077), (1.37, .115, .149, .059),
                              (1.405, .126, .145, .041), (1.435, .121, .134, .016),
                              (1.454, .105, .115, -.008), (1.464, .088, .095, -.027)]:
        hood.append([
            (w * sin(2 * pi * i / 60), front + (back - front) * (.5 + .5 * cos(2 * pi * i / 60)) +
             .008 * sin(3 * pi * (z - 1.274) / .19 + 3 * abs(sin(2 * pi * i / 60))),
             z + .018 * cos(2 * pi * i / 60) - .014 * (1 - abs(sin(2 * pi * i / 60))))
            for i in range(60)
        ])
    surface('Hood • dropped outer shell', hood, 'Shell', chest, True, (2, 1.2), flip=True)
    inside = [
        hood[-1], [(x * .91, y * .94, z - .015) for x, y, z in hood[-1]],
        [(x * .62, y * .74 + .022, z - .069) for x, y, z in hood[-1]],
        [(x * .18, .089 + y * .11, 1.33) for x, y, z in hood[-1]]
    ]
    surface('Hood • recessed lining', inside, 'Lapel', chest, True)
    tube('Hood • opening welt', hood[-1], .003, 'Binding', chest, loop=True)
    tube('Hood • back seam', [row[0] for row in hood], .0019, 'Binding', chest)
    for side, s in [('L', 1), ('R', -1)]:
        sleeve = []
        for j, (x, ry, rz) in enumerate([(.109, .071, .055), (.137, .078, .061), (.166, .077, .060),
                                         (.195, .073, .055), (.228, .064, .052), (.271, .058, .050),
                                         (.306, .057, .049), (.322, .061, .052), (.335, .056, .047),
                                         (.346, .061, .049), (.362, .055, .045), (.378, .065, .051),
                                         (.389, .055, .046), (.403, .063, .049), (.415, .053, .043),
                                         (.425, .053, .043), (.430, .048, .039)]):
            row = []
            for i in range(48):
                t = 2 * pi * i / 48
                fold = max(0, (x - .24) / .20)
                row.append((s * (x + .006 * fold * sin(2 * t + j * .43)), -.008 - ry * cos(t),
                            1.397 + rz * sin(t) + .002 * fold * sin(3 * t + j)))
            sleeve.append(row)
        surface(side + ' • gathered sleeve', sleeve, 'Shell', arm_weights, True, (2, 2), flip=s > 0)
        for j in (14, 16):
            tube(side + ' • rolled cuff ' + str(j),
                 sleeve[j],
                 .0023,
                 'Binding',
                 arm_weights,
                 loop=True)

        # Pocket flaps follow the curved chest, with reinforced edges and press studs.
        def shell_front(x, z):
            levels_at_x = []
            for row in shell_rows:
                front = sorted((abs(px), py) for px, py, pz in row if px * s > 0 and py < -.05)
                levels_at_x.append(
                    float(np.interp(x, [v[0] for v in front], [v[1]
                                                               for v in front])) if front else -.11)
            return float(np.interp(z, [v[0] for v in levels], levels_at_x))

        def pocket(z):
            rows = []
            for dz, taper, depth in [(-.066, .80, 0), (-.060, 1, .002), (0, 1, 0), (.006, .97, 0)]:
                row = []
                for i in range(9):
                    u = i / 8
                    x = .067 + .070 * u
                    y = shell_front(.101 + (x - .101) * taper, z + dz + .009 * u) - .0028
                    row.append((s * (.101 + (x - .101) * taper), y - depth, z + dz + .009 * u))
                rows.append(row)
            surface(side + ' • chest patch', rows, 'Shell', torso, flip=s < 0)
            flap = [[(x, y - .004, z_) for x, y, z_ in rows[-1]],
                    [(x, y - .008, z_ - .019 - .009 * sin(pi * i / 8))
                     for i, (x, y, z_) in enumerate(rows[-1])]]
            surface(side + ' • pocket flap', flap, 'Lapel', torso, flip=s > 0)
            tube(side + ' • flap stitching', flap[-1], .00095, 'Binding', torso)
            rivet(side + ' • pocket snap', (s * .101, -.114, z - .012), .0032, 'Rivets', chest, .55)

        pocket(1.312)
        pts = [(s * (.076 + .060 * t), -.133 + .046 * t, 1.052 + .055 * t)
               for t in np.linspace(0, 1, 12)]
        tube(side + ' • waist pocket welt', pts, .0036, 'Lapel', torso)
        tube(side + ' • waist pocket zip', [(x, y - .002, z) for x, y, z in pts], .0012, 'Rivets',
             torso)
        # Each shoulder lame is separately bound. They overlap at rest and articulate at the joint.
        for k, (x, wide, rz, bn) in enumerate([(.148, .051, .060, 'Shoulder'),
                                               (.177, .045, .063, 'UpperArm'),
                                               (.201, .038, .058, 'UpperArm')]):
            rows = []
            for t in np.linspace(-1., 1., 7):
                row = []
                for ang in np.linspace(-1.16, 1.16, 19):
                    wid = wide * (1 - .20 * (abs(ang) / 1.16)**2)
                    row.append((s * (x + .5 * wid * t), -.011 + .079 * sin(ang),
                                1.400 + rz * cos(ang) - .005 * t * t))
                rows.append(row)
            bone = 'J_Bip_' + side + '_' + bn
            surface(side + ' • articulated shoulder plate ' + str(k + 1),
                    rows,
                    'Metal',
                    bone,
                    flip=s < 0)
            tube(side + ' • rolled plate edge ' + str(k), rows[-1], .0022, 'Lapel', bone)
            for ang in [-.88, .88]:
                rivet(side + ' • shoulder rivet ' + str(k),
                      (s * x, -.011 + .079 * sin(ang), 1.402 + rz * cos(ang)), .0032, 'Rivets',
                      bone)
        bx = s * .109
        box(side + ' • shoulder attachment tab', (bx, -.010, 1.449), (.053, .017, .011), 'Lapel',
            'J_Bip_' + side + '_Shoulder')


_sections = {}


def cloth_section(z, side=None):
    """Intersect a horizontal plane with the actual trousers, then sample the outside contour."""
    key = (round(z, 6), side)
    if key in _sections: return _sections[key]
    ob = next(o for o in bpy.context.scene.objects if o.name.startswith('Utility trousers'))
    me = ob.data
    me.calc_loop_triangles()
    co = np.array([list(ob.matrix_world @ v.co) for v in me.vertices])
    seg = []
    for tri in me.loop_triangles:
        q = co[list(tri.vertices)]
        if side and side * q[:, 0].mean() < 0: continue
        if q[:, 2].min() > z or q[:, 2].max() < z: continue
        points = []
        for j in range(3):
            a, b = q[j - 1], q[j]
            if (a[2] < z) == (b[2] < z): continue
            points.append((a + (b - a) * (z - a[2]) / (b[2] - a[2]))[:2])
        if len(points) == 2: seg.append(points)
    seg = np.array(seg)
    c = (seg.reshape(-1, 2).max(0) + seg.reshape(-1, 2).min(0)) * .5
    result = []
    for t in np.linspace(0, 2 * pi, 96, endpoint=False):
        d = np.array([sin(t), -cos(t)])
        perp = np.array([-d[1], d[0]])
        a, b = seg[:, 0] - c, seg[:, 1] - c
        ab = a @ perp
        bb = b @ perp
        active = (ab * bb <= 0) & (abs(ab - bb) > 1e-9)
        f = ab[active] / (ab[active] - bb[active])
        r = np.max((a[active] + (b[active] - a[active]) * f[:, None]) @ d)
        result.append((c[0] + r * d[0], c[1] + r * d[1], z))
    _sections[key] = result
    return result


def contour(z, side, pad):
    row = cloth_section(z, side)
    return [(x + pad * sin(2 * pi * i / len(row)), y - pad * cos(2 * pi * i / len(row)), z)
            for i, (x, y, z) in enumerate(row)]


def strap(name, z, h, s, bone, mat='Webbing', pad=.005):
    return surface(
        name, [contour(z - h / 2, s, pad), contour(z + h / 2, s, pad)], mat, bone, True, (2, .2))


def lower():
    strap('Belt • trouser waistband', 1.079, .037, None, hips, 'GloveHide', .006)
    _, cy, z = contour(1.079, None, .009)[0]
    buckle('Belt • rectangular clasp', (0, cy - .001, z), .052, .037, (1, 0, 0), hips)
    for side, s in [('L', 1), ('R', -1)]:
        thigh = 'J_Bip_' + side + '_UpperLeg'
        shin = 'J_Bip_' + side + '_LowerLeg'
        foot = 'J_Bip_' + side + '_Foot'
        toe = 'J_Bip_' + side + '_ToeBase'

        def trousers(v):
            return blend((.625 - v.z) / .10, thigh, shin)

        for k, (z, h) in enumerate([(.829, .027), (.744, .022)]):
            strap(side + ' • thigh strap ' + str(k + 1), z, h, s, thigh)
            sr = contour(z, s, .008)
            q = sr[14 if s == 1 else 82]
            buckle(side + ' • thigh adjuster ' + str(k + 1), q, .023, .019, (s * .64, .76, 0),
                   thigh)
        cx = s * .153
        box(side + ' • gusseted field pouch', (cx, -.004, .798), (.052, .094, .133), 'BootHide',
            thigh, .012)
        box(side + ' • pouch lid', (cx + s * .017, -.003, .842), (.030, .101, .055), 'Lapel', thigh,
            .009)
        for k, yy in enumerate([-.033, .029]):
            box(side + ' • pouch keeper ' + str(k), (cx + s * .027, yy, .827), (.009, .013, .054),
                'Webbing', thigh)
            rivet(side + ' • pouch fastener ' + str(k), (cx + s * .033, yy, .816), .0044, 'Rivets',
                  thigh)
            rr = []
            for t in np.linspace(0, 1, 15):
                z = 1.069 - .223 * t
                x = s * (.148 + .009 * sin(pi * t) + .008 * t)
                y = yy - .010 * cos(t * pi)
                rr.append([(x, y - .009, z), (x + s * .0015, y + .009, z)])
            weights = lambda v, b=thigh: blend((1.064 - v.z) / .11, hips, b)
            surface(side + ' • pouch suspension ' + str(k), rr, 'Webbing', weights)
        # Pocket mouths and twin topstitched seat pockets follow the trouser surface.
        for idx, label in [(11 if s == 1 else 85, 'front slant'),
                           (42 if s == 1 else 54, 'rear pocket')]:
            path = []
            for j, z in enumerate(np.linspace(.967, 1.045, 16)):
                path.append(contour(z, None, .0023)[(idx + round(s * (j - 7) * .33)) % 96])
            tube(side + ' • ' + label + ' welt', path, .0024, 'Binding', hips)
        seam = []
        for z in np.linspace(.32, .94, 34):
            seam.append(contour(z, s, .0018)[24 if s == 1 else 72])
        tube(side + ' • trouser outer seam', seam, .00155, 'Binding', trousers)
        for j, z in enumerate([.546, .616]):
            strap(side + ' • knee strap ' + str(j), z, .019, s, shin, pad=.004)
        # Three discrete lames over the patella, with room at the back of the joint.
        for j, (z, h, w) in enumerate([(.537, .044, .045), (.574, .061, .054), (.615, .039, .051)]):
            rows = []
            base_y = contour(z, s, .005)[0][1]
            for vv in np.linspace(-1, 1, 9):
                row = []
                for uu in np.linspace(-1, 1, 17):
                    xx = .063 * s + w * uu * (1 - .19 * vv**2)
                    yy = base_y + .030 * uu**2 - .012 * (1 - vv**2) + .003 * vv**2
                    row.append((xx, yy, z + vv * h / 2))
                rows.append(row)
            surface(side + ' • patella lame ' + str(j + 1), rows, 'Metal', shin)
            tube(side + ' • knee plate rim ' + str(j), rows[-1], .002, 'Lapel', shin)
            for uu in [-.82, .82]:
                rivet(side + ' • knee rivet ' + str(j),
                      (s * .063 + w * uu, base_y + .030 * uu**2 - .010, z), .0035, 'Rivets', shin,
                      .65)
        boot_levels = [(.012, .052, -.042, .137), (.027, .054, -.043, .138),
                       (.039, .054, -.043, .138), (.052, .053, -.045, .133),
                       (.065, .052, -.039, .126), (.079, .050, -.030, .110),
                       (.094, .048, -.012, .090), (.115, .045, .006, .076), (.14, .044, .020, .067),
                       (.165, .044, .029, .061), (.20, .046, .032, .060), (.238, .049, .032, .063),
                       (.272, .052, .031, .068), (.30, .052, .033, .066), (.309, .053, .034, .066)]

        def boot_bind(v, foot=foot, toe=toe, shin=shin):
            if v.z < .115: return blend((-.054 - v.y) / .075, foot, toe)
            return blend((v.z - .115) / .052, foot, shin)

        def boot_ctr(z):
            return s * (.052 + max(0, z - .1) * .077)

        def outline(z, rx, cy, ry):
            pts = []
            for i in range(64):
                t = 2 * pi * i / 64
                X = math.copysign(abs(sin(t))**.79, sin(t))
                Y = math.copysign(abs(cos(t))**.84, cos(t))
                toe_box = 1 + .040 * max(0, Y) - .09 * max(0, -Y)
                pts.append((boot_ctr(z) + rx * X * toe_box, cy - ry * Y, z))
            return pts

        rows = [outline(*q) for q in boot_levels]
        surface(side + ' • leather boot upper', rows, 'BootHide', boot_bind, True, (2.1, 2))
        sole = [
            outline(z, r, c, d)
            for z, r, c, d in [(.002, .050, -.042,
                                .135), (.005, .054, -.042,
                                        .138), (.017, .055, -.043,
                                                .139), (.027, .055, -.043,
                                                        .139), (.032, .054, -.043, .138)]
        ]
        surface(side + ' • welted sole', sole, 'Sole', boot_bind, True, (2, .5))
        surface(side + ' • outsole base',
                [[(boot_ctr(.002) + (x - boot_ctr(.002)) * .001, -.042 + (y + .042) * .001, .002)
                  for x, y, z in sole[0]], sole[0]], 'Sole', boot_bind, True)
        tube(side + ' • sole welt', sole[3], .002, 'Binding', boot_bind, loop=True)
        for j, yy in enumerate(np.linspace(-.147, .059, 10)):
            for k in [-1, 1]:
                box(side + ' • tread ' + str(j) + ' ' + str(k), (boot_ctr(0) + k * .020, yy, .0028),
                    (.029, .012, .0056), 'Sole', toe if yy < -.10 else foot, .0015)
        box(side + ' • low stacked heel', (boot_ctr(0), .052, .008), (.071, .069, .016), 'Sole',
            foot, .006)

        def front(z, x):
            rx, cy, ry = [
                float(np.interp(z, [q[0] for q in boot_levels], [q[i] for q in boot_levels]))
                for i in (1, 2, 3)
            ]
            return cy - ry * (max(0, 1 - (abs(x) / rx)**(2 / .79)))**(.84 / 2)

        for j, z in enumerate([.195, .277]):
            rx, cy, ry = [
                np.interp(z, [q[0] for q in boot_levels], [q[i] for q in boot_levels])
                for i in (1, 2, 3)
            ]
            band(side + ' • boot shaft band ' + str(j), z - .008, z + .008, boot_ctr(z), cy,
                 rx + .004, ry + .004, 'GloveHide', shin)
            buckle(side + ' • shaft buckle ' + str(j),
                   (boot_ctr(z) + s * (rx + .002) * .84, cy - (ry + .005) * .60, z), .025, .020,
                   (s * .46, .89, 0), shin)
        for j, z in enumerate([.075, .095, .117, .14, .163, .187, .21, .232, .254]):
            for k in [-1, 1]:
                xx = .019 * k
                point = (boot_ctr(z) + xx, front(z, xx) - .002, z)
                rivet(side + ' • boot eyelet ' + str(j), point, .0035, 'Rivets',
                      shin if z > .14 else foot, .63)
                if j < 8:
                    end = [.095, .117, .14, .163, .187, .21, .232, .254][j]
                    path = []
                    for f in np.linspace(0, 1, 9):
                        zz = z * (1 - f) + f * end
                        xx = k * .019 * (1 - 2 * f)
                        path.append((boot_ctr(zz) + xx, front(zz, xx) - .0042, zz))
                    tube(side + ' • boot crosslace ' + str(j) + ' ' + str(k), path, .0015,
                         'Binding', boot_bind, 6)
        tube(side + ' • boot collar', rows[-1], .0033, 'GloveHide', shin, loop=True)
        toe_seam = [(boot_ctr(.059) + x, front(.059, x) - .001, .059 - .003 * (x / .047)**2)
                    for x in np.linspace(-.047, .047, 25)]
        tube(side + ' • reinforced toe seam', toe_seam, .0016, 'Binding', boot_bind)


def hardware():
    for side, s in [('L', 1), ('R', -1)]:
        hand = 'J_Bip_' + side + '_Hand'
        strap = []
        for x, rad in [(.584, .030), (.588, .032), (.607, .032), (.611, .030)]:
            strap.append([(s * x, -.023 - rad * cos(2 * pi * i / 40),
                           1.393 + .021 * sin(2 * pi * i / 40)) for i in range(40)])
        surface(side + ' • glove wrist closure',
                strap,
                'GloveHide',
                hand,
                True, (1, .4),
                flip=s > 0)
        # Wrist buckle rises on the back of the hand in T-pose.
        p = Vector((s * .597, -.025, 1.416))
        w = .020
        h = .019
        coords = [
            p + Vector((s * x, y, 0))
            for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        ]
        tube(side + ' • glove buckle', coords, .0017, 'Rivets', hand, 8, True)
        tube(side + ' • glove buckle tongue',
             [p - Vector((0, h * .36, 0)), p + Vector((0, h * .53, 0))], .001, 'Metal', hand)
        for j, (yy, zz) in enumerate([(-.051, 1.411), (-.032, 1.416), (-.013, 1.415),
                                      (.003, 1.408)]):
            box(side + ' • knuckle pad ' + str(j), (s * .679, yy, zz), (.020, .013, .0055), 'Lapel',
                hand, .0026)


def layered_hair():
    """Fine swept sections frame the eyes, with split tips at the temples and nape."""
    import random
    rng = random.Random(308)
    bones = [b for b in ARM.data.bones if b.name.startswith('Hair') and not b.name.endswith('_end')]

    def lock(name, anchors, width, shallowness=.30):
        p0, p1, p2, p3 = map(Vector, anchors)
        rows = []
        for j in range(17):
            t = j / 16
            u = 1 - t
            p = u**3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t**3 * p3
            direction = (3 * u * u * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * t * t *
                         (p3 - p2)).normalized()
            radial = Vector((p.x, -.108 if p.y < 0 else .09, 0)).normalized()
            sideways = direction.cross(radial).normalized()
            out = sideways.cross(direction).normalized()
            w = width * (.43 + .75 * sin(pi * (t * .91 + .09))**.8) * (1 - t**1.5) + .00012
            rows.append([
                p + sideways * (w * cos(2 * pi * i / 10)) + out *
                (w * shallowness * sin(2 * pi * i / 10)) for i in range(10)
            ])
        near = min(bones, key=lambda b: ((ARM.matrix_world @ b.head_local) - p2).length)
        if ((ARM.matrix_world @ near.head_local) - p2).length > .10: bind = head
        else:
            length = max(.014, (p0 - p3).length)
            bind = lambda v: blend(min(.47, ((v - p0).length / length)**2 * .50), head, near.name)
        return surface(name, rows, 'Lock', bind, True, (1, 1))

    for s in [-1, 1]:
        for i in range(11):
            t = i / 10
            x0 = s * (.004 + .073 * t)
            xe = s * (.023 + .087 * t)
            ze = 1.626 - .042 * t + .011 * sin(i * 2.6 + s)
            anchors = [(x0, -.106 + .035 * t, 1.690 + .008 * sin(i)),
                       (x0 - s * .012, -.138 + .032 * t, 1.658),
                       (xe - s * .010, -.145 + .058 * t, ze + .020), (xe, -.125 + .050 * t, ze)]
            lock('Fringe • parted ' + str(s) + ' ' + str(i), anchors, .0095 + .003 * (1 - t))
        for i in range(9):
            v = i / 8
            x = s * (.090 + .011 * sin(v * pi))
            yy = -.075 + .112 * v
            ze = 1.564 + .016 * sin(2 * i) + .012 * v
            lock('Temple • feather ' + str(s) + ' ' + str(i),
                 [(x * .87, yy, 1.686), (x * 1.15, yy - .027, 1.636),
                  (x * 1.16, yy - .024, ze + .019),
                  (x * (.90 + .085 * sin(i)), yy + .007, ze)], .008 + rng.random() * .004)
        for i in range(8):
            t = i / 7
            theta = .3 + t * 1.2
            x = s * .096 * cos(theta)
            y = .096 * sin(theta)
            lock('Nape • tapered ' + str(s) + ' ' + str(i),
                 [(x, y, 1.655), (x * 1.13, y * 1.12, 1.593), (x * 1.17, y * 1.05, 1.544),
                  (x * (1.09 + .06 * cos(i)) + .003 * s, y *
                   (1.02 + .065 * cos(i)), 1.526 + .013 * sin(i))], .012)
    lock('Forelock • loose hook', [(.005, -.122, 1.675), (-.008, -.139, 1.656),
                                   (-.019, -.145, 1.637), (-.002, -.143, 1.609)], .0065)
