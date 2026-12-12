from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
for n in ('SM_MoonMountains','SM_MoonPineRidges'):imp(n,'.fbx')
for name in ('MoonSchist','MoonFir','MoonLarch'):
    m=plain('M_'+name);p=expr(m,u.MaterialExpressionWorldPosition)
    n=expr(m,u.MaterialExpressionPixelNormalWS)
    noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
    code=noise+'''
float2 axis=P.xy-float2(435,4275);float u=dot(axis,float2(.891,.454));
float distance=smoothstep(4800,17200,u);
float light=.5+.5*dot(normalize(N),normalize(float3(-.31,-.57,.74)));
float grain=F.fb(P.xy*.004+P.z*.002);
float stratum=F.fb(float2(.006*(P.x+P.y),P.z*.023+.003*P.x+.18*grain));
'''
    if name=='MoonSchist':
        code+='''float exposed=smoothstep(780.,1690.,P.z+160*grain);
float3 stone=lerp(float3(.022,.041,.060),float3(.054,.080,.129),light*.64+.13*grain+.23*stratum);
stone*=lerp(.47,1.23,exposed);stone*=.61+.46*stratum+.24*light;return lerp(stone,float3(.025,.044,.081),distance*.38);'''
    else:
        code+='''float3 wood=lerp(float3(.008,.026,.032),float3(.030,.051,.065),light*.40+.60*grain);
return lerp(wood,float3(.038,.060,.093),distance*.62)*'''+('1.;' if name=='MoonFir' else '1.18;')
    pigment=custom(m,code,{'P':p,'N':n})
    prop(m,pigment,'EMISSIVE_COLOR');prop(m,constant(m,(.023,.034,.042)),'BASE_COLOR')
    prop(m,scalar(m,.89),'ROUGHNESS');done(m)
print('MOUNTAIN_RIDGES_READY')
