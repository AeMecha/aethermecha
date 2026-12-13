from pathlib import Path
import bpy, bmesh, json, collections

D = Path(__file__).resolve().parent
pano = D.parents[1] / "Environments/RefluxCity/NightTransit/Panorama"


def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(path))
    obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.transform(obj.matrix_world)
    mesh.normal_update()
    shapes = collections.Counter()
    used = set()
    for v in mesh.verts:
        if v in used:
            continue
        stack = [v]
        used.add(v)
        vs = []
        while stack:
            q = stack.pop()
            vs.append(q)
            for edge in q.link_edges:
                b = edge.other_vert(q)
                if b not in used:
                    stack.append(b)
                    used.add(b)
        shapes[len(vs)] += 1
    area = sum(f.calc_area() for f in mesh.faces)
    aligned = sum(
        f.calc_area() for f in mesh.faces if max(map(abs, f.normal)) > 0.99996
    )
    glass = collections.Counter()
    for f in mesh.faces:
        slot = obj.material_slots[f.material_index].name
        if "glass" in slot.lower() or slot in ("Room", "Warm", "Smoke", "Pane"):
            glass[slot] += 1
    info = dict(
        vertices=len(mesh.verts),
        components=sum(shapes.values()),
        eight_vertex_islands=shapes[8],
        smallest_common_shapes=shapes.most_common(6),
        metric_dimensions=[round(d, 2) for d in obj.dimensions],
        axis_area_pct=round(100 * aligned / area, 2),
        UVs=len(obj.data.uv_layers),
        glazing_faces=glass,
    )
    print(path.stem, info)
    mesh.free()
    return info


data = {}
for name in [
    "CisternLeases",
    "PenstockArcade",
    "ReturnViaduct",
    "UpperCondenser",
    "TwinReturn",
    "C04_Retrofit",
    "C04_Wheel",
]:
    base = pano / "Authoring/Condenser04" if name.startswith("C04") else pano
    data[name] = inspect(base / "Source" / ("SM_" + name + ".fbx"))
(D / "Blender_inventory.json").write_text(json.dumps(data, indent=2))
