"""Apply the midnight-water palette and the final moonlit meadow dress."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ebb_scapes import *
meadow();terraces()
noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
water=load(B+'/Scenery/M_LivingSurf')
node=ML.get_material_property_input_node(water,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert 'LeftPad' in node.get_editor_property('code')
node.set_editor_property('code',noise+(here/'swash_surface.ush').read_text());done(water)
print('BLUE_WATER_READY')
