"""Read the rigid shoe contact surfaces directly from Unreal's imported LOD 0."""
from pathlib import Path
import json
import unreal as u

source = Path(__file__).resolve().parents[1] / 'Source'
mesh = u.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
dynamic = u.DynamicMesh()
_, outcome = u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(
    mesh, dynamic, u.GeometryScriptCopyMeshFromAssetOptions(), u.GeometryScriptMeshReadLOD())
assert outcome == u.GeometryScriptOutcomePins.SUCCESS
bone_names = {b.index: str(b.name) for b in dynamic.get_all_bones_info()[1]}
positions = u.GeometryScript_List.convert_vector_list_to_array(
    dynamic.get_all_vertex_positions(False)[1])
soles = {f'J_Bip_{side}_Foot': [] for side in ('L', 'R')}
for i, p in enumerate(positions):
    if p.z > 7:
        continue
    _, weights, valid = dynamic.get_vertex_bone_weights(i)
    if not valid:
        continue
    for weight in weights:
        bone = bone_names[weight.bone_index]
        if bone in soles and weight.weight > .995:
            soles[bone].append([round(v, 5) for v in (p.x, p.y, p.z)])
for name, verts in soles.items():
    assert len(verts) > 100
    print('BOOT', name, len(verts), min(v[2] for v in verts), max(v[2] for v in verts))
(source / 'boot_soles.json').write_text(json.dumps(soles, separators=(',', ':')))
