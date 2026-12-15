"""Count pocket and binding triangles crossed by the outside of the near sleeve.
Edge/ray test in both directions in local centimetres, independent of the camera."""

from space import *
from sleeve import reweight
from drape import fields, posed
from trimesh import Trimesh


def group(a, selected):
    t = a["tri"][selected]
    idx, reindex = np.unique(t.flatten(), return_inverse=True)
    return dict(
        names=a["names"], tri=reindex.reshape(-1, 3), xyz=a["xyz"][idx], w=a["w"][idx]
    )


def probes():
    a = data("Mechanic | continuous armholes")
    x = a["xyz"][a["tri"], 0].mean(1)
    z = a["xyz"][a["tri"], 2].mean(1)
    arm = sum(
        a["w"][:, list(a["names"]).index("J_Bip_R_" + joint)]
        for joint in ("UpperArm", "LowerArm")
    )
    return [group(a, (x < -18) & (z > 123) & (arm[a["tri"]].mean(1) > 0.48))] + [
        data(s)
        for s in (
            "Bound pocket",
            "Bound pocket.001",
            "Bound pocket.002",
            "Bound pocket.003",
            "Pen sleeve",
            "Rig stitching",
            "Rig stitching.001",
            "Harness webbing",
        )
    ]


def bake(arr, new):
    return [
        dict(a, w=reweight(a["xyz"], a["names"], a["w"])) if new else a for a in arr
    ]


def hits(a, b):
    edges = a.vertices[a.edges_unique]
    ray = edges[:, 1] - edges[:, 0]
    loc, ind, tri = b.ray.intersects_location(edges[:, 0], ray, multiple_hits=False)
    if not len(loc):
        return 0
    return int(
        np.count_nonzero(
            np.linalg.norm(loc - edges[ind, 0], axis=1)
            <= np.linalg.norm(ray[ind], axis=1) + 0.00002
        )
    )


def test(arr, f):
    posed = [Trimesh(surface(a, f), a["tri"], process=False) for a in arr]
    sleeve = posed[0]
    return [hits(p, sleeve) + hits(sleeve, p) for p in posed[1:]]


if __name__ == "__main__":
    report = {}
    for lab, score, new in [
        ("before", "Aside", False),
        ("motion", "Accord", False),
        ("after", "Accord", True),
    ]:
        pose(read(score))
        arr = bake(probes(), new)
        out = report[lab] = {}
        deltas = [fields(a) for a in arr] if new else None
        for f in range(504, 561):
            counts = test(
                [posed(a, d, f) for a, d in zip(arr, deltas)] if new else arr, f
            )
            print(lab, f, counts, flush=True)
            out[str(f)] = counts
    (home / "Clearance.json").write_text(json.dumps(report, indent=1) + "\n")
