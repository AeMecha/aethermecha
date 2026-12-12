# Trace the density of the bonfire inside a single bounded volume. Empty air has zero coverage.
flow=imp(S/'EmberFlow.png','T_EmberFlow','Light')
flow.set_editor_property('srgb',False);flow.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS);save(flow)
m=mat('M_ClearingFire');m.set_editor_property('two_sided',False)
m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
dct={'P':node(u.MaterialExpressionWorldPosition),'Origin':node(u.MaterialExpressionActorPositionWS),'Cam':node(u.MaterialExpressionCameraPositionWS),'Clock':node(u.MaterialExpressionTime),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)}
field=custom(r"""
float3 entry=(P-Origin)/100., ray=normalize(P-Cam), halfSize=float3(1.05,.68,1.43);
float3 stop=(sign(ray)*halfSize-entry)/(ray+float3(1.e-6,1.e-6,1.e-6));
float span=clamp(min(stop.x,min(stop.y,stop.z)),0.,3.15);
float stepSize=span/38.;float transmission=1.;float3 sum=0.;
[loop] for(int i=0;i<38;i++){
 float3 q=entry+ray*(i+.5)*stepSize;
 float z=q.z+halfSize.z, h=z/1.19; float2 xy=q.xy;
 float2 uv=float2(.31*xy.x+.14*xy.y,.255*z-.52*Clock);
 float3 n=Texture2DSampleLevel(Flow,FlowSampler,uv,0).rgb;
 float3 m=Texture2DSampleLevel(Flow,FlowSampler,float2(.27*xy.y-.20*xy.x,.22*z-.37*Clock)+n.rg*.16+.31,0).rgb;
 float fold=(n.r-.5)*.41+(m.g-.5)*.15;
 float2 curl=float2(fold+.075*sin(Clock*1.35+3.7*h),(.5-m.r)*.29)*(.35+h);
 float2 v=xy+curl+float2(.10*sin(3.8*z-2.6*Clock+2.*xy.y),.038*cos(3.2*z+Clock))*smoothstep(.18,1.2,z);
 float core=1.-length(v/float2(.79,.42));
 float t0=1.-length((v-float2(-.42,.03))/float2(.32,.27))-.85*h;
 float t1=1.-length((v-float2(.36,-.03))/float2(.37,.25))-.69*h;
 float t2=1.-length((v-float2(.0,.13))/float2(.29,.25))-.72*h;
 float level=max(core-1.63*h,max(t0,max(t1,t2)))+.51*(n.r-.5)+.39*(n.g-.5)+.26*(m.b-.5);
 float hot=smoothstep(-.105,.275,level);
 float edge=exp(-abs(level+.04)*14.)*(.68+.32*m.r);
 float density=(hot*2.15+edge*.52)*smoothstep(.012,.10,z)*(1.-smoothstep(1.45,1.83,z));
 float heat=saturate(.32+level*.74+.12*n.b-.16*h);
 float3 flame=lerp(float3(2.0,.085,.009),float3(4.1,.69,.06),smoothstep(.08,.49,heat));
 flame=lerp(flame,float3(6.2,2.42,.42),smoothstep(.5,1.,heat))+edge*float3(1.4,.36,.035);
 // Cooler rolling smoke fans out above the bed, losing density into open air.
 float2 smokeXY=xy-float2(.15*(h-.5)+.12*sin(Clock*.72+z*2.2),-.09*h)+curl*.54;
 float sr=length(smokeXY/float2(.50+.13*h,.36+.12*h));
 float smoke=(1.-smoothstep(.22,1.1,sr))*(.06+.65*smoothstep(.30,.74,.6*n.r+.4*m.g))
            *smoothstep(.38,1.25,z)*(1.-smoothstep(1.85,2.77,z));
 float3 soot=lerp(float3(.058,.015,.011),float3(.29,.087,.060),m.r)*(1.1-.20*h);
 float d=density+smoke;float a=1.-exp(-d*stepSize*1.95);
 sum+=transmission*a*(flame*density+soot*smoke)/max(d,.00001);transmission*=1.-a;
 if(transmission<.008)break;
}
return float4(sum/max(.0001,1.-transmission),1.-transmission);
""",dct,u.CustomMaterialOutputType.CMOT_FLOAT4)
link(custom('return V.rgb;',{'V':field}),MP.MP_EMISSIVE_COLOR)
link(custom('return V.a;',{'V':field},u.CustomMaterialOutputType.CMOT_FLOAT1),MP.MP_OPACITY);done()
m=mat('M_FireHeatShimmer');m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('refraction_method',u.RefractionMode.RM_2D_OFFSET)
args={'P':node(u.MaterialExpressionWorldPosition),'O':node(u.MaterialExpressionActorPositionWS),'T':node(u.MaterialExpressionTime),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)}
rr=custom(r"""float x=(P.x-O.x)/96.,z=P.z/245.;
float3 n=Texture2DSampleLevel(Flow,FlowSampler,float2(x*.33,z*.72-T*.42),0).rgb;
float mask=(1.-smoothstep(.21,.90,abs(x+.13*sin(z*7.+T))))*smoothstep(.09,.36,z)*(1.-smoothstep(.67,1.,z));
return float2((n.g-.5)*.008,(n.r-.5)*.0035)*mask;""",args,u.CustomMaterialOutputType.CMOT_FLOAT2)
link(rr,MP.MP_REFRACTION);link(constant(.006),MP.MP_OPACITY);done()
m=mat('M_ClearingNight');m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);link(node(u.MaterialExpressionConstant3Vector,constant=color((.0045,.00025,.00022))),MP.MP_EMISSIVE_COLOR);done()
