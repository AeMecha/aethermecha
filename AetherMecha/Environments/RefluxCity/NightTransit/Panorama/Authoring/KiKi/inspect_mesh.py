"""Reopen the on-disk Blender assets. Compare bone rest matrices and every expression."""

import sys, bpy, json
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "Cast"))
SOURCES = {n: HERE.parent / f"Cast/SK_{n}_Cast.blend" for n in ["Jay", "Ryder"]}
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
    b, dst, new, large = inspect(HERE / ("SK_" + n + "_KiKi.blend"))
    assert a.keys() == b.keys() and len(a) == 91 and all(a[k][0] == b[k][0] for k in a)
    err = max(float(np.max(abs(a[k][1] - b[k][1]))) for k in a)
    assert (
        err < 1e-6 and keys.keys() < new.keys() and len(new) == 64 and len(keys) == 54
    )
    rows = {}
    for k, v in keys.items():
        delta = new[k] - dst
        assert np.isfinite(delta).all()
        p, q = (np.linalg.norm(d, axis=1).max() * 1000 for d in (v - src, delta))
        assert p < 0.01 or q > 0.01, k
        rows[k] = [round(float(p), 4), round(float(q), 4)]
    residual = max(
        abs(sum(group.weight for group in v.groups) - 1)
        for o in bpy.context.scene.objects
        if o.type == "MESH"
        for v in o.data.vertices
        if len(v.groups)
    )
    assert residual < 1e-5
    from beats import expression

    corrections = {
        k.split("_Fcl_")[-1]: val - dst for k, val in new.items() if "_Fcl_" in k
    }
    fields = list(expression(716, n == "Jay"))
    deltas = np.stack([corrections[x] for x in fields])
    cues = np.array(
        [[expression(f, n == "Jay")[x] for x in fields] for f in range(716, 922)]
    )
    assert np.min(cues) >= 0 and np.max(cues) <= 1
    out = []
    for i in range(0, len(cues), 12):
        vs = dst + (cues[i : i + 12] @ deltas.reshape(len(fields), -1)).reshape(
            -1, len(dst), 3
        )
        assert np.isfinite(vs).all()
        out.extend(((vs[:, 1370, 2] - vs[:, 1313, 2]) * 1000).tolist())
    gap = {
        f: round(out[f - 716], 3)
        for f in ([809, 821, 822, 835, 836] if n == "Jay" else [723, 724, 908, 910])
    }
    print(n, "lip closure", gap, "max gap", max(out))
    assert max(gap.values()) < 0.18
    return {
        "checkedPoses": len(out),
        "closureSeparationMM": gap,
        "minMaxLipGapMm": [min(out), max(out)],
        "bones": len(b),
        "maxRestMatrixError": err,
        "maxWeightSumError": residual,
        "original": small,
        "revised": large,
        "maxTravelMmBeforeAfter": rows,
    }


report = {n: compare(n, p) for n, p in SOURCES.items()}
(HERE / "RestPose.json").write_text(json.dumps(report, indent=2))
