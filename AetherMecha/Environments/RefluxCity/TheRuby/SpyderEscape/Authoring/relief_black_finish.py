"""Two neutral black finishes for the field forearms, with the existing mill wear map."""
from pathlib import Path
import unreal as u
a=Path(__file__).resolve().parent
exec((a/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
for name,base,wear,metal,rough in [('OxideBlack',.011,.028,.73,.26),('BlackEnamel',.019,.017,.55,.35)]:
 mat=make(name);tex=node(u.MaterialExpressionTextureSample,texture=asset('T_Arc_MillFinish'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 out(custom('float v='+str(base)+'*(.6+.65*F.r)+'+str(wear)+'*F.b;return float3(v,v,v);',{'F':tex}),'BASE_COLOR')
 out(scalar(metal),'METALLIC');out(custom('return saturate('+str(rough)+'+.31*F.g-.08*F.b);',{'F':tex},1),'ROUGHNESS')
 save(mat)
print('EX47 SUCCESS')

