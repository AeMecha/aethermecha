from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/Grooms/SmoothBreeze'
C=B+'/Grooms/CloudWind'
R=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/SmoothBreeze')
source=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Source/Grooms/Jay_SmoothCloudBreeze.abc')
E=u.EditorAssetLibrary
E.make_directory(F)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actor_sys=u.get_editor_subsystem(u.EditorActorSubsystem)
bone='J_Bip_C_Head'
def save(obj):assert E.save_loaded_asset(obj,False),obj.get_path_name()
def cache_asset():
    found=[s for s in E.list_assets(F) if s.endswith('guides_cache') or s.endswith('strands_cache')]
    if found:return u.load_asset(found[0])
    tasks=u.AssetToolsHelpers.get_asset_tools();task=u.AssetImportTask()
    task.automated=True;task.save=True;task.filename=str(source);task.destination_path=F;task.factory=u.HairStrandsFactory()
    opts=u.GroomCacheImportOptions();settings=opts.get_editor_property('import_settings')
    settings.set_editor_property('groom_asset',u.SoftObjectPath(C+'/GR_Jay_CloudLayers.GR_Jay_CloudLayers'))
    settings.set_editor_property('import_groom_cache',True);settings.set_editor_property('import_groom_asset',False)
    settings.set_editor_property('import_type',u.GroomCacheImportType.GUIDES)
    cv=u.GroomConversionSettings();cv.set_editor_property('rotation',u.Vector());cv.set_editor_property('scale',u.Vector(1,1,1))
    settings.set_editor_property('override_conversion_settings',True);settings.set_editor_property('conversion_settings',cv)
    opts.set_editor_property('import_settings',settings);task.options=opts
    tasks.import_asset_tasks([task]);objects=[obj for obj in task.get_objects() if isinstance(obj,u.GroomCache)]
    print('IMPORTED BREEZE',task.imported_object_paths)
    assert len(objects)==1;save(objects[0])
    return objects[0]
def stage(map_name,sequence_names):
    cache=cache_asset()
    assert level.load_level(map_name)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    by={a.get_actor_label():a for a in actor_sys.get_all_level_actors()}
    sk=by['Jay | before Reflux'].skeletal_mesh_component
    actor=by['Jay | cinematic strand groom'];comp=actor.get_component_by_class(u.GroomComponent)
    settings=comp.get_editor_property('simulation_settings')
    settings.set_editor_property('override_settings',True)
    solver=settings.get_editor_property('solver_settings');solver.set_editor_property('enable_simulation',False)
    settings.set_editor_property('solver_settings',solver);comp.set_editor_property('simulation_settings',settings)
    comp.set_binding_asset(None)
    ref=u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton)
    head=u.AnimPoseExtensions.get_bone_pose(ref,bone,u.AnimPoseSpaces.WORLD)
    snap=u.AttachmentRule.SNAP_TO_TARGET
    actor.attach_to_component(sk,bone,snap,snap,snap,False)
    actor.set_actor_relative_transform(u.MathLibrary.invert_transform(head),False,True)
    comp.set_groom_cache(cache)
    assert level.save_current_level()
    for seq_name in sequence_names:
        seq=u.load_asset(seq_name)
        binding=next(b for b in seq.get_bindings() if comp in seq.locate_bound_objects(b,world))
        for track in list(binding.get_tracks()):
            if isinstance(track,u.MovieSceneGroomCacheTrack) or (isinstance(track,u.MovieSceneDoubleTrack) and 'AirVelocity' in str(track.get_property_path())):binding.remove_track(track)
        tr=binding.add_track(u.MovieSceneGroomCacheTrack);tr.set_display_name('Jay · breeze through the hair tips')
        sec=tr.add_section();pr=sec.get_editor_property('params')
        pr.set_editor_property('groom_cache',cache);sec.set_editor_property('params',pr)
        sec.set_range(seq.get_playback_start(),seq.get_playback_end());save(seq)
    print('BREEZE STAGED',map_name,cache.get_path_name(),actor.get_attach_parent_socket_name())
def presets():
    for name in ('Quick','Portrait','Open','Veil','Return','Farewell'):
        p=F+'/MRQ_'+name
        cfg=u.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(C+'/MRQ_'+name,p)
        o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        o.output_directory=u.DirectoryPath(str(R/(name if name in ('Quick','Portrait') else 'Master')))
        if name=='Quick':o.custom_start_frame=406;o.custom_end_frame=504
        save(cfg)
