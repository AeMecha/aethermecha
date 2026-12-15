"""Support the anterior shoulder, spread the bend across the rolled cuff."""

import numpy as np


def smooth(v):
    a = np.clip(v, 0, 1)
    return a * a * (3 - 2 * a)


def reweight(coords, names, weights):
    w = weights.copy()
    r, _, z = coords.T
    r = -r
    col = lambda b: list(names).index("J_Bip_R_" + b)
    u, l, s = col("UpperArm"), col("LowerArm"), col("Shoulder")
    pc = w[:, u] + w[:, s] + w[:, l]
    # Share the cap with the clavicle without adding weight at the underarm.
    top = smooth((z - 129) / 15)
    h = pc
    cap = 0.16 * smooth((r - 13) / 6) * smooth((26 - r) / 6) * top
    w[:, s] = np.minimum(w[:, s], h) + cap * np.maximum(h - w[:, s], 0)
    d = (r - 36.7) / 14.6 + 0.5
    lobe = 0.70 * np.clip(d, 0, 1) + 0.30 * smooth(d)
    w[:, u] = (h - w[:, s]) * (1 - lobe)
    w[:, l] = h * lobe
    assert w.min() > -1e-5
    return w
