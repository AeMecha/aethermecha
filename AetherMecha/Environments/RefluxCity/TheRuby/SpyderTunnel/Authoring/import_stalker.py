"""Unreal import for the far-bore creature, reverse walk, groom cache and sound stems."""
from pathlib import Path
import sys,json,unreal as u
folder=Path(__file__).resolve().parent;src=folder.parent/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel'
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def asset(name):
    a=E.load_asset(name);assert a,name;return a
def save(o):assert E.save_loaded_asset(o,False)
def import_asset(file,dest,opt=None):
    t=u.AssetImportTask();t.filename=str(file);t.destination_name=file.stem;t.destination_path=B+'/'+dest;t.automated=True;t.replace_existing=True;t.save=True
    if opt:t.options=opt
    tools.import_asset_tasks([t]);return asset(t.destination_path+'/'+file.stem)
def material(name):
    n='M_Stalker_'+name;path=B+'/Set/'+n
    m=asset(path) if E.does_asset_exist(path) else tools.create_asset(n,B+'/Set',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m);m.set_editor_property('two_sided',True);return m
def node(cls,**kw):
    n=M.create_material_expression(m,cls)
    for k,v in kw.items():n.set_editor_property(k,v)
    return n
def prop(n,p,pin=''):assert M.connect_material_property(n,pin,getattr(u.MaterialProperty,'MP_'+p))
def const(v):return node(u.MaterialExpressionConstant,r=v)
def color(c):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*c,1))
def code(source,inputmap,width):
    pins=[]
    for k,v in inputmap.items():
        pin=u.CustomInput();pin.set_editor_property('input_name',k);pins.append(pin)
    n=node(u.MaterialExpressionCustom,code=source,inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
    for k,v in inputmap.items():assert M.connect_material_expressions(v,'',n,k)
    return n
def finish(m):M.layout_material_expressions(m);M.recompile_material(m);save(m)
palette={
 'Ash':((.245,.185,.16),.81,.035),'Hide':((.13,.104,.09),.70,.09),'Suture':((.075,.032,.028),.43,.19),
 'Tendon':((.23,.080,.061),.34,.13),'Plate':((.115,.105,.098),.39,.86),'Cable':((.033,.028,.033),.37,.51),
 'Ferrule':((.44,.39,.33),.24,.86),'Gum':((.108,.017,.023),.125,.04),'Throat':((.017,.004,.007),.24,.02),
 'Tongue':((.16,.041,.047),.20,.04),'Tooth':((.61,.45,.31),.32,.32),'Socket':((.012,.008,.01),.12,.29),
 'WornTooth':((.39,.24,.13),.51,.08),'ScarEmber':((.9,.0001,.0002),.90,0.),'Ember':((.76,.001,.002),.22,.07),'EyeCore':((.90,.09,.054),.11,.04),'Spit':((.44,.27,.27),.06,.44)}
palette.update({'LidWet':((.065,.006,.013),.12,.09),'Gingiva':((.22,.032,.048),.24,.035),'SluiceLens':((.40,.014,.002),.26,.1),'Veil':((.08,.018,.01),.85,0.)})
mpath=B+'/Set/MPC_Crimstalker';mpc=asset(mpath) if E.does_asset_exist(mpath) else tools.create_asset('MPC_Crimstalker',B+'/Set',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
params=list(mpc.get_editor_property('scalar_parameters'))
count_before=len(params)
for n in ('HuntFrame','CoatLagX','CoatLagY','CoatTwist','PocketLHeight','PocketLSlope','PocketRHeight','PocketRSlope'):
    if n not in [str(p.get_editor_property('parameter_name')) for p in params]:
        prm=u.CollectionScalarParameter();prm.set_editor_property('parameter_name',n);prm.set_editor_property('default_value',0.);params.append(prm)
if len(params)!=count_before:mpc.set_editor_property('scalar_parameters',params);save(mpc)
def clock(name='HuntFrame'):return node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=name)
# The two fabric instances keep the resident shell and seam textures. Motion fades out above the vent.
ward='/Game/AetherMecha/Characters/Spyder/Materials/'
master=B+'/Performance/M_Spyder_SumpCoat'
m=asset(master) if E.does_asset_exist(master) else E.duplicate_asset(ward+'M_Spyder_Surface',master)
hem_source="float3 q=P-O;float hem=1.-smoothstep(53.,91.,q.z);return hem*float3(X-q.y*T,Y+q.x*T,.07*(abs(X)+abs(Y)));"
hem=M.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
if isinstance(hem,u.MaterialExpressionCustom):
    hem.set_editor_property('code',hem_source)
else:
    hem=code(hem_source,{'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionActorPositionWS),'X':clock('CoatLagX'),'Y':clock('CoatLagY'),'T':clock('CoatTwist')},3)
    prop(hem,'WORLD_POSITION_OFFSET')
finish(m)
for part in ('Shell','Lapel'):
    path=B+'/Performance/MI_Spyder_Sump'+part
    mi=asset(path) if E.does_asset_exist(path) else E.duplicate_asset(ward+'MI_Spyder_'+part,path)
    M.set_material_instance_parent(mi,m);save(mi)
# Occlude finger skin below the sewn lip while a hand is in its pocket.
# The line tracks the actual two-bone welt in the baked performance.
skin=B+'/Performance/M_Spyder_PocketLining'
m=asset(skin) if E.does_asset_exist(skin) else E.duplicate_asset(ward+'M_Spyder_Surface',skin)
m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
mask="float3 q=P-O;float seam=q.x>0?LH+LS*q.x:RH+RS*q.x;return (q.z<65.||abs(q.x)>36.||q.z>seam)?1.:0.;"
lining=M.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY_MASK)
if isinstance(lining,u.MaterialExpressionCustom):lining.set_editor_property('code',mask)
else:
    lining=code(mask,{'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionActorPositionWS),
        'LH':clock('PocketLHeight'),'LS':clock('PocketLSlope'),'RH':clock('PocketRHeight'),'RS':clock('PocketRSlope')},1)
    prop(lining,'OPACITY_MASK')
finish(m)
skin_instance=B+'/Performance/MI_Spyder_PocketLining'
mi=asset(skin_instance) if E.does_asset_exist(skin_instance) else E.duplicate_asset(ward+'MI_Spyder_Skin',skin_instance)
M.set_material_instance_parent(mi,m);save(mi)
mats={'Quicksilver':asset(B+'/Set/M_Sump_Quicksilver')}
for name,(col,rough,metal) in palette.items():
    m=material(name);mats[name]=m;pos=node(u.MaterialExpressionWorldPosition);offset=node(u.MaterialExpressionObjectPositionWS)
    vals={'P':pos,'O':offset,'C':color(col)}
    grain="""float3 q=P-O;
    float stria=sin(.96*q.z+.40*q.x+.58*q.y+1.3*sin(q.x*.35+q.z*.21));
    float mottle=sin(.19*q.x+.29*q.z+1.8*sin(q.y*.18))*cos(.21*q.y-.26*q.z);
    return C*(.79+.18*mottle+.075*stria+.095*sin(2.19*q.x+1.64*q.y)*cos(1.07*q.z));"""
    prop(code(grain,vals,3),'BASE_COLOR');prop(const(rough),'ROUGHNESS');prop(const(metal),'METALLIC')
    if name in ('Ash','Hide','Plate','Tendon'):
        normal=node(u.MaterialExpressionTextureSample,texture=asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_ConcreteNormal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        blend=node(u.MaterialExpressionLinearInterpolate);M.connect_material_expressions(color((0,0,1)),'',blend,'A');M.connect_material_expressions(normal,'RGB',blend,'B');M.connect_material_expressions(const(.24 if name=='Ash' else .34),'',blend,'Alpha');prop(blend,'NORMAL')
    if name in ('Ember','ScarEmber'):
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        fade='smoothstep(475.,525.,F)' if name=='ScarEmber' else 'smoothstep(393.,433.,F)'
        eye="""float2 d=2.*(UV-.5);float radius=length(d);
        float falloff=1.-smoothstep(.40,1.,radius);
        float grain=.97+.03*sin(19.*d.x+7.*d.y)*sin(13.*d.y-6.*d.x);
        float3 light=lerp(float3(.043,.0004,.0015),float3(1.26,.012,.025),falloff*grain);
        return light*WEIGHT*(.00008+.99992*FADE);"""
        prop(code(eye.replace('FADE',fade).replace('WEIGHT','.72' if name=='ScarEmber' else '1.0'),{'F':clock(),'UV':node(u.MaterialExpressionTextureCoordinate)},3),'EMISSIVE_COLOR')
    if name=='LidWet':
        prop(code("float facing=pow(1.-abs(dot(normalize(N),normalize(V))),3.2);return float3(.26,.010,.024)*(.08+.92*facing)*smoothstep(396.,446.,F);",{'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS),'F':clock()},3),'EMISSIVE_COLOR')
    if name=='Gingiva':
        m.set_editor_property('used_with_geometry_cache',True)
        prop(code("float3 q=P-O;float r=.5+.5*sin(q.x*6.7+q.z*3.7+1.6*sin(q.y*2.7));return .10+.23*r;",{'P':pos,'O':offset},1),'ROUGHNESS')
        prop(code("float3 q=P-O;float fiber=.5+.5*sin(5.3*q.x+2.7*q.z+1.8*sin(1.2*q.y));float pit=pow(.5+.5*cos(q.x*12.+q.y*6.-q.z*.8),13.)*pow(.5+.5*sin(q.z*13.-q.y*3.),4.);return lerp(float3(.068,.008,.013),float3(.31,.058,.063),fiber)*(1.-.56*pit);",{'P':pos,'O':offset},3),'BASE_COLOR')
    if name=='SluiceLens':
        prop(code("return float3(2.6,.032,.008)*.055*(1.-.999*smoothstep(337.,446.,F));",{'F':clock()},3),'EMISSIVE_COLOR')
    if name=='Veil':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        prop(color((.22,.037,.021)),'EMISSIVE_COLOR')
        prop(code("float2 q=(P-O).xz;float z=q.y-4.*sin(q.x*.047+F*.023)-2.4*sin(q.x*.087-F*.009);float center=-87.+167.*smoothstep(279.,477.,F);float haze=exp(-pow((q.x-center)/68.,2.)-pow(z/9.,2.));return .28*haze*(.67+.33*sin(q.x*.077+F*.022))*smoothstep(285.,328.,F)*(1.-smoothstep(430.,491.,F));",{'P':pos,'O':node(u.MaterialExpressionActorPositionWS),'F':clock()},1),'OPACITY')
    if name=='Spit':
        m.set_editor_property('used_with_geometry_cache',True)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        prop(const(.74),'OPACITY');view=node(u.MaterialExpressionCameraVectorWS);norm=node(u.MaterialExpressionPixelNormalWS)
        prop(code('float h=1-abs(dot(normalize(N),normalize(V)));float wet=smoothstep(476.,495.,F)*(1.-smoothstep(514.,539.,F))+.88*smoothstep(674.,694.,F)*(1.-smoothstep(713.,733.,F));return float3(.52,.25,.20)*(.03+.84*h*h)*wet;',{'N':norm,'V':view,'F':clock()},3),'EMISSIVE_COLOR')
    if name in ('Ash','Hide','Plate','Cable','Ferrule','Tendon','Suture'):
        active=node(u.MaterialExpressionScalarParameter,parameter_name='CrouchBody',use_custom_primitive_data=True,primitive_data_index=0)
        wpo="""float3 q=P-O;float3 h=(q-float3(-74,85,25))/float3(26,35,32),e=(q-float3(-69,54,63))/float3(20,24,26),s=(q-float3(-36,32,96))/float3(31,29,25),c=(q-float3(-4,9,85))/float3(40,34,30);float hand=exp(-dot(h,h)),el=exp(-dot(e,e)),sh=exp(-dot(s,s)),ch=exp(-dot(c,c));return I*smoothstep(365.,414.,F)*float3(-2.8*el-1.3*sh,1.3*hand+4.1*el+2*ch,-6.8*hand-5.4*el+5.1*sh-.8*ch);"""
        prop(code(wpo,{'P':pos,'O':node(u.MaterialExpressionActorPositionWS),'I':active,'F':clock()},3),'WORLD_POSITION_OFFSET')
    finish(m)
m=material('JawAlloy');m.set_editor_property('used_with_geometry_cache',True)
prop(color((.245,.21,.205)),'BASE_COLOR');prop(const(.95),'METALLIC');prop(const(.15),'ROUGHNESS')
# Reflection of the long utility slit in wet metal. Its angular width leaves
# the dark reflected tunnel between crests and never lights the chin behind it.
alloy_shader="""float3 n=normalize(N),v=normalize(V);
float3 r=reflect(-v,n);float band=exp(-pow((r.z-.23+.18*r.x)/.115,2.))*smoothstep(-.80,.15,r.y);
float second=exp(-pow((r.x+.48*r.z+.45)/.105,2.))*smoothstep(-.65,.25,r.y);
float edge=pow(1.-saturate(abs(dot(v,n))),4.);
float macro=smoothstep(778.,813.,F)*(1.-smoothstep(823.,838.,F));
macro*=1.-smoothstep(138.,255.,distance(P,C));
float gain=smoothstep(440.,480.,F)*(.022+.978*macro);
return gain*(band*float3(.72,.38,.32)+second*float3(.60,.54,.53)+edge*float3(.11,.056,.048)+float3(.009,.003,.003));"""
prop(code(alloy_shader,{'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS),'F':clock(),'P':node(u.MaterialExpressionWorldPosition),'C':node(u.MaterialExpressionCameraPositionWS)},3),'EMISSIVE_COLOR');finish(m)
m=material('Mercury');m.set_editor_property('used_with_geometry_cache',True)
prop(color((.35,.30,.30)),'BASE_COLOR');prop(const(.91),'METALLIC');prop(const(.24),'ROUGHNESS')
blade="""float3 n=normalize(N),v=normalize(V);float rim=pow(1.-abs(dot(n,v)),3.5);
float highlight=pow(saturate(dot(n,normalize(float3(-.65,-.58,.62)))),13.)+.75*pow(saturate(dot(reflect(-v,n),normalize(float3(-.68,.43,.58)))),21.);
float first=smoothstep(475.,492.,F)*(1.-smoothstep(516.,540.,F));float reach=smoothstep(674.,697.,F)*(1.-smoothstep(732.,746.,F));
float ridge1=exp(-pow((P.y-lerp(-736.,-706.,smoothstep(482.,525.,F)))/8.,2.));
float ridge2=exp(-pow((P.y-lerp(-738.,-651.,smoothstep(698.,740.,F)))/7.2,2.));
float shine=(first*(.06+.94*ridge1)+reach*(.045+.955*ridge2));
return shine*(rim*float3(.47,.24,.19)+highlight*float3(.94,.50,.39));"""
prop(code(blade,{'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS),'P':node(u.MaterialExpressionWorldPosition),'F':clock()},3),'EMISSIVE_COLOR');finish(m)
for name in ('LowLamp','DeepFlood'):
    old=asset(B+'/Set/M_Sump_'+('RedGlass' if name=='LowLamp' else 'Flood'))
    path=B+'/Set/M_Stalker_'+name
    m=asset(path) if E.does_asset_exist(path) else E.duplicate_asset(old.get_path_name().split('.')[0],path)
    previous=M.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
    if name=='LowLamp':
        prop(code("float y=P.y;float v=saturate((y+560.)/970.);float dead=exp(-pow((y+240.)/60.,2.));return float3(1.,.022,.005)*(.11+6.8*v*v)*(1.-.94*dead)*lerp(.075,1.,smoothstep(-680.,-360.,y));",{'P':node(u.MaterialExpressionWorldPosition)},3),'EMISSIVE_COLOR')
    else:
        normal=M.get_material_property_input_node(m,u.MaterialProperty.MP_NORMAL)
        shader="""float3 q=P-O,v=normalize(C-P),r=reflect(-v,normalize(float3(N.xy,1.)));float light=0;float ly[8]={-640,-240,135,500,865,1245,1620,2025};float power[8]={.18,.038,.53,.79,.91,.61,.95,.74};
        for(int i=0;i<8;i++){float3 l=float3((i%2==0?-204.:204.),ly[i],189.)-q;float d=length(l),h=saturate(dot(r,l/d));light+=power[i]*(1.9*pow(h,560.)+.20*pow(h,42.))/(1.+d*d*.000012);}
        float swing=lerp(-18.,1.,smoothstep(269.,365.,F));float3 l=float3(-36.+175.*sin(radians(swing)),-986.,316.-175.*cos(radians(swing)))-q;float d=length(l),h=saturate(dot(r,l/d));float strip=(5.8*pow(h,400.)+.35*pow(h,80.))/(1.+d*d*.000009);
        float cut=1.-.96*smoothstep(303.,349.,F)*exp(-pow((q.x+31.+3.2*sin(q.y*.051))/17.,2.));light+=strip*cut;
        light*=lerp(.055,1.,smoothstep(-640.,-375.,q.y));
        float radius=length(q.xy-float2(-102,-707)),wave=radius-max(0.,F-399.)*7.37;float crest=exp(-pow(wave/2.5,2.))+.32*exp(-pow((wave+8.)/2.8,2.));
        light+=.31*crest*smoothstep(399.,402.,F)*(1.-smoothstep(437.,452.,F))*(.58+.42*cos(q.x*.085+q.y*.115));
        light*=1.-.972*(1.-smoothstep(-690.,-530.,q.y))*smoothstep(417.,468.,F);return float3(light,.024*light,.008*light);"""
        prop(code(shader,{'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionActorPositionWS),'N':normal,'C':node(u.MaterialExpressionCameraPositionWS),'F':clock()},3),'EMISSIVE_COLOR')
    finish(m)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for f in sorted(src.glob('SM_Stalker_*.fbx')):
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False,import_animations=False,reset_to_fbx_on_material_conflict=True).items():opt.set_editor_property(k,v)
    opt.static_mesh_import_data.set_editor_property('combine_meshes',True);opt.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    ob=import_asset(f,'Set',opt);slots=list(ob.static_materials)
    for sl in slots:
        imported=str(sl.get_editor_property('imported_material_slot_name'))
        label=imported if imported in mats else str(sl.material_slot_name)
        sl.material_slot_name=label;sl.material_interface=mats[label]
    if f.stem=='SM_Stalker_Skull':
        assert {'Ember','ScarEmber'}<=set(str(sl.material_slot_name) for sl in slots),[str(sl.material_slot_name) for sl in slots]
    ob.static_materials=slots;save(ob)
sk=asset('/Game/AetherMecha/Characters/Spyder/SK_Spyder');opt=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_as_skeletal=True,import_mesh=False,import_animations=True,import_materials=False,import_textures=False,skeleton=sk.skeleton).items():opt.set_editor_property(k,v)
opt.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False);opt.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
take=import_asset(src/'A_Spyder_Backtrack.fbx','Performance',opt)
pose=u.AnimPoseExtensions.get_anim_pose_at_time(take,0,u.AnimPoseEvaluationOptions())
root=u.AnimPoseExtensions.get_ref_bone_pose(pose,'Root',u.AnimPoseSpaces.LOCAL)
con=take.controller;con.open_bracket('Backtrack | weight transfer and blinks',False)
positions=[root.translation+u.Vector(*q) for q in json.loads((src/'BacktrackHipOffsets.json').read_text())]
con.set_bone_track_keys('Root',positions,[root.rotation]*len(positions),[root.scale3d]*len(positions),False)
name=next(str(n) for n in sk.get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'))
ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):con.add_curve(ident,4,False)
curve={0.:0.,25.:0.}
for at in (.93,5.25,9.6,13.55,18.27,19.36,23.55):curve.update({at:0.,at+.072:.96,at+.135:.18,at+.20:0.})
con.set_curve_keys(ident,[u.RichCurveKey(time=k,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for k,v in sorted(curve.items())],False)
con.close_bracket(False);save(take)
for name in ('Air','Dread','Outline','Growl','ReturnBleed'):import_asset(src/('Hunt_'+name+'.wav'),'Audio')
sys.path.insert(0,str(folder.parent.parent/'SensualPrime/Authoring'));import handoff_performance as hp
hp.SOURCE=src;hp.DEST=B+'/Performance'
reference=asset(hp.DEST+'/GR_Spyder_Surveyor')
hp.import_hair('Spyder_BacktrackFollow',reference,refresh=True)
sys.path.insert(0,str(folder))
from crimstalker_import import install
install(globals())
from import_saliva import install as install_saliva
install_saliva()
print('STALKER IMPORT COMPLETE')
print('EX47 SUCCESS')

