"""Reopen the on-disk Blender assets. Compare bone rest matrices and every expression."""

import sys, bpy, json
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_cast import HERE, SOURCES
from faces import read


def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    bones = {
        b.name: (b.parent.name if b.parent else "", np.array(b.matrix_local))
        for b in arm.data.bones
    }
    face = bpy.data.objects["Face"]
    d = face.data
    coords = {k.name: read(face, k.data) for k in d.shape_keys.key_blocks}
    basis = coords.pop(next(iter(coords)))
    skin = np.unique(
        [j for f in d.polygons if f.material_index == 5 for j in f.vertices]
    )
    assert np.isfinite(basis).all()
    profile = basis[skin]
    x, y, z = profile.T
    bridge = np.argmin(x * x + (z - 1.611) ** 2 + np.maximum(0, y + 0.09) ** 2)
    tip = np.argmin(np.where((abs(x) < 0.016) & (abs(z - 1.573) < 0.014), y, 100))
    print(profile[tip], profile[bridge])
    return (
        bones,
        basis,
        coords,
        {
            "skinVertices": len(skin),
            "faceVertices": len(basis),
            "bridge_mm": [round(float(a) * 1000, 2) for a in profile[bridge]],
            "tip_mm": [round(float(a) * 1000, 2) for a in profile[tip]],
        },
    )


def compare(n, path):
    a, src, keys, small = inspect(path)
    b, dst, new, large = inspect(HERE / ("SK_" + n + "_Cast.blend"))
    assert a.keys() == b.keys() and len(a) == 91 and all(a[k][0] == b[k][0] for k in a)
    err = max(float(np.max(abs(a[k][1] - b[k][1]))) for k in a)
    assert err < 1e-6 and keys.keys() == new.keys() and len(keys) == 54
    rows = {}
    for k, v in keys.items():
        delta = new[k] - dst
        assert np.isfinite(delta).all()
        p, q = (np.linalg.norm(d, axis=1).max() * 1000 for d in (v - src, delta))
        assert p < 0.01 or q > 0.01, k
        rows[k] = [round(float(p), 4), round(float(q), 4)]
    stats = json.loads((HERE / (n + "_revised.json")).read_text())
    residual = max(o["weightError"] for o in stats["objects"].values())
    assert residual < 1e-5
    return {
        "bones": len(b),
        "maxRestMatrixError": err,
        "maxWeightSumError": residual,
        "original": small,
        "revised": large,
        "maxTravelMmBeforeAfter": rows,
    }


report = {n: compare(n, p) for n, p in SOURCES.items()}
(HERE / "RestPose.json").write_text(json.dumps(report, indent=2))
