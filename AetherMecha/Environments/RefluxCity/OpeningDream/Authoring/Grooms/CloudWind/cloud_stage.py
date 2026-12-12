from pathlib import Path
import math,unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/Grooms/CloudWind';E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools();level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
src=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Source/Grooms')
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudWind')
E.make_directory(F)
def asset(name,kind,factory):
    path=F+'/'+name
    return u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,F,kind,factory())
def save(obj):assert E.save_loaded_asset(obj,False),obj.get_path_name()
def nested(struct,field,values):
    part=struct.get_editor_property(field)
    for k,v in values.items():part.set_editor_property(k,v)
    struct.set_editor_property(field,part)
def materials():
    name='M_CloudFeather';m=asset(name,u.Material,u.MaterialFactoryNew)
    L.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_HAIR);m.set_editor_property('used_with_hair_strands',True)
    def node(cls,x,y):return L.create_material_expression(m,cls,x,y)
    attr=node(u.MaterialExpressionHairAttributes,-620,30)
    def ramp(dark,light,y,property):
        blend=node(u.MaterialExpressionLinearInterpolate,-190,y)
        for j,(value,pin) in enumerate(((dark,'A'),(light,'B'))):
            n=node(u.MaterialExpressionConstant3Vector if isinstance(value,tuple) else u.MaterialExpressionConstant,-500,y+80*j)
            if isinstance(value,tuple):n.constant=u.LinearColor(*value,1)
            else:n.r=value
            assert L.connect_material_expressions(n,'',blend,pin)
        assert L.connect_material_expressions(attr,'Seed',blend,'Alpha')
        assert L.connect_material_property(blend,'',property)
    ramp((.0022,.0019,.0017),(.021,.014,.009),0,u.MaterialProperty.MP_BASE_COLOR)
    ramp(.315,.423,240,u.MaterialProperty.MP_ROUGHNESS)
    n=node(u.MaterialExpressionConstant,-160,470);n.r=.045;assert L.connect_material_property(n,'',u.MaterialProperty.MP_SPECULAR)
    L.recompile_material(m);save(m)
    hidden=asset('M_CloudCardMask',u.Material,u.MaterialFactoryNew)
    L.delete_all_material_expressions(hidden);hidden.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);hidden.set_editor_property('used_with_skeletal_mesh',True)
    n=L.create_material_expression(hidden,u.MaterialExpressionConstant);n.r=0
    assert L.connect_material_property(n,'',u.MaterialProperty.MP_OPACITY_MASK);L.recompile_material(hidden);save(hidden)
    return m,hidden
def load_groom(mesh,mat):
    name='GR_Jay_CloudLayers'
    if not E.does_asset_exist(F+'/'+name):
        task=u.AssetImportTask();task.filename=str(src/(name+'.abc'));task.destination_path=F;task.destination_name=name
        task.automated=True;task.save=True;task.factory=u.HairStrandsFactory();task.options=u.GroomImportOptions()
        cv=u.GroomConversionSettings();cv.set_editor_property('rotation',u.Vector());cv.set_editor_property('scale',u.Vector(1,1,1));task.options.set_editor_property('conversion_settings',cv)
        tools.import_asset_tasks([task])
    groom=u.load_asset(F+'/'+name);assert groom
    slots=list(groom.get_editor_property('hair_groups_materials'));slot=slots[0] if slots else u.HairGroupsMaterial()
    slot.set_editor_property('material',mat);groom.set_editor_property('hair_groups_materials',[slot])
    groom.set_editor_property('enable_simulation_cache',True)
    physics=list(groom.get_editor_property('hair_groups_physics'))
    for grp in physics:
        nested(grp,'solver_settings',dict(enable_simulation=True,sub_steps=8,iteration_count=8))
        nested(grp,'external_forces',dict(gravity_vector=u.Vector(0,0,-96),air_drag=.70,air_velocity=u.Vector(54,-21,12)))
        constraints=grp.get_editor_property('material_constraints');nested(constraints,'bend_constraint',dict(bend_stiffness=.0009,bend_damping=.038));grp.set_editor_property('material_constraints',constraints)
    groom.set_editor_property('hair_groups_physics',physics);save(groom)
    path=F+'/GB_Jay_CloudLayers'
    binding=u.load_asset(path) if E.does_asset_exist(path) else u.GroomLibrary.create_new_groom_binding_asset_with_path(path,groom,mesh,64)
    assert binding;save(binding);return groom,binding
# Smooth, unequal swells with a small change in direction. Values are world cm/s.
def velocity(t):
    gust=.5+.5*math.cos((t-16.65)*2*math.pi/4.9+.42*math.sin(t*.61))
    broad=.5+.5*math.sin(t*.63-.45)
    speed=(64+305*gust**1.30+57*broad)*38.
    return (speed, -speed*(.32+.17*math.sin(t*.93)),speed*(.18+.11*math.cos(t*1.08-.4)))
def key_wind(seq,world,actor,comp):
    bindings=list(seq.get_bindings())
    def find(obj):
        return next((b for b in bindings if obj in seq.locate_bound_objects(b,world)),None)
    ab=find(actor) or seq.add_possessable(actor);cb=find(comp) or seq.add_possessable(comp);cb.set_parent(ab)
    end=seq.get_playback_end()
    for axis,name in enumerate(('X','Y','Z')):
        path='SimulationSettings.ExternalForces.AirVelocity.'+name
        tr=next((tr for tr in cb.get_tracks() if isinstance(tr,u.MovieSceneDoubleTrack) and str(tr.get_property_path())==path),None)
        if tr is None:tr=cb.add_track(u.MovieSceneDoubleTrack)
        tr.set_display_name('Cloud breeze · '+name);tr.set_property_name_and_path(name,path)
        for old in list(tr.get_sections()):tr.remove_section(old)
        sec=tr.add_section();sec.set_range(seq.get_playback_start(),end)
        channel=sec.get_all_channels()[0]
        for frame in range(0,end+7,6):
            channel.add_key(u.FrameNumber(frame),velocity(frame/24)[axis],interpolation=u.MovieSceneKeyInterpolation.AUTO)
    save(seq)
def stage(map_name,sequences):
    assert level.load_level(map_name)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    by={a.get_actor_label():a for a in actors.get_all_level_actors()}
    sk=by['Jay | before Reflux'].skeletal_mesh_component;ga=by['Jay | cinematic strand groom'];gc=ga.get_component_by_class(u.GroomComponent)
    if not E.does_asset_exist(F+'/GB_Jay_CloudLayers'):
        mat,hid=materials();groom,binding=load_groom(sk.skeletal_mesh_asset,mat)
    else:
        mat=u.load_asset(F+'/M_CloudFeather');hid=u.load_asset(F+'/M_CloudCardMask');groom=u.load_asset(F+'/GR_Jay_CloudLayers');binding=u.load_asset(F+'/GB_Jay_CloudLayers')
    for name in ('JayPre_Lock','JayPre_Hair'):
        index=sk.get_material_index(name);assert index>=0,name;sk.set_material(index,hid)
    gc.set_binding_asset(None);gc.set_groom_asset(groom);gc.set_binding_asset(binding);gc.set_material(0,mat)
    st=gc.get_editor_property('simulation_settings');st.set_editor_property('override_settings',True)
    nested(st,'simulation_setup',dict(local_bone='J_Bip_C_Head',linear_velocity_scale=.065,angular_velocity_scale=.085))
    nested(st,'solver_settings',dict(enable_simulation=True))
    nested(st,'external_forces',dict(gravity_vector=u.Vector(0,0,-96),air_drag=.70,air_velocity=u.Vector(54,-21,12)))
    nested(st,'material_constraints',dict(bend_damping=.038,bend_stiffness=.0009,stretch_damping=.016,stretch_stiffness=1.0,collision_radius=.10))
    gc.set_editor_property('simulation_settings',st)
    assert level.save_current_level()
    for path in sequences:key_wind(u.load_asset(path),world,ga,gc)
    print('CLOUD SCENE READY',map_name,groom.get_editor_property('hair_groups_info')[0].export_text())
def presets():
    defs={'Quick':(344,460,1600,670),'Portrait':(306,504,3840,1608),'Open':(0,696,3840,1608),'Veil':(966,1080,3840,1608),'Return':(1284,1440,3840,1608),'Farewell':(1776,1848,3840,1608)}
    for name,(lo,hi,w,h) in defs.items():
        path=F+'/MRQ_'+name
        cfg=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Grooms/MRQ_Closing',path)
        o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_resolution=u.IntPoint(w,h);o.custom_start_frame=lo;o.custom_end_frame=hi
        o.output_directory=u.DirectoryPath(str(out/(name if name in ('Quick','Portrait') else 'Master')))
        save(cfg)
