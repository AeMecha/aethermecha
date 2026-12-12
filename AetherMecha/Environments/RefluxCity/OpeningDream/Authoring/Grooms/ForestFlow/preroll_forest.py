"""Start the forest camera early so exposure and temporal samples are clean on the cut."""
import unreal as u
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestFlow'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level(base+'/L_OpeningDream_ForestFlow')
E=u.EditorAssetLibrary
path=base+'/LS_ForestFlow_Render'
seq=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(base+'/LS_OpeningDream_ForestFlow',path)
track=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
forest=next(s for s in track.get_sections() if s.get_end_frame()==1944)
for s in list(track.get_sections()):
    if s!=forest:track.remove_section(s)
forest.set_start_frame(1808)
seq.set_playback_start(1808)
assert E.save_loaded_asset(seq,False)
cfg=u.load_asset(base+'/MRQ_Forest')
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.custom_start_frame=1828;o.custom_end_frame=1944
o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestFlow/ForestWarm')
assert E.save_loaded_asset(cfg,False)
print('FOREST PREROLL READY')
