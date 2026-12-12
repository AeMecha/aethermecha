from pathlib import Path
import unreal as u,json,gzip,math,os
D=Path(__file__).resolve().parents[1];S=D/'Source';here=D/'Authoring'
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
TUN='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_'
E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def get(n,folder,cls,fac):
 p=B+'/'+folder+'/'+n
 return E.load_asset(p) if E.does_asset_exist(p) else tools.create_asset(n,B+'/'+folder,cls,fac)
def save(a):assert E.save_loaded_asset(a,False),a
for f in ('District','Materials','Performance','Edit','Audio'):E.make_directory(B+'/'+f)
def imp(p,folder,options=None):
 dest=B+'/'+folder+'/'+p.stem
 refresh=p.stem in os.environ.get('OPENING_REFRESH_GEOMETRY','').split(',')
 if E.does_asset_exist(dest) and not refresh:return E.load_asset(dest)
 task=u.AssetImportTask();task.filename=str(p);task.destination_path=B+'/'+folder;task.destination_name=p.stem;task.automated=True;task.save=True;task.replace_existing=refresh;task.replace_existing_settings=refresh
 if options:task.options=options
 tools.import_asset_tasks([task]);assert E.does_asset_exist(dest),dest;return E.load_asset(dest)
for p in S.glob('SW_*.wav'):imp(p,'Audio')
title=imp(S/'T_TitleAetherMecha.png','Materials')
title.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON);save(title)
mpc=get('MPC_Opening','Materials',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
ps=list(mpc.get_editor_property('scalar_parameters'))
known={str(x.get_editor_property('parameter_name')) for x in ps}
for n in ('Seconds','TitleOpacity','LocalTrainX'):
 if n not in known:
  q=u.CollectionScalarParameter();q.set_editor_property('parameter_name',n);q.set_editor_property('default_value',0.);ps.append(q)
if len(ps)!=len(known):mpc.set_editor_property('scalar_parameters',ps);save(mpc)
def node(cls,**kw):
 e=L.create_material_expression(m,cls,-380,0)
 for k,v in kw.items():e.set_editor_property(k,v)
 return e
def custom(code,inputs,size):
 e=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+(str(size) if size>1 else '1')))
 pins=[]
 for n in inputs:
  pin=u.CustomInput();pin.set_editor_property('input_name',n);pins.append(pin)
 e.set_editor_property('inputs',pins)
 for n,v in inputs.items():
  if isinstance(v,tuple):v,o=v
  else:o=''
  assert L.connect_material_expressions(v,o,e,n),(n,o)
 return e
def prop(e,n,o=''):assert L.connect_material_property(e,o,getattr(u.MaterialProperty,'MP_'+n))
def finish():
 L.layout_material_expressions(m);L.recompile_material(m);save(m)
def mat(n):
 m=get('M_'+n,'Materials',u.Material,u.MaterialFactoryNew());L.delete_all_material_expressions(m);return m
def scalar(v):return node(u.MaterialExpressionConstant,r=v)
def tint(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
def param(n):return node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=n)
def base_nodes():return dict(P=node(u.MaterialExpressionWorldPosition),N=node(u.MaterialExpressionVertexNormalWS),C=node(u.MaterialExpressionActorPositionWS))
new={}
for i,n in enumerate(['Ward','Mills','Arcade']):
 m=mat(n);pins=base_nodes();pins['Style']=scalar(i);pins['T']=param('Seconds');pins['View']=node(u.MaterialExpressionCameraVectorWS);prop(custom((here/'facade.ush').read_text(),pins,3),'EMISSIVE_COLOR');panel=custom('float2 st=float2(abs(N.x)>.58?P.y:P.x,P.z)/290.;float metal=dot(Texture2DSample(Steel,SteelSampler,st).rgb,float3(.27,.58,.15));float seam=smoothstep(.008,.04,min(frac(st.x),frac(st.y*.88)));return lerp(float3(.033,.042,.050),float3(.125,.145,.158),saturate(metal*1.8))*(.52+.48*seam);',{'N':pins['N'],'P':pins['P'],'Steel':node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_ConcreteColor'))},3);prop(panel,'BASE_COLOR');prop(scalar(.48 if i==1 else .57),'ROUGHNESS');prop(scalar(.37 if i==1 else .21),'METALLIC');finish();new[n]=m
for n,col,glow in [('Stone',(.094,.116,.14),0),('Enamel',(.11,.255,.265),.10),('Coat',(.071,.058,.054),.22),('CarGlass',(.47,.48,.44),.90),('Cobalt',(.026,.115,.91),2.1),('GateLetter',(.12,.36,.88),2.95),('BlueSteel',(.028,.068,.155),.12),('QuietCar',(.59,.58,.51),.84),('IceLamp',(.47,.68,.96),1.37),('Signal',(1,.023,.012),2.7),('Ice',(.09,.65,.83),1.65),('Amber',(1,.32,.07),1.55)]:
 m=mat(n)
 if n=='Stone':
  code="""float3 p=P*.0012;float s=.5+.5*sin(p.x*1.43+p.z*3.+1.3*sin(p.y*2.5+p.x)+.4*sin(p.z*12.));
float r=.58+.42*cos(p.x*.67-p.y*.94+p.z*.58);float fracture=abs(sin(p.x*3.1+p.y*.37+sin(p.z*5.+p.x*.77)));float grit=.5+.5*sin(p.x*31.+cos(p.y*22.))*cos(p.z*25.+sin(p.x*19.));return lerp(float3(.051,.059,.063),float3(.11,.114,.118),s*r)*(.32+.35*r+.16*grit+.21*smoothstep(.04,.21,fracture));"""
  v=custom(code,{'P':node(u.MaterialExpressionWorldPosition)},3);prop(v,'BASE_COLOR')
  prop(custom('return Color*.105;',{'Color':v},3),'EMISSIVE_COLOR')
 elif n=='CarGlass':
  uv=node(u.MaterialExpressionTextureCoordinate);pane=custom('float2 a=UV*2.;float r=frac(sin(dot(floor(a*float2(.72,0.)+.34),float2(31.1,6.17)))*4371.2);float3 col=lerp(float3(.24,.29,.31),float3(.62,.61,.53),r);float head=length(float2((frac(a.x*.81+r*.19)-.5)*4.1,(frac(a.y*.79+.17)-.49)*4.7));return col*(.49+.49*frac(a.y*.79+.17))*(.32+.68*smoothstep(.23,.71,head));',{'UV':uv},3);prop(pane,'EMISSIVE_COLOR');prop(tint((.21,.24,.19)),'BASE_COLOR')
 else:prop(tint(col),'BASE_COLOR');prop(tint(tuple(x*glow for x in col)),'EMISSIVE_COLOR')
 prop(scalar(.76 if n=='Stone' else .41),'ROUGHNESS');finish();new[n]=m
for i,n in enumerate(['Cloud','Steam','CavernMist']):
 m=mat(n);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 pins=dict(P=node(u.MaterialExpressionWorldPosition),Cam=node(u.MaterialExpressionCameraPositionWS),C=node(u.MaterialExpressionActorPositionWS),B=node(u.MaterialExpressionObjectBounds),T=param('Seconds'),Kind=scalar(i),Face=node(u.MaterialExpressionTwoSidedSign),OpaqueDepth=node(u.MaterialExpressionSceneDepth))
 v=custom((here/'vapor.ush').read_text(),pins,4)
 mask=node(u.MaterialExpressionComponentMask,r=False,g=False,b=False,a=True);L.connect_material_expressions(v,'',mask,'');prop(v,'EMISSIVE_COLOR');prop(mask,'OPACITY');finish()
for mode,name in enumerate(['DreamCurrent','FingerWisp','ForestAir','ClothEdgeMist','EyeCloud']):
 m=mat(name);m.set_editor_property('disable_depth_test',True);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 pins=dict(P=node(u.MaterialExpressionWorldPosition),Cam=node(u.MaterialExpressionCameraPositionWS),C=node(u.MaterialExpressionActorPositionWS),B=node(u.MaterialExpressionObjectBounds),T=param('Seconds'),Mode=scalar(mode),Face=node(u.MaterialExpressionTwoSidedSign),OpaqueDepth=node(u.MaterialExpressionSceneDepth))
 v=custom((here/'dream_current.ush').read_text(),pins,4);mask=node(u.MaterialExpressionComponentMask,r=False,g=False,b=False,a=True);L.connect_material_expressions(v,'',mask,'');prop(v,'EMISSIVE_COLOR');prop(mask,'OPACITY');finish()

# Persist the instancing permutation in opening-owned materials, including isolated copies of tunnel finishes.
for n in ['Iron','Oxide','Brass','Concrete']:
 path=B+'/Materials/M_'+n
 new[n]=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(TUN+n,path)
for n in ['Ward','Mills','Arcade','Iron','Oxide','Brass','Concrete','Amber','Ice','Signal']:
 new[n].set_editor_property('used_with_instanced_static_meshes',True);L.recompile_material(new[n]);save(new[n])
def signstock(name):
 tex=imp(S/('T_Hero_'+name+'.png'),'Materials')
 tex.set_editor_property('never_stream',True);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_SHARPEN2);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7);save(tex)
 return tex
for sign in ['KilnGate','Bellows','OuterRing']:
 tex=signstock(sign);m=mat(sign);sample=node(u.MaterialExpressionTextureSample,texture=tex)
 uv=custom('return float2(1.-UV.x,UV.y);',{'UV':node(u.MaterialExpressionTextureCoordinate)},2);L.connect_material_expressions(uv,'',sample,'UVs');prop(sample,'BASE_COLOR');prop(custom('return RGB*.87;',{'RGB':sample},3),'EMISSIVE_COLOR');finish();new[sign]=m
# Dark bedrock and exposed flowstone share the project's photographic stone texture.
for kind,name in enumerate(['Bedrock','Flowstone']):
 m=mat(name);v=custom((here/'karst.ush').read_text(),{'P':node(u.MaterialExpressionWorldPosition),'N':node(u.MaterialExpressionVertexNormalWS),'Rock':node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Textures/T_DT_Ballast')),'Kind':scalar(kind)},3)
 m.set_editor_property('tangent_space_normal',False)
 detail=node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Textures/T_DT_Ballast_N'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
 prop(custom('float3 n=normalize(N),wt=pow(abs(n),5.);wt/=wt.x+wt.y+wt.z;float3 p=P*.00102;float2 a=2.*Texture2DSample(Map,MapSampler,p.yz).rg-1.,b=2.*Texture2DSample(Map,MapSampler,p.xz).rg-1.,c=2.*Texture2DSample(Map,MapSampler,p.xy).rg-1.;float3 d=float3(0,a.x,a.y)*wt.x+float3(b.x,0,b.y)*wt.y+float3(c.x,c.y,0)*wt.z;return normalize(n+.29*(d-n*dot(n,d)));',{'P':node(u.MaterialExpressionWorldPosition),'N':node(u.MaterialExpressionVertexNormalWS),'Map':detail},3),'NORMAL')
 prop(v,'BASE_COLOR');prop(custom('float3 w=P*.01;float cool=exp(-length((w-float3(38,160,30))*float3(.008,.006,.012)));float amber=exp(-length((w-float3(-44,115,16))*float3(.015,.011,.021)));float r=.35+.65*abs(dot(normalize(N),normalize(float3(.75,-.34,-.47))));return C*(.018+r*(cool*float3(.064,.113,.207)+amber*float3(.132,.061,.027)));',{'C':v,'P':node(u.MaterialExpressionWorldPosition),'N':node(u.MaterialExpressionVertexNormalWS)},3),'EMISSIVE_COLOR');prop(custom('float3 w=P*.00052;float fissure=abs(sin(dot(w,float3(2.1,.83,1.7))+.8*sin(w.z*1.8+w.y)));return lerp(.85,.39,Kind*.27+(1.-smoothstep(.03,.24,fissure))*.58);',{'P':node(u.MaterialExpressionWorldPosition),'Kind':scalar(kind)},1),'ROUGHNESS');finish();new[name]=m

m=mat('Firebox')
v=custom('float rise=smoothstep(39.45,40.99,T);float w=.54+.46*cos(P.x*.013+sin(P.z*.057+T*.51)+T*.73);return lerp(float3(.085,.024,.008),float3(2.22,.70,.146)+pow(w,2.)*float3(.71,.47,.21),rise);',{'P':node(u.MaterialExpressionWorldPosition),'T':param('Seconds')},3)
prop(v,'EMISSIVE_COLOR');prop(tint((.16,.063,.031)),'BASE_COLOR');prop(scalar(.37),'ROUGHNESS');finish();new['Firebox']=m
m=mat('BlockGlass')
block=custom('float isLocal=abs(P.y-5650.)<400.;float d=isLocal>.5?P.x:P.y;float train=isLocal>.5?LocalX:-3700.+308.*T;float rel=d-train;float approach=exp(-pow((rel-2250.)/2060.,2));float held=exp(-pow((rel+290.)/1510.,4));float relay=.5+.5*cos(d*.00155-T*1.19);return lerp(float3(.015,.21,.24)*(.58+.48*relay),float3(.12,1.75,2.42),approach)*(1.-held)+held*float3(2.35,.46,.042);',{'P':node(u.MaterialExpressionWorldPosition),'T':param('Seconds'),'LocalX':param('LocalTrainX')},3)
prop(block,'EMISSIVE_COLOR');prop(tint((.075,.12,.13)),'BASE_COLOR');prop(scalar(.27),'ROUGHNESS');finish();new['BlockGlass']=m

m=mat('SuspendedSilt');m.set_editor_property('two_sided',True);m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
uv=node(u.MaterialExpressionTextureCoordinate);data=node(u.MaterialExpressionTextureCoordinate,coordinate_index=1);clock=param('Seconds')
wind=custom((here/'motes_wind.ush').read_text(),{'P':node(u.MaterialExpressionWorldPosition),'UV':uv,'Data':data,'T':clock},3);prop(wind,'WORLD_POSITION_OFFSET')
brightness=custom('float h=frac(D.x*39.37);float3 tint=lerp(float3(.26,.63,.82),float3(1.,.62,.30),smoothstep(.49,.63,h));float glint=pow(.5+.5*sin(T*(.25+.26*h)+D.x*271.),3.);return tint*(.46+2.1*glint);',{'D':data,'T':clock},3);prop(brightness,'EMISSIVE_COLOR')
opacity=custom('float r2=dot(UV*2.-1.,UV*2.-1.);float d=length(P-Cam);return (.35+.46*D.x)*exp(-3.1*r2)*(1.-smoothstep(.62,1.,r2))*smoothstep(22.,68.,d);',{'UV':uv,'P':node(u.MaterialExpressionWorldPosition),'Cam':node(u.MaterialExpressionCameraPositionWS),'D':data},1);prop(opacity,'OPACITY');finish();new['SuspendedSilt']=m

m=mat('Beam');m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
prop(tint((.14,.47,.64)),'EMISSIVE_COLOR')
prop(custom('return .134*pow(saturate(abs(dot(normalize(N),normalize(V)))),1.57)*pow(saturate(UV.y),1.28)*smoothstep(0.,.085,1.-UV.y);',{'UV':node(u.MaterialExpressionTextureCoordinate),'N':node(u.MaterialExpressionVertexNormalWS),'V':node(u.MaterialExpressionCameraVectorWS)},1),'OPACITY');finish();new['Beam']=m
m=mat('OpeningTitle');m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS);m.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
screen=node(u.MaterialExpressionScreenPosition);scene=node(u.MaterialExpressionSceneTexture,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
# The supplied RGB plate is composited using its own ivory-on-black coverage.
# Screen UVs preserve the source pixel aspect and fix the letters to the optical frame.
uv=custom((here/'wordmark.ush').read_text(),{'UV':(screen,'ViewportUV')},2)
sample=node(u.MaterialExpressionTextureSample,texture=title);L.connect_material_expressions(uv,'',sample,'UVs')
code='float inside=all(TexUV>0.)&&all(TexUV<1.);float lum=max(RGB.r,max(RGB.g,RGB.b));float coverage=smoothstep(.003,.93,lum);float3 ink=RGB/max(.001,coverage);return (T<.29?0.:1.)*lerp(Scene.rgb,min(ink,1.),inside*coverage*Alpha);'
pins={'Scene':scene,'TexUV':uv,'RGB':sample,'Alpha':param('TitleOpacity'),'T':param('Seconds'),'FrameUV':(screen,'ViewportUV')}
alarm='if (T>=81.-.5/24.){int f=clamp((int)floor((T-81.)*24.+.5),0,47);int tile=f%8;float2 auv=(clamp(FrameUV,float2(.5/1920.,.5/804.),float2(1.-.5/1920.,1.-.5/804.))+float2(tile%2,tile/2))/float2(2.,4.);'
for index in range(6):
 tex=imp(S/('T_BG_Alarm_%d.png'%index),'Materials')
 tex.set_editor_property('srgb',True);tex.set_editor_property('never_stream',True);save(tex)
 name='W'+str(index);pins[name]=node(u.MaterialExpressionTextureObject,texture=tex)
 alarm+='if(f<'+str(8*(index+1))+')return Texture2DSampleLevel('+name+','+name+'Sampler,auv,0).rgb;'
# A moving, feathered veil across the editorial cut matches the direction of the practical mist.
veil='float drift=(T-76.45)*1.35;float noise=.055*sin(17.*FrameUV.y+3.*sin(9.*FrameUV.x))+.024*sin(31.*FrameUV.y+11.*FrameUV.x+T*.6);float w=exp(-pow((FrameUV.x-drift+noise)/.36,2.))*smoothstep(76.35,76.75,T)*(1.-smoothstep(77.35,77.85,T));'
code=alarm+'}'+veil+code.replace('lerp(Scene.rgb,','lerp(lerp(Scene.rgb,float3(.083,.104,.139),w*.64),')
prop(custom(code,pins,3),'EMISSIVE_COLOR');finish()
m=mat('DistrictGlazing');m.set_editor_property('used_with_instanced_static_meshes',True)
colour=node(u.MaterialExpressionVectorParameter,parameter_name='PaneTint',default_value=u.LinearColor(.6,.29,.11,1))
watts=node(u.MaterialExpressionScalarParameter,parameter_name='LightLevel',default_value=.7)
prop(custom('float floorID=floor(P.z/300.);float roomID=floor((P.x+.37*P.y)/330.);float h=frac(sin(dot(float2(roomID,floorID),float2(11.71,39.2)))*7154.8);float2 uv=frac(float2(P.x/315.+P.y/711.,P.z/300.));float aisle=.68+.32*smoothstep(.12,.63,uv.y);float furnishings=.45+.55*smoothstep(.08,.22,abs(uv.x-.47-h*.12)+.85*max(uv.y-.49,0.));return RGB*Power*(.54+.42*h+.04*cos(.17*T+h*12.))*aisle*furnishings;',{'P':node(u.MaterialExpressionWorldPosition),'RGB':colour,'Power':watts,'T':param('Seconds')},3),'EMISSIVE_COLOR')
prop(tint((.085,.10,.11)),'BASE_COLOR');prop(scalar(.24),'ROUGHNESS');prop(scalar(.20),'METALLIC');finish()
for n,col,watts in [('RoomGlass',(.74,.37,.15),1.14),('SleepGlass',(.12,.23,.28),.23),('ShopGlass',(.47,.24,.187),.54),('LiftGlass',(.22,.59,.65),.91),('FurnaceTrim',(.92,.38,.105),1.16)]:
 mi=get('MI_'+n,'Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 L.set_material_instance_parent(mi,m);L.set_material_instance_vector_parameter_value(mi,'PaneTint',u.LinearColor(*col,1));L.set_material_instance_scalar_parameter_value(mi,'LightLevel',watts);L.update_material_instance(mi);save(mi);new[n]=mi
m=mat('TenementBrick');m.set_editor_property('used_with_instanced_static_meshes',True)
tex=node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_ConcreteColor'))
pins={'P':node(u.MaterialExpressionWorldPosition),'N':node(u.MaterialExpressionVertexNormalWS),'Tex':tex}
body=custom('float2 st=float2(abs(N.x)>.55?P.y:P.x,P.z);float2 uv=st/250.;float c=dot(Texture2DSample(Tex,TexSampler,uv).rgb,float3(.29,.58,.13));float rows=floor(st.y/76.);float2 a=frac(float2(st.x/167.+.5*fmod(rows,2.),st.y/76.));float seam=smoothstep(0.,.032,min(min(a.x,1.-a.x),min(a.y,1.-a.y)));return lerp(float3(.048,.042,.047),float3(.19,.154,.125),saturate(c*1.75))*(.79+.21*seam);',pins,3)
prop(body,'BASE_COLOR');prop(custom('float r=dot(C,float3(.27,.59,.14));return clamp(.87-1.6*r,.52,.84);',{'C':body},1),'ROUGHNESS');finish();new['TenementBrick']=m
# Glass tubes, phosphor displays and projected membrane, all on the sequence clock.
for n,col,gain in [('NeonRose',(.95,.19,.077),2.85),('NeonJade',(.074,.79,.57),2.30),('NeonLilac',(.65,.20,.77),2.43),('HoloWire',(.052,.66,.92),1.82),('HoloViolet',(.45,.24,.93),1.89),('HoloPearl',(.48,.88,.95),1.96)]:
 m=mat(n);prop(tint(tuple(.20*x for x in col)),'BASE_COLOR')
 prop(custom('float ripple=.97+.03*cos(.76*T+P.z*.013);float dim=smoothstep(32.,35.2,T)*(1.-smoothstep(43.6,48.,T));return Col*Gain*ripple*(1.-dim*'+('.87' if n.startswith('Holo') else '.62' if n!='NeonRose' else '.66')+');',{'Col':tint(col),'Gain':scalar(gain),'P':node(u.MaterialExpressionWorldPosition),'T':param('Seconds')},3),'EMISSIVE_COLOR')
 prop(scalar(.28),'ROUGHNESS');finish();new[n]=m
m=mat('HoloMembrane');m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
p=node(u.MaterialExpressionWorldPosition);clock=param('Seconds')
prop(custom('float h=.5+.5*sin(P.z*.013+T*.59);return lerp(float3(.08,.53,1.20),float3(.22,1.17,1.22),h);',{'P':p,'T':clock},3),'EMISSIVE_COLOR')
prop(custom('float fres=pow(1.-abs(dot(normalize(N),normalize(V))),1.4);float wave=.5+.5*cos(P.z*.31-T*2.4);return (.13+.43*fres)*(.72+.28*wave)*(1.-.91*smoothstep(32.,35.2,T)*(1.-smoothstep(43.6,48.,T)));',{'P':p,'N':node(u.MaterialExpressionVertexNormalWS),'V':node(u.MaterialExpressionCameraVectorWS),'T':clock},1),'OPACITY');finish();new['HoloMembrane']=m
m=mat('LensSpill');m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
prop(tint((.10,.63,.90)),'EMISSIVE_COLOR');prop(custom('float t=saturate((P.z-C.z)/max(1.,2.*B.z));return .067*pow(1.-t,1.7)*smoothstep(0.,.045,t);',{'P':node(u.MaterialExpressionWorldPosition),'C':node(u.MaterialExpressionActorPositionWS),'B':node(u.MaterialExpressionObjectBounds)},1),'OPACITY');finish();new['LensSpill']=m
for idx,n in enumerate(('Line','Heat')):
 tex=signstock(n);m=mat(n+'Display')
 props={'UV':node(u.MaterialExpressionTextureCoordinate),'T':param('Seconds'),'Atlas':node(u.MaterialExpressionTextureObject,texture=tex),'Phase':scalar(2.6*idx)}
 phosphor=custom('float2 uv=float2(1.-UV.x,UV.y);uv=clamp(uv,.002,.998);float cycle=frac((T+Phase)/13.);float k=smoothstep(.43,.48,cycle)*(1.-smoothstep(.92,.97,cycle));float3 a=Texture2DSample(Atlas,AtlasSampler,uv*float2(.5,1.)).rgb;float3 b=Texture2DSample(Atlas,AtlasSampler,uv*float2(.5,1.)+float2(.5,0.)).rgb;float scan=.5+.5*cos(uv.y*6.283*96.);scan=lerp(scan,.5,saturate(fwidth(uv.y)*100.));float sweep=exp(-pow((uv.y-frac(T*.082+Phase))/.047,2.));return lerp(a,b,k)*(.94+.11*scan+.09*sweep)*1.33*(1.-.68*smoothstep(32.,35.2,T)*(1.-smoothstep(43.6,48.,T)));',props,3)
 prop(phosphor,'EMISSIVE_COLOR');prop(tint((.021,.03,.039)),'BASE_COLOR');prop(scalar(.35),'ROUGHNESS');finish();new[n+'Display']=m

for slot,parameter,strength in [('Iris','IrisIntensity',3.1),('Body','VeinIntensity',.30),('Face','VeinIntensity',.24)]:
 mi=get('MI_DreamLhaeira'+slot,'Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 L.set_material_instance_parent(mi,E.load_asset('/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_Lhaeira'+slot))
 if slot in ('Body','Face'):
  parent=E.load_asset('/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_Lhaeira'+slot);col=L.get_material_instance_vector_parameter_value(parent,'Tint');L.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(col.r*(.56 if slot=='Face' else .69),col.g*(.58 if slot=='Face' else .72),col.b*(.66 if slot=='Face' else .78),1.))
 L.set_material_instance_scalar_parameter_value(mi,parameter,strength);L.update_material_instance(mi);save(mi)
m=mat('CliffMasonry')
p=node(u.MaterialExpressionWorldPosition);normal=node(u.MaterialExpressionVertexNormalWS)
stone=custom((here/'karst.ush').read_text(),{'P':p,'N':normal,'Rock':node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Textures/T_DT_Ballast')),'Kind':scalar(.40)},3)
prop(stone,'BASE_COLOR');prop(scalar(.78),'ROUGHNESS')
prop(custom('float3 w=P*.01;float rake=.27+.73*abs(dot(normalize(N),normalize(float3(.72,-.43,.49))));float district=.45+.55*pow(.5+.5*cos(w.x*.13+w.z*.043),3.);return Stone*rake*district*float3(.19,.25,.31);',{'P':p,'N':normal,'Stone':stone},3),'EMISSIVE_COLOR');finish();new['CliffMasonry']=m
board=signstock('Dispatch')
for n,kind in [('GateDispatch',0),('CanaryExchange',1)]:
 m=mat(n)
 pins={'Atlas':node(u.MaterialExpressionTextureObject,texture=board),'UV':node(u.MaterialExpressionTextureCoordinate),'T':param('Seconds'),'Which':scalar(kind)}
 code='float tile=Which>.5?3.:(T<44.?0.:(T<47.75?1.:2.));float2 uv=clamp(float2(1.-UV.x,UV.y),.002,.998);float3 ink=Texture2DSample(Atlas,AtlasSampler,float2((tile+uv.x)*.25,uv.y)).rgb;float scan=lerp(.95+.05*cos(uv.y*6.283*90.),.97,saturate(fwidth(uv.y)*100.));return ink*scan*1.45*(1.-.77*smoothstep(32.,35.2,T)*(1.-smoothstep(43.6,48.,T)));'
 prop(custom(code,pins,3),'EMISSIVE_COLOR');prop(tint((.016,.023,.031)),'BASE_COLOR');prop(scalar(.31),'ROUGHNESS');finish()

# Coatings and reflection bands stay in UV space as the carriages move.
for name,col,metal,rough in [('RailEnamel',(.049,.145,.143),.42,.30),('RailOxide',(.152,.075,.043),.46,.38),('RailRoof',(.10,.134,.145),.58,.38),('RailSkirt',(.029,.037,.042),.51,.43),('RailBand',(.60,.36,.113),.59,.27)]:
 m=mat(name);uv=node(u.MaterialExpressionTextureCoordinate);paint=tint(col)
 flake=custom('float patina=dot(Texture2DSample(Steel,SteelSampler,UV*.72).rgb,float3(.29,.58,.13));float drip=.5+.5*cos(UV.x*71.+.84*sin(UV.y*1.7));return Paint*(.58+.69*saturate(patina*1.76)+.057*drip);',dict(UV=uv,Paint=paint,Steel=node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_ConcreteColor'))),3)
 prop(flake,'BASE_COLOR');prop(custom('return C*.09;',dict(C=flake),3),'EMISSIVE_COLOR');prop(scalar(metal),'METALLIC');prop(scalar(rough),'ROUGHNESS');finish();new[name]=m
for name,cab in [('CabGlass',1),('SaloonPane',0)]:
 m=mat(name);uv=node(u.MaterialExpressionTextureCoordinate)
 code='float pane=saturate(UV.y);float reflectedRoof=UV.y+.24*UV.x+View.y*.17+World.x*.00005;float skylight=exp(-pow((frac(reflectedRoof)-.71)/.105,2.));float edge=smoothstep(.0,.08,min(UV.x,1.-UV.x));return (float3(.014,.029,.040)+pane*float3(.010,.018,.025)+skylight*float3(.067,.142,.160))*(.7+.3*edge);' if cab else 'float h=smoothstep(.02,1.,UV.y);float blind=smoothstep(.045,.11,abs(UV.x-.77));float seat=smoothstep(.23,.38,UV.y+.10*cos(UV.x*9.));return lerp(float3(.039,.069,.077),float3(.59,.52,.37),(.24+.64*h)*(.35+.65*seat)*(.65+.35*blind));'
 v=custom(code,dict(UV=uv,View=node(u.MaterialExpressionCameraVectorWS),World=node(u.MaterialExpressionWorldPosition)),3)
 prop(v,'EMISSIVE_COLOR');prop(tint((.022,.037,.043)),'BASE_COLOR');prop(scalar(.28),'ROUGHNESS');prop(scalar(.15),'SPECULAR');prop(scalar(.27),'METALLIC');finish();new[name]=m
m=mat('Windshield');m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True)
uv=node(u.MaterialExpressionTextureCoordinate);look=node(u.MaterialExpressionCameraVectorWS);norm=node(u.MaterialExpressionVertexNormalWS)
reflection=custom('float rim=1.-abs(dot(normalize(V),normalize(N)));float phase=UV.y+.17*UV.x+V.y*.24;float lamp=exp(-pow((frac(phase)-.71)/.074,2.));return float3(.013,.029,.039)+rim*float3(.039,.097,.12)+lamp*float3(.061,.112,.15);',dict(UV=uv,V=look,N=norm),3)
prop(reflection,'EMISSIVE_COLOR');prop(custom('return .32+.38*pow(1.-abs(dot(normalize(V),normalize(N))),2.);',dict(V=look,N=norm),1),'OPACITY');finish();new['Windshield']=m
for name,col in [('CabLining',(.052,.065,.068)),('CabDial',(.23,.34,.29))]:
 m=mat(name);prop(tint(col),'BASE_COLOR');prop(tint(tuple(v*(.72 if name=='CabLining' else 1.08) for v in col)),'EMISSIVE_COLOR');prop(scalar(.66),'ROUGHNESS');finish();new[name]=m
m=mat('HeadlampLens');uv=node(u.MaterialExpressionTextureCoordinate)
beam=custom('float2 q=UV*2.-1.;float r=length(q);float core=exp(-4.7*r*r);float band=.5+.5*cos(56.*r);float flute=.5+.5*cos(51.*q.x+1.7*sin(q.y*12.));return lerp(float3(.26,.37,.41),float3(2.6,2.67,2.43),.21*band+.14*flute+.60*core);',dict(UV=uv),3)
prop(beam,'EMISSIVE_COLOR');prop(tint((.20,.24,.26)),'BASE_COLOR');prop(scalar(.24),'ROUGHNESS');finish();new['HeadlampLens']=m
for name,base,rough,metal in [('ShaftBasalt',(.052,.050,.064),.84,.055),('TreadSteel',(.12,.14,.15),.61,.43)]:
 m=mat(name);uv=node(u.MaterialExpressionTextureCoordinate)
 tex=node(u.MaterialExpressionTextureObject,texture=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_ConcreteColor'))
 v=custom('float n=dot(Texture2DSample(Tex,TexSampler,UV*.81).rgb,float3(.27,.58,.15));float a=abs(frac((UV.x+UV.y)*46.)-.5);float b=abs(frac((UV.x-UV.y)*46.)-.5);float grain=1.-.10*Deck*smoothstep(.31,.47,min(a,b));return Col*(.47+1.38*n)*grain;',dict(Tex=tex,UV=uv,Col=tint(base),Deck=scalar(1. if name=='TreadSteel' else 0.)),3)
 prop(v,'BASE_COLOR');prop(custom('return C*.072;',dict(C=v),3),'EMISSIVE_COLOR');prop(scalar(rough),'ROUGHNESS');prop(scalar(metal),'METALLIC');finish();new[name]=m
for name,art in [('RailDestination','Blind'),('BranchBlind','BranchBlind'),('ExpressBlind','ExpressBlind')]:
 m=mat(name);blind=signstock(art)
 v=node(u.MaterialExpressionTextureSample,texture=blind);prop(v,'EMISSIVE_COLOR');prop(scalar(.43),'ROUGHNESS');finish();new[name]=m
from cloud_performance import build_iris,follow_shuttle,settle_fringe
build_iris(B)
from station_optical_material import build as make_headlamp_air
make_headlamp_air()
make_headlamp_air('M_KilnPlatformDrift')
from train_materials import build_train_materials
new.update(build_train_materials())
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for p in sorted(S.glob('SM_*.fbx')):
 ui=u.FbxImportUI()
 for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
 d=ui.static_mesh_import_data;d.set_editor_property('generate_lightmap_u_vs',False);d.set_editor_property('auto_generate_collision',False);d.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 mesh=imp(p,'District',ui);ms=mesh.static_materials
 for idx,sm in enumerate(ms):
  name=str(sm.get_editor_property('material_slot_name')); material=new.get(name) or E.load_asset(TUN+name);assert material,(name,p);sm.material_interface=material;ms[idx]=sm
 mesh.static_materials=ms;save(mesh)
sk=E.load_asset('/Game/AetherMecha/Characters/Jay/PreAetherMecha/SK_Jay_Pre_AetherMecha')
fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton
anim=get('A_Jay_Above_Reflux_FirstLight','Performance',u.AnimSequence,fac)
settings=get('AC_Jay_DreamContacts','Performance',u.AnimBoneCompressionSettings,u.AnimBoneCompressionSettingsFactory())
codec_type=u.load_class(None,'/Script/Engine.AnimCompress_LeastDestructive')
if not any(k.get_class()==codec_type for k in settings.get_editor_property('codecs')):
 codec=u.new_object(codec_type,outer=settings);settings.set_editor_property('codecs',[codec]);save(settings)
anim.set_editor_property('bone_compression_settings',settings)
c=anim.controller;c.open_bracket('Supported prone performance',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(6,1),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(1992),False)
with gzip.open(S/'Jay_opening_motion.json.gz','rt') as f: tracks=json.load(f)
for n,rows in tracks.items():
 # Hold the original contact pose. The new motion is in Jay's gaze and upper neck.
 source=rows[-1];rows.extend([source]*(1993-len(rows)))
 if 'FaceEye' in n or n in ('J_Bip_C_Head','J_Bip_C_Neck'):
  def smooth(q):
   q=min(1.,max(0.,q));return q*q*(3.-2.*q)
  for i in range(1764,1993):
   t=i/24.;eyes='FaceEye' in n
   cue=smooth((t-(74.36 if eyes else 74.58))/(.38 if eyes else 1.05))
   focus=smooth((t-(79.64 if eyes else 79.83))/.54)
   angle=math.radians((5.2*cue-1.9*focus) if eyes else (.95*cue+.62*focus))
   dx=math.sin(angle/2);dw=math.cos(angle/2);p=rows[i];x,y,z,w=p[3:7]
   rows[i]=[*p[:3],x*dw+y*dx,y*dw-x*dx,z*dw+w*dx,w*dw-z*dx,*p[7:]]
 follow_shuttle(n,rows)
 settle_fringe(n,rows)
 c.add_bone_curve(n,False)
 if rows.count(rows[0])==len(rows):rows=rows[:1]
 assert c.set_bone_track_keys(n,[u.Vector(*p[:3]) for p in rows],[u.Quat(*p[3:7]) for p in rows],[u.Vector(*p[7:]) for p in rows],False),n
names=list(map(str,sk.get_all_morph_target_names()))
def lid(delay):
 pts=[(0,.046)]
 for t in [4.62,10.76,18.38,30.2,42.23,52.65,58.63,71.21,75.86]:
  for dt,value in [(-.13,.008),(-.070,.28),(-.025,.88),(0,1.),(.035,.98),(.092,.50),(.16,.11),(.23,.01)]:
   pts.append((t+dt+delay,value))
 return pts+[(83,.01)]
for suffix,pts in [('EYE_Close_L',lid(0)),('EYE_Close_R',lid(.012)),
 ('BRW_Surprised',[(0,.016),(8,.036),(13,.08),(15.1,.21),(18,.15),(49,.058),(53.32,.066),(54.4,.24),(57,.19),(60,.12),(75,.1)]),
 ('BRW_Sorrow',[(0,.045),(14,.052),(17,.025),(53.28,.018),(55,.046),(64,.018),(75,.018)]),
 ('EYE_Surprised',[(0,0),(9,.012),(14.9,.049),(45,.018),(53.32,.018),(54.13,.078),(57.9,.032),(75,.019),(76.8,.061),(79.75,.063),(80.30,.089),(83,.082)]),
 ('MTH_A',[(0,.017),(11,.028),(16,.065),(49,.025),(53.55,.023),(55.3,.099),(58.6,.065),(62,.045),(75,.033),(79.70,.051),(80.10,.030),(80.44,.026),(81,.026)]),
 ('MTH_Up',[(0,.004),(51,.009),(53.6,.013),(56.7,.049),(60,.087),(75,.045)]),
 ('MTH_Natural',[(0,.038),(15,.052),(53,.044),(56,.069),(75,.055)])]:
 n=next(n for n in names if n.endswith('Fcl_'+suffix));ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
 if not u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
 assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in pts],False)
c.close_bracket(False);save(anim)
print('DREAM_ASSETS_READY')

