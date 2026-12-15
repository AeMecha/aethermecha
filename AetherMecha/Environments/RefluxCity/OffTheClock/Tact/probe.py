from contacts import *

solve()
survey([246, 252, 256, 260, 265, 270, 278, 281, 285, 290, 296, 301, 306, 311, 313])
frames = np.arange(243, 315)
audit(frames)
for mach in ["Socket", "Ratchet"]:
    tool = fixture(mach)
    key = p.obj[mach][frames]
    v = R.from_euler("z", key[:, 5:6], degrees=True).as_matrix()
    world = np.einsum("fij,vj->fvi", v, tool.vertices) + key[:, None, :3]
    for hit in ["ServiceRail", "Adjuster"]:
        fixed = fixture(hit)
        v = world if hit == "ServiceRail" else world - p.obj[hit][frames, None, :3]
        hits = edge_hits(v, tool.faces, fixed).sum(1)
        print(
            mach,
            hit,
            list(zip(frames[hits > 0].tolist(), hits[hits > 0].tolist()))[-40:],
        )
