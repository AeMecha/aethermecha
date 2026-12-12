from pathlib import Path
import unreal as u, math, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
s=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel'
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters'
E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def load(p):return E.load_asset(p) if E.does_asset_exist(p) else None
def imp(file,name,folder,opt=None):
 p=folder+'/'+name
 if load(p):return load(p)
 a=u.AssetImportTask();a.filename=str(file);a.destination_path=folder;a.destination_name=name
 a.automated=True;a.save=True
 if opt:a.options=opt
 tools.import_asset_tasks([a]);res=load(p);assert res,(p,a.imported_object_paths);return res
def material(n):
 global m
 p=B+'/Materials/M_DT_'+n
 m=load(p) or tools.create_asset('M_DT_'+n,B+'/Materials',u.Material,u.MaterialFactoryNew())
 L.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
 return m
def node(cls,**kw):
 n=L.create_material_expression(m,cls,-440,100)
 for k,v in kw.items():n.set_editor_property(k,v)
 return n
def scalar(val):return node(u.MaterialExpressionConstant,r=val)
def rgb(color):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*color,1))
def tex(t,normal=False):
 return node(u.MaterialExpressionTextureSample,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
def custom(code,ins,width=3):
 n=node(u.MaterialExpressionCustom,code=code,output_type={1:u.CustomMaterialOutputType.CMOT_FLOAT1,2:u.CustomMaterialOutputType.CMOT_FLOAT2,3:u.CustomMaterialOutputType.CMOT_FLOAT3,4:u.CustomMaterialOutputType.CMOT_FLOAT4}[width])
 pins=[]
 for name in ins:
  pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
 n.set_editor_property('inputs',pins)
 for k,(v,out) in ins.items():assert L.connect_material_expressions(v,out,n,k)
 return n
def prop(e,which,output=''):
 name=m.get_name().removeprefix('M_DT_')
 if which=='EMISSIVE_COLOR' and name not in ('FloorInversion','ExitGlass'):
  inputs={'Radiance':(e,output),'P':(world(),''),'Grid':line_parameter('Mains')}
  code='float3 lit=Radiance*Grid*(1.-smoothstep(1900.,4130.,P.y));'
  if name not in ('Teal','Rose','Honey','Ice','RustLight','GhostGlass','Wayfinding'):
   inputs['Alarm']=line_parameter('Emergency')
   factor={'Water':.55,'PressureSteam':.65,'Drip':.38}.get(name,.16)
   code+='float proximity=.14+.86*pow(.5+.5*cos((P.y-5230.)*.0083),2.);lit+=float3(1.,.003,.001)*dot(Radiance,float3(.30,.56,.14))*Alarm*proximity*'+str(factor)+';'
  e=custom(code+'return lit;',inputs);output=''
 assert L.connect_material_property(e,output,getattr(u.MaterialProperty,'MP_'+which))
def save():L.layout_material_expressions(m);L.recompile_material(m);assert E.save_loaded_asset(m,False)
def world():return node(u.MaterialExpressionWorldPosition)
def time():return node(u.MaterialExpressionTime)
line_name='MPC_DT_LinePower'
line=load(B+'/Materials/'+line_name) or tools.create_asset(line_name,B+'/Materials',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
line_names={str(n) for n in line.get_scalar_parameter_names()}
if not {'Mains','Emergency','NoirSight'}<=line_names:
 parameters=list(line.get_editor_property('scalar_parameters'))
 for name,default in [('Mains',1.),('Emergency',0.),('NoirSight',0.)]:
  if name in line_names:continue
  item=u.CollectionScalarParameter();item.set_editor_property('parameter_name',name);item.set_editor_property('default_value',default);parameters.append(item)
 line.set_editor_property('scalar_parameters',parameters);assert E.save_loaded_asset(line,False)
def line_parameter(name):
 return node(u.MaterialExpressionCollectionParameter,collection=line,parameter_name=name),''
mats={}
for n,surface,tint,rough,metal in [
 ('Concrete','Concrete',(.41,.40,.365),.77,.08),('Paving','Concrete',(.26,.29,.305),.44,.14),
 ('Spall','Concrete',(.52,.47,.39),.76,.06),('Iron','Iron',(.33,.36,.37),.49,.62),
 ('Oxide','Iron',(.56,.29,.16),.65,.45),('Brass','Iron',(.74,.56,.31),.41,.64),
 ('Enamel','Iron',(.26,.38,.39),.46,.49),('Cable','Iron',(.12,.14,.15),.75,.15),
 ('Ceramic','Concrete',(.47,.57,.50),.28,.31)]:
 mats[n]=material(n); alb=tex(load(Q+'/Textures/T_Q_'+surface+'Color'));norm=tex(load(Q+'/Textures/T_Q_'+surface+'Normal'),True)
 color=custom("""float2 w=P.xy*.013;float z=P.z*.014;
 float seam=pow(.5+.5*sin(w.x*.7+w.y*2.1+sin(w.y*3.8)+1.6*sin(w.x*3.7)),8.);
 float drip=seam*pow(.5+.5*sin(w.x*2.1+w.y*7.6+sin(w.x*4.6)),3.)*smoothstep(-.4,.8,sin(z*.8+w.y*.12));
 return A*C*(.87+.15*sin(w.y*.59+sin(w.x*.8))-.32*drip);""",
 {'A':(alb,'RGB'),'C':(rgb(tint),''),'P':(world(),'')})
 prop(color,'BASE_COLOR')
 lift=custom('return Albedo*float3(.21,.27,.34);',{'Albedo':(color,'')});prop(lift,'EMISSIVE_COLOR')
 prop(norm,'NORMAL','RGB');prop(scalar(rough),'ROUGHNESS');prop(scalar(metal),'METALLIC');save()
# Every failing ballast has one sequenced value shared by the tube and its light pool.
from service_layout import failed_bays
mpcname='MPC_DT_CeilingCircuits'
mpc=load(B+'/Materials/'+mpcname) or tools.create_asset(mpcname,B+'/Materials',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
def circuit_name(bay):return 'Bay'+str(bay+5).zfill(2)
if len(mpc.get_scalar_parameter_names())!=len(failed_bays):
 params=[]
 for bay in failed_bays:
  p=u.CollectionScalarParameter();p.set_editor_property('parameter_name',circuit_name(bay));p.set_editor_property('default_value',1.)
  params.append(p)
 mpc.set_editor_property('scalar_parameters',params);E.save_loaded_asset(mpc,False)
def circuits():
 return {circuit_name(b):(node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=circuit_name(b)),'') for b in failed_bays}
def circuit_lookup(variable):
 return ''.join('if ('+variable+'=='+str(b)+'.) power='+circuit_name(b)+'; ' for b in failed_bays)

for n,tint,rough,metal in [('FanCast',(.68,.65,.54),.48,.55),('BladeEdge',(.91,.86,.71),.32,.63),
 ('FanStripe',(.88,.39,.064),.53,.36),('GreyChip',(.43,.43,.41),.84,.02),
 ('Coal',(.19,.22,.25),.71,.11),('OxideChip',(.51,.34,.24),.83,.05)]:
 mats[n]=material(n)
 metalpiece=n in ('FanCast','BladeEdge','FanStripe')
 surface='Iron' if metalpiece else 'Concrete'
 alb=tex(load(Q+'/Textures/T_Q_'+surface+'Color'))
 col=custom('return C*(.24+.69*dot(A,float3(.28,.55,.17)));',{'C':(rgb(tint),''),'A':(alb,'RGB')})
 prop(col,'BASE_COLOR');prop(tex(load(Q+'/Textures/T_Q_'+surface+'Normal'),True),'NORMAL','RGB');prop(scalar(rough),'ROUGHNESS');prop(scalar(metal),'METALLIC')
 prop(custom('return C*float3(.105,.125,.15);',{'C':(col,'')}),'EMISSIVE_COLOR');save()
mats['Ballast']=material('Ballast')
gravel=s/'Ballast'
albedo=imp(gravel/'Diffuse.jpg','T_DT_Ballast',B+'/Textures')
normal=imp(gravel/'nor_dx.jpg','T_DT_Ballast_N',B+'/Textures')
normal.set_editor_property('srgb',False);normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);E.save_loaded_asset(normal,False)
rough=imp(gravel/'Rough.jpg','T_DT_Ballast_R',B+'/Textures')
rough.set_editor_property('srgb',False);rough.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS);E.save_loaded_asset(rough,False)
texrough=node(u.MaterialExpressionTextureSample,texture=rough,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
col=custom("""float brown=dot(A,float3(.30,.56,.14));float wet=smoothstep(.6,5.,P.z);
 float3 ore=lerp(brown*float3(.82,.86,.91),A*.96,.27);
 return ore*(.44+.52*wet)*(.91+.09*sin(P.y*.012+P.x*.008));""",{'A':(tex(albedo),'RGB'),'P':(world(),'')})
prop(col,'BASE_COLOR');prop(tex(normal,True),'NORMAL','RGB');prop(custom('return lerp(.27,max(.60,R),smoothstep(.1,4.4,P.z));',{'R':(texrough,'R'),'P':(world(),'')},1),'ROUGHNESS')
prop(custom('return A*float3(.20,.23,.27);',{'A':(col,'')}),'EMISSIVE_COLOR');save()
mats['Steam']=material('PressureSteam')
m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('disable_depth_test',True);m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
noise=load('/Game/AetherMecha/Environments/Nightwood/Textures/T_NW_VeilTurbulence')
params={'Surface':(world(),''),'T':(time(),''),'NoiseTex':(node(u.MaterialExpressionTextureObjectParameter,parameter_name='Turbulence',texture=noise,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS),'')}
for label,cls in [('Camera',u.MaterialExpressionCameraPositionWS),('Center',u.MaterialExpressionObjectPositionWS),('Extent',u.MaterialExpressionObjectBounds),('OpaqueDepth',u.MaterialExpressionSceneDepth),('FragmentDepth',u.MaterialExpressionPixelDepth),('Side',u.MaterialExpressionTwoSidedSign)]:params[label]=(node(cls),'')
v=custom(Path(__file__).with_name('steam.ush').read_text(),params,1);prop(v,'OPACITY')
prop(custom('float warm=.5+.5*sin(P.y*.008);return lerp(float3(.60,.89,1.02),float3(.96,.75,.56),warm)*1.27;',{'P':(world(),'')}),'EMISSIVE_COLOR');save()

mats['FloorInversion']=material('FloorInversion')
m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('disable_depth_test',True);m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
params={'Surface':(world(),''),'T':(time(),''),'NoiseTex':(node(u.MaterialExpressionTextureObjectParameter,parameter_name='Turbulence',texture=noise,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS),''),'Grid':line_parameter('Mains'),'Alarm':line_parameter('Emergency'),'Sight':line_parameter('NoirSight')}
for label,cls in [('Camera',u.MaterialExpressionCameraPositionWS),('Center',u.MaterialExpressionObjectPositionWS),('Extent',u.MaterialExpressionObjectBounds),('OpaqueDepth',u.MaterialExpressionSceneDepth),('FragmentDepth',u.MaterialExpressionPixelDepth),('Side',u.MaterialExpressionTwoSidedSign)]:params[label]=(node(cls),'')
fog=custom(Path(__file__).with_name('floor_fog.ush').read_text(),params,4)
prop(custom('return Optics.rgb;',{'Optics':(fog,'')}),'EMISSIVE_COLOR')
prop(custom('return Optics.a;',{'Optics':(fog,'')},1),'OPACITY');save()
mats['ExitGlass']=material('ExitGlass')
prop(rgb((.20,.006,.002)),'BASE_COLOR');prop(scalar(.21),'ROUGHNESS')
prop(custom('return float3(3.6,.004,.001)*Alarm*(1.-.965*smoothstep(5550.,8350.,P.y));',{'Alarm':line_parameter('Emergency'),'P':(world(),'')}),'EMISSIVE_COLOR');save()
hues={'Teal':(.045,.83,.95),'Rose':(.99,.071,.35),'Honey':(1.,.37,.067),'Ice':(.39,.65,.86),'RustLight':(1.,.18,.038)}
for name,col in hues.items():
 mats[name]=material(name);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);ins=circuits();ins.update({'P':(world(),''),'Color':(rgb([5.4*x for x in col]),'')})
 code='float power=1.;if(P.z>592. && P.z<613.){float bay=floor(P.y/520.);'+circuit_lookup('bay')+'}return Color*power;'
 prop(custom(code,ins),'EMISSIVE_COLOR');save()
mats['Wayfinding']=material('Wayfinding')
a=imp(s/'Transit_Enamel.jpg','T_Transit_Enamel',B+'/Textures');e=imp(s/'Transit_Phosphor.png','T_Transit_Phosphor',B+'/Textures')
plateuv=custom('return float2((floor(U.x*4.)+1.-frac(U.x*4.))*.25,U.y);',{'U':(node(u.MaterialExpressionTextureCoordinate),'')},2)
def plate_texture(t):
 sample=tex(t)
 assert L.connect_material_expressions(plateuv,'',sample,'UVs')
 return sample
prop(plate_texture(a),'BASE_COLOR','RGB')
v=custom('float decay=smoothstep(2500.,7100.,P.y);float sputter=pow(saturate(sin(T*4.17+floor(P.y/520.)*2.)*sin(T*17.1)),7.);return C*(4.5+3.2*decay)*(1.-decay*.8*sputter);',{'C':(plate_texture(e),'RGB'),'P':(world(),''),'T':(time(),'')})
prop(v,'EMISSIVE_COLOR');prop(scalar(.47),'ROUGHNESS');save()
mats['GhostGlass']=material('GhostGlass')
echo=tex(imp(s/'RelayEcho.jpg','T_RelayEcho',B+'/Textures'))
uv=node(u.MaterialExpressionTextureCoordinate)
v=custom("""float l=dot(F,float3(.2126,.7152,.0722));float lines=.72+.28*sin(U.y*605.);float show=pow(.5+.5*sin(T*.78+P.y*.002),2.);
 float vign=saturate(1.1-dot((U-.5)*1.6,(U-.5)*1.6));
 float roll=exp(-abs(frac(T*.21)-U.y)*58.);return (float3(.24,.75,.69)*pow(max(l,.00001),.88)*5.3+F*.92)*(.99+1.78*show)*vign*lines+float3(.002,.008,.010)+.023*roll;""",
 {'F':(echo,'RGB'),'P':(world(),''),'U':(uv,''),'T':(time(),'')})
prop(v,'EMISSIVE_COLOR');prop(rgb((.009,.018,.021)),'BASE_COLOR');prop(scalar(.16),'ROUGHNESS');save()
mats['Drip']=material('Drip')
m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
uv=node(u.MaterialExpressionTextureCoordinate)
drop=custom('float height=1.-U.y;float phase=frac(U.x+T*(.40+.12*U.x));return float3(0.,0.,-100.*height*phase*phase);',{'U':(uv,''),'T':(time(),'')})
prop(drop,'WORLD_POSITION_OFFSET');prop(rgb((.40,.66,.73)),'EMISSIVE_COLOR');save()
mats['Water']=material('Water')
ins=circuits();ins.update({'P':(world(),''),'V':(node(u.MaterialExpressionCameraVectorWS),''),'T':(time(),'')})
watercode=Path(__file__).with_name('reflection.ush').read_text().replace('float strip=', 'float power=1.;'+circuit_lookup('bay')+'lamp*=power; float strip=')
v=custom(watercode,ins)
prop(v,'EMISSIVE_COLOR');prop(rgb((.025,.039,.043)),'BASE_COLOR');prop(scalar(.12),'ROUGHNESS');prop(scalar(.50),'SPECULAR');prop(scalar(.27),'METALLIC');save()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():ui.static_mesh_import_data.set_editor_property(k,v)
for f in sorted((s/'Meshes').glob('*.fbx')):
 mesh=imp(f,f.stem,B+'/Meshes',ui)
 for i,slot in enumerate(mesh.get_editor_property('static_materials')):mesh.set_material(i,mats[str(slot.material_slot_name).split('.')[0]])
 assert E.save_loaded_asset(mesh,False)
 print('TUNNEL_MESH',f.stem,mesh.get_bounding_box())
imp(s/'JaysDreamsInReflux.wav','SW_JaysDreamsInReflux',B+'/Performance')
u.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()
print('TUNNEL_IMPORTED')
