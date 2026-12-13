"""Build three isolated Upper Line still experiments. Run with UnrealEditor-Cmd -ExecutePythonScript."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vesper_media import DIRECTORY as P, E, M, custom, expr

D = P + '/LookDevelopment'
Q = '/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_'
TOOLS = u.AssetToolsHelpers.get_asset_tools()
LEVEL = u.get_editor_subsystem(u.LevelEditorSubsystem)
EDITOR = u.get_editor_subsystem(u.UnrealEditorSubsystem)
ACTORS = u.get_editor_subsystem(u.EditorActorSubsystem)
PROP = u.MaterialProperty
V = u.Vector
COLOR = u.LinearColor
SCALAR = u.CustomMaterialOutputType.CMOT_FLOAT1
RGB = u.CustomMaterialOutputType.CMOT_FLOAT3

# Every optical choice has a related on-set choice. We keep the original fixed exposure.
LOOKS = {
 'A_Industrial': dict(display=10., windows=.75, fog=.012, canyon=.50, warm=1.40, key=1.0, rail=1.4,
                      polish=1.0, bloom=.65, threshold=.80, fft=False, shoulder=.30, toe=.52),
 'B_Ethereal': dict(display=17., windows=.37, fog=.015, canyon=1.8, warm=.22, key=1.8, rail=.70,
                    polish=.58, bloom=1.1, threshold=1.45, fft=True, shoulder=.31, toe=.57),
 'C_Hybrid': dict(display=13., windows=.57, fog=.014, canyon=1.18, warm=.80, key=1.46, rail=1.10,
                  polish=.87, bloom=.82, threshold=1.0, fft=False, shoulder=.30, toe=.54)
}

def dup(src, dest):
    return E.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(src, dest)

def asset(folder, name, kind, factory):
    path = folder+'/'+name
    return E.load_asset(path) if E.does_asset_exist(path) else TOOLS.create_asset(name,folder,kind,factory())

def save(obj):
    assert obj and E.save_loaded_asset(obj,False), obj

def finish_master():
    m = asset(D,'M_SurfaceFinish',u.Material,u.MaterialFactoryNew)
    M.delete_all_material_expressions(m)
    uv=expr(m,u.MaterialExpressionTextureCoordinate,-1050,20)
    def par(name,v,x,y):
        return expr(m,u.MaterialExpressionScalarParameter,x,y,parameter_name=name,default_value=v)
    tiling=par('Repeat',1.,-1050,160)
    coord=custom(m,'return UV*Freq;',u.CustomMaterialOutputType.CMOT_FLOAT2,-820,100,UV=uv,Freq=tiling)
    def sample(name,tex,typ,y):
        n=expr(m,u.MaterialExpressionTextureSampleParameter2D,-570,y,parameter_name=name,texture=u.load_asset(Q+tex),sampler_type=typ)
        assert M.connect_material_expressions(coord,'',n,'UVs')
        return n
    rough=sample('Breakup','IronRough',u.MaterialSamplerType.SAMPLERTYPE_MASKS,-110)
    normal=sample('Relief','IronNormal',u.MaterialSamplerType.SAMPLERTYPE_NORMAL,600)
    tint=expr(m,u.MaterialExpressionVectorParameter,-580,-440,parameter_name='Albedo',default_value=COLOR(.22,.26,.27,1))
    def connect(node,p):
        assert M.connect_material_property(node,'',p)
    connect(custom(m,'return Tint.rgb*(.90+.19*saturate(R.r));',RGB,20,-320,Tint=tint,R=rough),PROP.MP_BASE_COLOR)
    connect(custom(m,'return saturate(FloorR+Span*saturate((R.r-.34)*2.15+.36));',SCALAR,20,-15,
                   R=rough,FloorR=par('Minimum roughness',.26,-570,65),Span=par('Roughness spread',.27,-570,190)),PROP.MP_ROUGHNESS)
    connect(par('Metal',0.,20,245),PROP.MP_METALLIC)
    connect(par('Brush directionality',0.,20,370),PROP.MP_ANISOTROPY)
    connect(custom(m,'return normalize(float3(N.xy*ReliefScale,N.z));',RGB,20,510,N=normal,ReliefScale=par('Relief scale',.38,-570,805)),PROP.MP_NORMAL)
    M.recompile_material(m)
    save(m)
    return m

# Colors are linear reflectance. Painted steel and concrete use dielectric shading.
FINISHES = {
 'Concrete': ((.19,.18,.17),0.,.69,.20,.67,.8,'Concrete'),
 'Enamel': ((.082,.132,.161),0.,.28,.30,.24,.75,'Iron'),
 'Nickel': ((.64,.69,.71),.98,.19,.22,.24,1.6,'Iron'),
 'Cladding': ((.31,.35,.37),.78,.28,.33,.48,.86,'Iron'),
 'DampRoof': ((.12,.145,.16),.46,.16,.44,.50,.78,'Iron'),
 'Polymer': ((.029,.033,.038),0.,.49,.22,.20,1.35,'Iron'),
}
def finishes(folder, conf, master):
    result={}
    for name,(tint,metal,low,spread,relief,tile,tex) in FINISHES.items():
        obj=asset(folder,'MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
        M.set_material_instance_parent(obj,master)
        M.set_material_instance_vector_parameter_value(obj,'Albedo',COLOR(*tint,1))
        if name=='DampRoof':
            # Cut the broad hot reflection while keeping narrow wet catches across the roof ribs.
            cool=(1.4-conf['warm'])/1.18
            tint=tuple(v*(1.-.61*cool) for v in tint)
            M.set_material_instance_vector_parameter_value(obj,'Albedo',COLOR(*tint,1))
            low+=.12*cool
            metal*=1.-.5*cool
        for key,val in {'Metal':metal,'Minimum roughness':low+(1-conf['polish'])*.24,'Roughness spread':spread,
                        'Brush directionality':.53 if name=='Nickel' else .0,'Repeat':tile,'Relief scale':relief*(.68+.32*conf['polish'])}.items():
            M.set_material_instance_scalar_parameter_value(obj,key,val)
        for param,suffix in [('Relief','Normal'),('Breakup','Rough')]:
            M.set_material_instance_texture_parameter_value(obj,param,u.load_asset(Q+tex+suffix))
        M.update_material_instance(obj)
        save(obj)
        result[name]=obj
    return result

def signage(folder,conf):
    screen=dup(P+'/M_VesperAirDisplay',folder+'/M_Display')
    old=u.load_asset(P+'/M_VesperAirDisplay')
    code=M.get_material_property_input_node(old,PROP.MP_EMISSIVE_COLOR).get_editor_property('code')
    # Lift the bright print more strongly than the midtone face. Same MediaTexture and UV fit.
    code=code.replace('Pixel.rgb * 5.15','Pixel.rgb * lerp(5.0,'+str(conf['display'])+',smoothstep(.05,.55,dot(Pixel.rgb,float3(.2126,.7152,.0722))))')
    M.get_material_property_input_node(screen,PROP.MP_EMISSIVE_COLOR).set_editor_property('code',code)
    M.recompile_material(screen)
    save(screen)
    glass=dup(P+'/M_InhabitedGlazing',folder+'/M_LeasedGlass')
    src=M.get_material_property_input_node(u.load_asset(P+'/M_InhabitedGlazing'),PROP.MP_EMISSIVE_COLOR).get_editor_property('code')
    M.get_material_property_input_node(glass,PROP.MP_EMISSIVE_COLOR).set_editor_property('code',src.replace('(room*lumen)',f"(room*lumen*{conf['windows']:.3f})"))
    M.get_material_property_input_node(glass,PROP.MP_METALLIC).set_editor_property('r',0.)
    M.get_material_property_input_node(glass,PROP.MP_BASE_COLOR).set_editor_property('constant',COLOR(.016,.036,.049,1))
    M.recompile_material(glass)
    save(glass)
    replacements={'M_VesperAirDisplay':screen}
    for i,label in enumerate(('MI_OfficeGlass','MI_LeaseGlass')):
        mi=asset(folder,label,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
        M.set_material_instance_parent(mi,glass)
        M.set_material_instance_scalar_parameter_value(mi,'Plan',float(i))
        M.update_material_instance(mi)
        save(mi)
        replacements[label]=mi
    return replacements

def set_finishes(actors, mats, overwrites):
    slots={'Concrete':'Concrete','Panel':'Enamel','Paint':'Enamel','RailEnamel':'Enamel','Shell':'Cladding','Iron':'Cladding',
           'Roof':'DampRoof','RailRoof':'DampRoof','Dark':'Polymer','Carbon':'Polymer','CabLining':'Polymer','RailSkirt':'Polymer',
           'Edge':'Nickel','TrainNickel':'Nickel','TreadSteel':'Nickel'}
    heroes=('Vesper municipal','Condenser 04','West lung / atmospheric','High transfer / girder','South gallery / service span',
            'Transfer / enclosed','Secondary line / curved','Passenger car /','Night local /','Crossing /')
    count=0
    for name,a in actors.items():
        if not isinstance(a,u.StaticMeshActor): continue
        comp=a.static_mesh_component
        for i,slot in enumerate(comp.get_material_slot_names()):
            mat=comp.get_material(i)
            if not mat: continue
            new=overwrites.get(mat.get_name())
            if new is None and name.startswith(heroes):
                new=mats.get(slots.get(str(slot)))
            if new:
                comp.set_material(i,new)
                count+=1
    return count

def lamp(label,pos,aim,color,power,width,height,radius,scattering):
    a=ACTORS.spawn_actor_from_class(u.RectLight,V(*pos),u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim)))
    a.set_actor_label(label)
    a.set_folder_path('Look study / motivated light')
    c=a.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_light_color(COLOR(*color,1))
    c.set_intensity(power)
    c.set_editor_property('source_width',width)
    c.set_editor_property('source_height',height)
    c.set_editor_property('attenuation_radius',radius)
    c.set_volumetric_scattering_intensity(scattering)
    c.set_cast_shadows(True)
    c.set_editor_property('contact_shadow_length',.045)
    return c

def district_air(folder, conf):
    mat=dup(P+'/M_CondenserWardAir',folder+'/M_DistrictAir')
    source=Path(__file__).with_name('canyon_air.ush').read_text()
    for key,val in [('VESPER_AIR',conf['key']),('CANYON_AIR',conf['canyon']**1.6),
                    ('SHADOW_TRANS',.53 if conf['fft'] else .66)]:
        source=source.replace(key,str(val))
    M.get_material_property_input_node(mat,PROP.MP_EMISSIVE_COLOR).set_editor_property('code',source)
    M.recompile_material(mat)
    save(mat)
    return mat

def lighting(actors, conf, folder):
    pp=actors['Night stock']
    settings=pp.get_editor_property('settings')
    def grade(name,value):
        settings.set_editor_property('override_'+name,True)
        settings.set_editor_property(name,value)
    for name,val in [('bloom_method',u.BloomMethod.BM_FFT if conf['fft'] else u.BloomMethod.BM_SOG),
                     ('bloom_intensity',conf['bloom']),('color_saturation_midtones',u.Vector4(1.04,1.04,1.04,1.0)),('bloom_threshold',conf['threshold']),
                     ('film_toe',conf['toe']),('film_shoulder',conf['shoulder']),('film_slope',.90),
                     ('lumen_scene_view_distance',54000.),('lumen_max_trace_distance',52000.),
                     ('lumen_scene_lighting_quality',2.5),('lumen_scene_detail',2.5),('lumen_reflection_quality',2.5),
                     ('local_exposure_highlight_contrast_scale',1.),('local_exposure_shadow_contrast_scale',1.)]:
        grade(name,val)
    if conf['fft']:
        for key,val in [('bloom_convolution_texture',u.load_asset('/Engine/EngineMaterials/DefaultBloomKernel')),
                        ('bloom_convolution_size',.13),('bloom_convolution_scatter_dispersion',.48),
                        ('bloom_convolution_intensity',.96)]:
            grade(key,val)
    layers=settings.weighted_blendables
    layers.array=[]
    settings.weighted_blendables=layers
    pp.set_editor_property('settings',settings)
    pp.add_or_update_blendable(district_air(folder,conf),1.)
    fog=actors['Air between the rail decks'].get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_editor_property('fog_density',conf['fog'])
    fog.set_editor_property('fog_inscattering_luminance',COLOR(.006,.012,.023,1))
    fog.set_volumetric_fog_extinction_scale(.80)
    fog.set_volumetric_fog_distance(65000.)
    # Different pools occupy different transects of the city. Dark structure is left between them.
    k=conf['key']; w=conf['warm']; h=conf['canyon']; r=conf['rail']
    specs=[
      ('VESPER / carrier wrap',(21180,6070,5010),(21700,6930,3270),(.042,.68,1.),36500*k,1500,2100,4900,.55),
      ('VESPER / compressor reflection',(20580,5750,3070),(19080,5560,1750),(.065,.74,.94),16200*k,2050,690,5100,.55),
      ('Service fluorescent / carriage edge',(15700,-720,410),(15150,5,170),(.31,.77,.88),7400*r,2350,70,3200,.11),
      ('Furnace / copper return',(15100,2560,1860),(13510,3170,1240),(1.,.30,.062),7800*w*w,740,150,3400,.20),
      ('Clerestory / grazing arc',(12180,1750,2170),(13900,3210,1530),(.35,.58,.82),2500*r,220,1300,4800,.16),
      ('District / deep cobalt',(22500,13600,-1600),(18400,14100,3300),(.038,.165,1.),64000*h,2350,1050,12500,1.85),
      ('District / cyan lift shaft',(16200,10200,-2440),(18850,10500,980),(.026,.57,.78),30500*h,1800,1050,9000,1.25),
      ('Kiln / red glass service beacon',(12600,7030,3750),(11980,7970,3440),(.95,.026,.012),4200*k,460,110,2000,.55)
    ]
    for s in specs: lamp(*s)
    for name,a in actors.items():
        if isinstance(a,u.RectLight) and name.startswith(('Clerestory / spill','Duct rim / sodium','West lung / furnace','Western arcade / amber','Archive vent / tungsten')):
            a.light_component.set_intensity(a.light_component.intensity*w)
    actors['Blue return off the cavern'].light_component.set_intensity(.52 if conf['fft'] else .70)
    for name,pos,radius,ext,color,emission in [
        ('Vesper carrier air',(21750,7350,3240),2750,.28,(.14,.65,.77),(.001,.012,.016)),
        ('Blue downshaft',(20400,16200,-1200),6650,.39,(.16,.36,.81),(.0008,.005,.023)),
        ('Deep cyan return',(13600,13200,-3200),5100,.29,(.12,.63,.70),(.0006,.013,.018))]:
        a=ACTORS.spawn_actor_from_class(u.LocalFogVolume,V(*pos))
        a.set_actor_label(name)
        a.set_folder_path('Look study / district air')
        a.set_actor_scale3d(V(radius/500.,radius/500.,radius/500.))
        c=a.get_component_by_class(u.LocalFogVolumeComponent)
        c.set_radial_fog_extinction(ext*h)
        c.set_height_fog_extinction(0)
        c.set_fog_albedo(COLOR(*color,1))
        c.set_fog_emissive(COLOR(*(v*h for v in emission),1))
        c.set_fog_phase_g(.37)

def preset(folder):
    cfg=dup(P+'/MRQ_UpperLine_Final',folder+'/MRQ_Review')
    dest=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    dest.output_directory=u.DirectoryPath('{project_dir}/Saved/MovieRenders/UpperLineLooks/'+folder.split('/')[-1])
    dest.output_resolution=u.IntPoint(1920,1080)
    dest.output_frame_step=1
    dest.file_name_format='{frame_number}'
    dest.use_custom_playback_range=True
    dest.custom_start_frame=399
    dest.custom_end_frame=409
    ext=cfg.find_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    if ext: cfg.remove_setting(ext)
    cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
    aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.use_camera_cut_for_warm_up=False
    aa.engine_warm_up_count=24
    aa.render_warm_up_count=12
    aa.render_warm_up_frames=True
    cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    cv.add_or_update_console_variable('r.Shadow.Virtual.Enable',1.)
    cv.add_or_update_console_variable('r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel',32.)
    save(cfg)

def build(tag,conf,master):
    folder=D+'/'+tag
    map_path=folder+'/L_Review'
    assert LEVEL.load_level(P+'/L_UpperLine')
    original_power={a.get_name():a.light_component.intensity for a in ACTORS.get_all_level_actors() if isinstance(a,u.RectLight)}
    if not E.does_asset_exist(map_path):
        assert u.EditorLoadingAndSavingUtils.save_map(EDITOR.get_editor_world(),map_path)
    assert LEVEL.load_level(map_path)
    world=EDITOR.get_editor_world()
    assert world.get_path_name().split('.')[0]==map_path
    for a in ACTORS.get_all_level_actors():
        if str(a.get_folder_path()).startswith('Look study /'):
            ACTORS.destroy_actor(a)
        elif isinstance(a,u.RectLight) and a.get_name() in original_power:
            a.light_component.set_intensity(original_power[a.get_name()])
    actors={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    count=set_finishes(actors,finishes(folder,conf,master),signage(folder,conf))
    lighting(actors,conf,folder)
    # Possessables are resolved by level path in this project. Only rebind on the duplicate.
    seq=dup(P+'/LS_UpperLine',folder+'/LS_Review')
    for a in actors.values():
        if isinstance(a,u.LevelSequenceActor): a.set_sequence(seq)
    assert u.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
    u.get_editor_subsystem(u.LevelSequenceEditorSubsystem).fix_actor_references()
    root=[b for b in seq.get_bindings() if not b.get_parent().is_valid()]
    assert all(seq.locate_bound_objects(b,world) for b in root)
    save(seq)
    u.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    assert LEVEL.save_current_level()
    preset(folder)
    print('LOOK_SAVED',tag,count,len(root))

if __name__=='__main__':
    master=finish_master()
    for label,config in LOOKS.items(): build(label,config,master)
