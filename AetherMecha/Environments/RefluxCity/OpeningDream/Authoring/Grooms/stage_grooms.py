from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/Grooms'
SRC=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Source/Grooms')
DEST=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/GroomEdition')
E=u.EditorAssetLibrary; tools=u.AssetToolsHelpers.get_asset_tools()
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level(B+'/L_OpeningDream')
by_name={a.get_actor_label():a for a in actors.get_all_level_actors()}
E.make_directory(F)
def material(person):
    name='M_'+person+'_Fibers'
    m=u.load_asset(F+'/'+name) if E.does_asset_exist(F+'/'+name) else tools.create_asset(name,F,u.Material,u.MaterialFactoryNew())
    u.MaterialEditingLibrary.delete_all_material_expressions(m)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_HAIR)
    m.set_editor_property('used_with_hair_strands',True)
    ed=u.MaterialEditingLibrary
    def node(cls,x,y):return ed.create_material_expression(m,cls,x,y)
    dark,light=((.0015,.0014,.0013),(.013,.011,.009)) if person=='Jay' else ((.020,.0028,.008),(.165,.018,.041))
    lerp=node(u.MaterialExpressionLinearInterpolate,-220,0)
    for i,(port,rgb) in enumerate([('A',dark),('B',light)]):
        tint=node(u.MaterialExpressionConstant3Vector,-540,i*100);tint.constant=u.LinearColor(*rgb,1)
        assert ed.connect_material_expressions(tint,'',lerp,port)
    attr=node(u.MaterialExpressionHairAttributes,-560,240)
    assert ed.connect_material_expressions(attr,'Seed',lerp,'Alpha')
    assert ed.connect_material_property(lerp,'',u.MaterialProperty.MP_BASE_COLOR)
    for i,(pin,value) in enumerate([(u.MaterialProperty.MP_ROUGHNESS,.34 if person=='Jay' else .44),(u.MaterialProperty.MP_SPECULAR,.046 if person=='Jay' else .32)]):
        scalar=node(u.MaterialExpressionConstant,-200,220+i*90);scalar.r=value
        assert ed.connect_material_property(scalar,'',pin)
    ed.recompile_material(m);assert E.save_loaded_asset(m,False)
    return m
for person,label in [('Lhaeira','Surface vision | Lhaeira'),('Jay','Jay | before Reflux')]:
    parent=by_name[label].skeletal_mesh_component
    assert u.GroomLibrary.is_hair_strands_supported_in_world(parent), 'Unsupported renderer'
    style='ForestWind' if person=='Lhaeira' else 'CavernWind'
    name='GR_'+person+'_'+style; path=F+'/'+name
    if not E.does_asset_exist(path):
        task=u.AssetImportTask();task.filename=str(SRC/(name+'.abc'));task.destination_path=F;task.destination_name=name
        task.automated=True;task.save=True;task.factory=u.HairStrandsFactory();task.options=u.GroomImportOptions()
        conv=u.GroomConversionSettings();conv.set_editor_property('rotation',u.Vector(0,0,0));conv.set_editor_property('scale',u.Vector(1,1,1))
        task.options.set_editor_property('conversion_settings',conv)
        tools.import_asset_tasks([task])
        print('FIBERS imported',task.imported_object_paths)
    groom=u.load_asset(path);assert isinstance(groom,u.GroomAsset), path
    mat=material(person)
    slots=groom.get_editor_property('hair_groups_materials')
    slot=slots[0] if slots else u.HairGroupsMaterial();slot.set_editor_property('material',mat)
    groom.set_editor_property('hair_groups_materials',[slot])
    # Build the guide interpolation buffers before attaching a live Niagara solver.
    groom.set_editor_property('enable_simulation_cache',True)
    physics=list(groom.get_editor_property('hair_groups_physics'))
    def change(struct,name,values):
        field=struct.get_editor_property(name)
        for prop,val in values.items():field.set_editor_property(prop,val)
        struct.set_editor_property(name,field)
    for group in physics:
        change(group,'solver_settings',dict(enable_simulation=True,sub_steps=8,iteration_count=8))
        change(group,'external_forces',dict(gravity_vector=u.Vector(0,0,-125 if person=='Lhaeira' else -55),air_drag=.20,air_velocity=u.Vector(32,-16,6) if person=='Lhaeira' else u.Vector(8,3,1)))
        constraints=group.get_editor_property('material_constraints')
        change(constraints,'bend_constraint',dict(bend_damping=.024,bend_stiffness=.065 if person=='Lhaeira' else .24))
        group.set_editor_property('material_constraints',constraints)
    groom.set_editor_property('hair_groups_physics',physics)
    assert groom.get_editor_property('hair_groups_physics')[0].get_editor_property('solver_settings').get_editor_property('enable_simulation')
    assert E.save_loaded_asset(groom,False)
    bindpath=F+'/GB_'+person+'_'+style
    binding=u.load_asset(bindpath) if E.does_asset_exist(bindpath) else u.GroomLibrary.create_new_groom_binding_asset_with_path(bindpath,groom,parent.skeletal_mesh_asset,64)
    assert binding,(person,'binding')
    assert E.save_loaded_asset(binding,False)
    actor_label=person+' | cinematic strand groom'
    actor=by_name.get(actor_label) or actors.spawn_actor_from_class(u.GroomActor,u.Vector(0,0,0))
    actor.set_actor_label(actor_label);actor.set_folder_path('Performance/Grooms')
    comp=actor.get_component_by_class(u.GroomComponent)
    comp.set_mobility(u.ComponentMobility.MOVABLE)
    snap=u.AttachmentRule.SNAP_TO_TARGET
    actor.attach_to_component(parent,'None',snap,snap,snap,False)
    comp.set_groom_asset(groom);comp.set_binding_asset(binding);comp.set_material(0,mat)
    if person=='Lhaeira':
        settings=comp.get_editor_property('simulation_settings')
        setup=settings.get_editor_property('simulation_setup')
        setup.set_editor_property('local_bone','J_Bip_C_Head')
        setup.set_editor_property('linear_velocity_scale',.06)
        setup.set_editor_property('angular_velocity_scale',.10)
        settings.set_editor_property('simulation_setup',setup)
        comp.set_editor_property('simulation_settings',settings)
    print('FIBERS ready',person,binding.get_path_name(),groom.get_editor_property('hair_groups_info')[0].export_text())
assert level.save_current_level()
ranges={'TestForest':(1848,1944),'TestJay':(388,400),'JayOpening':(0,696),'JayVeil':(966,1080),'JayRecognition':(1284,1440),'Closing':(1776,1944)}
for name,(lo,hi) in ranges.items():
    path=F+'/MRQ_'+name
    cfg=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Finish/MRQ_Dream_Master',path)
    o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.output_directory=u.DirectoryPath(str(DEST/(name if name.startswith('Test') else 'Master')))
    o.custom_start_frame=lo;o.custom_end_frame=hi
    cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    cv.add_or_update_console_variable('r.HairStrands.Strands',1.)
    cv.add_or_update_console_variable('r.HairStrands.Visibility.PPLL',0.)
    if name.startswith('Test'):o.output_resolution=u.IntPoint(1600,670)
    assert E.save_loaded_asset(cfg,False)
print('FIBERS COMPLETE')
