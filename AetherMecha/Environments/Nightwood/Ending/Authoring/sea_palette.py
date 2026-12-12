"""Apply the credits ocean, its sky reflection and the matching marine air layer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from build_assets import B,SETS,here,load,done,ML,u
noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
def update(material,filename):
    shader=ML.get_material_property_input_node(material,u.MaterialProperty.MP_EMISSIVE_COLOR)
    shader.set_editor_property('code',noise+(here/filename).read_text())
    return shader
sky=load(B+'/Scenery/M_BrokenSky')
update(sky,'sky.ush')
done(sky)
water=load(B+'/Scenery/M_LivingSurf')
surface=update(water,'swash_surface.ush')
combined=next(node for node in ML.get_inputs_for_material_expression(water,surface) if isinstance(node,u.MaterialExpressionAdd))
life=next(node for node in ML.get_inputs_for_material_expression(water,combined)
          if isinstance(node,u.MaterialExpressionCustom) and 'twinkle' in node.get_editor_property('code'))
life.set_editor_property('code',noise+(here/'ocean.ush').read_text())
done(water)
print('SEA_PALETTE_READY')
