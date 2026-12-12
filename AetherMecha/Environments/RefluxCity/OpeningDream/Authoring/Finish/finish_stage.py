"""Stage the film lighting, rail wake, and hero tread in the existing Opening Dream."""
import sys
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from departure_stage import B,E,A,levels,V,key
folder=B+'/Finish'
tools=u.AssetToolsHelpers.get_asset_tools()
lib=u.MaterialEditingLibrary
def material(name):
    path=folder+'/'+name
    m=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(m)
    return m
def expr(m,cls,**settings):
    n=lib.create_material_expression(m,cls)
    for k,v in settings.items():n.set_editor_property(k,v)
    return n
def custom(m,inputs,code,kind):
    n=expr(m,u.MaterialExpressionCustom,code=code,output_type=kind)
    pins=[]
    for k in inputs:
        p=u.CustomInput();p.set_editor_property("input_name",k);pins.append(p)
    n.set_editor_property("inputs",pins)
    for k,src in inputs.items():assert lib.connect_material_expressions(src,'',n,k)
    return n
def plug(m,node,prop):assert lib.connect_material_property(node,'',getattr(u.MaterialProperty,'MP_'+prop))
def finish(m):
    lib.layout_material_expressions(m);lib.recompile_material(m);assert E.save_loaded_asset(m,False)
def hardware():
    colors={'PressSteel':(.078,.070,.060,.61,.43),'RubbedEdge':(.25,.24,.205,.80,.31),'Grip':(.030,.027,.024,.03,.77),'RubbedGrip':(.083,.077,.071,.16,.53),'HeelRubber':(.059,.050,.045,.07,.61)}
    materials={}
    for name,(r,g,b,metal,rough) in colors.items():
        m=material('M_Kiln_'+name);uv=expr(m,u.MaterialExpressionTextureCoordinate)
        grain=custom(m,{'UV':uv},'''float2 p=UV*200.;
float abrasion=saturate(sin(p.x*8.+p.y*1.3)*.5+.5);
float fleck=frac(sin(dot(floor(p*8.),float2(93.9,17.2)))*14782.23);
float polish=exp(-dot((p-float2(-7.,0.))/float2(6.1,4.7),(p-float2(-7.,0.))/float2(6.1,4.7)));
return saturate(.35+.18*abrasion+.14*fleck+HEELS*polish);'''.replace('HEELS','.33' if name=='HeelRubber' else '.04'),u.CustomMaterialOutputType.CMOT_FLOAT1)
        col=custom(m,{'Wear':grain},f'return float3({r},{g},{b})*(.60+.85*Wear);',u.CustomMaterialOutputType.CMOT_FLOAT3)
        gloss=custom(m,{'Wear':grain},f'return saturate({rough}+.16-.30*Wear);',u.CustomMaterialOutputType.CMOT_FLOAT1)
        plug(m,col,'BASE_COLOR');plug(m,gloss,'ROUGHNESS');plug(m,expr(m,u.MaterialExpressionConstant,r=metal),'METALLIC');finish(m);materials[name]=m
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    for label,name in [('Kiln Gate local | fixed heel cup','SM_KilnHeelWell'),('Kiln Gate local | hinged traction tread','SM_KilnPressedTread')]:
        task=u.AssetImportTask();task.filename=str(here.parents[1]/'Source/Finish'/(name+'.fbx'));task.destination_path=folder;task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True
        ui=u.FbxImportUI();ui.automated_import_should_detect_type=False;ui.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;ui.import_mesh=True;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.generate_lightmap_u_vs=False;ui.static_mesh_import_data.auto_generate_collision=False
        task.options=ui;tools.import_asset_tasks([task])
        mesh=u.load_asset(folder+'/'+name);slots=mesh.static_materials
        for i,s in enumerate(slots):
            s.material_interface=materials[str(s.get_editor_property('imported_material_slot_name'))];slots[i]=s
        mesh.static_materials=slots;assert E.save_loaded_asset(mesh,False)
        actors[label].static_mesh_component.set_static_mesh(mesh)
def wake_material(mist):
    m=material('M_Rail_'+('Condensate' if mist else 'Motes'));m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('used_with_niagara_sprites',True)
    inputs={'UV':expr(m,u.MaterialExpressionTextureCoordinate),'P':expr(m,u.MaterialExpressionParticlePositionWS)}
    mpc=u.load_asset(B+'/Materials/MPC_Opening')
    for k,param in [('T','Seconds'),('Train','LocalTrainX')]:inputs[k]=expr(m,u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=param)
    code='''float2 uv=UV*2.-1.; float nose=Train+1579.;
float along=P.x-nose;
float shoulder=abs(P.y-5650.);
float side=exp(-pow((shoulder-175.)/175.,2.));
float range=exp(-pow((along-92.)/370.,2.))*side;
float height=saturate((P.z+4540.)/24.)*(1.-smoothstep(-4375.,-4310.,P.z));
float cue=smoothstep(50.12,50.63,T)*(1.-smoothstep(53.45,54.2,T));
float d=dot(uv,uv);
float wave=sin(P.x*.043+T*.91+uv.y*7.+sin(uv.x*7.+T*.4));
'''
    if mist:code+='return .14*range*height*cue*pow(saturate(1.-d),2.)*(.74+.26*wave);'
    else:code+='return .76*range*height*cue*exp(-5.*d)*(1.-smoothstep(.4,1.,d));'
    opacity=custom(m,inputs,code,u.CustomMaterialOutputType.CMOT_FLOAT1)
    plug(m,opacity,'OPACITY');plug(m,expr(m,u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*((.175,.215,.27) if mist else (.78,.89,1.)),1)),'EMISSIVE_COLOR')
    if mist:
        offset=custom(m,{'W':expr(m,u.MaterialExpressionWorldPosition),'Centre':inputs['P']},
            'float3 d=W-Centre;return float3(d.xy*10.,d.z*3.8);',u.CustomMaterialOutputType.CMOT_FLOAT3)
        plug(m,offset,'WORLD_POSITION_OFFSET')
    finish(m);return m
def rail_fx():
    mats={k:wake_material(k=='BlowingParticles') for k in ('BlowingParticles','HangingParticulates')}
    name='NS_KilnRailWake';path=folder+'/'+name
    s=u.load_asset(path) if E.does_asset_exist(path) else None
    if s is None:
        s=tools.create_asset(name,folder,u.NiagaraSystem,u.NiagaraSystemFactoryNew())
        ctx=u.FXConverterUtilitiesLibrary.create_system_conversion_context(s)
        for k in mats:ctx.add_template_emitter(k,'/Niagara/DefaultAssets/Templates/Emitters/'+k+'.'+k)
        ctx.finalize()
    s.set_editor_property('determinism',True);s.set_editor_property('random_seed',419)
    found=set()
    for r in u.ObjectIterator(u.NiagaraSpriteRendererProperties):
        p=r.get_path_name()
        if p.startswith(s.get_path_name()+':'):
            k=p.split(':')[1].split('.')[0]
            if k in mats:r.set_editor_property('material',mats[k]);found.add(k)
    assert found==set(mats),found
    assert E.save_loaded_asset(s,False)
    for side in [-1,1]:
        name='Kiln Gate | rail condensate '+('near' if side<0 else 'far')
        car=actors['Kiln Gate local'];a=actors.get(name) or A.spawn_actor_from_class(u.NiagaraActor,V(0,0,0))
        a.set_actor_label(name);a.set_folder_path('Kiln Gate / Air');a.tags=['OpeningDream']
        nc=a.get_component_by_class(u.NiagaraComponent);nc.set_asset(s);nc.set_auto_activate(False)
        snap=u.AttachmentRule.SNAP_TO_TARGET;a.attach_to_component(car.root_component,'',snap,snap,snap,False)
        nc.set_relative_location(V(1658,side*178,87),False,False)
        nc.set_relative_rotation(u.Rotator(yaw=160. if side<0 else 192.),False,False)
        for seq in seqs:
            b=next((b for b in seq.get_bindings() if str(b.get_display_name())==name),None) or seq.add_possessable(a)
            sub=next(iter(b.get_child_possessables()),None)
            if not sub:sub=seq.add_possessable(nc);sub.set_parent(b)
            track=next((t for t in sub.get_tracks() if isinstance(t,u.MovieSceneNiagaraSystemTrack)),None) or sub.add_track(u.MovieSceneNiagaraSystemTrack)
            if not track.get_sections():
                section=track.add_section();section.set_range(1152,1320);section.set_age_update_mode(u.NiagaraAgeUpdateMode.DESIRED_AGE)
def practical(name,pos,aim,cd,color,width,height,radius,parent=None):
    a=actors.get(name) or A.spawn_actor_from_class(u.RectLight,V(*pos))
    a.set_actor_label(name);a.set_folder_path('Lighting / Cinematic finish');a.tags=['OpeningDream']
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    if parent:
        rule=u.AttachmentRule.SNAP_TO_TARGET
        a.attach_to_component(parent.root_component,'',rule,rule,rule,False)
        c.set_relative_location(V(*pos),False,False);c.set_relative_rotation(u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim)),False,False)
    else:a.set_actor_location_and_rotation(V(*pos),u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim)),False,False)
    c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(cd);c.set_light_color(u.LinearColor(*color,1));c.set_attenuation_radius(radius);c.set_editor_property('source_width',width);c.set_editor_property('source_height',height);c.set_volumetric_scattering_intensity(.035);c.set_cast_shadows(True)
    return a
assert levels.load_level(B+'/L_OpeningDream')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
seqs=[u.load_asset(B+'/Edit/'+n) for n in ['LS_OpeningDream','LS_OpeningDream_Clean']]
hardware()
rail_fx()
post=actors['Cavern exposure and optical title'];pp=post.settings
for k,v in {'dynamic_global_illumination_method':u.DynamicGlobalIlluminationMethod.LUMEN,'reflection_method':u.ReflectionMethod.LUMEN,'lumen_scene_lighting_quality':2.,'lumen_scene_view_distance':34000.,'lumen_final_gather_quality':2.,'lumen_reflection_quality':2.}.items():
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.settings=pp
carriage=actors['Lantern loader | Carriage']
instrument=practical('Lantern | amber instrument return',(12,-54,91),(0,-29,127),2.8,(1,.36,.095),35,7,128,carriage)
for seq in seqs:
    label=instrument.get_actor_label()
    b=next((x for x in seq.get_bindings() if str(x.get_display_name())==label),None) or seq.add_possessable(instrument)
    comp=next(iter(b.get_child_possessables()),None)
    if not comp:comp=seq.add_possessable(instrument.light_component);comp.set_parent(b)
    tr=next(iter(comp.get_tracks()),None) or comp.add_track(u.MovieSceneFloatTrack)
    tr.set_property_name_and_path('Intensity','Intensity')
    for old in list(tr.get_sections()):tr.remove_section(old)
    s=tr.add_section();s.set_range(0,1992);ch=s.get_all_channels()[0]
    for f,v in [(0,2.8),(780,2.8),(797,8.5),(819,7.),(1992,7.)]:key(ch,f,v)
practical('Lantern | blue gallery reflection',(-94,-61,164),(17,-11,127),6.,(.22,.46,1.),59,11,229,carriage)
practical('Kiln Gate | reveal on the fault',(1870,6330,-4010),(2310,6970,-3710),390,(.26,.46,.81),170,55,1560)
tread=actors['Kiln Gate local | hinged traction tread']
practical('Kiln Gate | pedal inspection slit',(1489,-77,135),(1536,-16,110),1.7,(.65,.71,.82),15,2,118,actors['Kiln Gate local'])
# The cavern facades cover many angles in one mesh; give the software Lumen cache room for them.
sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for label in ('Bellows | lantern tenements','Eastern fault | lift cloister','Old kilns | column archive'):
    mesh=actors[label].static_mesh_component.static_mesh
    bs=sms.get_lod_build_settings(mesh,0)
    if bs.max_lumen_mesh_cards<48:
        bs.max_lumen_mesh_cards=48;bs.distance_field_resolution_scale=max(1.25,bs.distance_field_resolution_scale)
        sms.set_lod_build_settings(mesh,0,bs);assert E.save_loaded_asset(mesh,False)
for seq in seqs:assert E.save_loaded_asset(seq,False)
assert levels.save_current_level()
print('FINISH_STAGE_SAVED')
