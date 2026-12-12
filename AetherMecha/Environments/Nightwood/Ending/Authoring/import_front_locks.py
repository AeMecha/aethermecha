"""Import the two temple locks separately so the rest of the dry groom retains its original breeze."""
from pathlib import Path
import os
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
text=(SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_performance.py').read_text()
scope=dict(u=u,E=E,SOURCE=ROOT/'Source',DEST=B+'/Performance')
exec(text[text.index('def import_hair('):text.index('def owner_hair(')],scope)
asset=scope['import_hair']
refresh=os.environ.get('DRAPE_REFRESH')=='1'
for layer in ('Mantle','Wisps'):
    ref=load('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/GR_Lhaeira_Ruby'+layer)
    for head,motions in [('GR_CoastalLoose',['LooseBreeze']),('GR_CoastalLocks',['Front'+x for x in ('Forest','Dance','Strand','Tide','Cliff','Reaching','Offshore','Lawn')])]:
        g=asset(head+layer,refresh=refresh)
        # Preserve the signed-off thickness, scaling, scattering and LOD.
        for key in ('hair_groups_rendering','hair_groups_lod','hair_groups_materials'):
            g.set_editor_property(key,ref.get_editor_property(key))
        save(g)
        for motion in motions:asset(motion+layer,g,refresh=refresh)
    print('FRONT_LAYER_READY',layer)
print('FRONT_GROOMS_READY')
