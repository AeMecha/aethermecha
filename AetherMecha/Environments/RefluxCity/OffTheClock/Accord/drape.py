"""Pose-space sleeve clearance. Inputs are centimetres in the character reference frame."""

from space import *
from sleeve import smooth, reweight

# Garment shapes include the hardware in the same pressure field.
parts = (
    "Mechanic |",
    "Rig stitching",
    "Harness webbing",
    "Yoke ",
    "Pen sleeve",
    "Bound pocket",
    "Placket felled",
    "Folded storm",
    "Antique brass",
    "Graphite zip",
)
knots = [504, 514, 521, 528, 536, 544, 554, 560]


def track():
    # Local support, convex blends, continuous velocity.
    x = np.clip(np.arange(p.N), min(knots), max(knots))
    # Positive quadratic B-spline weights
    from scipy.interpolate import BSpline

    vs = BSpline(
        [knots[0]] * 3 + knots[1:-1] + [knots[-1]] * 3, np.eye(len(knots) + 1), 2
    )(x)
    return vs


def names():
    return ["Act_Sleeve%02d" % j for j in range(len(knots) + 1)]


def times():
    return [knots[0]] + [(a + b) // 2 for a, b in zip(knots, knots[1:])] + [knots[-1]]


def adjust(a, i):
    # LBS matrix in the moving chest's frame. Move ease out of the bodice,
    # then wrap the inside of the sleeve around the reduced contour.
    v = a["xyz"]
    w = a["w"]
    x, y, z = v.T
    arm = sum(
        w[:, list(a["names"]).index("J_Bip_R_" + b)] for b in ("UpperArm", "LowerArm")
    )
    bodice = (
        (1 - smooth(arm / 0.55))
        * smooth((-x - 1) / 8)
        * smooth((y - 3) / 8)
        * smooth((z - 111) / 14)
        * smooth((145.2 - z) / 9)
    )
    delta = np.zeros_like(v)
    delta[:, 1] = -bodice * 5.75
    delta[:, 0] = bodice * 1.55
    ids = np.where((arm > 0.075) & (x < -16) & (z > 123))[0]
    if not len(ids):
        return delta
    bone = "J_Bip_C_UpperChest"
    r, t = p.fk(bone)
    inv = p.bind(bone) * t[i].inv()
    M = np.zeros((len(ids), 3, 3))
    for k in np.nonzero(w[ids].sum(0))[0]:
        b = a["names"][k]
        M += w[ids, k, None, None] * (inv * p.fk(b)[1][i] * p.bind(b).inv()).as_matrix()
    q = (
        inv.apply(p.heading[i].inv().apply(surface(a, i)[ids] - p.base[i]) - r[i])
        + p.ref[bone][2][:3]
    )
    xx, yy, zz = q.T
    # 2 cm of ease at the hardware and a shorter radius at the collar.
    rx = xx / 18.6
    ry = yy / 17.2
    rad = np.sqrt(rx * rx + ry * ry)
    h = 1.085 - 0.36 * smooth((zz - 132) / 13)
    rise = 0.5 * (h - rad + np.hypot(h - rad, 0.073)) * smooth((arm[ids] - 0.08) / 0.37)
    vec = np.c_[xx, yy, 0 * xx] * (rise / np.maximum(0.15, rad))[:, None]
    delta[ids] += np.linalg.solve(M, vec[:, :, None])[:, :, 0]
    return delta


def fields(a):
    return np.array([adjust(a, i) for i in times()])


def posed(a, deltas, i):
    return dict(a, xyz=a["xyz"] + np.einsum("i,ijk->jk", track()[i], deltas))


if __name__ == "__main__":
    (raw / "drape").mkdir(parents=True, exist_ok=True)
    pose(read("Accord"))
    for file in sorted(raw.glob("*.npz")):
        if not file.name.startswith(parts):
            continue
        a = data(file.stem)
        a["w"] = reweight(a["xyz"], a["names"], a["w"])
        d = fields(a)
        if np.abs(d).max() < 0.001:
            continue
        print(file.stem, len(d[0]), d.min(), d.max())
        np.savez_compressed(raw / "drape" / (file.stem + ".fit"), d=d)
