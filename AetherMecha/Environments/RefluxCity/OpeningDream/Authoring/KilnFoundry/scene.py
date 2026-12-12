from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
source=here.parents[1]/'Source/KilnFoundry'
renders=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/KilnFoundry')
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
dest=root+'/KilnFoundry'
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
def world():return u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def save(obj):assert E.save_loaded_asset(obj,False),obj
def duplicate(source,target):
    return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(source,target)
def cuttrack(seq):return next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
def fork_level(oldmap,oldsequence,newmap,newsequence):
    assert L.load_level(oldmap);old=u.load_asset(oldsequence)
    ids={}
    for b in old.get_bindings():
        if b.get_parent().is_valid():continue
        resolved=old.locate_bound_objects(b,world())
        if len(resolved)==1:ids[b.get_id().export_text()]=resolved[0].get_name()
    if not E.does_asset_exist(newmap):assert u.EditorLoadingAndSavingUtils.save_map(world(),newmap)
    assert L.load_level(newmap)
    allactors=A.get_all_level_actors();named={a.get_name():a for a in allactors}
    seq=duplicate(oldsequence,newsequence)
    for b in list(seq.get_bindings()):
        if b.get_parent().is_valid() or seq.locate_bound_objects(b,world()):continue
        linked=[s for s in cuttrack(seq).get_sections() if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
        new=seq.add_possessable(named[ids[b.get_id().export_text()]])
        b.move_binding_contents(new)
        for s in linked:s.set_camera_binding_id(seq.get_binding_id(new))
        b.remove()
    assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
    return seq,{a.get_actor_label():a for a in allactors}
def import_asset(path,directory,opts=None):
    t=u.AssetImportTask();t.automated=t.replace_existing=t.replace_existing_settings=t.save=True
    t.filename=str(path);t.destination_name=path.stem;t.destination_path=directory
    if opts:t.options=opts
    T.import_asset_tasks([t]);asset=u.load_asset(directory+'/'+path.stem)
    assert asset,path
    return asset
def configure(name,preset,lo,hi,size=None):
    cfg=duplicate(preset,dest+'/MRQ_'+name)
    o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.custom_start_frame=lo;o.custom_end_frame=hi
    if size:o.output_resolution=u.IntPoint(*size)
    o.output_directory=u.DirectoryPath(str(renders/name));save(cfg)
def veins(component,create=False):
    for key,power in [('Face',6.8),('Body',8.0)]:
        path=dest+'/Materials/MI_Lhaeira_'+key
        n=component.get_material_index('LH_'+key);assert n>=0
        if create:
            proto=root+'/Materials/MI_DreamLhaeira'+key
            mi=duplicate(proto,path)
            tex=import_asset(source/('T_Foundry_'+key+'Veins.png'),dest+'/Materials')
            M.set_material_instance_texture_parameter_value(mi,'Veins',tex)
            M.set_material_instance_scalar_parameter_value(mi,'VeinIntensity',power)
            M.update_material_instance(mi);save(mi)
        mi=u.load_asset(path);assert mi;component.set_material(n,mi)
def midnight(actors):
    # The city volume uses -0.34 EV. Give the forest its own camera exposure and narrow patches of moonlight.
    lens=actors['09 | Her returning gaze'].get_cine_camera_component()
    pp=lens.post_process_settings;pp.override_auto_exposure_bias=True;pp.auto_exposure_bias=-1.96
    lens.post_process_settings=pp;lens.post_process_blend_weight=1.
    for name,level in [('Moon through birches',3.95),('Burgundy edge',11.0),('Ridge on the left bole',4.2),
                     ('Right bough skylight',2.6),('Far bark',8.2),('Silver on the firs',9.3),('Canopy slit | eye and cheek',4.6)]:
        actors[name].light_component.set_intensity(level)
    c=actors['Surface vision | Lhaeira'].skeletal_mesh_component
    mi=duplicate(root+'/Materials/MI_DreamLhaeiraIris',dest+'/Materials/MI_Lhaeira_NightIris')
    M.set_material_instance_scalar_parameter_value(mi,'IrisIntensity',6.4)
    M.update_material_instance(mi);save(mi);c.set_material(c.get_material_index('LH_Iris'),mi)
