from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
clock=asset('MPC_LockNineAtmosphere')
def tm():return node(u.MaterialExpressionCollectionParameter,collection=clock,parameter_name='FilmSeconds')
def uv():return node(u.MaterialExpressionTextureCoordinate)
mat=make('RailPuddle');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('two_sided',True)
mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
out(color((.009,.019,.022)),'BASE_COLOR');out(scalar(.16),'OPACITY');out(scalar(.09),'ROUGHNESS');out(scalar(.68),'SPECULAR')
n=custom("""float2 d=UV*float2(19,24)-float2(10,9);float r=length(d);float a=sin(UV.y*680+T*1.35+sin(UV.x*77))*.019;float w=.042*sin(r*54.-T*12.)*exp(-.55*r);return normalize(float3(a+w*d.x/(r+.01),.028*sin(UV.x*493.+T)+w*d.y/(r+.01),1));""",{'UV':uv(),'T':tm()})
out(n,'NORMAL');out(scalar(1.021),'REFRACTION');save(mat)
mat=make('WaterlineRings');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('two_sided',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
bands=custom("""float2 st=UV;float2 a=(st-float2(.64,.35))*float2(1.,1.18);float2 b=(st-float2(.31,.67))*float2(1.,1.18);
float r=length(a),s=length(b);float av=atan2(a.y,a.x),bv=atan2(b.y,b.x);float pa=frac(T*.48),pb=frac(T*.36+.31);
float aw=.32*pa,bw=.28*pb;
float k=exp(-abs(r-aw)*480.)+.41*exp(-abs(r-aw+.027)*530.);float m=exp(-abs(s-bw)*460.)+.34*exp(-abs(s-bw+.031)*530.);
return saturate(k*smoothstep(-.54,.72,sin(av*2.3+.7))*(1.-pa)*smoothstep(0.,.13,pa)+m*smoothstep(-.36,.7,cos(bv*2.-.52))*(1.-pb)*smoothstep(0.,.12,pb));""",{'UV':uv(),'T':tm()},1)
out(bands,'OPACITY');out(color((.096,.17,.19)),'EMISSIVE_COLOR');save(mat)
mat=make('NearGlassMist');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('two_sided',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
flow=E.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light/T_EmberFlow')
mask=custom("""float f=S*24.;float p=smoothstep(606.7,609.6,f);float2 d=(UV-.50)*float2(1.,.82);float n=Texture2DSampleLevel(Noise,NoiseSampler,UV*2.1,0).r;float n2=Texture2DSampleLevel(Noise,NoiseSampler,UV*8.1,0).g;
float front=length(d)+.08*n+.055*n2;float solid=1.-smoothstep(.41*p,.46*p+.01,front);float mist=(1.-smoothstep(.45*p,.77*p,front))*smoothstep(.20,.66,n);return saturate(solid+mist*.80)*smoothstep(606.7,608.3,f)*(1.-smoothstep(619.,626.,f));""",{'UV':uv(),'Noise':node(u.MaterialExpressionTextureObject,texture=flow),'S':tm()},1)
out(mask,'OPACITY');out(custom('return lerp(float3(.080,.0028,.0035),float3(.014,.00055,.0011),M);',{'M':mask}),'EMISSIVE_COLOR');save(mat)
print('EX47 SUCCESS')
