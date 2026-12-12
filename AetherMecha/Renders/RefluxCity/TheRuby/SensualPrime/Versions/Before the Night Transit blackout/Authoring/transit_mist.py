"""Rolling, illuminated fog banks along the elevated line."""
from pathlib import Path
def build(g):
    u,B,E,M,load,save=[g[k] for k in ('u','B','E','M','load','save')]
    target=B+'/M_LowerLineFog'
    material=load(target) if E.does_asset_exist(target) else E.duplicate_asset(g['dream']+'/Materials/M_CavernMist',target)
    scatter=M.get_material_property_input_node(material,u.MaterialProperty.MP_EMISSIVE_COLOR)
    code=(Path(__file__).resolve().parents[2]/'OpeningDream/Authoring/vapor.ush').read_text()
    a=code.index('  float kiln=');b=code.index('\n }',a)
    code=code[:a]+"""
  float3 world=C+q*s;
  float blue=exp(-abs(world.x-3480.)/950.)+.72*exp(-abs(world.x-7850.)/1280.);
  float amber=exp(-abs(world.x-1480.)/1080.)+.60*exp(-abs(world.x-6520.)/820.);
  float filament=.53+.55*n;
  col=filament*(float3(.066,.088,.115)+blue*float3(.027,.103,.18)+amber*float3(.147,.074,.027));
  col+=float3(.013,.020,.028)*glow;"""+code[b:]
    scatter.set_editor_property('code',code.replace('Kind>1.5?.51','Kind>1.5?.86').replace('T*.028','T*.083').replace('T*.009','T*.039'))
    time=next((n for n in M.get_inputs_for_material_expression(material,scatter) if isinstance(n,u.MaterialExpressionCollectionParameter)),None)
    if not time:time=M.create_material_expression(material,u.MaterialExpressionCollectionParameter)
    time.set_editor_property('collection',g['mp']);time.set_editor_property('parameter_name','OnAirSeconds')
    assert M.connect_material_expressions(time,'',scatter,'T')
    M.recompile_material(material);save(material)

