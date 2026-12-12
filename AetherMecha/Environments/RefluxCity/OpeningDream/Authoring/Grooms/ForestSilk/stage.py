"""Create the playable cut and an isolated forest preroll for the movie render."""
from pathlib import Path
import gzip,json,time
import unreal as u

base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
prior=base+'/ForestBreeze'
target=base+'/ForestSilk'
files=Path(__file__).resolve().parents[3]/'Source/Grooms'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/ForestSilk')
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
assert level.load_level(prior+'/L_OpeningDream_ForestBreeze')
previous=u.load_asset(prior+'/LS_OpeningDream_ForestBreeze')
identities={}
for b in previous.get_bindings():
    if b.get_parent().is_valid():continue
    obs=previous.locate_bound_objects(b,world())
    if len(obs)==1 and isinstance(obs[0],u.Actor):identities[b.get_id().export_text()]=obs[0].get_name()
map_path=target+'/L_OpeningDream_ForestSilk'
if not E.does_asset_exist(map_path):assert u.EditorLoadingAndSavingUtils.save_map(world(),map_path)
assert level.load_level(map_path)
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by_name={a.get_name():a for a in actors}
by_label={a.get_actor_label():a for a in actors}
seq=copy(previous.get_path_name(),target+'/LS_OpeningDream_ForestSilk')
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
clip=copy(body.params.animation.get_path_name(),target+'/A_Lhaeira_ForestSilk')
with gzip.open(files/'Lhaeira_SilkLocks.json.gz','rt') as f:tracks=json.load(f)
assert len(tracks)==20 and all(len(rows)==129 for rows in tracks.values())
ctrl=clip.controller;ctrl.open_bracket('Roll the breeze down the five hair chains',False)
for n,rows in tracks.items():
    assert ctrl.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],[u.Vector(1,1,1)]*len(rows),False)
ctrl.close_bracket(False);save(clip)
p=body.params;p.animation=clip;body.params=p
ga=by_label['Lhaeira | cinematic strand groom']
g=ga.get_component_by_class(u.GroomComponent)
assert str(ga.get_attach_parent_socket_name())=='J_Bip_C_Head'
from runpy import run_path
pigment,backing=run_path(str(Path(__file__).with_name('materials.py')))['create']()
sk=actor.skeletal_mesh_component
slots=[str(x) for x in sk.get_material_slot_names()]
hair_slots=[i for i,n in enumerate(slots) if n.lower() in ('lh_hair','lh_garnethair')]
assert len(hair_slots)==2,slots
for i in hair_slots:sk.set_material(i,backing)
def conversion():
    x=u.GroomConversionSettings();x.set_editor_property('rotation',u.Vector());x.set_editor_property('scale',u.Vector(1,1,1));return x
def import_task(name,opts):
    task=u.AssetImportTask();task.filename=str(files/(name+'.abc'));task.destination_path=target
    task.automated=True;task.save=True;task.factory=u.HairStrandsFactory();task.options=opts
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
detail_name='GR_Lhaeira_Fringes';detail_path=target+'/'+detail_name
if not E.does_asset_exist(detail_path):
    opt=u.GroomImportOptions();opt.set_editor_property('conversion_settings',conversion());import_task(detail_name,opt)
detail=u.load_asset(detail_path);assert detail
mats=detail.get_editor_property('hair_groups_materials')
slot=mats[0] if mats else u.HairGroupsMaterial();slot.set_editor_property('material',pigment);detail.set_editor_property('hair_groups_materials',[slot]);save(detail)
def load_cache(name,groom):
    path=target+'/'+name+'_strands_cache'
    if not E.does_asset_exist(path):
        opts=u.GroomCacheImportOptions();s=opts.get_editor_property('import_settings')
        for k,v in dict(groom_asset=u.SoftObjectPath(groom.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=conversion()).items():
            s.set_editor_property(k,v)
        opts.set_editor_property('import_settings',s);import_task(name,opts)
    c=u.load_asset(path);assert c,path;return c
def track_cache(comp,cache,label):
    comp.set_groom_cache(cache);comp.set_material(0,pigment)
    bind=binding(comp)
    tr=next((tr for tr in bind.get_tracks() if isinstance(tr,u.MovieSceneGroomCacheTrack)),None) or bind.add_track(u.MovieSceneGroomCacheTrack)
    tr.set_display_name(label)
    for old in list(tr.get_sections()):tr.remove_section(old)
    sec=tr.add_section();p=sec.get_editor_property('params');p.set_editor_property('groom_cache',cache);sec.set_editor_property('params',p)
    sec.set_range(1816,1956)
cache=load_cache('Lhaeira_SilkMantle',g.get_editor_property('groom_asset'));track_cache(g,cache,'Breeze through the long hair')
label='Lhaeira | fringe and temple fibers'
actor_api=u.get_editor_subsystem(u.EditorActorSubsystem)
extra=by_label.get(label) or actor_api.spawn_actor_from_class(u.GroomActor,u.Vector())
extra.set_actor_label(label);extra.set_folder_path('Performance/Grooms')
gc=extra.get_component_by_class(u.GroomComponent);gc.set_mobility(u.ComponentMobility.MOVABLE)
snap=u.AttachmentRule.SNAP_TO_TARGET;extra.attach_to_component(sk,'J_Bip_C_Head',snap,snap,snap,False)
head=u.AnimPoseExtensions.get_bone_pose(u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton),'J_Bip_C_Head',u.AnimPoseSpaces.WORLD)
extra.set_actor_relative_transform(u.MathLibrary.invert_transform(head),False,True)
gc.set_groom_asset(detail)
parent=next((b for b in seq.get_bindings() if extra in seq.locate_bound_objects(b,world())),None) or seq.add_possessable(extra)
child=next((b for b in seq.get_bindings() if gc in seq.locate_bound_objects(b,world())),None) or seq.add_possessable(gc)
child.set_parent(parent)
edge_cache=load_cache('Lhaeira_SilkFringe',detail)
track_cache(gc,edge_cache,'Fine hairs along the part and ears')
print('SILK CURVES',g.get_editor_property('groom_asset').get_editor_property('hair_groups_info')[0].get_editor_property('num_curves'),detail.get_editor_property('hair_groups_info')[0].get_editor_property('num_curves'))
forest_camera=by_label['09 | Her returning gaze'].get_cine_camera_component()
forest_camera.current_aperture=5.0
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
        elapsed=min(comp.get_editor_property('elapsed_time') for comp in (g,gc))
        if abs(elapsed-(frame-1816)/24)<.007:break
        time.sleep(.01)
    assert abs(elapsed-(frame-1816)/24)<.007,(frame,elapsed)
ed.close_level_sequence()
render=copy(seq.get_path_name(),target+'/LS_ForestSilk_Render')
# The render sequence may already exist when the shot is refined.
for obj,latest in [(g,cache),(gc,edge_cache)]:
    br=next(b for b in render.get_bindings() if obj in render.locate_bound_objects(b,world()))
    t=next(t for t in br.get_tracks() if isinstance(t,u.MovieSceneGroomCacheTrack))
    ss=t.get_sections()[0];pp=ss.get_editor_property('params');pp.set_editor_property('groom_cache',latest);ss.set_editor_property('params',pp)

ct=cuts(render);forest=next(s for s in ct.get_sections() if s.get_end_frame()==1944)
for s in list(ct.get_sections()):
    if s!=forest:ct.remove_section(s)
forest.set_start_frame(1808);render.set_playback_start(1808);save(render)
cfg=copy(prior+'/MRQ_Forest',target+'/MRQ_Forest')
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.custom_start_frame=1828;o.custom_end_frame=1944;o.output_directory=u.DirectoryPath(str(out/'ForestWarm'));aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=8
console=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
console.add_or_update_console_variable('r.HairStrands.Visibility.MSAA.SamplePerPixel',8.)
save(cfg)
print('FOREST SILK READY',seq.get_path_name(),cache.get_path_name())
