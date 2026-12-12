"""Warm mineral caps, low-growing coastal turf and cleanly framed headland coverage."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from marine_detail import *
from geography import shots,body
from optics import camera
# Replace the geometry from the newest sculpt while retaining the map's asset path.
name='SM_BeddedPromontory'
task=u.AssetImportTask();task.filename=str(ROOT/'Source'/(name+'.fbx'));task.destination_path=B+'/Scenery';task.destination_name=name;task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=False
AT.import_asset_tasks([task])
assert load(B+'/Scenery/'+name).get_num_triangles(0)>123000
from geography import GROVE_X,GROVE_Y,GROVE_Z
pond=load(B+'/Scenery/M_StillwaterCoast');node=ML.get_material_property_input_node(pond,u.MaterialProperty.MP_EMISSIVE_COLOR)
node.set_editor_property('code',(NW/'Authoring/pond_water.ush').read_text().replace('float2 p = Pos.xy;',f'float2 p = Pos.xy - float2({GROVE_X},{GROVE_Y});'));done(pond)
veil=load(B+'/Scenery/M_CoastalForestShroud');node=ML.get_material_property_input_node(veil,u.MaterialProperty.MP_OPACITY)
node.set_editor_property('code',(NW/'Authoring/woodland_veil.ush').read_text().replace('float2 g = pos.xy',f'pos-=float3({GROVE_X},{GROVE_Y},{GROVE_Z});\n        float2 g = pos.xy'));done(veil)
# Reflected sky separates the unlit turf and broken limestone at night. Local material fill leaves the singer's lights untouched.
m=load(B+'/Scenery/M_SaltGrass');src=ML.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
m.set_editor_property('two_sided',True)
em=expr(m,u.MaterialExpressionMultiply);ML.connect_material_expressions(src,'',em,'A');em.set_editor_property('const_b',.235)
prop(m,em,'EMISSIVE_COLOR');done(m)
rock=load(B+'/Scenery/M_StormShelfRock');node=ML.get_material_property_input_node(rock,u.MaterialProperty.MP_EMISSIVE_COLOR)
node.set_editor_property('code',node.get_editor_property('code').replace('(.022+.12*','(.060+.27*'));done(rock)
print('PROMONTORY_FINISH')
