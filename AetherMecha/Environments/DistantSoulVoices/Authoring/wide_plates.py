"""Open the sides of the approved cameras for the solo edit, retaining their vertical framing."""
import unreal as u
from pathlib import Path

assets=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
base='/Game/AetherMecha/Cinematics/DistantSoul/Counterpoint'
output=base.rsplit('/',1)[0]+'/Voices'
render=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul/Voices/Plates')
assets.make_directory(output)
def copy(name):
    destination=output+'/'+name
    return assets.load_asset(destination) if assets.does_asset_exist(destination) else assets.duplicate_asset(base+'/'+name,destination)
for location in ('Tunnel','Forest'):
    map_name = 'L_DistantSoul_' + location
    if not assets.does_asset_exist(output + '/' + map_name):
        assert levels.load_level(base + '/' + map_name)
        assert u.EditorLoadingAndSavingUtils.save_map(worlds.get_editor_world(), output + '/' + map_name)
    assert levels.load_level(output + '/' + map_name)
    world=worlds.get_editor_world()
    actors = {a.get_actor_label(): a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
    sequence=copy('LS_DistantSoul_'+location)
    rig=copy('LS_DistantSoul_'+location+'Environment')
    for seq in (rig, sequence):
        for binding in list(seq.get_bindings()):
            if binding.get_parent().is_valid() or seq.locate_bound_objects(binding, world):
                continue
            name = str(binding.get_name())
            local = seq.add_possessable(actors[name])
            binding.move_binding_contents(local)
            binding.remove()
        missing=[str(b.get_name()) for b in seq.get_bindings() if not seq.locate_bound_objects(b,world)]
        assert not missing, missing
    bindings={str(b.get_name()): b for b in sequence.get_bindings()}
    for track in sequence.get_tracks():
        if isinstance(track,u.MovieSceneSubTrack):
            track.get_sections()[0].set_sequence(rig)
        elif isinstance(track,u.MovieSceneCameraCutTrack):
            for index,cut in enumerate(sorted(track.get_sections(),key=lambda section:section.get_start_frame())):
                prefix = f'{location} {index+1:02d} |'
                camera=next(b for name,b in bindings.items() if name.startswith(prefix))
                cut.set_camera_binding_id(sequence.get_binding_id(camera))
    actors['Distant Soul | '+location].set_sequence(sequence)
    assert assets.save_loaded_asset(rig,False)
    assert levels.save_current_level()
    cameras=0
    for binding in sequence.get_bindings():
        objects=sequence.locate_bound_objects(binding,world)
        assert objects,str(binding.get_name())
        if not isinstance(objects[0],u.CineCameraComponent):
            continue
        name='Filmback.SensorWidth'
        track=next((track for track in binding.get_tracks() if isinstance(track,u.MovieSceneFloatTrack) and str(track.get_property_path())==name),None)
        if track is None:
            track=binding.add_track(u.MovieSceneFloatTrack)
            track.set_property_name_and_path('SensorWidth',name)
        if not track.get_sections():
            section=track.add_section()
        else:
            section=track.get_sections()[0]
        section.set_range(sequence.get_playback_start(),sequence.get_playback_end())
        height=objects[0].filmback.sensor_height
        section.get_all_channels()[0].set_default(height*(2560/1080))
        cameras+=1
    assert cameras==len(next(t for t in sequence.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections())
    assert assets.save_loaded_asset(sequence,False)
    preset=copy('MRQ_DistantSoul_'+location)
    setting=preset.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
    setting.output_resolution=u.IntPoint(2560,1080)
    setting.output_directory=u.DirectoryPath(str(render/location))
    assert assets.save_loaded_asset(preset,False)
    print('WIDE_CAMERAS',location,cameras,flush=True)
