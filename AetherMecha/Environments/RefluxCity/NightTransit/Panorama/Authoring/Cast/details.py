"""Fitted ear relief and garment finishing in bind space."""

import numpy as np, math
from mathutils import Vector


def auricle(s, tree, sew):
    # Trace the pinna on the outside of the actual remeshed ear. Roll the helix over the scapha.
    def at(y, z, h):
        p, n, _, _ = tree.ray_cast((s * 0.165, y, z), (-s, 0, 0), 0.077)
        if p is None:
            raise ValueError((y, z))
        return p + Vector((s * h, 0, 0))

    ctrl = np.array(
        [
            (-0.006, 1.614),
            (-0.002, 1.622),
            (0.006, 1.625),
            (0.013, 1.621),
            (0.018, 1.613),
            (0.021, 1.603),
            (0.020, 1.593),
            (0.016, 1.587),
            (0.010, 1.583),
        ]
    )

    def spline(cs):
        out = []
        for i in range(len(cs) - 1):
            a, b, c, d = (
                cs[max(i - 1, 0)],
                cs[i],
                cs[i + 1],
                cs[min(i + 2, len(cs) - 1)],
            )
            for t in np.arange(6) / 6:
                out.append(
                    b
                    + 0.5
                    * t
                    * (
                        (c - a)
                        + t
                        * ((2 * a - 5 * b + 4 * c - d) + t * (-a + 3 * b - 3 * c + d))
                    )
                )
        return out

    for name, cs, r in [
        ("Helix", ctrl, 0.0022),
        (
            "Antihelix",
            np.array(
                [
                    (0.002, 1.616),
                    (0.007, 1.612),
                    (0.011, 1.606),
                    (0.012, 1.598),
                    (0.008, 1.592),
                ]
            ),
            0.0015,
        ),
    ]:
        path = spline(cs)
        points = []
        for i, (y, z) in enumerate(path):
            try:
                points.append(
                    at(y, z, r * (0.48 - 1.26 * (2 * i / (len(path) - 1) - 1) ** 4))
                )
            except ValueError:
                pass
        if len(points) > 4:
            part = sew.tube(name, points, r, "Ryder_Skin", "J_Bip_C_Head", n=12)
            # Reserve an individual shading slot for the two folds.
            part.data.materials[0] = sew.MATERIALS["Ryder_Ear"]
