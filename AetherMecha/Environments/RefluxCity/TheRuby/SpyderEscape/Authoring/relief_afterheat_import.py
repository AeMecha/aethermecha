"""Shot-clocked condensation and low pockets of fire on the flooded exchange floor."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
clockname='MPC_LockNineAtmosphere'
clock=asset(clockname) if E.does_asset_exist(dst+'/'+clockname) else T.create_asset(clockname,dst,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
params=list(clock.get_editor_property('scalar_parameters'))
for n in ('FilmSeconds','Exhale'):
 if not any(str(v.get_editor_property('parameter_name'))==n for v in params):
  par=u.CollectionScalarParameter();par.set_editor_property('parameter_name',n);par.set_editor_property('default_value',0.);params.append(par)
clock.set_editor_property('scalar_parameters',params);assert E.save_loaded_asset(clock,False)
def channel(n):
 return node(u.MaterialExpressionCollectionParameter,collection=clock,parameter_name=n)
def primitive(n,i):
 return node(u.MaterialExpressionScalarParameter,parameter_name=n,use_custom_primitive_data=True,primitive_data_index=i)
def translucent(m,unlit=False):
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 if unlit:m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 else:m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
flow=E.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light/T_EmberFlow');assert flow

mat=make('KeeperGlass');translucent(mat);mat.set_editor_property('two_sided',True)
uv=node(u.MaterialExpressionTextureCoordinate)
patch=custom("""
float2 delta=frac(float2(UV.x+.105,1.-UV.y-6.984)+.5)-.5;
float2 p=delta/float2(.205,.201);
p.y-=.29*B;
float2 n=Texture2DSample(Flow,FlowSampler,delta*4.1+.35).rg;
float r=length(float2(p.x+.16*(n.r-.5)+.14*p.y,p.y)*(1.30-.40*B));
float coverage=1.-smoothstep(.28,1.27,r+(n.g-.5)*.27);
float grain=Texture2DSample(Flow,FlowSampler,UV*21.).b;
return B*coverage*(.81+.19*grain);
""",{'UV':uv,'B':channel('Exhale'),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)},1)
fr=node(u.MaterialExpressionFresnel,exponent=3.5,base_reflect_fraction=.024)
out(custom('return lerp(float3(.23,.18,.082),float3(.58,.62,.61),Fog);',{'Fog':patch}),'BASE_COLOR')
out(custom('return float3(.25,.27,.26)*Fog;',{'Fog':patch}),'EMISSIVE_COLOR')
out(custom('return .14+.58*Fog;',{'Fog':patch},1),'ROUGHNESS');out(scalar(.32),'SPECULAR')
out(custom('return saturate(.125+.32*F+.55*Fog);',{'Fog':patch,'F':fr},1),'OPACITY')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat)

mat=make('FloodFire');translucent(mat,True)
args={'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionObjectPositionWS),'Cam':node(u.MaterialExpressionCameraPositionWS),'S':channel('FilmSeconds'),'Start':primitive('IgnitionSecond',0),'Seed':primitive('DraftSeed',1),'W':primitive('HalfWidth',2),'D':primitive('HalfDepth',3),'H':primitive('HalfHeight',4),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)}
volume=custom("""
float age=S-Start;
if(age<=0.) return float4(0,0,0,0);
float3 extent=max(float3(W,D,H),1.);float3 p=(P-O)/extent;
float3 d=normalize(normalize(P-Cam)/extent);
float3 lim=(sign(d)-p)/(d+1.e-6);
float span=clamp(min(lim.x,min(lim.y,lim.z)),0.,3.47);
float ds=span/30., trans=1.; float3 rgb=0.;
float burst=smoothstep(0.,.15,age),settle=1.-.34*smoothstep(.30,2.1,age);
[loop] for(int i=0;i<30;i++){
 float3 q=p+d*(i+.5)*ds;
 float h=saturate(.5*q.z+.5);float2 xy=q.xy;
 float3 n=Texture2DSampleLevel(Flow,FlowSampler,float2(.52*xy.x+.23*xy.y+Seed,h*.69-S*.59),0).rgb;
 float3 m=Texture2DSampleLevel(Flow,FlowSampler,float2(xy.y*.41-xy.x*.28+.3*Seed,h*1.12-S*.91)+.2*n.rg,0).rgb;
 xy.x+=(n.r-.47)*(.17+h*.77)-.28*h;
 xy.y+=(m.g-.48)*(.29+.38*h);
 float bed=1.-length(xy*float2(1.11,1.3));
 float lobes=max(1.-length((xy-float2(-.40,-.09))*float2(3.4,2.2)),
                1.-length((xy-float2(.33,.11))*float2(2.65,2.55)));
 float k=max(bed-3.05*h/(burst*settle+.025),lobes-1.36*h/(burst*settle+.025));
 k+=.78*(n.g-.50)+.53*(m.b-.5);
 float fire=smoothstep(-.13,.28,k)*burst*(1.-smoothstep(.89,1.,h));
 float edge=exp(-abs(k+.02)*12.)*fire;
 float soot=(1.-smoothstep(.18,.97,length(xy*float2(1.44,1.70))))*smoothstep(.28,.79,.65*n.r+.35*m.g)*smoothstep(.23,.65,h)*(1.-smoothstep(.74,1.,h))*burst;
 float density=fire*3.6+soot*.93;
 float heat=saturate(.23+k*.78+.13*m.g-.22*h);
 float3 flame=lerp(float3(2.6,.095,.009),float3(4.9,1.05,.057),smoothstep(.10,.53,heat));
 flame=lerp(flame,float3(6.8,2.95,.49),smoothstep(.5,.88,heat))+edge*float3(.81,.18,.018);
 float3 light=(flame*fire*3.6+float3(.102,.066,.052)*soot*.93)/max(.0001,density);
 float a=1.-exp(-density*ds*1.55);rgb+=trans*a*light;trans*=1.-a;
 if(trans<.012)break;
}
return float4(rgb/max(.0001,1.-trans),1.-trans);
""",args,4)
out(custom('return V.rgb;',{'V':volume}),'EMISSIVE_COLOR')
out(custom('return V.a;',{'V':volume},1),'OPACITY');save(mat)
mat=make('FloodCoals');translucent(mat,True);mat.set_editor_property('two_sided',True)
soil=custom("""
float age=S-Start;if(age<=0.)return float4(0,0,0,0);
float2 p=2.*UV-1.;float3 n=Texture2DSample(Flow,FlowSampler,p*float2(.82,1.61)+Seed).rgb;
float mask=smoothstep(-.07,.27,1.-length(p*float2(1.06,1.25))+.47*(n.g-.54))*smoothstep(0.,.14,age);
float crack=pow(saturate(1.-7.5*abs(n.r+.34*n.b-.67)),3.2)*(.4+.6*n.g);
return float4(lerp(float3(.032,.014,.007),float3(2.8,.37,.022),crack*(.88+.12*sin(S*7.+Seed))),mask*.82);
""",{'UV':node(u.MaterialExpressionTextureCoordinate),'Flow':node(u.MaterialExpressionTextureObject,texture=flow),'S':channel('FilmSeconds'),'Start':primitive('IgnitionSecond',0),'Seed':primitive('DraftSeed',1)},4)
out(custom('return C.rgb;',{'C':soil}),'EMISSIVE_COLOR');out(custom('return C.a;',{'C':soil},1),'OPACITY');save(mat)
mat=make('RotaryAfterglow');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);mat.set_editor_property('two_sided',True)
jet=custom("""
float2 p=UV*2.-1.;float t=S*21.;
float3 n=Texture2DSample(Flow,FlowSampler,UV*float2(.73,1.2)+float2(-.46*t,.13*t)).rgb;
float width=(.33+.22*cos(8.2*p.x+.32*t))*(1.-p.x*p.x);
float shape=1.-smoothstep(width*.28,max(.01,width*.92),abs(p.y+(n.r-.49)*.23));
float feather=1.-smoothstep(.35,.98,abs(p.x));
float heat=feather*shape*smoothstep(.19,.74,n.g+.13*cos(12.*p.x-t));
float core=exp(-12.*p.y*p.y-5.*p.x*p.x);
return heat*lerp(float3(2.8,.31,.035),float3(6.7,2.35,.44),core);
""",{'UV':node(u.MaterialExpressionTextureCoordinate),'S':channel('FilmSeconds'),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)})
out(jet,'EMISSIVE_COLOR');out(scalar(1.),'OPACITY');save(mat)
# The eye artwork sits directly on the whites. Move the iris and its glint by the
# same millimetres so that the eye stays legible at the top of the gaze.
facepath='/Game/AetherMecha/Characters/Ryder/Materials/'
name='M_Rail_KeeperEye'
mat=asset(name) if E.does_asset_exist(dst+'/'+name) else E.duplicate_asset(facepath+'M_Ryder_Cutout',dst+'/'+name)
gaze=custom("""
float f=S*24.;float k=(.65*smoothstep(246.,251.,f)+.35*smoothstep(252.,258.,f))*(1.-smoothstep(276.,298.,f));
return float3(-.34,.22,.35)*k;
""",{'S':channel('FilmSeconds')})
out(gaze,'WORLD_POSITION_OFFSET');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat)
for slot in ('Iris','Catchlight'):
 n='MI_Rail_Keeper'+slot
 mi=asset(n) if E.does_asset_exist(dst+'/'+n) else E.duplicate_asset(facepath+'MI_Ryder_'+slot,dst+'/'+n)
 M.set_material_instance_parent(mi,mat);assert E.save_loaded_asset(mi,False)

mat=make('ImpactAir');translucent(mat,True);mat.set_editor_property('two_sided',True)
mat.set_editor_property('refraction_method',u.RefractionMode.RM_2D_OFFSET)
air=custom("""
float age=S-Start;if(age<0.)return float3(0,0,0);
float2 p=UV*2.-1.;float r=length(p*float2(1.02,.92));
float soft=1.-smoothstep(.60,.98,r);
float2 stream=float2(p.x*.79,p.y*.78+S*.75);
float3 n=Texture2DSample(Flow,FlowSampler,stream+Seed).rgb;
float3 m=Texture2DSample(Flow,FlowSampler,stream*1.53+float2(n.r*.34,S*.30)+.17*Seed).rgb;
float roll=sin(p.y*9.8+4.5*n.r+S*8.+Seed)*.54+(n.g-.5)*1.16;
float lobe=.46+.54*smoothstep(-.84,.71,-p.y+.24*n.b);
float2 shimmer=float2(roll,(m.b-.5)*1.43+.18*sin(6.*p.x+S*4.))*soft*lobe;
float ring=exp(-pow((r-.24-1.61*age)/.17,2.))*(1.-smoothstep(.20,.53,age));
float2 wave=p/(r+.14)*ring*.76;
float gate=smoothstep(0.,.085,age)*(1.-smoothstep(Life-.39,Life,age));
return float3((shimmer+wave)*Strength*gate,soft*gate);
""",{'UV':node(u.MaterialExpressionTextureCoordinate),'Flow':node(u.MaterialExpressionTextureObject,texture=flow),'S':channel('FilmSeconds'),'Start':primitive('HitSecond',0),'Seed':primitive('DraftSeed',1),'Strength':primitive('Warp',2),'Life':primitive('Lifetime',3)})
out(custom('return A.xy;',{'A':air},2),'REFRACTION')
out(custom('return .035*A.z;',{'A':air},1),'OPACITY')
out(color((.21,.115,.055)),'EMISSIVE_COLOR');save(mat)
print('EX47 SUCCESS')

