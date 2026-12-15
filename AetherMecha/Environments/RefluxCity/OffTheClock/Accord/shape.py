"""Correctives for the KiKi sculpt, expressed in its rest-space millimetres."""

from pathlib import Path
import sys, json, bpy
import numpy as np

home = Path(__file__).resolve().parent
K = home.parents[1] / "NightTransit/Panorama/Authoring/KiKi"
sys.path[:0] = [str(home), str(K)]
import sculpt
from sculpt import read, write, ease
from sleeve import reweight

sculpt.HERE = home
bpy.context.preferences.filepaths.save_version = 0
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
face = bpy.data.objects["Face"]


def fit(o):
    names = [b.name for b in arm.data.bones]
    xyz = read(o, o.data.vertices) * [100, -100, 100]
    w = np.zeros((len(xyz), len(names)))
    for v in o.data.vertices:
        for g in v.groups:
            name = o.vertex_groups[g.group].name
            if name in names:
                w[v.index, names.index(name)] = g.weight
    nw = reweight(xyz, names, w)
    idx = np.where(abs(nw - w).max(1) > 1e-6)[0]
    for j, key in enumerate(names):
        ids = idx[np.abs(w[idx, j] - nw[idx, j]) > 1e-7]
        if not len(ids):
            continue
        group = o.vertex_groups.get(key) or o.vertex_groups.new(name=key)
        for i in ids:
            value = nw[i, j]
            if value > 1e-7:
                group.add([int(i)], float(value), "REPLACE")
            else:
                group.remove([int(i)])
    return len(idx)


changed = {}
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.name.startswith(
        (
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
    ):
        n = fit(o)
        if n:
            changed[o.name] = n
        src = Path(
            "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Accord/drape"
        ) / (o.name + ".fit.npz")
        if src.exists():
            base = read(o, o.data.vertices)
            assert not o.data.shape_keys
            o.shape_key_add(name="Basis", from_mix=False)
            for j, delta in enumerate(np.load(src)["d"]):
                k = o.shape_key_add(
                    name="Face.M_F00_000_00_Fcl_Act_Sleeve%02d" % j, from_mix=False
                )
                write(o, k.data, base + delta * [0.01, -0.01, 0.01])
d = face.data
keys = d.shape_keys.key_blocks
m = np.zeros(len(d.vertices), int)
for poly in d.polygons:
    m[list(poly.vertices)] = poly.material_index
src = read(face, keys[0].data) * 1000
base = src.copy()


def bell(x, w):
    return np.exp(-((x / w) ** 2))


# Thin and stagger the edge tufts. Keep the paired roots buried against the cheek.
beard = m == 9
tufts = base[beard].reshape((-1, 6, 3))
root = tufts[:, :2].mean(1)
x, y, z = root.T
rng = np.random.default_rng(902)
line = np.minimum(1591, 1554 + 0.85 * (abs(x) - 32))
edge = ease(13, -2, line - z) * ease(25, 43, abs(x))
scale = (1 - 0.63 * edge * rng.uniform(0.48, 1.32, len(x)))[:, None, None]
tufts = root[:, None, :] + (tufts - root[:, None, :]) * scale
slide = edge * rng.uniform(-1.8, 2.35, len(x))
tufts[:, :, 2] += slide[:, None]
tufts[:, :, 1] += edge[:, None] * 0.20
base[beard] = tufts.reshape(-1, 3)
# Change rest surface equally on every inherited key, preserving its expression deltas.
dx = (base - src) / 1000
for k in list(keys):
    if k == keys[0]:
        continue
    write(face, k.data, read(face, k.data) + dx)
write(face, keys[0].data, base / 1000)
write(face, d.vertices, base / 1000)
x, y, z = base.T
x = x + 0.67
r = abs(x)
lip = z - 1545.62
front = ease(53, 99, -y)
cheek = bell(r - 44, 22) * bell(lip - 27, 17) * front


def key(name, du=0, dv=0, dz=0):
    vec = np.zeros_like(base)
    for j, val in enumerate([du, dv, dz]):
        vec[:, j] = val
    vec[beard] = np.repeat(vec[beard].reshape(-1, 6, 3)[:, :2].mean(1), 6, axis=0)
    k = face.shape_key_add(name="Face.M_F00_000_00_Fcl_Act_" + name, from_mix=False)
    write(face, k.data, (base + vec) / 1000)


# A soft exhale, unilateral orbicularis tension and an oblique mentalis release.
hide = np.isin(m, [2, 3, 4, 6, 7, 8])
lips = front * bell(x, 26) * bell(lip, 11)
key(
    "Breath",
    -0.96 * np.tanh(x / 12) * lips - 0.55 * np.sign(x) * cheek,
    -1.1 * lips + 0.91 * cheek,
    0.42 * np.tanh(lip / 3) * lips - 0.53 * cheek,
)
lower = front * bell(x, 37) * ease(1, -8, lip) * bell(lip + 14, 25)
key("ChinEase", 0.91 * lower, 1.02 * lower, -2.9 * lower)
for sg, side in [(1, "L"), (-1, "R")]:
    weight = ease(9, 27, x * sg)
    under = (
        weight
        * bell(r - 47, 23)
        * bell(z - 1594.1, 7)
        * ease(50, 79, -y)
        * (~np.isin(m, [2, 3, 4]))
    )
    key(
        "LowerLid" + side,
        dv=-0.43 * under - 0.87 * weight * cheek,
        dz=1.75 * under + 1.06 * cheek * weight,
    )
    brow = (m == 0) * weight * bell(r - 27, 25)
    key("BrowRelease" + side, du=-1.1 * sg * brow, dz=3.85 * brow)
d.update()
assert len(keys) == 71
print("RIG", changed)
(home / "Fitting.json").write_text(json.dumps(changed, indent=2) + "\n")
sculpt.output("Ryder", arm, face)
for ext in ["blend", "fbx"]:
    (home / ("SK_Ryder_KiKi." + ext)).replace(home / ("SK_Ryder_Accord." + ext))
