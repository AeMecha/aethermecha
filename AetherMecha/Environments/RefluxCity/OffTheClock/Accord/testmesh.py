from space import *

pose(read("Aside"))
cam = np.array([333, 76, 121])
axis = np.array([265, -3, 109.8]) - cam
axis = axis / np.linalg.norm(axis)
right = np.cross([0, 0, 1], axis)
right = right / np.linalg.norm(right)
mat = np.array([right, np.cross(right, axis), axis]).T


def project(q):
    r = (q - cam) @ mat
    return r[:, :2] / r[:, 2:] * 38.5 / 36 * 1920 + [960, 540]


if __name__ == "__main__":
    for k in [
        "Mechanic | continuous armholes",
        "Body",
        "Yoke | orange inset",
        "Yoke | orange inset.001",
        "Yoke piping",
        "Harness webbing",
        "Face",
    ]:
        a = data(k)
        t = a["tri"]
        v = a["xyz"]
        w = a["w"]
        m = surface(a, 525)
        xy = project(m)
        print(k, np.int32(xy.min(0)), np.int32(xy.max(0)))
        if k.startswith("Mech"):
            print(
                [
                    (b, round(w[:, j].sum()))
                    for j, b in enumerate(a["names"])
                    if w[:, j].sum() > 0
                ]
            )
            for j in set(a["group"]):
                ids = t[a["group"] == j].flatten()
                print(j, len(ids), v[ids].min(0).round(1), v[ids].max(0).round(1))

            def area(r):
                return np.cross(r[t[:, 1]] - r[t[:, 0]], r[t[:, 2]] - r[t[:, 0]])

            n = area(v)
            d = area(m)
            normals = np.zeros_like(d)
            for j in np.nonzero(w.sum(0))[0]:
                b = a["names"][j]
                normals += w[t, j].mean(1)[:, None] * (
                    p.heading[525] * p.fk(b)[1][525] * p.bind(b).inv()
                ).apply(n)
            fold = (d * normals).sum(1) < 0
            print("inverted", fold.sum())
            for j in [True, False]:
                ids = np.where(fold & ((v[t[:, 0], 0] < 0) == j))[0]
                if len(ids):
                    print(
                        "coordinates",
                        v[t[ids]].min((0, 1)).round(1),
                        v[t[ids]].max((0, 1)).round(1),
                        "screen",
                        xy[t[ids]].min((0, 1)).round(0),
                        xy[t[ids]].max((0, 1)).round(0),
                    )
