"""Import both release paths onto the original strand topology."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
ruby=SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_performance.py'
src=ruby.read_text();scope=dict(u=u,E=E,SOURCE=ROOT/'Source',DEST=B+'/Performance')
exec(src[src.index('def import_hair('):src.index('def owner_hair(')],scope)
for layer in ('Mantle','Wisps'):
 shape=load('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/GR_Lhaeira_Ruby'+layer)
 for mode in ('air','water'):scope['import_hair']('TidalGuard'+layer+mode,shape)
print('TIDE_FIBERS_READY')
