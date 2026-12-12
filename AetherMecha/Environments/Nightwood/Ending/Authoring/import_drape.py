"""Import both release paths onto the original strand topology."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
ruby=SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_performance.py'
src=ruby.read_text();scope=dict(u=u,E=E,SOURCE=ROOT/'Source',DEST=B+'/Performance')
exec(src[src.index('def import_hair('):src.index('def owner_hair(')],scope)
import os
for zone in os.environ.get('DRAPE_ZONES','Glade Walk Water Reach Cliff').split():
 for layer in ('Mantle','Wisps'):
  shape=load('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/GR_Lhaeira_Ruby'+layer)
  scope['import_hair']('Silk'+zone+layer,shape,refresh=os.environ.get('DRAPE_REFRESH')=='1')
 print('DRAPE_IMPORTED',zone,flush=True)
print('DRAPES_READY')
