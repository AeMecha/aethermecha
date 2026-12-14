"""Blender, export sparse reference weights for repeatable posed surface probes."""

from pathlib import Path
import bpy, numpy as np

root = Path(__file__).resolve().parent
for who in ["Jay", "Ryder"]:
    bpy.ops.wm.open_mainfile(
        filepath=str(
            root.parents[1]
            / f"NightTransit/Panorama/Authoring/KiKi/SK_{who}_KiKi.blend"
        )
    )
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    for side in "LR":
        prefix = "J_Bip_" + side + "_"
        bones = [
            b.name
            for b in arm.data.bones
            if b.name.startswith(prefix)
            and b.name[8:].startswith(
                ("Hand", "Thumb", "Index", "Middle", "Ring", "Little", "LowerArm")
            )
            and not b.name.endswith("_end")
        ]
        verts = []
        for o in bpy.context.scene.objects:
            if o.type != "MESH" or not any(
                s.name.endswith("_Skin") for s in o.material_slots
            ):
                continue
            groups = {
                g.index: bones.index(g.name) for g in o.vertex_groups if g.name in bones
            }
            toarm = arm.matrix_world.inverted() @ o.matrix_world
            for v in o.data.vertices:
                w = np.zeros(len(bones))
                for r in v.groups:
                    if r.group in groups:
                        w[groups[r.group]] = r.weight
                if sum(w) < 0.99 or w[bones.index(prefix + "LowerArm")] > 0.98:
                    continue
                verts.append(
                    np.r_[np.array(toarm @ v.co) * [100, -100, 100], w / w.sum()]
                )
        print(who, side, len(verts))
        np.savez_compressed(
            root / f"{who}_{side}.npz", data=np.stack(verts), bones=bones
        )
