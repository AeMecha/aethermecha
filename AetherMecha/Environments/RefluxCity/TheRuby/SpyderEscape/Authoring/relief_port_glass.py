"""A single glazed surface whose mist follows the creature's breath on the edit clock."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
clock=asset('MPC_LockNineAtmosphere')
flow=E.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light/T_EmberFlow')
mat=make('WitnessGlass');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('two_sided',True);mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
patch=custom("""
float n=Texture2DSampleLevel(Flow,FlowSampler,UV*2.3,0).g;
float g=Texture2DSampleLevel(Flow,FlowSampler,UV*11.7,0).r;
float breath=smoothstep(46.9,48.45,S)*(1.-.76*smoothstep(48.9,53.7,S));
breath+=.46*smoothstep(54.45,55.5,S)*(1.-smoothstep(56.,57.,S));
float2 d=(UV-float2(.49,.54))*float2(1.32,1.04);
float k=length(d+float2(.035*(n-.48),.023*(g-.5)));
float fog=(1.-smoothstep(.025,.035+.32*breath,k+.038*(n-.5)))*breath;
float grain=smoothstep(.31,.81,n*.55+g*.45);
float2 grid=UV*float2(117.,96.);
float seed=frac(sin(dot(floor(grid),float2(51.71,114.3)))*37586.5);
float bead=(1.-smoothstep(.07,.21,length(frac(grid)-float2(.5,.5))))*smoothstep(.73,.98,seed);
return saturate(fog*(.31+.55*grain)+bead*(.04+.24*fog));
""",{'S':node(u.MaterialExpressionCollectionParameter,collection=clock,parameter_name='FilmSeconds'),'UV':node(u.MaterialExpressionTextureCoordinate),'Flow':node(u.MaterialExpressionTextureObject,texture=flow)},1)
out(custom('return lerp(float3(.055,.093,.097),float3(.36,.43,.41),K);',{'K':patch}),'BASE_COLOR')
out(custom('return .10+K*.61;',{'K':patch},1),'ROUGHNESS');out(scalar(.38),'SPECULAR')
out(custom('return .052+.26*K+.22*F;',{'K':patch,'F':node(u.MaterialExpressionFresnel,exponent=3.7)},1),'OPACITY')
out(custom('return K*float3(.077,.092,.091);',{'K':patch}),'EMISSIVE_COLOR');save(mat)
print('EX47 SUCCESS')
