"""Make a separate playable cut ending on Lhaeira's return glance."""
import gzip,json
from pathlib import Path
import unreal as u
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
prior=base+'/PlatformDoors'
target=base+'/ForestFlow'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestFlow')
out.mkdir(exist_ok=True)
files=Path(__file__).resolve().parents[3]/'Source/Grooms'
E=u.EditorAssetLibrary
E.make_directory(target)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
tools=u.AssetToolsHelpers.get_asset_tools()
def save(a):assert E.save_loaded_asset(a,False),a.get_name()
assert levels.load_level(prior+'/L_OpeningDream_PlatformDoors')
world=worlds.get_editor_world()
source=u.load_asset(prior+'/LS_OpeningDream_PlatformDoors')
identities={}
for b in source.get_bindings():
    if b.get_parent().is_valid():continue
    obs=source.locate_bound_objects(b,world)
    if len(obs)==1 and isinstance(obs[0],u.Actor):identities[b.get_id().export_text()]=obs[0].get_name()
mp=target+'/L_OpeningDream_ForestFlow';sp=target+'/LS_OpeningDream_ForestFlow'
if not E.does_asset_exist(mp):assert u.EditorLoadingAndSavingUtils.save_map(world,mp)
assert levels.load_level(mp)
world=worlds.get_editor_world()
by_name={a.get_name():a for a in actors.get_all_level_actors()}
by_label={a.get_actor_label():a for a in by_name.values()}
seq=u.load_asset(sp) if E.does_asset_exist(sp) else E.duplicate_asset(source.get_path_name(),sp)
ct=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
    new=seq.add_possessable(by_name[identities[b.get_id().export_text()]])
    cuts=[s for s in ct.get_sections() if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(new)
    for s in cuts:s.set_camera_binding_id(seq.get_binding_id(new))
    b.remove()
for s in list(ct.get_sections()):
    if s.get_start_frame()>=1944:ct.remove_section(s)
for tr in list(seq.get_tracks()):
    if isinstance(tr,u.MovieSceneAudioTrack) and any('Alarm' in s.sound.get_name() for s in tr.get_sections()):seq.remove_track(tr)
# The original author stored display-frame numbers in the raw marker fields.
seq.delete_marked_frames()
for mark in source.get_marked_frames_from_sequence(u.MovieSceneTimeUnit.TICK_RESOLUTION):
    if mark.frame_number.value<1944:
        seq.add_marked_frame_to_sequence(mark,u.MovieSceneTimeUnit.DISPLAY_RATE)
end_mark=u.MovieSceneMarkedFrame();end_mark.frame_number=u.FrameNumber(1944);end_mark.label='End'
seq.add_marked_frame_to_sequence(end_mark,u.MovieSceneTimeUnit.DISPLAY_RATE)
seq.set_playback_end(1944)
actor=by_label['Surface vision | Lhaeira']
sk=actor.skeletal_mesh_component
char_binding=next(b for b in seq.get_bindings() if actor in seq.locate_bound_objects(b,world))
sec=next(tr for tr in char_binding.get_tracks() if isinstance(tr,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0]
path=target+'/A_Lhaeira_ForestFlow'
clip=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(base+'/Performance/A_Lhaeira_SurfaceGlimpse',path)
controller=clip.controller
with gzip.open(files/'Lhaeira_ForestLockMotion.json.gz','rt') as stream:tracks=json.load(stream)
controller.open_bracket('Smooth the secondary motion on the existing lock chains',False)
for n,keys in tracks.items():
    rows=[keys[0]]*24+keys
    assert controller.set_bone_track_keys(n,[u.Vector(*p[:3]) for p in rows],[u.Quat(*p[3:]) for p in rows],[u.Vector(1,1,1)]*len(rows),False),n
controller.close_bracket(False);save(clip)
params=sec.params;params.animation=clip;sec.params=params;sec.set_end_frame(1944)

groom_actor=by_label['Lhaeira | cinematic strand groom'];g=groom_actor.get_component_by_class(u.GroomComponent)
groom=g.get_editor_property('groom_asset')
cache_path=target+'/Lhaeira_ForestFollow_guides_cache'
if not E.does_asset_exist(cache_path):
    task=u.AssetImportTask();task.filename=str(files/'Lhaeira_ForestFollow.abc');task.destination_path=target
    task.automated=True;task.save=True;task.factory=u.HairStrandsFactory()
    opts=u.GroomCacheImportOptions();settings=opts.get_editor_property('import_settings')
    for k,val in dict(groom_asset=u.SoftObjectPath(groom.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.GUIDES,override_conversion_settings=True).items():settings.set_editor_property(k,val)
    cv=u.GroomConversionSettings();cv.set_editor_property('rotation',u.Vector());cv.set_editor_property('scale',u.Vector(1,1,1));settings.set_editor_property('conversion_settings',cv)
    opts.set_editor_property('import_settings',settings);task.options=opts;tools.import_asset_tasks([task])
cache=u.load_asset(cache_path);assert cache
settings=g.get_editor_property('simulation_settings');settings.set_editor_property('override_settings',True)
solver=settings.get_editor_property('solver_settings');solver.set_editor_property('enable_simulation',False)
settings.set_editor_property('solver_settings',solver);g.set_editor_property('simulation_settings',settings)
g.set_binding_asset(None)
bone='J_Bip_C_Head';ref=u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton)
head=u.AnimPoseExtensions.get_bone_pose(ref,bone,u.AnimPoseSpaces.WORLD)
snap=u.AttachmentRule.SNAP_TO_TARGET
groom_actor.attach_to_component(sk,bone,snap,snap,snap,False)
groom_actor.set_actor_relative_transform(u.MathLibrary.invert_transform(head),False,True)
g.set_groom_cache(cache)
def binding(obj):
    return next((b for b in seq.get_bindings() if obj in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(obj)
parent=binding(groom_actor);cb=binding(g);cb.set_parent(parent)
for tr in list(cb.get_tracks()):
    if isinstance(tr,u.MovieSceneGroomCacheTrack):cb.remove_track(tr)
tr=cb.add_track(u.MovieSceneGroomCacheTrack);tr.set_display_name('Forest breeze along the locks')
s=tr.add_section();params=s.get_editor_property('params');params.set_editor_property('groom_cache',cache);s.set_editor_property('params',params);s.set_range(1848,1944)
by_label['Opening Dream | master sequence'].set_sequence(seq)
assert len(ct.get_sections())==19 and max(s.get_end_frame() for s in ct.get_sections())==1944
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
save(seq);assert levels.save_current_level()
ed=u.LevelSequenceEditorBlueprintLibrary;assert ed.open_level_sequence(seq)
for f in [1848,1850,1872,1896,1918,1943]:
    ed.set_current_time(f);elapsed=g.get_editor_property('elapsed_time')
    assert abs(elapsed-(f-1848)/24)<.006,(f,elapsed)
ed.close_level_sequence()
cfgpath=target+'/MRQ_Forest'
cfg=u.load_asset(cfgpath) if E.does_asset_exist(cfgpath) else E.duplicate_asset(prior+'/MRQ_Reveal',cfgpath)
cfgout=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
cfgout.custom_start_frame=1848;cfgout.custom_end_frame=1944;cfgout.output_directory=u.DirectoryPath(str(out/'Master'))
save(cfg)
print('FOREST ENDING STAGED',seq.get_path_name(),len(tracks),'lock tracks, 19 cuts, 1944 frames')
