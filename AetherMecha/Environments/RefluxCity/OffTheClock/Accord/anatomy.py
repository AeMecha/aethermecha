from pathlib import Path
import bpy, numpy as np

raw = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Accord")
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
names = [b.name for b in arm.data.bones]
for i, o in enumerate(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    xyz = np.array([o.matrix_world @ v.co for v in o.data.vertices]) * [100, -100, 100]
    weights = np.zeros((len(xyz), len(names)), np.float32)
    for v in o.data.vertices:
        for g in v.groups:
            k = o.vertex_groups[g.group].name
            if k in names:
                weights[v.index, names.index(k)] = g.weight
    o.data.calc_loop_triangles()
    tri = np.array([list(p.vertices) for p in o.data.loop_triangles])
    group = np.array([p.material_index for p in o.data.loop_triangles])
    uv = np.zeros((len(xyz), 2))
    if o.data.uv_layers.active:
        for l in o.data.loops:
            uv[l.vertex_index] = o.data.uv_layers.active.data[l.index].uv
    np.savez(
        raw / (o.name + ".npz"),
        xyz=xyz,
        w=weights,
        tri=tri,
        group=group,
        uv=uv,
        names=names,
    )
    if "armholes" in o.name or o.name == "Body":
        print(
            o.name,
            np.round(xyz.min(0), 2),
            np.round(xyz.max(0), 2),
            weights.sum(1).min(),
            weights.sum(1).max(),
            [
                (names[k], round(weights[:, k].sum()))
                for k in np.where(weights.sum(0) > 10)[0]
            ],
        )
