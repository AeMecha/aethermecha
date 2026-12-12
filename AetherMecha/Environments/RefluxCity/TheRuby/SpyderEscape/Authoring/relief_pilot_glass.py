"""The cockpit insert uses a curved, moving instrument reflection on smoked laminated glass."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
B=dst.rsplit('/',1)[0]
def build():
    global mat
    mat=make('PilotSignalGlass');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);mat.set_editor_property('two_sided',True)
    mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    out(color((.017,.025,.032)),'BASE_COLOR');out(scalar(.035),'METALLIC')
    out(scalar(.24),'ROUGHNESS');out(scalar(.135),'SPECULAR')
    pins={'UV':node(u.MaterialExpressionTextureCoordinate),'T':node(u.MaterialExpressionCollectionParameter,collection=asset('MPC_LockNineAtmosphere'),parameter_name='FilmSeconds'),'F':node(u.MaterialExpressionFresnel,exponent=3.)}
    common="""float f=T*24.;float2 t=UV;float travel=smoothstep(804.5,824.,f);
float sweep=lerp(.02,.99,travel)+.13*(t.y-.5)-.72*(t.y-.5)*(t.y-.5);
float d=t.x-sweep;float band=exp(-d*d/.00027)+.16*exp(-d*d/.0032);
float lamp=band*smoothstep(.04,.25,t.y)*(1.-smoothstep(.78,.98,t.y));
"""
    reflection="""float arc=t.y-(.78-.47*pow(t.x-.42,2.)+.048*t.x);
float rail=exp(-arc*arc/.00032)*(.24+.76*smoothstep(.09,.43,t.x))*(1.-smoothstep(.76,.97,t.x));
float broad=exp(-pow((arc+.066)/.091,2.))*smoothstep(.12,.56,t.x);
float r=t.x-.10-.16*pow(t.y-.42,2.);
float side=exp(-r*r/.00048)*(1.-smoothstep(.62,.88,t.y))*smoothstep(.11,.37,t.y);"""
    out(custom(common+reflection+"return float3(.004,.007,.010)+F*float3(.078,.093,.10)+lamp*float3(1.62,.040,.014)+rail*float3(.62,.41,.27)+broad*float3(.053,.077,.099)+side*float3(.10,.16,.18);",pins),'EMISSIVE_COLOR')
    out(custom('return .84+.12*F;',{'F':pins['F']},1),'OPACITY')
    save(mat)
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
    ob=imp('SM_LockNine_PilotGlass','.fbx',op)
    slot=next(i for i,s in enumerate(ob.static_materials) if str(s.material_slot_name)=='Insert_SignalGlass')
    ob.set_material(slot,mat)
    assert E.save_loaded_asset(ob,False);return ob
def stage(body,world,A,by):
    hull=by['EX-47E 2 | graphite field conversion'];assert 'PumpExchangeLine' in map(str,hull.tags)
    sc=hull.static_mesh_component
    def binding(o):
        return next((b for b in body.get_bindings() if o in body.locate_bound_objects(b,world)),None) or body.add_possessable(o)
    def actor(name,cl):
        label='Lock Nine standalone | '+name;ob=by.get(label) or A.spawn_actor_from_class(cl,hull.get_actor_location())
        ob.set_actor_label(label);ob.set_folder_path('Lock Nine/Standalone');snap=u.AttachmentRule.SNAP_TO_TARGET
        ob.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        ob.attach_to_actor(hull,'',snap,snap,snap,False);return ob
    def visible(ob):
        ob.set_actor_hidden_in_game(True);b=binding(ob)
        for t in b.find_tracks_by_type(u.MovieSceneVisibilityTrack):b.remove_track(t)
        sec=b.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,1488);ch=sec.get_all_channels()[0]
        for f,v in [(0,False),(805,True),(826,False)]:ch.add_key(u.FrameNumber(f),v)
    insert=actor('behind the smoked faceplate',u.StaticMeshActor);c=insert.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(asset('SM_LockNine_PilotGlass'));c.set_cast_shadow(False);insert.set_actor_enable_collision(False)
    visible(insert);b=binding(sc);b.set_parent(binding(hull))
    slot=next(i for i,n in enumerate(sc.get_material_slot_names()) if str(n).split('.')[0]=='Visor')
    for t in list(b.find_tracks_by_type(u.MovieScenePrimitiveMaterialTrack)):
        if t.get_material_info().material_slot_index==slot:b.remove_track(t)
    t=b.add_track(u.MovieScenePrimitiveMaterialTrack);info=u.ComponentMaterialInfo();info.material_type=u.ComponentMaterialType.INDEXED_MATERIAL;info.material_slot_index=slot;info.material_slot_name=sc.get_material_slot_names()[slot];t.set_material_info(info)
    sec=t.add_section();sec.set_range(0,1488);ch=sec.get_all_channels()[0]
    clear_glass=asset('M_Rail_RemovedPane')
    standard=sc.get_material(slot)
    if standard==clear_glass:standard=sc.static_mesh.get_material(slot)
    for f,v in [(0,standard),(805,clear_glass),(826,standard)]:ch.add_key(u.FrameNumber(f),v)
    lamp=actor('instrument bounce behind lens',u.PointLight);lamp.set_actor_relative_location(u.Vector(-9,-38.1,341.5),False,True)
    lc=lamp.light_component;lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_cast_shadows(False);lc.set_attenuation_radius(40);lc.set_light_color(u.LinearColor(1.,.56,.42));lc.set_intensity(0);lc.set_lighting_channels(True,True,False)
    cb=binding(lc);cb.set_parent(binding(lamp))
    for t in list(cb.find_tracks_by_type(u.MovieSceneFloatTrack)):cb.remove_track(t)
    t=cb.add_track(u.MovieSceneFloatTrack);t.set_property_name_and_path('Intensity','Intensity');s=t.add_section();s.set_range(0,1488);ch=s.get_all_channels()[0]
    for f,v in [(0,0),(806,0),(813,.7),(817,.8),(824,0)]:ch.add_key(u.FrameNumber(f),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
if __name__=='__main__':
    build()
    L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert L.load_level(B+'/L_Reflux_PumpExchange')
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();seq=E.load_asset(B+'/Edit/LS_LockNine_Standalone_Performance')
    stage(seq,world,A,{a.get_actor_label():a for a in A.get_all_level_actors()});assert E.save_loaded_asset(seq,False) and L.save_current_level()
    print('EX47 SUCCESS')
