from pathlib import Path
import bpy, numpy as np, json

base = Path(__file__).resolve().parent
report = {}
for who in ["Jay", "Ryder"]:
    bpy.ops.wm.open_mainfile(
        filepath=str(
            base.parents[1]
            / f"NightTransit/Panorama/Authoring/KiKi/SK_{who}_KiKi.blend"
        )
    )
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    data = report[who] = {"bones": {}, "surfaces": {}, "geometry": {}}
    bones = arm.data.bones
    for b in bones:
        if any(
            x in b.name
            for x in [
                "R_Hand",
                "R_Thumb",
                "R_Index",
                "R_Middle",
                "R_Ring",
                "R_Little",
                "R_LowerArm",
            ]
        ):
            data["bones"][b.name[8:]] = [
                list(np.round(np.array(v) * 100, 3))
                for v in [b.head_local, b.tail_local]
            ] + [
                round(b.length * 100, 3),
                list(np.round(np.asarray(b.matrix_local.to_3x3()).T, 4).tolist()),
            ]
    pts = {}
    w = {}
    mats = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        labels = {
            g.index: g.name[8:]
            for g in o.vertex_groups
            if g.name in ["J_Bip_R_" + k for k in data["bones"]]
        }
        if not labels:
            continue
        for v in o.data.vertices:
            g = {
                labels[r.group]: r.weight
                for r in v.groups
                if r.group in labels and r.weight > 0.01
            }
            if not g:
                continue
            k = max(g, key=g.get)
            if k == "LowerArm":
                continue
            p = np.array(arm.matrix_world.inverted() @ o.matrix_world @ v.co) * 100
            pts.setdefault(k, []).append(p)
            w.setdefault(k, []).append(len(g))
            mats[v.index] = k
        for f in o.data.polygons:
            if f.vertices[0] in mats:
                name = o.material_slots[f.material_index].name
                s = data["surfaces"].setdefault(name, {})
                k = mats[f.vertices[0]]
                s[k] = s.get(k, 0) + 1
        mats = {}
    for k, l in pts.items():
        a = np.array(l)
        data["geometry"][k] = [
            len(l),
            round(float(np.mean(w[k])), 3),
            a.min(0).round(2).tolist(),
            a.max(0).round(2).tolist(),
        ]
    print(
        who,
        "JOINTS",
        [
            (k, v[:3])
            for k, v in data["bones"].items()
            if k
            not in ("Ring1", "Ring2", "Ring3", "Index1", "Index2", "Index3", "LowerArm")
        ],
    )
    print(
        "MESH",
        [
            (k, v)
            for k, v in data["geometry"].items()
            if k in ["Thumb3", "Hand", "Middle1", "Middle2", "Middle3"]
        ],
    )
    print("MATS", list(data["surfaces"]))
    print(
        "RYDER",
        [
            (o.name, [m.name for m in o.material_slots][:15])
            for o in bpy.context.scene.objects
            if o.type == "MESH"
        ][:10],
    )
(base / "Anatomy.json").write_text(json.dumps(report, indent=1, default=float))
