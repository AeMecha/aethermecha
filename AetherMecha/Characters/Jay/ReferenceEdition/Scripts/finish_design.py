"""Tailored finishing and wardrobe fitting on the editable pieces."""
import bpy, math
import numpy as np
from atelier import *
from wardrobe import chest


def finish():
    from scarf import settle_ends
    settle_ends()
    # Cut compression ridges into the hood drape itself so the tips cannot detach under motion.
    hood = bpy.data.objects.get('Hood • dropped outer shell')
    for v in hood.data.vertices:
        x, y, z = v.co
        back = max(0., min(1., (y - .073) / .054))
        if back:
            center = 1.363 + .043 * (abs(x) / .115)**1.65
            relief = .008 * math.exp(-((z - center) / .007)**2) - .004 * math.exp(-(
                (z - center - .011) / .008)**2)
            v.co.y += back * (relief + .005 * math.exp(-((z - center - .033) / .009)**2))
    # A discontinuous sleeve crease carries the rolled silhouette through a bent elbow.
    for side, sgn in [('L', 1), ('R', -1)]:
        for idx, (x, ry, rz) in enumerate([(.305, .057, .049), (.342, .059, .048),
                                           (.378, .064, .051), (.407, .060, .048)]):
            rows = []
            for j in range(5):
                f = j / 4
                row = []
                for h in np.linspace(-1, 1, 24):
                    ang = -.20 + 1.72 * h + idx * .66
                    relief = .0045 * math.sin(math.pi * f) * (1 - h * h)
                    row.append(
                        (sgn * (x + .008 * f + .013 * h), -.008 - (ry + relief) * math.cos(ang),
                         1.397 + (rz + relief) * math.sin(ang)))
                rows.append(row)
            surface(side + ' • sleeve compression fold ' + str(idx + 1),
                    rows,
                    'Shell',
                    arm_weights,
                    flip=sgn < 0)
