"""Rolling, illuminated fog banks along the elevated line."""
from pathlib import Path
def build(g):
    u,B,E,M,load,save=[g[k] for k in ('u','B','E','M','load','save')]
    target=B+'/M_LowerLineFog'
    material=load(target) if E.does_asset_exist(target) else E.duplicate_asset(g['dream']+'/Materials/M_CavernMist',target)
    scatter=M.get_material_property_input_node(material,u.MaterialProperty.MP_EMISSIVE_COLOR)
    code=(Path(__file__).resolve().parents[2]/'OpeningDream/Authoring/vapor.ush').read_text()
    a=code.index('  float kiln=');b=code.index('\n }',a)
    code=code[:a]+Path(__file__).with_name('tunnel_air.ush').read_text()+code[b:]
    code=code.replace('Kind>1.5?.51','Kind>1.5?.64').replace('density*=.63','density*=.81')
    code=code.replace('-T*.028,T*.009,-T*.003','-T*.052,T*.019,-T*.0045')
    code=code.replace('core*.63+3.28*(n-.49)-.25','core*.76+2.77*(n-.49)-.20')
    code=code.replace('(t1-t0)/22.','(t1-t0)/32.').replace('j<22','j<32')
    scatter.set_editor_property('code',code)
    time=next((n for n in M.get_inputs_for_material_expression(material,scatter) if isinstance(n,u.MaterialExpressionCollectionParameter)),None)
    if not time:time=M.create_material_expression(material,u.MaterialExpressionCollectionParameter)
    time.set_editor_property('collection',g['mp']);time.set_editor_property('parameter_name','OnAirSeconds')
    assert M.connect_material_expressions(time,'',scatter,'T')
    M.recompile_material(material);save(material)

