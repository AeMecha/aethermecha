"""Reload the saved Unreal packages, check every material and exercise facial controls."""
import unreal as u, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dst = '/Game/AetherMecha/Characters/Lhaeira'
E = u.EditorAssetLibrary
L = u.MaterialEditingLibrary
mesh = E.load_asset(dst + '/SK_Lhaeira')
sk = mesh.get_editor_property('skeleton')
assert sk and sk.get_path_name().startswith(dst + '/')
desc = json.loads((root / 'Textures/Materials.json').read_text())
slots = mesh.get_editor_property('materials')
checks = {}
for slot in slots:
    name = str(slot.get_editor_property('material_slot_name')).removeprefix('LH_')
    d = desc[name]
    mi = slot.get_editor_property('material_interface')
    assert mi.get_name() == 'MI_LH_' + name
    for label, key in [('Metallic', 'metal'), ('Roughness', 'rough')]:
        v = L.get_material_instance_scalar_parameter_value(mi, label)
        assert abs(v - d[key]) < .002, (name, key, v)
    if d.get('fill'):
        assert abs(L.get_material_instance_vector_parameter_value(mi, 'ReflectionFill').r -
                   d['fill'][0]) < .001
    if d['texture']:
        assert L.get_material_instance_texture_parameter_value(
            mi, 'Surface').get_name() == 'T_LH_' + d['texture']
    if d['em']:
        assert abs(L.get_material_instance_scalar_parameter_value(mi, 'VeinIntensity') - .13) < .001
        assert L.get_material_instance_texture_parameter_value(mi,
                                                               'Veins').get_name() == 'T_LH_' + d['em']
    checks[name] = mi.get_name()
names = list(mesh.get_all_morph_target_names())
sub = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
actor = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SkeletalMeshActor,
                                                                              u.Vector(0, 0, 0),
                                                                              transient=True)
comp = actor.skeletal_mesh_component
comp.set_skeletal_mesh_asset(mesh)
bones = [str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())]
assert all(x in bones for x in ('J_Bip_C_Head', 'LH_Lock_Back_4', 'LH_Mantle_L_2', 'J_Bip_L_Index3',
                                'J_Adj_R_FaceEye'))
for suffix in ('Fcl_EYE_Close', 'Fcl_MTH_A', 'Fcl_MTH_I', 'Fcl_MTH_U', 'Fcl_MTH_E', 'Fcl_MTH_O'):
    name = next(x for x in names if x.endswith(suffix))
    comp.set_morph_target(name, .63)
    assert abs(comp.get_morph_target(name) - .63) < .001
    comp.set_morph_target(name, 0)
origin, extent = actor.get_actor_bounds(False)
height = 2 * extent.z
assert 145 < height < 185, height
qa = {
    'skeletal_mesh': mesh.get_path_name(),
    'skeleton': sk.get_path_name(),
    'bones': len(bones),
    'morph_targets': len(names),
    'morph_names': names,
    'lod0_vertices': sub.get_num_verts(mesh, 0),
    'lod0_sections': sub.get_num_sections(mesh, 0),
    'height_cm': round(height, 2),
    'material_instances': checks
}
(root / 'Renders/Unreal_checks.json').write_text(json.dumps(qa, indent=2))
print('LH_UNREAL_VERIFIED', qa)
