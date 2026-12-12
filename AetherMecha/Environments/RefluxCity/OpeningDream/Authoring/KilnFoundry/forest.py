import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import *
def build():
    E.make_directory(dest+'/Materials')
    f=root+'/ForestDrift';seq,actors=fork_level(f+'/L_OpeningDream_ForestDrift',f+'/LS_ForestDrift_Render',dest+'/L_ForestLightPass',dest+'/LS_ForestLightPass')
    veins(actors['Surface vision | Lhaeira'].skeletal_mesh_component,True)
    midnight(actors)
    actors['Opening Dream | master sequence'].set_sequence(seq);save(seq);assert L.save_current_level()
    for name in ['ForestDark','ForestNeutral']:configure(name,f+'/MRQ_Forest',1828,1944)
    configure('MidnightProof',f+'/MRQ_Forest',1908,1912,(1680,704))
    print('EX47 SUCCESS native forest pass')
build()
import gc
gc.collect()
