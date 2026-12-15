import bpy, json, collections
from pathlib import Path

here = Path(__file__).resolve().parent
data = {}
for o in bpy.context.scene.objects:
    if o.type == "ARMATURE":
        data["bones"] = {
            b.name: [
                list(b.head_local),
                list(b.tail_local),
                b.parent.name if b.parent else "-",
            ]
            for b in o.data.bones
        }
    if o.type != "MESH":
        continue
    m = o.data
    data[o.name] = dict(
        v=len(m.vertices),
        poly=len(m.polygons),
        slots=[s.name for s in o.material_slots],
        mod=[md.type for md in o.modifiers],
        keys=len(m.shape_keys.key_blocks) if m.shape_keys else 0,
        weights=dict(collections.Counter(len(v.groups) for v in m.vertices)),
        transform=[list(x) for x in o.matrix_world],
    )
(here / "Blender.json").write_text(json.dumps(data, indent=1) + "\n")
