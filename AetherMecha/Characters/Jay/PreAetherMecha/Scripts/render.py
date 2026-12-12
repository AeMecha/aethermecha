from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
for n,v in [('Front',(0,-1,.006)),('Profile',(1,-.015,.008)),('Back',(0,1,.008))]:
 shot(n,(0,-.012,.89),v,1.93,(710,970))
shot('Face',(0,-.02,1.622),(.09,-1,.035),.385,(860,850))
shot('Hair',(0,.004,1.68),(.70,.57,.33),.378,(770,740))
shot('Shoes',(0,-.045,.102),(.84,-1,.26),.449,(810,630))
