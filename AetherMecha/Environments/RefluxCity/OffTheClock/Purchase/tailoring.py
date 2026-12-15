"""Correctives for the KiKi sculpt, expressed in its rest-space millimetres."""

from pathlib import Path
import sys, json, bpy
import numpy as np

home = Path(__file__).resolve().parent
K = home.parents[1] / "NightTransit/Panorama/Authoring/KiKi"
sys.path[:0] = [str(home.parent / "Accord"), str(K)]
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
            "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Purchase/drape"
        ) / (o.name + ".fit.npz")
        if src.exists():
            base = read(o, o.data.vertices)
            assert not o.data.shape_keys
            o.shape_key_add(name="Basis", from_mix=False)
            for j, delta in enumerate(np.load(src)["d"]):
                k = o.shape_key_add(
                    name="Face.M_F00_000_00_Fcl_Act_Purchase%02d" % j, from_mix=False
                )
                write(o, k.data, base + delta * [0.01, -0.01, 0.01])
sculpt.output("Ryder", arm, face)
for ext in ["blend", "fbx"]:
    (home / ("SK_Ryder_KiKi." + ext)).replace(home / ("SK_Ryder_Purchase." + ext))
