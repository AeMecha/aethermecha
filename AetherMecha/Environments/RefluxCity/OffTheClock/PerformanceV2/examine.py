from pathlib import Path
import bpy, numpy as np, json

root = Path(__file__).resolve().parent
report = {}
for who in ["Jay", "Ryder"]:
    bpy.ops.wm.open_mainfile(
        filepath=str(
            root.parents[1]
            / f"NightTransit/Panorama/Authoring/KiKi/SK_{who}_KiKi.blend"
        )
    )
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    bones = arm.data.bones
    stats = {
        "bones": len(bones),
        "constraints": sum(len(b.constraints) for b in arm.pose.bones),
        "weights": {},
    }
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        groups = {
            g.index: g.name
            for g in o.vertex_groups
            if any(
                p in g.name
                for p in [
                    "Head",
                    "Foot",
                    "Hand",
                    "Index",
                    "Middle",
                    "Ring",
                    "Little",
                    "Thumb",
                    "LowerArm",
                    "UpperLeg",
                    "LowerLeg",
                    "UpperArm",
                ]
            )
        }
        if not groups:
            continue
        influences = {}
        for v in o.data.vertices:
            for gr in v.groups:
                if gr.group in groups and gr.weight > 0.1:
                    influences[groups[gr.group]] = (
                        influences.get(groups[gr.group], 0) + 1
                    )
        if influences:
            stats["weights"][o.name] = influences
    print(
        who,
        stats["bones"],
        stats["constraints"],
        [(o, len(n)) for o, n in stats["weights"].items()][:13],
    )
    report[who] = stats
(root / "Skin.json").write_text(json.dumps(report, indent=1))
bpy.ops.wm.open_mainfile(
    filepath=str(root.parents[1] / "OpeningDream/Source/Jay_CloudPortrait.blend")
)
print(
    "crown",
    [
        (o.name, len(o.data.vertices))
        for o in bpy.context.scene.objects
        if "Covered crown" in o.name
    ],
)
