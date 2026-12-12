"""Save the lamp polish on a new version of the approved playable Survey map and sequence."""
import unreal as u,sys,json
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from mount import *
def build():
    V=u.Vector;F=u.FrameNumber;editor=u.LevelSequenceEditorBlueprintLibrary
    base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_'
    prior=base+'Survey';dest=base+'ShoulderMounts';movie='LS_OpeningDream_EX47E_ShoulderMounts'
    root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_ShoulderMounts')
    E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world
    def save(x):assert E.save_loaded_asset(x,False)
    def duplicate(path,target):return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(path,target)
    def cuts(s):return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections()
    # Import only the two new castings, preserving their exact surface assignments.
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
    imp=ui.static_mesh_import_data;imp.generate_lightmap_u_vs=False;imp.auto_generate_collision=False;imp.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    modules={}
    for name in ('Carriage','RouteProjector'):
        key='SM_EX47E_'+name;source=u.load_asset(prior+'/Modules/'+key)
        materials={str(s.get_editor_property('imported_material_slot_name')):s.material_interface for s in source.static_materials}
        task=u.AssetImportTask();task.automated=True;task.replace_existing=True;task.replace_existing_settings=True;task.save=True
        task.destination_path=dest+'/Modules';task.destination_name=key;task.options=ui;task.filename=str(here.parents[1]/'Source/EX47E_ShoulderMounts'/(key+'.fbx'))
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);m=u.load_asset(dest+'/Modules/'+key);slots=m.static_materials
        for i,slot in enumerate(slots):
            slot.material_interface=materials[str(slot.get_editor_property('imported_material_slot_name'))];slots[i]=slot
        m.static_materials=slots;save(m);modules[name]=m
    assert L.load_level(prior+'/L_OpeningDream_EX47E_Survey')
    original=u.load_asset(prior+'/LS_OpeningDream_EX47E_Survey');ids={}
    for b in original.get_bindings():
        if not b.get_parent().is_valid():
            found=original.locate_bound_objects(b,world())
            if len(found)==1:ids[b.get_id().export_text()]=found[0].get_name()
    level=dest+'/L_OpeningDream_EX47E_ShoulderMounts'
    if not E.does_asset_exist(level):assert u.EditorLoadingAndSavingUtils.save_map(world(),level)
    assert L.load_level(level);w=world();actors={a.get_actor_label():a for a in A.get_all_level_actors()};byid={a.get_name():a for a in actors.values()}
    seq=duplicate(original.get_path_name(),dest+'/'+movie)
    for b in list(seq.get_bindings()):
        if b.get_parent().is_valid() or seq.locate_bound_objects(b,w):continue
        fresh=seq.add_possessable(byid[ids[b.get_id().export_text()]])
        matching=[c for c in cuts(seq) if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
        b.move_binding_contents(fresh)
        for c in matching:c.set_camera_binding_id(seq.get_binding_id(fresh))
        b.remove()
    actors['Opening Dream | master sequence'].set_sequence(seq)
    def loader(n):return actors['Lantern loader | '+n]
    cab=loader('Carriage');cab.static_mesh_component.set_static_mesh(modules['Carriage'])
    proj=actors['EX-47E | starboard route projector'];assert proj.get_attach_parent_actor()==cab
    proj.static_mesh_component.set_static_mesh(modules['RouteProjector']);proj.root_component.set_relative_location(V(*[100*v for v in PROJECTOR]),False,False)
    # Keep the earlier pane's moving practical reflections and tune absorption on the two plies.
    canopy=loader('Canopy').static_mesh_component;materials=u.MaterialEditingLibrary
    E.make_directory(dest+'/Materials')
    for layer,(rgb,alpha) in GLASS.items():
        path='/Materials/M_EX47E_'+layer;m=duplicate(prior+path,dest+path)
        opacity=materials.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)
        color=materials.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
        def result(node,expr):
            code=node.get_editor_property('code');node.set_editor_property('code',code[:code.rindex('return ')]+expr)
        falloff='+.35*F+.160*edge+.010*scratch' if layer=='Windshield' else '+.095*F+.085*edge'
        result(opacity,f'return saturate({alpha}{falloff});')
        result(color,f'return lerp(float3({rgb[0]},{rgb[1]},{rgb[2]}),float3(.142,.111,.081),.064+.20*F)*(1.-.29*edge);')
        materials.recompile_material(m);save(m);slot=canopy.get_material_index(layer);assert slot>=0;canopy.set_material(slot,m)
    # Record native rotation and carriage transform. Derive the light and volumetric origins from the housing optic.
    editor.open_level_sequence(seq)
    parts={};targets={}
    for side in ('Port','Starboard'):
        for k in ('Lamp','Gimbal','Spot','Beam'):
            key=k+side;parts[key]=actors['EX-47E | '+side+' searchlight pan yoke'] if k=='Gimbal' else loader(key)
            assert not parts[key].get_attach_parent_actor(),key
            targets[key]=[]
    for f in range(648,985):
        editor.set_current_time(f)
        for side in ('Port','Starboard'):
            pos=cab.get_actor_transform().transform_location(V(*[100*n for n in pivot(side)]))
            axis=parts['Lamp'+side].get_actor_transform().rotation.rotate_vector(V(0,-1,0))
            for k in ('Lamp','Gimbal','Spot','Beam'):
                point=pos if k in ('Lamp','Gimbal') else pos+axis*13.5
                targets[k+side].append(point.to_tuple())
    editor.close_level_sequence()
    for key,a in parts.items():
        b=next(b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,w))
        track=next(tr for tr in b.get_tracks() if isinstance(tr,u.MovieScene3DTransformTrack))
        sections=track.get_sections();assert len(sections)==1
        channels=sections[0].get_all_channels()[:3]
        for j,ch in enumerate(channels):
            for k in ch.get_keys():ch.remove_key(k)
            vs=[pt[j] for pt in targets[key]];ch.set_default(vs[0])
            for i,v in enumerate(vs):
                if 0<i<len(vs)-1 and abs(v-vs[i-1])+abs(v-vs[i+1])<.00001:continue
                ch.add_key(F(i+648),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
        a.set_actor_location(V(*targets[key][0]),False,False)
    assert all(seq.locate_bound_objects(b,w) for b in seq.get_bindings())
    save(seq);assert L.save_current_level()
    for name,lo,hi,size in [('Bay',696,966,(3840,1608)),('Seal',819,825,(1600,670)),('Front',853,857,(1600,670))]:
        cfg=duplicate(prior+'/MRQ_'+name,dest+'/MRQ_'+name);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(*size);o.output_directory=u.DirectoryPath(str(root/name));save(cfg)
    print('EX47 SUCCESS centred pivots and survey emitter',level)

build()
import gc
gc.collect()
