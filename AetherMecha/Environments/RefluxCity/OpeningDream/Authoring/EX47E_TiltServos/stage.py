"""Install the EX-47E's outboard tilt drives and localized exhaust refraction."""
from pathlib import Path
import unreal as u

def build():
    here = Path(__file__).resolve().parent
    root = '/Game/AetherMecha/Environments/RefluxCity/OpeningDream/'
    old = root+'EX47E_ShoulderMounts'
    dest = root+'EX47E_TiltServos'
    stock = root+'EX47E_Industrial/Materials/M_EX47E_'
    survey = root+'EX47E_Survey/Materials/'
    renders = Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_TiltServos')
    E = u.EditorAssetLibrary
    L = u.get_editor_subsystem(u.LevelEditorSubsystem)
    A = u.get_editor_subsystem(u.EditorActorSubsystem)
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world
    matlib = u.MaterialEditingLibrary
    def save(obj):
        assert E.save_loaded_asset(obj,False),obj
    def duplicate(source,target):
        return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(source,target)
    def cuts(s):
        return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections()

    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():
        ui.set_editor_property(k,v)
    imp=ui.static_mesh_import_data
    imp.generate_lightmap_u_vs=False
    imp.auto_generate_collision=False
    imp.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    import sys
    sys.path.insert(0,str(here))
    from instrument_materials import instrument_materials
    extras=instrument_materials(u,dest+'/Materials',here.parents[1]/'Source/EX47E_TiltServos')
    previous_carriage=u.load_asset(old+'/Modules/SM_EX47E_Carriage')
    carriage_materials={str(s.get_editor_property('imported_material_slot_name')):s.material_interface for s in previous_carriage.static_materials}
    modules={}
    for path in sorted((here.parents[1]/'Source/EX47E_TiltServos').glob('*.fbx')):
        task=u.AssetImportTask()
        task.automated=task.replace_existing=task.replace_existing_settings=task.save=True
        task.destination_path=dest+'/Modules'
        task.destination_name=path.stem
        task.options=ui
        task.filename=str(path)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh=u.load_asset(dest+'/Modules/'+path.stem)
        slots=mesh.static_materials
        for i,slot in enumerate(slots):
            key=str(slot.get_editor_property('imported_material_slot_name'))
            slot.material_interface=extras.get(key) or (carriage_materials.get(key) if path.stem.endswith('Carriage') else None) or u.load_asset(stock+('Rubber' if key=='Cable' else key))
            assert slot.material_interface,(path,key)
            slots[i]=slot
        mesh.static_materials=slots
        save(mesh)
        modules[path.stem.removeprefix('SM_EX47E_')]=mesh
    assert len(modules)==5
    assert L.load_level(old+'/L_OpeningDream_EX47E_ShoulderMounts')
    original=u.load_asset(old+'/LS_OpeningDream_EX47E_ShoulderMounts')
    ids={}
    for binding in original.get_bindings():
        if not binding.get_parent().is_valid():
            found=original.locate_bound_objects(binding,world())
            if len(found)==1:
                ids[binding.get_id().export_text()]=found[0].get_name()
    level=dest+'/L_OpeningDream_EX47E_TiltServos'
    if not E.does_asset_exist(level):
        assert u.EditorLoadingAndSavingUtils.save_map(world(),level)
    assert L.load_level(level)
    w=world()
    actors={a.get_actor_label():a for a in A.get_all_level_actors()}
    byid={a.get_name():a for a in actors.values()}
    seq=duplicate(original.get_path_name(),dest+'/LS_OpeningDream_EX47E_TiltServos')
    for b in list(seq.get_bindings()):
        if b.get_parent().is_valid() or seq.locate_bound_objects(b,w):
            continue
        fresh=seq.add_possessable(byid[ids[b.get_id().export_text()]])
        matching=[c for c in cuts(seq) if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
        b.move_binding_contents(fresh)
        for c in matching:
            c.set_camera_binding_id(seq.get_binding_id(fresh))
        b.remove()
    actors['Opening Dream | master sequence'].set_sequence(seq)
    cab=actors['Lantern loader | Carriage'].static_mesh_component
    # Preserve runtime coolant and cockpit overrides by slot name across mesh reimport.
    overrides={str(n):cab.get_material(i) for i,n in enumerate(cab.get_material_slot_names()) if i<len(cab.get_editor_property('override_materials')) and cab.get_editor_property('override_materials')[i]}
    cab.set_editor_property('override_materials',[])
    cab.set_static_mesh(modules['Carriage'])
    for name,material in overrides.items():
        slot=cab.get_material_index(name)
        if slot>=0:cab.set_material(slot,material)
    E.make_directory(dest+'/Materials')
    mpc=u.load_asset(survey+'MPC_EX47E_Survey')
    enum=next(getattr(u.RefractionMode,k) for k in dir(u.RefractionMode) if '2D' in k or '2_D' in k)
    for side,phase in [('Port',.7),('Starboard',3.9)]:
        for part,label in [('Lamp','Lantern loader | Lamp'+side),('Gimbal','EX-47E | '+side+' searchlight pan yoke')]:
            component=actors[label].static_mesh_component
            component.set_static_mesh(modules[part+side])
            component.set_editor_property('override_materials',[])
        source=survey+'M_EX47E_ExhaustMist'+side
        m=duplicate(source,dest+'/Materials/M_EX47E_ExhaustHeat'+side)
        m.set_editor_property('refraction_method',enum)
        m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        fog=matlib.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)
        def node(cls,**props):
            n=matlib.create_material_expression(m,cls)
            for key,v in props.items():
                n.set_editor_property(key,v)
            return n
        def link(a,b,k):
            assert matlib.connect_material_expressions(a,'',b,k)
        heat=matlib.get_material_property_input_node(m,u.MaterialProperty.MP_REFRACTION)
        if not heat:
            heat=node(u.MaterialExpressionCustom,description='Temperature gradients in the extractor wake',output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
            inputs={}
            for n,p in enumerate(fog.get_editor_property('inputs')):
                name=str(p.get_editor_property('input_name'))
                inputs[name]=matlib.get_inputs_for_material_expression(m,fog)[n]
            inputs.update(Depth=node(u.MaterialExpressionPixelDepth),Size=node(u.MaterialExpressionViewSize),Strength=node(u.MaterialExpressionScalarParameter,parameter_name='HeatStrength',default_value=1.))
            pins=[]
            for key in inputs:
                p=u.CustomInput()
                p.set_editor_property('input_name',key)
                pins.append(p)
            heat.set_editor_property('inputs',pins)
            for k,expr in inputs.items():
                link(expr,heat,k)
        heat.set_editor_property('code',(here/'heat.ush').read_text())
        assert matlib.connect_material_property(heat,'',u.MaterialProperty.MP_REFRACTION)
        assert matlib.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)==fog
        matlib.layout_material_expressions(m)
        matlib.recompile_material(m)
        save(m)
        actors['EX-47E | '+side+' disturbed bay mist'].static_mesh_component.set_material(0,m)

    assert len(cuts(seq))==19 and all(seq.locate_bound_objects(b,w) for b in seq.get_bindings())
    save(seq)
    assert L.save_current_level()
    for name,lo,hi,size in [('Bay',696,966,(3840,1608)),('Exhaust',898,916,(1600,670)),('Control',898,916,(1600,670)),('Front',853,857,(1600,670))]:
        cfg=duplicate(old+'/MRQ_'+('Bay' if name=='Bay' else 'Front'),dest+'/MRQ_'+name)
        output=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        output.custom_start_frame=lo
        output.custom_end_frame=hi
        output.output_resolution=u.IntPoint(*size)
        output.output_directory=u.DirectoryPath(str(renders/name))
        save(cfg)
    print('EX47 SUCCESS tilt drives, heat refraction, 19 bound camera cuts',level)
build()
import gc
gc.collect()
