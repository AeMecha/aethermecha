"""Moonlit dry grass, with the far flower drifts filtering into the night air."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
imp('SM_WindwardMeadow','.fbx')
noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
common=noise+"""
float2 uv=float2(dot(P.xy-float2(435,4275),float2(.891,.454)),
                 dot(P.xy-float2(435,4275),float2(-.454,.891)));
float2 patch=uv*float2(.00078,.00053);
float cloud=F.fb(patch);
float tuft=F.fb(uv*.007);
float current=sin(uv.x*.0031+uv.y*.0013+2.*cloud-T*.75)*.5+.5;
float blades=(.32+.48*tuft+.20*current)*(1.-smoothstep(1.,4.,length(fwidth(uv*.007))));
float basin=F.fb(uv*float2(.00024,.00036));
float swath=smoothstep(.51,.77,F.fb(float2(uv.x*.0012+basin*3.5,uv.y*.00029)));
float farAir=smoothstep(3800.,53000.,distance(P.xy,Cam.xy));
float3 green=lerp(float3(.009,.024,.026),float3(.029,.081,.069),.43*cloud+.36*basin+.21*blades);
float3 blossom=lerp(float3(.019,.050,.053),float3(.106,.074,.157),basin);
"""
for n,body in [
    ('Ground','float3 c=green*(.75+.42*current)+blossom*swath*.68;'),
    ('Blades','float3 c=green*(1.23+cloud*.82)+float3(.010,.025,.025);'),
    ('Flowers','float3 c=lerp(float3(.19,.12,.30),float3(.10,.26,.25),cloud);')]:
    m=plain('M_Windward'+n)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    inputs=dict(P=expr(m,u.MaterialExpressionWorldPosition),T=params(m),Cam=expr(m,u.MaterialExpressionCameraPositionWS))
    prop(m,custom(m,common+body+'return lerp(c,float3(.033,.051,.078),.77*farAir);',inputs),'EMISSIVE_COLOR')
    done(m)
print('WINDWARD_FIELD_READY')
