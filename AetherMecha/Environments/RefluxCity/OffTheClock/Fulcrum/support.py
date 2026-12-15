from contacts import *

solve()
fr = np.array([283, 317, 418, 467])
v, n, t = skin("L", fr)
mesh = fixture("ServiceRail")
q = mesh.submesh(
    [
        np.where(
            np.linalg.norm(mesh.triangles_center - [314.5, -38.2, 102], axis=1) < 5
        )[0]
    ],
    append=True,
)
for j in range(len(fr)):
    pt = trimesh.Trimesh(v[j], t, process=False)
    uv, g, tid = trimesh.proximity.closest_point(pt, q.vertices)
    print("dist", g.min(), uv[g.argmin()], n[t[tid[g.argmin()]]])
