"""A soft, layered gas volume with separate hot cores and cooling vapour."""
import unreal as u
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
flow=E.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light/T_EmberFlow')
for smoke in (False,True):
 mat=make('ResidualGas' if smoke else 'HotGas')
 mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if smoke else u.BlendMode.BLEND_ADDITIVE)
 mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 fr=node(u.MaterialExpressionFresnel,exponent=1.3)
 inputs={'Rim':fr,'UV':node(u.MaterialExpressionTextureCoordinate),'Noise':node(u.MaterialExpressionTextureObject,texture=flow)}
 op=custom('float n=Texture2DSampleLevel(Noise,NoiseSampler,UV*2.6,0).r;return saturate((1.-Rim)*(.12+.8*n)*'+('.21' if smoke else '.93')+');',inputs,1)
 out(op,'OPACITY')
 out(color((.20,.22,.23)) if smoke else custom('float n=Texture2DSampleLevel(Noise,NoiseSampler,UV*2.3,0).r;return lerp(float3(2.6,.19,.017),float3(12.,6.2,1.9),saturate((1.-Rim)*.9+n*.28));',inputs),'EMISSIVE_COLOR');save(mat)
print('EX47 SUCCESS')
