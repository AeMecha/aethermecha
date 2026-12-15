import numpy as np, json, gzip, itertools
from pathlib import Path
from scipy.spatial.transform import Rotation as R

D = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders")
d = json.load(gzip.open(D / "Threshold/Carry.json.gz"))
a = json.loads((D / "Cinder/actors.json").read_text())
for k, v in a.items():
    if v[0] != "StaticMeshActor":
        continue
    x, y, z = v[2]
    w, l, h = v[3]
    if (
        x - w < -135
        and x + w > -223
        and y - l < 292
        and y + l > 210
        and z + h > 83
        and z - h < 138
    ):
        print(k, v[2:4])
x = np.array(d["objects"]["Carton"])
pts = np.array(
    list(
        itertools.product(
            np.linspace(-16.5, 16.5, 34), np.linspace(-16.5, 16.5, 34), [0, 5.12]
        )
    )
)
m = R.from_euler("xyz", x[:, 3:] * [-1, -1, 1], degrees=True).as_matrix()
v = x[:, None, :3] + np.einsum("fij,vj->fvi", m, pts)
dist = np.maximum.reduce(
    [v[:, :, 0] + 155, -245 - v[:, :, 0], 279.8 - v[:, :, 1], v[:, :, 1] - 333]
).min(1)
print("clearance", dist[210:].min(), np.where(dist < 0.5)[0])
for i in range(205, 302, 7):
    print(i, x[i, :3].round(), v[i].max(0).round(), round(dist[i], 2))
