from pathlib import Path
import bpy, json

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
parts = [o for o in scene.objects if o.type == 'MESH']
assert all(o.parent == arm and any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers)
           for o in parts)
assert all(
    max((g.weight for g in v.groups), default=0) > 0. for o in parts for v in o.data.vertices)
images = set()
for mat in {slot.material for o in parts for slot in o.material_slots}:
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            assert n.image.packed_file, (mat.name, n.image.name)
            images.add(n.image.name)
qa = dict(editable_mesh_parts=len(parts),
          vertices=sum(len(o.data.vertices) for o in parts),
          blender=bpy.app.version_string,
          packed_material_images=len(images),
          collections=[c.name for c in bpy.data.collections['Jay • editable parts'].children])
(root / 'Renders/Master_checks.json').write_text(json.dumps(qa, indent=2))
print('EDITABLE_MASTER_VERIFIED', qa)
