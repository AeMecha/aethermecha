"""Create the playable cut and an isolated forest preroll for the movie render."""
from pathlib import Path
import gzip,json,time
import unreal as u

base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
prior=base+'/ForestFlow'
target=base+'/ForestBreeze'
files=Path(__file__).resolve().parents[3]/'Source/Grooms'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestBreeze')
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
def world():return worlds.get_editor_world()
def save(asset):assert E.save_loaded_asset(asset,False),asset.get_path_name()
def copy(path,new):
    return u.load_asset(new) if E.does_asset_exist(new) else E.duplicate_asset(path,new)
def cuts(seq):return next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
E.make_directory(target)
assert level.load_level(prior+'/L_OpeningDream_ForestFlow')
previous=u.load_asset(prior+'/LS_OpeningDream_ForestFlow')
identities={}
for b in previous.get_bindings():
    if b.get_parent().is_valid():continue
    obs=previous.locate_bound_objects(b,world())
    if len(obs)==1 and isinstance(obs[0],u.Actor):identities[b.get_id().export_text()]=obs[0].get_name()
map_path=target+'/L_OpeningDream_ForestBreeze'
if not E.does_asset_exist(map_path):assert u.EditorLoadingAndSavingUtils.save_map(world(),map_path)
assert level.load_level(map_path)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by_name={a.get_name():a for a in actors}
by_label={a.get_actor_label():a for a in actors}
seq=copy(previous.get_path_name(),target+'/LS_OpeningDream_ForestBreeze')
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world()):continue
    replacement=seq.add_possessable(by_name[identities[b.get_id().export_text()]])
    attached=[s for s in cuts(seq).get_sections() if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(replacement)
    for s in attached:s.set_camera_binding_id(seq.get_binding_id(replacement))
    b.remove()
actor=by_label['Surface vision | Lhaeira']
def binding(obj):return next(b for b in seq.get_bindings() if obj in seq.locate_bound_objects(b,world()))
body=next(tr for tr in binding(actor).get_tracks() if isinstance(tr,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0]
clip=copy(body.params.animation.get_path_name(),target+'/A_Lhaeira_ForestBreeze')
with gzip.open(files/'Lhaeira_BreezeLocks.json.gz','rt') as f:tracks=json.load(f)
assert len(tracks)==20 and all(len(rows)==129 for rows in tracks.values())
ctrl=clip.controller;ctrl.open_bracket('Roll the breeze down the five hair chains',False)
for n,rows in tracks.items():
    assert ctrl.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],[u.Vector(1,1,1)]*len(rows),False)
ctrl.close_bracket(False);save(clip)
p=body.params;p.animation=clip;body.params=p
ga=by_label['Lhaeira | cinematic strand groom']
g=ga.get_component_by_class(u.GroomComponent)
assert str(ga.get_attach_parent_socket_name())=='J_Bip_C_Head'
cache_path=target+'/Lhaeira_RollingBreeze_strands_cache'
if not E.does_asset_exist(cache_path):
    task=u.AssetImportTask();task.filename=str(files/'Lhaeira_RollingBreeze.abc');task.destination_path=target
    task.automated=True;task.save=True;task.factory=u.HairStrandsFactory()
    opts=u.GroomCacheImportOptions();settings=opts.get_editor_property('import_settings')
    groom=g.get_editor_property('groom_asset')
    for k,v in dict(groom_asset=u.SoftObjectPath(groom.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True).items():
        settings.set_editor_property(k,v)
    cv=u.GroomConversionSettings();cv.set_editor_property('rotation',u.Vector());cv.set_editor_property('scale',u.Vector(1,1,1))
    settings.set_editor_property('conversion_settings',cv);opts.set_editor_property('import_settings',settings);task.options=opts
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
cache=u.load_asset(cache_path);assert cache,cache_path
g.set_groom_cache(cache)
tr=next(tr for tr in binding(g).get_tracks() if isinstance(tr,u.MovieSceneGroomCacheTrack))
tr.set_display_name('Rolling forest breeze')
sec=tr.get_sections()[0];p=sec.get_editor_property('params');p.set_editor_property('groom_cache',cache);sec.set_editor_property('params',p)
sec.set_range(1816,1956)
by_label['Opening Dream | master sequence'].set_sequence(seq)
assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
timeline=sorted((s.get_start_frame(),s.get_end_frame()) for s in cuts(seq).get_sections())
assert len(timeline)==19 and timeline[-1]==(1848,1944) and seq.get_playback_end()==1944
save(seq);assert level.save_current_level()
ed=u.LevelSequenceEditorBlueprintLibrary
assert ed.open_level_sequence(seq)
for frame in [1828,1848,1872,1896,1920,1943]:
    ed.set_current_time(frame)
    for attempt in range(100):
        elapsed=g.get_editor_property('elapsed_time')
        if abs(elapsed-(frame-1816)/24)<.007:break
        time.sleep(.01)
    assert abs(elapsed-(frame-1816)/24)<.007,(frame,elapsed)
ed.close_level_sequence()
render=copy(seq.get_path_name(),target+'/LS_ForestBreeze_Render')
ct=cuts(render);forest=next(s for s in ct.get_sections() if s.get_end_frame()==1944)
for s in list(ct.get_sections()):
    if s!=forest:ct.remove_section(s)
forest.set_start_frame(1808);render.set_playback_start(1808);save(render)
cfg=copy(prior+'/MRQ_Forest',target+'/MRQ_Forest')
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.custom_start_frame=1828;o.custom_end_frame=1944;o.output_directory=u.DirectoryPath(str(out/'ForestWarm'));save(cfg)
print('FOREST BREEZE READY',seq.get_path_name(),cache.get_path_name())
