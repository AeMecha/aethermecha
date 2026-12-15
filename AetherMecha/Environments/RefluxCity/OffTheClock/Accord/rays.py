from testmesh import *


def probe(f, reader=surface):
    parts = []
    num = 0
    verts = []
    tris = []
    groups = []
    sources = []
    for fpath in raw.glob("*.npz"):
        a = data(fpath.stem)
        v = a["xyz"]
        if v[:, 0].min() >= 0 or v[:, 2].max() < 115 or "clipper" in fpath.stem:
            continue
        q = reader(a, f)
        verts.append(q)
        tris.append(a["tri"] + num)
        groups.extend([fpath.stem + " " + str(j) for j in a["group"]])
        num += len(q)
        sources.append(v)
    v = np.vstack(verts)
    t = np.vstack(tris)
    r = np.vstack(sources)
    uv = project(v) - [450, 0]
    ids = np.where(
        (uv[t, 0].min(1) < 350) & (uv[t, 1].max(1) > 600) & (uv[t, 1].min(1) < 1090)
    )[0]
    for x, y in [
        (93, 722),
        (170, 796),
        (151, 965),
        (89, 954),
        (120, 976),
        (170, 970),
        (237, 1024),
        (120, 1030),
        (130, 888),
        (263, 904),
    ]:
        xy = uv[t[ids]] - [x, y]
        a = xy[:, [1, 2, 0]]
        cr = xy[:, :, 0] * a[:, :, 1] - xy[:, :, 1] * a[:, :, 0]
        sel = ids[(cr > 0).all(1) | (cr < 0).all(1)]
        print(
            x,
            y,
            sorted(
                [
                    (
                        round(float(np.linalg.norm(v[t[i]].mean(0) - cam)), 1),
                        groups[i].replace("Mechanic | continuous armholes", "coat"),
                        r[t[i]].mean(0).round(1).tolist(),
                    )
                    for i in sel
                ]
            )[:4],
        )


if __name__ == "__main__":
    probe(525)
