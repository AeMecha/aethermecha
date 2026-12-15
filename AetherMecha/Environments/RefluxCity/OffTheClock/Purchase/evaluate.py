from contacts import *


def handle(v, g):
    # Main barrel including tapered steel and the end stops. Fit physical profile from source.
    x, y, z = v.transpose(2, 0, 1)
    d = np.hypot(y, z) - np.interp(
        x, [-4.90, -4.40, -3.2, 0.1, 4.8, 5.3], [0.976, 1.345, 1.07, 1.14, 1.2, 1.30]
    )
    d = np.maximum(d, np.maximum(-4.9 - x, x - 5.7))
    return (
        np.stack(
            [d[:, np.char.startswith(g, k)].min(1) for k in ("Hand", *p.digits)], axis=1
        )
        * 10
    )


def qrel(frames, v):
    key = p.obj["Ratchet"][frames]
    spin = R.from_euler("z", key[:, 5:6], degrees=True)
    return np.einsum("fij,fvj->fvi", spin.inv().as_matrix(), v - key[:, None, :3]) - [
        -14.9,
        0,
        4.3,
    ]


def test(frames):
    v, n, t = skin("R", frames)
    ed = np.unique(np.sort(trimesh.geometry.faces_to_edges(t), axis=1), axis=0)
    ed = ed[n[ed[:, 0]] == n[ed[:, 1]]]
    v = qrel(frames, v)
    q = np.concatenate(
        (
            v,
            *[v[:, ed[:, 0]] * w + v[:, ed[:, 1]] * (1 - w) for w in [0.25, 0.5, 0.75]],
        ),
        axis=1,
    )
    g = np.r_[n, np.tile(n[ed[:, 0]], 3)]
    d = handle(q, g)
    for i, line in zip(frames, d):
        print(i, line.round(2))
    v, n, t = skin("L", f[216:504])
    for mesh, q in [
        ("ServiceRail", v),
        ("Ratchet", qrel(f[216:504], v) + [-14.9, 0, 4.3]),
    ]:
        count = edge_hits(q, t, fixture(mesh))
        print(mesh, np.where(count.sum(1))[0] + 216)


if __name__ == "__main__":
    solve()
    test(np.r_[273:281, 453:460])
