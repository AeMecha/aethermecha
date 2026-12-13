"""Extract convex support vertices of the production soles and articulated toe pads in cm."""

from pathlib import Path
import json
import bpy
import bmesh

here = Path(__file__).resolve().parent
source = (
    here.parents[1]
    / "Environments/RefluxCity/OpeningDream/Source/EX47E_Industrial/EX47E_Industrial.blend"
)
keys = ["FootPort", "FootStarboard", "Toe0", "Toe1", "Toe2"]
with bpy.data.libraries.load(str(source)) as (library, selected):
    assert set(keys) <= set(library.objects), [n for n in library.objects if "oe" in n]
    selected.objects = keys
result = {}
for obj in selected.objects:
    bpy.context.collection.objects.link(obj)
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    hull = bmesh.ops.convex_hull(bm, input=list(bm.verts))["geom"]
    verts = [v.co for v in hull if isinstance(v, bmesh.types.BMVert)]
    result[obj.name] = sorted(
        [round(v.x * 100, 5), round(-v.y * 100, 5), round(v.z * 100, 5)] for v in verts
    )
    print(obj.name, len(verts), min(v.z for v in verts))
    bm.free()
    ev.to_mesh_clear()
(here / "SupportHull.json").write_text(json.dumps(result, separators=(",", ":")))
