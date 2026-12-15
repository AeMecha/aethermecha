"""Mesh checks in world cm. Narrow-phase intersections using the Blender topology."""

from stroke import *
from proportions import axis_scale, section
import trimesh
from scipy.spatial import cKDTree
from trimesh.ray.ray_pyembree import RayMeshIntersector


def skin(side, frames):
    data = a.data("Body")
    names = data["names"]
    group = names[data["w"].argmax(1)]
    m = np.char.startswith(group, "J_Bip_" + side + "_") & np.array(
        [not any(t in x for t in ["Leg", "Foot", "Toe"]) for x in group]
    )
    group = group[m]
    ids = np.nonzero(m)[0]
    triangles = data["tri"]
    triangles = np.searchsorted(ids, triangles[m[triangles].all(1)])
    v = np.zeros((len(frames), len(ids), 3))
    w = data["w"][m]
    for j in np.nonzero(w.sum(0))[0]:
        b = names[j]
        active = w[:, j] > 0
        pos, rr = p.fk(b)
        loc = p.bind(b).inv().apply(data["xyz"][m][active] - p.ref[b][2][:3])
        while b in p.ref:
            loc *= section(b)[0], axis_scale(b), section(b)[1]
            b = p.ref[b][0]
        v[:, active] += (
            p.world(pos)[frames, None, :]
            + np.einsum(
                "fij,pj->fpi", (p.heading[frames] * rr[frames]).as_matrix(), loc
            )
        ) * w[active, j, None]
    return v, np.array([x[8:] for x in group]), triangles


def fixture(name):
    d = np.load(raw / (name + ".npz"))
    return trimesh.Trimesh(d["v"] * [1, -1, 1], d["t"], process=False)


def edge_hits(v, t, mesh):
    ed = trimesh.geometry.faces_to_edges(t)
    ed = np.unique(np.sort(ed, axis=1), axis=0)
    lo, hi = mesh.bounds
    hit = RayMeshIntersector(mesh)
    count = np.zeros(v.shape[:2], int)
    for j in range(0, len(v), 16):
        q = v[j : j + 16]
        a = q[:, ed[:, 0]]
        b = q[:, ed[:, 1]]
        k, i = np.where(((np.minimum(a, b) < hi) & (np.maximum(a, b) > lo)).all(2))
        if not len(k):
            continue
        origin = a[k, i]
        direc = b[k, i] - origin
        ix = np.linalg.norm(direc, axis=1) > 1e-6
        origin = origin[ix]
        direc = direc[ix]
        k = k[ix]
        i = i[ix]
        if not len(i):
            continue
        # Embree normalises the passed directions.
        loc, ri, ti = hit.intersects_location(origin, direc.copy(), multiple_hits=False)
        if not len(ri):
            continue
        inside = np.linalg.norm(loc - origin[ri], axis=1) < np.linalg.norm(
            direc[ri], axis=1
        )
        np.add.at(count, (k[ri[inside]] + j, ed[i[ri[inside]], 0]), 1)
    return count


def audit(frames):
    from itertools import combinations

    hands = []
    for side in "LR":
        v, groups, t = skin(side, frames)
        hands.append(v)
        for mach in ["ServiceRail", "Ratchet", "Socket", "Adjuster"]:
            obj = fixture(mach)
            q = v
            if mach != "ServiceRail":
                key = p.obj[mach][frames]
                q = np.einsum(
                    "fij,fvj->fvi",
                    R.from_euler("z", key[:, 5:6], degrees=True).inv().as_matrix(),
                    v - key[:, None, :3],
                )
            counts = edge_hits(q, t, obj)
            for s in np.unique(groups[counts.sum(0) > 0]):
                per = counts[:, groups == s].sum(1)
                ids = frames[per > 0]
                print(side, mach, s, ids[0], ids[-1], len(ids), per.max())
        for one, two in combinations(p.digits, 2):

            def finger(x):
                return v[
                    :, np.char.startswith(groups, x) & ~np.char.endswith(groups, "1")
                ]

            dist = np.array(
                [cKDTree(u).query(w)[0].min() for u, w in zip(finger(one), finger(two))]
            )
            if dist.min() < 0.5:
                print(side, one, two, round(dist.min(), 3), frames[dist.argmin()])
        for b in ["Shoulder", "UpperArm", "LowerArm", "Hand"]:
            rr = p.fk("J_Bip_" + side + "_" + b)[1][frames]
            d = np.rad2deg((rr[1:] * rr[:-1].inv()).magnitude())
            print(side, b, round(d.max(), 2), frames[d.argmax()])
    print(
        "gap arms",
        min((cKDTree(l).query(r)[0].min(), i) for l, r, i in zip(*hands, frames)),
    )


if __name__ == "__main__":
    solve()
    audit(np.arange(236, 503))
