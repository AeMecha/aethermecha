from pathlib import Path
import sys,unreal as u
D=Path(__file__).resolve().parents[1]/'Source';sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import B,E,M,load,save,tools
P=B+'/BeneathTheNeon'
for path in D.glob('T_*.png'):
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=P;t.destination_name=path.stem;t.automated=t.replace_existing=t.save=True;tools.import_asset_tasks([t])
 tx=load(P+'/'+path.stem)
 n='M_'+path.stem[2:];m=load(P+'/'+n) if E.does_asset_exist(P+'/'+n) else tools.create_asset(n,P,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
 tex=M.create_material_expression(m,u.MaterialExpressionTextureSample);tex.texture=tx
 uv=M.create_material_expression(m,u.MaterialExpressionTextureCoordinate);mirror=M.create_material_expression(m,u.MaterialExpressionCustom);mirror.set_editor_property('code','return float2(1.-UV.x,UV.y);');mirror.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT2)
 pin=u.CustomInput();pin.set_editor_property('input_name','UV');mirror.set_editor_property('inputs',[pin]);M.connect_material_expressions(uv,'',mirror,'UV');M.connect_material_expressions(mirror,'',tex,'UVs')
 gain=M.create_material_expression(m,u.MaterialExpressionMultiply);gain.set_editor_property('const_b',.38 if n=='M_Notices' else 1.65)
 M.connect_material_expressions(tex,'RGB',gain,'A');M.connect_material_property(gain,'',u.MaterialProperty.MP_EMISSIVE_COLOR);M.connect_material_property(tex,'RGB',u.MaterialProperty.MP_BASE_COLOR);M.recompile_material(m);save(m)
