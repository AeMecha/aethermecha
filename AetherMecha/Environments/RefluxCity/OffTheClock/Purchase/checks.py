"""Run after verify.py. Compare the evaluated transforms with the skin/contact model."""

from evaluate import *


def finger_test(v, n, t, side):
    # Put each frame in its own cell. Test all the edges of each digit against
    # the other digits, excluding the shared skin at the web of the hand.
    count = len(v)
    pts = v.copy()
    pts[:, :, 0] += np.arange(count)[:, None] * 110
    pts = pts.reshape(-1, 3)
    mask = np.array([np.char.startswith(n, k) for k in p.digits])

    def batch(m):
        return (
            t[m[t].all(1)][None, :, :] + len(n) * np.arange(count)[:, None, None]
        ).reshape(-1, 3)

    for i, fi in enumerate(p.digits):
        obj = trimesh.Trimesh(pts, batch(mask.any(0) & ~mask[i]), process=False)
        hits = edge_hits(pts[None], batch(mask[i]), obj).reshape(count, -1).sum(1)
        if hits.any():
            print(side, fi, "interdigit hits", frames[hits > 0][[0, -1]], sum(hits > 0))
        else:
            print(side, fi, "clear")


def clearance():
    pairs = [skin(s, frames)[0] for s in "LR"]
    dist = np.array([cKDTree(l).query(r)[0].min() for l, r in zip(*pairs)])
    print(
        "nearest inter-arm vertices cm, min, frame and final three",
        round(dist.min(), 3),
        frames[dist.argmin()],
        np.round(dist[-3:], 3),
    )
    for s in "LR":
        print(
            s,
            "bend degrees (250–468) median p95 peak",
            np.round(np.percentile(bend(s)[250:469], [50, 95, 100]), 2),
        )


if __name__ == "__main__":
    frames = np.arange(218, 469)
    clearance()
    solve()
    saved = json.loads((raw / "World.json").read_text())
    err = max(
        np.linalg.norm(p.fk(k)[0][int(i)] - v[0]) * 10
        for i, fr in saved.items()
        for k, v in fr.items()
    )
    print("Max position error mm", err)
    clearance()
    audit(frames)
    for s in "LR":
        v, n, t = skin(s, frames)
        finger_test(v, n, t, s)
        if s == "R":
            v = qrel(frames, v)
            ed = np.unique(np.sort(trimesh.geometry.faces_to_edges(t), axis=1), axis=0)
            ed = ed[n[ed[:, 0]] == n[ed[:, 1]]]
            q = np.concatenate(
                (
                    v,
                    *[
                        v[:, ed[:, 0]] * w + v[:, ed[:, 1]] * (1 - w)
                        for w in [0.25, 0.5, 0.75]
                    ],
                ),
                axis=1,
            )
            gaps = handle(q, np.r_[n, np.tile(n[ed[:, 0]], 3)])
            print(
                "grip profile estimate mm",
                p.digits,
                np.round(
                    np.percentile(
                        gaps[(frames >= 280) & (frames <= 453)], [0, 100], axis=0
                    ),
                    3,
                ),
            )
    delta = p.obj["Socket"][313:425] - p.obj["Adjuster"][313:425]
    print("socket relative cm/deg", delta.min(0), delta.max(0))
    for name in ["AsideSeams", "PurchaseSeams", "Cloth"]:
        d = json.loads((raw / (name + ".json")).read_text())
        rows = np.array([d[str(i)] for i in range(224, 469)])
        print(
            name,
            "affected frames, edge hits",
            np.count_nonzero(rows.sum(1)),
            rows.sum(),
        )
