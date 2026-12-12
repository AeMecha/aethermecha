"""One occluded, scene-locked volume. The channels store optical density, heat and top light."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
images=[]
for name in ('T_LockNine_Pressure0','T_LockNine_Pressure1','T_LockNine_Turbulence'):
 tx=asset(name) if E.does_asset_exist(dst+'/'+name) else imp(name,'.png');tx.set_editor_property('srgb',False);tx.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP);tx.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS);tx.set_editor_property('filter',u.TextureFilter.TF_BILINEAR);tx.set_editor_property('never_stream',True);assert E.save_loaded_asset(tx,False);images.append(tx)
mat=make('ReactorCloud');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_AFTER_DOF)
clock=asset('MPC_LockNineAtmosphere')
pins={'S':node(u.MaterialExpressionCollectionParameter,collection=clock,parameter_name='FilmSeconds'),'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionObjectPositionWS),'Cam':node(u.MaterialExpressionCameraPositionWS),'FloorZ':node(u.MaterialExpressionSceneDepth),'Depth':node(u.MaterialExpressionPixelDepth)}
for i,tx in enumerate(images):pins['T'+str(i)]=node(u.MaterialExpressionTextureObject,texture=tx,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
v=custom("""
struct Bank{
 float3 slice(Texture2D t,SamplerState ss,float2 xy,float z,float fr){
  float2 tile=float2(fmod(fr,4.),floor(fr/4.))*1024.+float2(fmod(z,8.),floor(z/8.))*128.;
  return Texture2DSampleLevel(t,ss,(tile+.5+saturate(xy)*127.)/4096.,0).rgb;
 }
 float3 eddy(Texture2D t,SamplerState ss,float3 u){
  float3 p=frac(u)*128.;float z=floor(p.z);float zz=fmod(z+1.,128.);
  float2 xy=(frac(u.xy)*127.+.5);
  float2 a=(float2(fmod(z,16.),floor(z/16.))*128.+xy)/float2(2048.,1024.);
  float2 b=(float2(fmod(zz,16.),floor(zz/16.))*128.+xy)/float2(2048.,1024.);
  return lerp(Texture2DSampleLevel(t,ss,a,0).rgb,Texture2DSampleLevel(t,ss,b,0).rgb,frac(p.z));
 }
 float3 field(Texture2D t,SamplerState ss,float3 uv,float fr){
  float z=saturate(uv.z)*63.;float i=floor(z);
  return lerp(slice(t,ss,uv.xy,i,fr),slice(t,ss,uv.xy,min(i+1.,63.),fr),frac(z));
 }
};Bank b;
float elapsed=max(0.,24.*S-868.);float F=clamp((elapsed-4.6*smoothstep(0.,12.,elapsed)*(1.-smoothstep(16.,34.,elapsed)))/1.16,0.,31.);float fi=floor(F),fj=min(fi+1.,31.);
float3 e=float3(1518.,901.,372.);
float3 dir=normalize(P-Cam);float3 q=P-O;
float3 safe=lerp(-1.,1.,step(0.,dir))*max(abs(dir),.00001);
float3 farT=(sign(safe)*e-q)/safe;
float span=max(0.,min(min(farT.x,farT.y),farT.z));
span=min(span,max(0.,(FloorZ-Depth)*length(P-Cam)/max(Depth,1.)));
float3 L=0.;float tr=1.;float ds=span/116.;float age=F*1.16/24.;
[loop]for(int j=0;j<116;j++){
 float3 wp=q+dir*((j+.5)*ds);
 float3 drift=wp-float3(53.,-88.,143.)*age;
 float3 n=b.eddy(T2,T2Sampler,drift/645.);
 float3 fine=b.eddy(T2,T2Sampler,drift/213.+.105*n+float3(.145*age,.023*age,-.22*age));
 float3 ed=n-.5,sm=fine-.5;
 float3 uv=.5+(wp+ed*83.+sm*22.)/(2.*e);
 float3 a=fi<16.?b.field(T0,T0Sampler,uv,fi):b.field(T1,T1Sampler,uv,fi-16.);
 float3 c=fj<16.?b.field(T0,T0Sampler,uv,fj):b.field(T1,T1Sampler,uv,fj-16.);
 float3 v=lerp(a,c,frac(F));if(v.r<.003)continue;
 float h=saturate(v.g*(1.46+1.33*ed.r+1.42*sm.g)+v.r*smoothstep(.49,.83,n.g)*.12);
 v.r=saturate((v.r-.026)*(.89+1.45*ed.b+1.18*sm.r));
 float fold=saturate(.48+ed.r*1.73+sm.b*.92);
 h=saturate(h*(.69+fold*.74));
 float3 glow=lerp(float3(.007,.010,.013),float3(.18,.152,.12),v.b*(.61+.72*fold));
 glow+=float3(1.44,.095,.003)*smoothstep(.10,.37,h);
 glow+=float3(4.6,.96,.037)*smoothstep(.27,.53,h);
 glow+=float3(8.5,5.7,2.4)*smoothstep(.44,.79,h);
 float floorShelf=lerp(.21,1.,smoothstep(80.,255.,wp.z+243.));float extinction=lerp(floorShelf,1.,smoothstep(18.,31.,elapsed));float al=1.-exp(-v.r*ds*.017*extinction);L+=tr*al*glow;tr*=1.-al;if(tr<.009)break;
}
return float4(L/max(.0001,1.-tr),1.-tr);
""",pins,4)
out(custom('return V.rgb;',{'V':v}),'EMISSIVE_COLOR');out(custom('return V.a;',{'V':v},1),'OPACITY');save(mat)
print('EX47 SUCCESS')
