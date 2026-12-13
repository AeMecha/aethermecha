"""Build a self-contained maintenance set from the approved closed, parked EX-47E pose."""
from pathlib import Path
import json,sys
import unreal as u
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment'))
import build_looks as b
V=u.Vector; R=u.Rotator; C=u.LinearColor
F='/Game/AetherMecha/Research/MechBay'
S=b.D+'/SurfaceBenchmark/Materials/MI_'
OLD='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Industrial/Materials/'
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_'
DECK=OLD.split('/EX47E_Industrial')[0]+'/EX47E_DeckFit'
M=u.MaterialEditingLibrary; E=u.EditorAssetLibrary
L=b.LEVEL;A=b.ACTORS;P=u.MaterialProperty
def load(path):
    obj=u.load_asset(path);assert obj,path
    return obj
def coating():
    m=b.asset(F,'M_FieldCoating',u.Material,u.MaterialFactoryNew);M.delete_all_material_expressions(m)
    uv=b.expr(m,u.MaterialExpressionTextureCoordinate,-1560,-160)
    def tex(name,typ,coord,x,y):
        t=b.expr(m,u.MaterialExpressionTextureSample,x,y,texture=load(name),sampler_type=typ)
        assert M.connect_material_expressions(coord,'',t,'UVs');return t
    def par(n,val,y):return b.expr(m,u.MaterialExpressionScalarParameter,-520,y,parameter_name=n,default_value=val)
    def vec(n,val,y):return b.expr(m,u.MaterialExpressionVectorParameter,-520,y,parameter_name=n,default_value=C(*val,1))
    def uvscale(code,y):return b.custom(m,code,u.CustomMaterialOutputType.CMOT_FLOAT2,-1270,y,U=uv)
    mask=tex(OLD+'T_EX47E_Wear',u.MaterialSamplerType.SAMPLERTYPE_MASKS,uvscale('return U*1.37;',-320),-920,-320)
    dust=tex(Q+'IronColor',u.MaterialSamplerType.SAMPLERTYPE_COLOR,uvscale('return U*.62+.13;',-575),-920,-575)
    grit=tex(Q+'IronRough',u.MaterialSamplerType.SAMPLERTYPE_MASKS,uvscale('return U*2.7;',90),-920,90)
    norm=tex(Q+'IronNormal',u.MaterialSamplerType.SAMPLERTYPE_NORMAL,uvscale('return U*3.8;',360),-920,360)
    def connect(key,exp):
        assert M.connect_material_property(exp,'',getattr(P,'MP_'+key))
    chip=b.custom(m,'return smoothstep(.25,.73,W.r+.38*W.g)*Amount;',b.SCALAR,-380,-185,W=mask,Amount=par('Abrasion',.62,-90))
    connect('BASE_COLOR',b.custom(m,'float lum=dot(D.rgb,float3(.26,.58,.16));float3 coat=C.rgb*(.84+.35*saturate(lum*2.3))*(1.-.16*W.b);return lerp(coat,float3(.14,.15,.147)*(.82+.37*D.r),Chip);',b.RGB,150,-330,C=vec('Enamel',(.38,.355,.29),-560),D=dust,W=mask,Chip=chip))
    connect('ROUGHNESS',b.custom(m,'return clamp(R + .26*(G.r-.5)+.11*W.b-.13*Chip,.13,.89);',b.SCALAR,150,-40,R=par('Finish',.4,30),G=grit,W=mask,Chip=chip))
    connect('METALLIC',b.custom(m,'return lerp(Metal,.91,Chip);',b.SCALAR,150,155,Metal=par('Metal base',.01,160),Chip=chip))
    connect('NORMAL',b.custom(m,'return normalize(float3(N.xy*Gain,N.z));',b.RGB,150,365,N=norm,Gain=par('Micro relief',.42,360)))
    connect('ANISOTROPY',par('Grain',.11,560));M.recompile_material(m);b.save(m)
    finishes={}
    for n,tint,metal,r,chip,g,rel in [
        ('CeramicEnamel',(.400,.389,.324),.018,.40,.76,.08,.45),
        ('Replacement',(.44,.446,.405),.015,.34,.33,.08,.30),
        ('JointSteel',(.113,.132,.135),.91,.32,.36,.40,.41),
        ('Graphite',(.048,.056,.057),.75,.39,.40,.24,.38),
        ('Piston',(.52,.56,.55),.97,.19,.08,.44,.19),
        ('Rubber',(.015,.019,.020),0,.69,0,0,.21)]:
        mi=b.asset(F,'MI_'+n,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew);M.set_material_instance_parent(mi,m)
        M.set_material_instance_vector_parameter_value(mi,'Enamel',C(*tint,1))
        for k,val in [('Metal base',metal),('Finish',r),('Abrasion',chip),('Grain',g),('Micro relief',rel)]:M.set_material_instance_scalar_parameter_value(mi,k,val)
        M.update_material_instance(mi);b.save(mi);finishes[n]=mi
    return finishes
def spawn(cls,name,p,rot=None):
    a=A.spawn_actor_from_class(cls,V(*p),rot or R());a.set_actor_label(name);return a
def build():
    E.make_directory(F)
    path=F+'/L_ServiceBay'
    if E.does_asset_exist(path):
        assert L.load_level(path)
        for a in A.get_all_level_actors():
            if str(a.get_folder_path())=='Bench':A.destroy_actor(a)
    else:assert L.new_level(path)
    def mark(a):a.set_folder_path('Bench');return a
    mats=coating()
    pane=b.dup(OLD.replace('EX47E_Industrial','EX47E_ShoulderMounts')+'M_EX47E_Windshield',F+'/M_InspectionGlass')
    node=M.get_material_property_input_node(pane,P.MP_OPACITY)
    if isinstance(node,u.MaterialExpressionCustom):
        code=str(node.get_editor_property('code'))
        if 'BENCH_PANE' not in code:
            start=code.rfind('return ')
            if start>=0:
                node.set_editor_property('code',code[:start]+'return .085 + .32*F + .06*edge + .009*scratch; // BENCH_PANE')
                M.recompile_material(pane);b.save(pane)
    mats['Laminate']=pane
    concrete=b.asset(F,'MI_OiledConcrete',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
    M.set_material_instance_parent(concrete,load(S+'Concrete'))
    M.set_material_instance_vector_parameter_value(concrete,'Coating',C(.038,.040,.041,1))
    M.set_material_instance_vector_parameter_value(concrete,'Finish range',C(.46,.35,.08,1))
    M.set_material_instance_scalar_parameter_value(concrete,'Detail repetition',.79)
    M.update_material_instance(concrete);b.save(concrete)
    data=json.loads((HERE/'MechPose.json').read_text())
    origin=(-5665.,9300.,-2902.)
    for part in data:
        n=part['label']
        if any(i in n for i in ('Beam','Stairs','disturbed bay mist','operator visor','survey position fix','relief map')):continue
        a=mark(spawn(u.StaticMeshActor,n,tuple(x-y for x,y in zip(part['pos'],origin)),R(*part['rot'])))
        c=a.static_mesh_component;c.set_static_mesh(load(part['mesh']));a.set_actor_scale3d(V(*part['scale']))
        for i,k in enumerate(c.get_material_slot_names()):
            k=str(k);key={'Porcelain':'CeramicEnamel','Steel':'JointSteel','Graphite':'Graphite','Rubber':'Rubber','Chrome':'Piston','ExtractorEnamel':'CeramicEnamel','Windshield':'Laminate'}.get(k)
            if k=='Porcelain' and n.endswith('GauntletStarboard'):key='Replacement'
            c.set_material(i,mats[key] if key else load(part['slots'][k]))
    # Flash seating, casting bevels, inner/outer glazing and the approved orange guides are retained.
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    task=u.AssetImportTask();task.filename=str(HERE/'SM_ServiceBay.fbx');task.destination_path=F;task.automated=True;task.replace_existing=True;task.save=True
    opt=u.FbxImportUI();opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    opt.import_as_skeletal=False;opt.import_materials=False;opt.import_textures=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
    opt.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS;opt.static_mesh_import_data.combine_meshes=True;task.options=opt;b.TOOLS.import_asset_tasks([task])
    wall=mark(spawn(u.StaticMeshActor,'Ribbed service pit', (0,0,0)))
    c=wall.static_mesh_component;c.set_static_mesh(load(F+'/SM_ServiceBay'))
    finishes={'Slab':'Concrete','Patch':'Concrete','Rail':'RailSteel','Black':'DarkPlate','Zinc':'BrushedMetal','Pipe':'Oxidized','Rubber':'Gasket'}
    for i,k in enumerate(c.get_material_slot_names()):
        k=str(k);c.set_material(i,concrete if k in ('Slab','Patch') else load(S+finishes[k]) if k in finishes else load(OLD+'M_EX47E_'+('Stripe' if k=='Ochre' else 'Amber')))
    def rect(name,p,t,tint,lm,w,h,radius):
        lamp=mark(spawn(u.RectLight,name,p,u.MathLibrary.find_look_at_rotation(V(*p),V(*t))));c=lamp.light_component
        c.set_mobility(u.ComponentMobility.MOVABLE);c.set_light_color(C(*tint,1));c.set_intensity(lm)
        c.set_editor_property('source_width',w);c.set_editor_property('source_height',h);c.set_editor_property('attenuation_radius',radius);c.set_volumetric_scattering_intensity(.35)
    rect('Overhead service softbox',(-235,-150,536),(0,-5,207),(.61,.78,1),18500,148,57,580)
    rect('Hot rear gantry',(225,210,420),(5,0,237),(1,.45,.19),19000,46,96,576)
    rect('Floor return',(190,-263,100),(-30,0,137),(.37,.59,.68),1300,76,105,432)
    rect('Inspection glass strip',(-134,-234,254),(0,0,274),(.90,.79,.62),900,9,110,366)
    rect('Warm cockpit service socket',(0,7,294),(4,-54,279),(1,.31,.075),700,21,5,110)
    rect('Work lamp over rear shutter',(-305,348,272),(-305,505,185),(1,.48,.22),1100,81,16,475)
    rect('Grazing light down the rear wall',(215,372,370),(90,481,209),(.32,.56,.72),1150,56,24,510)
    spill=mark(spawn(u.SpotLight,'Light through hoist grating',(-159,214,480),u.MathLibrary.find_look_at_rotation(V(-159,214,480),V(44,-63,185))))
    lc=spill.light_component;lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_light_color(C(.41,.62,.78,1));lc.set_intensity(12500)
    lc.set_editor_property('attenuation_radius',620);lc.set_editor_property('inner_cone_angle',13);lc.set_editor_property('outer_cone_angle',30);lc.set_volumetric_scattering_intensity(1.7)
    fog=mark(spawn(u.ExponentialHeightFog,'Cool suspended dust',(0,0,19))).get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_editor_property('fog_density',.011);fog.set_volumetric_fog(True);fog.set_editor_property('volumetric_fog_distance',1950)
    fog.set_editor_property('volumetric_fog_extinction_scale',.75)
    p=(377,-795,169);target=(-42,0,213)
    cam=mark(spawn(u.CineCameraActor,'Service pit / three-quarter',p,u.MathLibrary.find_look_at_rotation(V(*p),V(*target))))
    lens=cam.get_cine_camera_component();fb=lens.filmback;fb.sensor_width=36.;fb.sensor_height=20.25;lens.filmback=fb
    lens.current_focal_length=35.5;lens.current_aperture=4.5
    fs=lens.focus_settings;fs.manual_focus_distance=(V(*p)-V(0,-46,298)).length();lens.focus_settings=fs
    pp=lens.post_process_settings
    for k,val in [('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL),('auto_exposure_apply_physical_camera_exposure',False),('auto_exposure_bias',-6.8),('bloom_intensity',.14),('vignette_intensity',.09),('motion_blur_amount',0.),('path_tracing_max_bounces',9),('path_tracing_enable_denoiser',True)]:
        pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,val)
    lens.post_process_settings=pp;lens.post_process_blend_weight=1.
    seq=b.asset(F,'LS_ServiceBay',u.LevelSequence,u.LevelSequenceFactoryNew)
    for tr in seq.get_tracks():seq.remove_track(tr)
    for bind in seq.get_bindings():bind.remove()
    seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(-48);seq.set_playback_end(5)
    bind=seq.add_possessable(cam);cut=seq.add_track(u.MovieSceneCameraCutTrack).add_section();cut.set_range(-48,5);cut.set_camera_binding_id(seq.get_binding_id(bind))
    b.save(seq);assert L.save_current_level()
    for n in ('A','B','C','Scout'):
        cfg=b.dup(DECK+'/MRQ_CabinFinish',F+'/MRQ_'+n)
        out=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);out.output_resolution=u.IntPoint(960,540) if n=='Scout' else u.IntPoint(1920,1080)
        out.use_custom_playback_range=True;out.custom_start_frame=0;out.custom_end_frame=1;out.file_name_format='{frame_number}'
        out.output_directory=u.DirectoryPath('{project_dir}/Saved/MovieRenders/MechBay/'+n)
        aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
        if n in ('B','C','Scout'):
            aa.temporal_sample_count=1;aa.spatial_sample_count={'B':16,'C':256,'Scout':1}[n]
            aa.override_anti_aliasing=True;aa.anti_aliasing_method=u.AntiAliasingMethod.AAM_NONE
        cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        if n=='B':
            for k,val in [('r.Lumen.HardwareRayTracing',1),('r.Lumen.HardwareRayTracing.LightingMode',1),('r.Lumen.Reflections.HardwareRayTracing',1),('r.Lumen.Reflections.DownsampleFactor',1),('r.Lumen.ScreenProbeGather.DownsampleFactor',8),('r.VolumetricFog.GridPixelSize',4),('r.VolumetricFog.GridSizeZ',128),('r.ScreenPercentage',100)]:
                cv.add_or_update_console_variable(k,val)
        if n=='C':
            for old in list(cfg.get_all_settings()):
                if type(old)==u.MoviePipelineDeferredPassBase:cfg.remove_setting(old)
            cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPass_PathTracer)
            cv.add_or_update_console_variable('r.PathTracing.Denoiser',1);cv.add_or_update_console_variable('r.PathTracing.MaxBounces',9)
        co=cfg.find_or_add_setting_by_class(u.MoviePipelineColorSetting);co.disable_tone_curve=True
        b.save(cfg)
        print('BAY_CONFIG',n,aa.temporal_sample_count,aa.spatial_sample_count,aa.engine_warm_up_count,aa.render_warm_up_count)
    print('BAY_COMPLETE',len(A.get_all_level_actors()))
build()
