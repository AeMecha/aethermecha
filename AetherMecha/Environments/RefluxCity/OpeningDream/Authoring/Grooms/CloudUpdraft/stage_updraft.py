"""Give the lighting cut its own editable hair performance and render presets."""
from pathlib import Path
import sys
import unreal as u

directory = Path(__file__).resolve().parent
sys.path.insert(0, str(directory.parent / 'SmoothBreeze'))
import stage_breeze as breeze

base = breeze.B
previous = base + '/CinematicLighting'
target = base + '/CloudUpdraft'
render = Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudUpdraft')
render.mkdir(exist_ok=True)
assets = u.EditorAssetLibrary
assets.make_directory(target)
level = breeze.level
worlds = u.get_editor_subsystem(u.UnrealEditorSubsystem)
map_path = target + '/L_OpeningDream_CloudUpdraft'
sequence_path = target + '/LS_OpeningDream_CloudUpdraft'
assert level.load_level(previous + '/L_OpeningDream_CinematicLighting')
source = u.load_asset(previous + '/LS_OpeningDream_CinematicLighting')
world = worlds.get_editor_world()
labels = {}
for binding in source.get_bindings():
    if binding.get_parent().is_valid():
        continue
    objects = source.locate_bound_objects(binding, world)
    if len(objects)==1 and isinstance(objects[0], u.Actor):
        labels[binding.get_id().export_text()] = objects[0].get_actor_label()
if not assets.does_asset_exist(map_path):
    assert u.EditorLoadingAndSavingUtils.save_map(world, map_path)
assert level.load_level(map_path)
world = worlds.get_editor_world()
actors = {a.get_actor_label():a for a in breeze.actor_sys.get_all_level_actors()}
seq = u.load_asset(sequence_path) if assets.does_asset_exist(sequence_path) else assets.duplicate_asset(source.get_path_name(), sequence_path)
cuts = [s for t in seq.get_tracks() if isinstance(t, u.MovieSceneCameraCutTrack) for s in t.get_sections()]
for binding in list(seq.get_bindings()):
    if binding.get_parent().is_valid() or seq.locate_bound_objects(binding,world):
        continue
    label = labels[binding.get_id().export_text()]
    fresh = seq.add_possessable(actors[label])
    affected = [s for s in cuts if s.get_camera_binding_id().export_text() == seq.get_binding_id(binding).export_text()]
    binding.move_binding_contents(fresh)
    for cut in affected:
        cut.set_camera_binding_id(seq.get_binding_id(fresh))
    binding.remove()
actors['Opening Dream | master sequence'].set_sequence(seq)
assert level.save_current_level()
breeze.save(seq)
breeze.F = target
breeze.source = directory.parents[2] / 'Source/Grooms/Jay_CloudUpdraft.abc'
breeze.stage(map_path, [sequence_path])
world = worlds.get_editor_world()
actors = {a.get_actor_label():a for a in breeze.actor_sys.get_all_level_actors()}
seq = u.load_asset(sequence_path)
assert len(cuts)==20 and all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
hair = actors['Jay | cinematic strand groom'].get_component_by_class(u.GroomComponent)
cache = hair.get_editor_property('groom_cache')
assert cache.get_name()=='Jay_CloudUpdraft_guides_cache'
assert str(actors['Jay | cinematic strand groom'].get_attach_parent_socket_name())==breeze.bone
edit = u.LevelSequenceEditorBlueprintLibrary
assert edit.open_level_sequence(seq)
for frame in [1,287,288,289,400,481,576,577,1321,1804]:
    edit.set_current_time(frame)
    played = hair.get_editor_property('elapsed_time')
    expected = frame/24 % 12
    assert min(abs(played-expected),abs(abs(played-expected)-12)) < .005, (frame,played,expected)
edit.close_level_sequence()
for name,lo,hi in [('Open',0,696),('Veil',966,1080),('Return',1284,1440),('Farewell',1776,1848)]:
    path = target + '/MRQ_' + name
    cfg = u.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(previous+'/MRQ_Clouds',path)
    settings = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    settings.custom_start_frame = lo
    settings.custom_end_frame = hi
    settings.output_directory = u.DirectoryPath(str(render/'Master'))
    breeze.save(cfg)
print('CLOUD UPDRAFT READY',cache.get_path_name(),seq.get_path_name())
