"""Create the playable cut and an isolated forest preroll for the movie render."""
from pathlib import Path
import gzip,json,time
import unreal as u

base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
prior=base+'/ForestSilk'
target=base+'/ForestDrift'
files=Path(__file__).resolve().parents[3]/'Source/Grooms'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestDrift')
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
assert level.load_level(prior+'/L_OpeningDream_ForestSilk')
previous=u.load_asset(prior+'/LS_OpeningDream_ForestSilk')
identities={}
for b in previous.get_bindings():
    if b.get_parent().is_valid():continue
    obs=previous.locate_bound_objects(b,world())
    if len(obs)==1 and isinstance(obs[0],u.Actor):identities[b.get_id().export_text()]=obs[0].get_name()
map_path=target+'/L_OpeningDream_ForestDrift'
if not E.does_asset_exist(map_path):assert u.EditorLoadingAndSavingUtils.save_map(world(),map_path)
assert level.load_level(map_path)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by_name={a.get_name():a for a in actors}
by_label={a.get_actor_label():a for a in actors}
seq=copy(previous.get_path_name(),target+'/LS_OpeningDream_ForestDrift')
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world()):continue
    replacement=seq.add_possessable(by_name[identities[b.get_id().export_text()]])
    attached=[s for s in cuts(seq).get_sections() if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(replacement)
    for s in attached:s.set_camera_binding_id(seq.get_binding_id(replacement))
    b.remove()
cache_pairs=[]
for label,old_name,new_name in [('Lhaeira | cinematic strand groom','Lhaeira_SilkMantle','Lhaeira_ShoulderMantle'),
                                ('Lhaeira | fringe and temple fibers','Lhaeira_SilkFringe','Lhaeira_ShoulderWisps')]:
    actor=by_label[label];component=actor.get_component_by_class(u.GroomComponent)
    groom=component.get_editor_property('groom_asset')
    assert str(actor.get_attach_parent_socket_name())=='J_Bip_C_Head'
    path=target+'/'+new_name+'_strands_cache'
    if not E.does_asset_exist(path):
        task=u.AssetImportTask();task.filename=str(files/(new_name+'.abc'));task.destination_path=target
        task.automated=True;task.save=True;task.factory=u.HairStrandsFactory()
        opts=u.GroomCacheImportOptions();s=opts.get_editor_property('import_settings')
        cv=u.GroomConversionSettings();cv.set_editor_property('rotation',u.Vector());cv.set_editor_property('scale',u.Vector(1,1,1))
        data=dict(groom_asset=u.SoftObjectPath(groom.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=cv)
        for k,value in data.items():s.set_editor_property(k,value)
        opts.set_editor_property('import_settings',s);task.options=opts;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    cache=u.load_asset(path);assert cache,path
    component.set_groom_cache(cache)
    bind=next(b for b in seq.get_bindings() if component in seq.locate_bound_objects(b,world()))
    track=next(t for t in bind.get_tracks() if isinstance(t,u.MovieSceneGroomCacheTrack))
    sec=track.get_sections()[0];p=sec.get_editor_property('params')
    assert p.get_editor_property('groom_cache').get_name() in (old_name+'_strands_cache',new_name+'_strands_cache')
    p.set_editor_property('groom_cache',cache);sec.set_editor_property('params',p)
    assert (sec.get_start_frame(),sec.get_end_frame())==(1816,1956)
    cache_pairs.append((component,cache))
by_label['Opening Dream | master sequence'].set_sequence(seq)
assert len(cuts(seq).get_sections())==19 and seq.get_playback_end()==1944
assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
save(seq);assert level.save_current_level()
render=copy(seq.get_path_name(),target+'/LS_ForestDrift_Render')
ct=cuts(render);forest=next(s for s in ct.get_sections() if s.get_end_frame()==1944)
for s in list(ct.get_sections()):
    if s!=forest:ct.remove_section(s)
forest.set_start_frame(1808);render.set_playback_start(1808);save(render)
for scene in (seq,render):
    for component,cache in cache_pairs:
        bind=next(b for b in scene.get_bindings() if component in scene.locate_bound_objects(b,world()))
        tr=next(t for t in bind.get_tracks() if isinstance(t,u.MovieSceneGroomCacheTrack))
        assert tr.get_sections()[0].get_editor_property('params').get_editor_property('groom_cache')==cache
cfg=copy(prior+'/MRQ_Forest',target+'/MRQ_Forest')
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(out/'ForestWarm'))
# Sample coverage within the frame. Sampling the moving thin silhouette at
# adjacent times left a ghost fan at 79.50s even with velocity blur disabled.
aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
aa.override_anti_aliasing=True;aa.anti_aliasing_method=u.AntiAliasingMethod.AAM_NONE
aa.spatial_sample_count=16;aa.temporal_sample_count=1
cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
cv.add_or_update_console_variable('r.AntiAliasingMethod',0.)
cv.add_or_update_console_variable('r.MotionBlurQuality',0.)
save(cfg)
# Render a sharp foreground and a forest-only plate at each focus setting.
# The camera's thin hair pixels can otherwise inherit the distant fog's blur.
for name, directory, sharp, forest_only in [
        ('MRQ_ForestCleanPlate', 'ForestPlate', False, True),
        ('MRQ_FiberFocus', 'FiberFocus', True, False),
        ('MRQ_FiberBackground', 'FiberBackground', True, True)]:
    auxiliary = copy(cfg.get_path_name(), target + '/' + name)
    output = auxiliary.find_setting_by_class(u.MoviePipelineOutputSetting)
    output.output_directory = u.DirectoryPath(str(out / directory))
    output.custom_start_frame = 1828
    output.custom_end_frame = 1935
    overrides = auxiliary.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    if sharp:
        overrides.add_or_update_console_variable('r.DepthOfFieldQuality', 0.)
    if forest_only:
        overrides.add_or_update_console_variable('r.HairStrands.Strands', 0.)
        overrides.add_or_update_console_variable('ShowFlag.SkeletalMeshes', 0.)
    save(auxiliary)
print('SHOULDER TIMING READY',seq.get_path_name(),[v.get_name() for _,v in cache_pairs])
