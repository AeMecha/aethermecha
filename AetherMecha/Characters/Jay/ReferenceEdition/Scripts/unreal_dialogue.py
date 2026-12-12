"""Import the matching body performance and bind the screen test to the native face controls."""
from pathlib import Path
import json
import unreal as u

root = Path(__file__).resolve().parents[1]
base = '/Game/AetherMecha/Characters/Jay/ReferenceEdition'
E = u.EditorAssetLibrary
mesh = E.load_asset(base + '/SK_Jay_Reference')
sk = mesh.get_editor_property('skeleton')
lib = u.AnimationLibrary
u.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
ui = u.FbxImportUI()
for k, v in dict(automated_import_should_detect_type=False,
                 mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,
                 import_mesh=False,
                 import_animations=True,
                 import_as_skeletal=True,
                 import_materials=False,
                 import_textures=False,
                 skeleton=sk).items():
    ui.set_editor_property(k, v)
ui.anim_sequence_import_data.set_editor_property('use_default_sample_rate', False)
ui.anim_sequence_import_data.set_editor_property('custom_sample_rate', 24)
task = u.AssetImportTask()
task.filename = str(root / 'Exports/A_Jay_Reference_Scene01.fbx')
task.destination_path = base
task.destination_name = 'A_Jay_Reference_Scene01'
task.options = ui
task.automated = True
task.replace_existing = True
task.save = True
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
anim = E.load_asset(base + '/A_Jay_Reference_Scene01')
assert isinstance(
    anim, u.AnimSequence) and anim.get_editor_property('skeleton') == sk, task.imported_object_paths
data = json.loads((root / 'Exports/Scene01_faces.json').read_text())
keys = list(mesh.get_all_morph_target_names())
c = anim.controller
reference = u.AnimPoseExtensions.get_anim_pose_at_time(anim, 0, u.AnimPoseEvaluationOptions())
root_bind = u.AnimPoseExtensions.get_ref_bone_pose(reference, 'Root', u.AnimPoseSpaces.LOCAL)
c.open_bracket('Scene 01 voice and blinks', False)
# Blender's animation-only FBX normalizes the stationary root scale, whereas the
# paired skeletal FBX stores its metre-to-centimetre basis on the root bone.
assert c.set_bone_track_keys('Root', [root_bind.translation], [root_bind.rotation],
                             [root_bind.scale3d], False)
for key, values in data['curves'].items():
    suffix = key[key.index('Fcl_'):]
    name = next(n for n in keys if n.endswith(suffix))
    sk.add_curve_meta_data(name)
    sk.set_curve_meta_data_morph_target(name, True)
    ident = u.AnimationCurveIdentifier()
    ident.set_curve_identifier(name, u.RawCurveTrackTypes.RCT_FLOAT)
    if not lib.does_curve_exist(anim, name, u.RawCurveTrackTypes.RCT_FLOAT):
        assert c.add_curve(ident, 4, False)
    rich = [
        u.RichCurveKey(time=i / data['fps'], value=v, interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)
        for i, v in enumerate(values)
    ]
    assert c.set_curve_keys(ident, rich, False)
c.close_bracket(False)
assert E.save_loaded_asset(anim, False) and E.save_loaded_asset(sk, False)
assert abs(anim.get_play_length() - 13.21) < .06
poses = []
for t in [0., 1.4, 3., 6.8, 10., 13.]:
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(anim, t, u.AnimPoseEvaluationOptions())
    bones = {}
    for n in ['J_Bip_C_Head', 'J_Bip_L_Hand', 'J_Bip_R_Hand', 'J_Bip_L_Foot']:
        tr = u.AnimPoseExtensions.get_bone_pose(pose, n, u.AnimPoseSpaces.WORLD)
        p = tr.translation
        bones[n] = [
            round(k, 3)
            for k in [p.x, p.y, p.z, tr.rotation.x, tr.rotation.y, tr.rotation.z, tr.rotation.w]
        ]
    assert 140 < bones['J_Bip_C_Head'][2] < 169 and 67 < bones['J_Bip_L_Hand'][2] < 104, bones
    poses.append(bones)
assert poses[0]['J_Bip_C_Head'][3:] != poses[2]['J_Bip_C_Head'][3:]
for k, values in data['curves'].items():
    name = next(n for n in keys if n.endswith(k[k.index('Fcl_'):]))
    times, imported = lib.get_float_keys(anim, name)
    assert len(imported) == len(values) and max(abs(x - y)
                                                for x, y in zip(imported, values)) < .0001
(root / 'Renders/Unreal_dialogue.json').write_text(
    json.dumps(dict(animation=anim.get_path_name(),
                    seconds=anim.get_play_length(),
                    pose_samples=poses),
               indent=2))
print('JAY_NATIVE_DIALOGUE_OK', anim.get_play_length(), poses[0])
