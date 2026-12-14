"""Measure the original Blender masters in rest space before changing them."""

import bpy, sys, json, collections
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
SOURCES = {
    "Ryder": ROOT / "Characters/Ryder/Ryder.blend",
    "Jay": HERE.parents[3]
    / "TheRuby/SensualPrime/Source/HandoffCast/Jay_Ruby_Flight_Bomber.blend",
}


def vec(v):
    return [round(float(x), 6) for x in v]


def audit(name):
    a = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    stats = {"armature": a.name, "bones": [b.name for b in a.data.bones], "objects": {}}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        d = o.data
        if not len(d.vertices):
            continue
        vs = np.array([o.matrix_world @ v.co for v in d.vertices])
        mat = [m.name for m in d.materials]
        groups = collections.Counter()
        for v in d.vertices:
            for g in v.groups:
                if g.weight > 0.01:
                    groups[o.vertex_groups[g.group].name] += g.weight
        row = dict(
            v=len(vs),
            p=len(d.polygons),
            type=dict(collections.Counter(len(f.vertices) for f in d.polygons)),
            m=mat,
            weights=dict(groups.most_common(8)),
            weightError=round(
                max(abs(sum(g.weight for g in v.groups) - 1) for v in d.vertices), 6
            ),
            keys=[k.name for k in d.shape_keys.key_blocks] if d.shape_keys else [],
            customNormal=d.has_custom_normals,
            mods=[m.type for m in o.modifiers],
            bounds=[vec(vs.min(0)), vec(vs.max(0))],
            UV=[l.name for l in d.uv_layers],
        )
        stats["objects"][o.name] = row
        if o.name == "Face" and __name__ == "__main__":
            Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Cast").mkdir(
                parents=True, exist_ok=True
            )
            np.savez(
                str(
                    Path(
                        "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Cast"
                    )
                    / ("face" + name + ".npz")
                ),
                vs=vs,
                tris=np.array(
                    [[*p.vertices, p.material_index] for p in d.loop_triangles]
                ),
                mat=mat,
            )
    print("AUDIT", name, len(stats["bones"]), len(stats["objects"]))
    return stats


if __name__ == "__main__":
    for name, path in SOURCES.items():
        bpy.ops.wm.open_mainfile(filepath=str(path))
        data = audit(name)
        (HERE / (name + "_source.json")).write_text(json.dumps(data, indent=1))
