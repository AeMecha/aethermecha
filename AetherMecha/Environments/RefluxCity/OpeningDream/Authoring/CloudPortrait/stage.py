"""Keep the approved Opening Dream timeline and install Jay's repaired portrait mesh."""
from pathlib import Path
import unreal as u

root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
old=root+'/CloudWaking'
folder=root+'/CloudPortrait'
files=Path(__file__).resolve().parents[2]/'Source'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudPortrait')
out.mkdir(parents=True,exist_ok=True)
assets=u.EditorAssetLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assets.make_directory(folder)
def duplicate(source,path):
    if assets.does_asset_exist(path):
        return u.load_asset(path)
    result=assets.duplicate_asset(source.get_path_name(),path)
    assert result,path
    return result
def save(obj):
    assert assets.save_loaded_asset(obj,False),obj.get_path_name()
assert level.load_level(old+'/L_OpeningDream_CloudWaking')
prior=u.load_asset(old+'/LS_OpeningDream_CloudWaking')
world=worlds.get_editor_world()
original_jay=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Jay | before Reflux')
approved_skin=original_jay.skeletal_mesh_component
source=approved_skin.get_skeletal_mesh_asset()
active={str(s):approved_skin.get_material(approved_skin.get_material_index(s)) for s in approved_skin.get_material_slot_names()}
base={str(s.material_slot_name):s.material_interface for s in source.materials}
names={}
for binding in prior.get_bindings():
    if not binding.get_parent().is_valid():
        actors=prior.locate_bound_objects(binding,world)
        if len(actors)==1 and isinstance(actors[0],u.Actor):
            names[binding.get_id().export_text()]=actors[0].get_name()
map_name=folder+'/L_OpeningDream_CloudPortrait'
if not assets.does_asset_exist(map_name):
    assert u.EditorLoadingAndSavingUtils.save_map(world,map_name)
assert level.load_level(map_name)
world=worlds.get_editor_world()
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by_id={a.get_name():a for a in actors}
by_label={a.get_actor_label():a for a in actors}
seq=duplicate(prior,folder+'/LS_OpeningDream_CloudPortrait')
cuts=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections()
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
    new=seq.add_possessable(by_id[names[b.get_id().export_text()]])
    matching=[s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(new)
    for s in matching:s.set_camera_binding_id(seq.get_binding_id(new))
    b.remove()
jay=by_label['Jay | before Reflux']
comp=jay.skeletal_mesh_component
print('REFERENCE MESH',source.get_path_name())
name='SK_Jay_CloudPortrait'
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
        import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,
        create_physics_asset=False,skeleton=source.skeleton).items():ui.set_editor_property(k,v)
for k,v in dict(import_morph_targets=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        threshold_position=.00001,morph_threshold_position=.00001).items():ui.skeletal_mesh_import_data.set_editor_property(k,v)
task=u.AssetImportTask();task.filename=str(files/(name+'.fbx'));task.destination_path=folder+'/Model';task.destination_name=name
task.automated=True;task.replace_existing=True;task.options=ui;task.save=True
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh=u.load_asset(folder+'/Model/'+name)
assert mesh.skeleton==source.skeleton
assert set(mesh.get_all_morph_target_names())==set(source.get_all_morph_target_names())
assert {str(s.material_slot_name) for s in mesh.materials}==set(base)-{'JayPre_Nails'}
slots=mesh.materials
for i,slot in enumerate(slots):
    n=str(slot.material_slot_name)
    slot.material_interface=base[n]
    slots[i]=slot
mesh.set_editor_property('materials',slots)
sub=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
if sub.get_lod_count(mesh)<sub.get_lod_count(source):
    assert sub.regenerate_lod(mesh,sub.get_lod_count(source),False,False)
save(mesh)
comp.set_editor_property('override_materials',[])
comp.set_skeletal_mesh_asset(mesh)
for s in comp.get_material_slot_names():
    comp.set_material(comp.get_material_index(s),active[str(s)])
b=next(b for b in seq.get_bindings() if jay in seq.locate_bound_objects(b,world))
section=next(t for t in b.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0]
assert section.params.animation==u.load_asset(old+'/A_Jay_WakingHand')
assert seq.get_playback_end()==1944 and len(cuts)==19
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
by_label['Opening Dream | master sequence'].set_sequence(seq)
save(seq);assert level.save_current_level()
for label,lo,hi in [('Open',0,504),('Edge',504,696),('Return',1284,1440),('Farewell',1776,1848)]:
    cfg=duplicate(u.load_asset(root+'/CloudUpdraft/MRQ_'+('Open' if label=='Edge' else label)),folder+'/MRQ_'+label)
    setting=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    setting.custom_start_frame=lo;setting.custom_end_frame=hi
    setting.output_directory=u.DirectoryPath(str(out/label))
    save(cfg)
print('CLOUD PORTRAIT READY',mesh.get_path_name(),sub.get_lod_count(mesh),len(mesh.get_all_morph_target_names()),len(slots))
