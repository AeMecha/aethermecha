"""Verify the saved level, camera coverage, original track and evaluated animation."""
from pathlib import Path
import json, unreal as u

D = Path(__file__).resolve().parents[1]
B = '/Game/AetherMecha/Environments/Nightwood'
P = B + '/Performance'
E = u.EditorAssetLibrary
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(B + '/L_Nightwood')
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
singers = [x for x in actors if x.get_actor_label() == 'Lhaeira | forest song']
assert len(singers) == 1
starts = [actor for actor in actors if isinstance(actor, u.PlayerStart)]
assert len(starts) == 1
assert starts[0].get_distance_to(singers[0]) > 3000
players = [actor for actor in actors if isinstance(actor, u.LevelSequenceActor)]
assert len(players) == 1
assert players[0].playback_settings.auto_play and players[0].playback_settings.hide_player
seq = E.load_asset(P + '/LS_TheDoorBeneathTheNight')
anim = E.load_asset(P + '/A_Lhaeira_DoorBeneathTheNight')
audio = E.load_asset(P + '/SW_TheDoorBeneathTheNight')
assert players[0].get_sequence() == seq
mote_count = 0
for binding in seq.get_bindings():
    if not str(binding.get_display_name()).startswith('Amber spore '):
        continue
    sections = binding.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()
    channels = sections[0].get_all_channels()
    assert all(0 < channel.get_default() < .10 for channel in channels[6:9])
    mote_count += 1
assert mote_count == 132
roots = [actor for actor in actors if str(actor.get_folder_path()) == 'Forest/Nanobot vines']
assert len(roots) > 15
banks = [a for a in actors if isinstance(a, u.LocalFogVolume)]
assert len(banks) == 23
assert all(
    a.get_component_by_class(u.LocalFogVolumeComponent).get_editor_property('radial_fog_extinction')
    > .25 for a in banks)
canopy = [a for a in actors if str(a.get_folder_path()) in ('Forest/Old growth', 'Forest/Tree line', 'Forest/Understory trees')]
assert all(a.static_mesh_component.static_mesh.get_name().startswith('SM_Glade') for a in canopy)
assert sum(a.static_mesh_component.static_mesh.get_name() == 'SM_GladeBroadleaf' for a in canopy) == 12
floor_mist = next(a for a in actors if a.get_actor_label() == 'Violet shroud | forest bed')
assert u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(floor_mist.static_mesh_component.get_material(0), 'ForestBed') == 1
for name in ('Ferns', 'FirSpray', 'GladeBark', 'GladeJade', 'IslandLeaf'):
    instance = E.load_asset(B + '/Materials/MI_NW_' + name)
    assert u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(instance, 'Strength') > 1.
    if name != 'GladeBark':
        assert instance.parent.get_editor_property('blend_mode') == u.BlendMode.BLEND_MASKED
performer = singers[0]
veils = [a for a in actors if str(a.get_folder_path()) == 'Forest/Passing violet fog']
assert len(veils) == 2
assert all(a.static_mesh_component.get_material(0).get_name() == 'MI_NW_SingerMist' for a in veils)
veil_tracks = [
    binding.find_tracks_by_type(u.MovieScene3DTransformTrack) for binding in seq.get_bindings()
    if str(binding.get_display_name()).startswith('Violet veil |')
]
assert len(veil_tracks) == 2
for tracks in veil_tracks:
    scale_keys = tracks[0].get_sections()[0].get_all_channels()[6].get_keys()
    values = [key.get_value() for key in scale_keys]
    assert min(values) < .015 and max(values) > 3.0 and len(values) > 1000
woodland_banks = [a for a in actors if str(a.get_folder_path()) == 'Forest/Wind through the trees']
assert len(woodland_banks) == 20
centers = [a.get_actor_location() for a in woodland_banks]
assert all(
    any(p.x * sx > 800 and p.y * sy > 800 for p in centers) for sx in (-1, 1) for sy in (-1, 1))
assert any(p.z > 410 for p in centers) and any(p.z < 100 for p in centers)
for material in {a.static_mesh_component.get_material(0) for a in woodland_banks + veils}:
    color = u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(
        material, 'MistColor')
    assert color.b > color.r > color.g * 2
materials = performer.skeletal_mesh_component.get_materials()
canines = next(m for m in materials if m.get_name() == 'MI_NW_LhaeiraDentalSilver')
assert u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(canines, 'ReflectionFill').r >= 1.
eyes = next(m for m in materials if m.get_name() == 'MI_NW_LhaeiraIris')
assert u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(eyes,
                                                                             'IrisIntensity') > 5
for name in ('Face', 'Body'):
    skin = next(m for m in materials if m.get_name() == 'MI_NW_Lhaeira' + name)
    assert u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(
        skin, 'VeinIntensity') > 10
assert len([a for a in actors if str(a.get_folder_path()) == 'Performance/Foot contact']) == 2
end = seq.get_playback_end()
cuts = sorted([(s.get_start_frame(), s.get_end_frame())
               for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)
               for s in tr.get_sections()])
assert cuts[0][0] == 0 and cuts[-1][1] == end and all(a[1] == b[0] for a, b in zip(cuts, cuts[1:]))
assert len(cuts) == 36
# Catch Euler wraparound before sending the movie to the renderer.
max_pan = 0.
for take in seq.get_bindings():
    if not str(take.get_display_name()).startswith('Take '):
        continue
    section = take.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0]
    yaw = section.get_all_channels()[5].get_keys()
    for a,b in zip(yaw,yaw[1:]):
        seconds = (b.get_time().frame_number.value-a.get_time().frame_number.value)/24.
        speed = abs(b.get_value()-a.get_value())/seconds
        max_pan = max(max_pan,speed)
        assert speed < 20., (take.get_display_name(),speed)
waters = [a for a in actors if a.get_actor_label() == 'Stillwater | rippled surface']
assert len(waters) == 1 and waters[0].static_mesh_component.get_material(0).get_name() == 'M_NW_PondWater'
growth = next(a for a in actors if a.get_actor_label() == 'Stillwater | emergent neon vines')
origin,extent = growth.get_actor_bounds(False)
water_z = waters[0].get_actor_bounds(False)[0].z
assert origin.z-extent.z < water_z-5. and origin.z+extent.z > water_z+90.
assert any(str(b.get_display_name()).endswith('| stillwater') for b in seq.get_bindings())
focus_tracks = [
    t for binding in seq.get_bindings() for t in binding.find_tracks_by_type(u.MovieSceneFloatTrack)
    if str(t.get_property_path()) == 'FocusSettings.ManualFocusDistance'
]
assert len(focus_tracks) == len(cuts)
for track in focus_tracks:
    assert len(track.get_sections()[0].get_all_channels()[0].get_keys()) == 17
assert seq.find_tracks_by_type(u.MovieSceneAudioTrack)[0].get_sections()[0].get_sound() == audio
assert abs(audio.duration - 353.16) < .1 and abs(anim.get_play_length() - audio.duration) < 1 / 24
names = singers[0].skeletal_mesh_component.get_skeletal_mesh_asset().get_all_morph_target_names()
morphs = {}
lib = u.AnimationLibrary
for suffix in ['Fcl_MTH_A', 'Fcl_MTH_I', 'Fcl_MTH_U', 'Fcl_MTH_E', 'Fcl_MTH_O', 'Fcl_EYE_Close']:
    key = next(k for k in names if k.endswith(suffix))
    t, v = lib.get_float_keys(anim, key)
    morphs[suffix] = {'max': round(max(v), 3), 'keys': len(v)}
    assert max(v) > .20 and len(v) > 90
snap = []
opt = u.AnimPoseEvaluationOptions()
lib = u.AnimPoseExtensions
for t in [0, 13.2, 20, 29.2, 42.5, 78.4, 106, 153, 230, 286, 343.8]:
    pose = lib.get_anim_pose_at_time(anim, t, opt)
    row = {}
    for k in ['J_Bip_C_Head', 'J_Bip_L_Hand', 'J_Bip_R_Hand', 'J_Bip_L_Foot', 'J_Bip_R_Foot']:
        v = lib.get_bone_pose(pose, k, u.AnimPoseSpaces.WORLD).translation
        row[k] = [round(v.x, 2), round(v.y, 2), round(v.z, 2)]
    snap.append([t, row])
print('EVALUATED', snap[:2])
assert all(110 < r['J_Bip_C_Head'][2] < 170 for _, r in snap)
# Evaluate the compressed Unreal animation at every rendered time against the
# imported boot geometry. The radial center of the terrain is at constant height.
contacts = json.loads((D / 'Source/boot_contacts.json').read_text())['local_vertices']
floor = next(a for a in actors
             if a.get_actor_label() == 'Loam and fallen leaves').get_actor_location().z
min_gap, max_gap = 100., -100.
for frame in range(end):
    pose = lib.get_anim_pose_at_time(anim, frame / 24., opt)
    support = 100.
    for name, vertices in contacts.items():
        bone = lib.get_bone_pose(pose, name, u.AnimPoseSpaces.WORLD)
        q = bone.rotation
        # Last row of the rotation matrix projects centimetre offsets onto world Z.
        a, b, c = 2 * (q.x * q.z - q.w * q.y), 2 * (q.y * q.z +
                                                    q.w * q.x), 1 - 2 * (q.x * q.x + q.y * q.y)
        z = bone.translation.z + min(a * x + b * y + c * z for x, y, z in vertices)
        support = min(support, z + performer.get_actor_location().z - floor)
    min_gap, max_gap = min(min_gap, support), max(max_gap, support)
print('SOLE_CONTACT', end, min_gap, max_gap)
assert -1.5 < min_gap and max_gap < .30, (min_gap, max_gap)
result = {
    'level': B + '/L_Nightwood',
    'sequence': seq.get_path_name(),
    'seconds': audio.duration,
    'frames': end,
    'shots': len(cuts),
    'max_camera_yaw_degrees_per_second': max_pan,
    'pond_water_height_cm': water_z,
    'support_gap_cm': [min_gap, max_gap],
    'vines': len(roots),
    'animated_embers': mote_count,
    'passing_fog_layers': len(veils),
    'terrain_following_shroud': floor_mist.get_actor_label(),
    'wind_animated_trees': len(canopy),
    'woodland_drift_banks': len(woodland_banks),
    'background_haze_banks': len(banks),
    'morphs': morphs,
    'poses': snap
}
(D / 'Source/verified.json').write_text(json.dumps(result, indent=2))
print('SCENE_CHECKED')
