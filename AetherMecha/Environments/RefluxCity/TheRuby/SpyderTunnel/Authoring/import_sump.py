from pathlib import Path
import json,math,unreal as u
src=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel';C='/Game/AetherMecha/Characters/Spyder'
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
for folder in ('','/Set','/Performance','/Audio','/Edit'):E.make_directory(B+folder)
def load(p):
    v=E.load_asset(p);assert v,p;return v
def imp(path,name,directory,opt=None):
    t=u.AssetImportTask();t.filename=str(path);t.destination_name=name;t.destination_path=B+directory;t.replace_existing=True;t.automated=True;t.save=True
    if opt:t.options=opt
    tools.import_asset_tasks([t]);return load(B+directory+'/'+name)
def material(n):
    name='M_Sump_'+n;path=B+'/Set/'+name
    m=load(path) if E.does_asset_exist(path) else tools.create_asset(name,B+'/Set',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m);m.set_editor_property('two_sided',True);return m
def node(cls,**properties):
    q=M.create_material_expression(m,cls)
    for k,v in properties.items():q.set_editor_property(k,v)
    return q
def conn(q,p,out=''):assert M.connect_material_property(q,out,getattr(u.MaterialProperty,'MP_'+p))
def custom(code,params,width):
    pins=[]
    for n in params:
        pin=u.CustomInput();pin.set_editor_property('input_name',n);pins.append(pin)
    q=node(u.MaterialExpressionCustom,code=code,inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
    for k,(v,pin) in params.items():assert M.connect_material_expressions(v,pin,q,k)
    return q
def rgb(color):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*color,1))
def scalar(x):return node(u.MaterialExpressionConstant,r=x)
def save(m):M.layout_material_expressions(m);M.recompile_material(m);assert E.save_loaded_asset(m,False)
mats={}
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_'
for k,surface,tint,rough,metal in [
    ('Concrete','Concrete',(.49,.48,.45),.63,.05),('Paving','Concrete',(.33,.32,.31),.46,.12),('GreyChip','Concrete',(.39,.36,.34),.52,.1),
    ('Coal','Concrete',(.12,.13,.14),.60,.16),('Ballast','Concrete',(.18,.16,.15),.46,.10),
    ('Iron','Iron',(.28,.27,.25),.38,.57),('Oxide','Iron',(.47,.26,.19),.54,.43),('Cable','Iron',(.095,.093,.090),.43,.08)]:
    m=mats[k]=material(k)
    alb=node(u.MaterialExpressionTextureSample,texture=load(Q+surface+'Color'));normal=node(u.MaterialExpressionTextureSample,texture=load(Q+surface+'Normal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mix=node(u.MaterialExpressionMultiply);M.connect_material_expressions(alb,'RGB',mix,'A');M.connect_material_expressions(rgb(tint),'',mix,'B')
    conn(mix,'BASE_COLOR');conn(normal,'NORMAL','RGB');conn(scalar(rough),'ROUGHNESS');conn(scalar(metal),'METALLIC');save(m)
m=mats['RedGlass']=material('RedGlass');conn(rgb((.13,.004,.001)),'BASE_COLOR');conn(rgb((8.2,.15,.035)),'EMISSIVE_COLOR');conn(scalar(.26),'ROUGHNESS');save(m)
m=mats['BlackChrome']=material('BlackChrome');conn(rgb((.09,.078,.072)),'BASE_COLOR');conn(scalar(.75),'METALLIC');conn(scalar(.26),'ROUGHNESS')
pos=node(u.MaterialExpressionWorldPosition);time=node(u.MaterialExpressionTime)
conn(custom('return float3(.9*sin(P.y*.19+T*5.),.5*cos(P.x*.24+T*4.),.8*sin(P.y*.13-T*4.2));',{'P':(pos,''),'T':(time,'')},3),'WORLD_POSITION_OFFSET');save(m)
# A wet metallic coat; the glancing reflection is red light from the existing
# practicals. Preserve the continuity of the sensory wire's slender silhouette.
m=mats['Quicksilver']=material('Quicksilver')
conn(rgb((.53,.53,.54)),'BASE_COLOR');conn(scalar(.86),'METALLIC');conn(scalar(.16),'ROUGHNESS')
m.set_editor_property('used_with_geometry_cache',True)
view=node(u.MaterialExpressionCameraVectorWS);normal=node(u.MaterialExpressionPixelNormalWS)
shine="float edge=pow(1-abs(dot(normalize(N),normalize(V))),2.8); float lane=pow(saturate(dot(normalize(N),normalize(float3(-.65,-.58,.62)))),9.); return (edge*.67+lane*.81)*float3(1.,.46,.37);"
conn(custom(shine,{'V':(view,''),'N':(normal,'')},3),'EMISSIVE_COLOR');save(m)
m=mats['WaterRim']=material('WaterRim');conn(rgb((.015,.016,.017)),'BASE_COLOR');conn(scalar(.13),'ROUGHNESS');conn(scalar(.43),'METALLIC')
conn(rgb((.014,.0009,.0003)),'EMISSIVE_COLOR');save(m)
m=mats['Flood']=material('Flood');pos=node(u.MaterialExpressionWorldPosition);time=node(u.MaterialExpressionTime)
code="""float2 p=(P.xy-O.xy)*.01;
float2 n=float2(.036*cos(p.x*6.2+p.y*1.1+T*.92)+.019*cos(p.y*12.+p.x*4.-T*1.8),.047*sin(p.y*5.5+p.x*2.-T*.79)+.023*sin(p.x*15.+p.y*7.+T));
float2 drips[5]={float2(-.65,2.1),float2(.84,3.38),float2(-.72,6.),float2(.42,.64),float2(1.30,8.6)};
for(int i=0;i<5;i++){float2 d=p-drips[i];float l=max(.001,length(d));float a=frac(T*.62+i*.37)*1.8;float front=l-a*.93;n+=d/l*.16*cos(front*73.)*exp(-abs(front)*10.-l*1.3)*smoothstep(0.,.09,a);}
return normalize(float3(n,1.));"""
origin=node(u.MaterialExpressionActorPositionWS)
normal=custom(code,{'P':(pos,''),'O':(origin,''),'T':(time,'')},3);conn(normal,'NORMAL')
conn(rgb((.017,.014,.013)),'BASE_COLOR');conn(scalar(.21),'ROUGHNESS');conn(scalar(.45),'METALLIC')
# Red specular reflections from the positions of the practicals, including bulbs off screen.
mir="""float2 n=N.xy;float3 view=normalize(C-P);float3 r=reflect(-view,normalize(float3(n,1.)));float light=0;
float ly[8]={-640,-240,135,500,865,1245,1620,2025};
for(int i=0;i<8;i++){float3 to=O+float3((i%2==0?-204.:204.),ly[i],189.)-P;float d=length(to);float h=saturate(dot(r,to/d));light+=(1.9*pow(h,560.)+.20*pow(h,42.))/(1.+d*d*.000012);}
return float3(light,light*.018,light*.004);"""
conn(custom(mir,{'N':(normal,''),'P':(pos,''),'O':(origin,''),'C':(node(u.MaterialExpressionCameraPositionWS),'')},3),'EMISSIVE_COLOR');save(m)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for f in sorted(src.glob('SM_*.fbx')):
    if f.name.startswith('SM_Stalker_'):continue
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False,import_animations=False).items():opt.set_editor_property(k,v)
    opt.static_mesh_import_data.set_editor_property('combine_meshes',True);opt.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    ob=imp(f,f.stem,'/Set',opt);slots=list(ob.static_materials)
    for sl in slots:sl.material_interface=mats[str(sl.material_slot_name)]
    ob.static_materials=slots;E.save_loaded_asset(ob,False)
# Import the fully deforming mercury surface with a one-to-one frame clock.
abc=u.AbcImportSettings();abc.import_type=u.AlembicImportType.GEOMETRY_CACHE
conversion=abc.conversion_settings;conversion.preset=u.AbcConversionPreset.CUSTOM;conversion.scale=u.Vector(1,1,1);conversion.rotation=u.Vector();abc.conversion_settings=conversion
sampling=abc.sampling_settings;sampling.frame_start=0;sampling.frame_end=494;sampling.skip_empty=False;abc.sampling_settings=sampling
geometry=abc.geometry_cache_settings;geometry.flatten_tracks=True;geometry.compressed_position_precision=.012
geometry.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT
abc.geometry_cache_settings=geometry
task=u.AssetImportTask();task.filename=str(src/'GC_SumpMercury.abc');task.destination_name='GC_SumpMercury';task.destination_path=B+'/Set'
task.automated=True;task.replace_existing=True;task.save=True;task.factory=u.AlembicImportFactory();task.options=abc
tools.import_asset_tasks([task]);mercury=load(B+'/Set/GC_SumpMercury');assert isinstance(mercury,u.GeometryCache)
mercury.set_editor_property('materials',[mats['Quicksilver']]);E.save_loaded_asset(mercury,False)
sk=load(C+'/SK_Spyder');op=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_as_skeletal=True,import_mesh=False,import_animations=True,import_materials=False,import_textures=False,skeleton=sk.skeleton).items():op.set_editor_property(k,v)
op.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False);op.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
take=imp(src/'A_Spyder_Search.fbx','A_Spyder_Search','/Performance',op)
pose=u.AnimPoseExtensions.get_anim_pose_at_time(take,0,u.AnimPoseEvaluationOptions());root=u.AnimPoseExtensions.get_ref_bone_pose(pose,'Root',u.AnimPoseSpaces.LOCAL)
con=take.controller;con.open_bracket('Search pose and recorded speech',False)
# FBX folds the pelvis translation into the scene root. Restore the small
# weight transfers while retaining the canonical VRM root orientation and scale.
hip_offsets=json.loads((src/'SearchHipOffsets.json').read_text())
positions=[root.translation+u.Vector(*offset) for offset in hip_offsets]
con.set_bone_track_keys('Root',positions,[root.rotation]*len(positions),[root.scale3d]*len(positions),False)
names=list(map(str,sk.get_all_morph_target_names()))
def addcurve(suffix,values):
    name=next(n for n in names if n.endswith(suffix));id=u.AnimationCurveIdentifier();id.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):con.add_curve(id,4,False)
    con.set_curve_keys(id,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in sorted(values.items())],False)
speech=json.loads((src/'SearchVisemes.json').read_text())
for column,vowel in enumerate(speech['targets']):
    addcurve('Fcl_MTH_'+vowel,{frame/speech['fps']:row[column] for frame,row in enumerate(speech['weights'])})
v={0.:0.,494/24:0.}
for t in (1.11,5.8,8.0,11.41,15.62,19.34):v.update({t:0.,t+.06:.93,t+.15:.05,t+.19:0.})
addcurve('Fcl_EYE_Close',v)
con.close_bracket(False);E.save_loaded_asset(take,False)
for f in ('Spyder_Dialogue','Underworks_Ambience','Sump_DialoguePerspective','Sump_PipeTick'):imp(src/(f+'.wav'),'SW_'+f,'/Audio')
print('EX47 SUCCESS')

