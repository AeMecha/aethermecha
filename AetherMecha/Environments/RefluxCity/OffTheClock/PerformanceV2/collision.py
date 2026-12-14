"""Check the baked UE timeline against the actual case, catch and carton vertices."""
import bpy,json,gzip,numpy as np
from pathlib import Path
from math import radians,cos,sin
root=Path(__file__).resolve().parent
raw=Path('/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/PerformanceV2')
common=root.parent/'Contacts'
reference=(common/'checks.py').read_text()
exec(reference[reference.index('def matrix('):reference.index('door = json.loads')])
parts={ob.name[6:]:np.array([v.co[:] for v in ob.data.vertices])*[1,-1,1] for ob in bpy.context.scene.objects if ob.type=='MESH'}
face=json.loads((common/'Measurements.json').read_text())['body_m']['shutter']
with gzip.open(raw/'Delivery.json.gz','rt') as f:data=json.load(f)
gap=[]
for i,tick in enumerate(data['times']):
 if not 35<=tick<=100:continue
 door,floor=10.,10.
 for n in ['Fleet' if tick<55 else 'Bruised','Carton','Crease','LeftCatch','RightCatch','Fan 0','Fan 1','Fan 2','Fan 3']:
  p=data['objects'][n][i]
  cloud=pose(n if not n.startswith("Fan ") else "Impeller",np.r_[np.array(p[:3])*.01,p[3:]])
  door=min(door,cloud[:,1].min()-face)
  floor=min(floor,cloud[:,2].min())
 gap.append([tick,door,floor])
a=np.array(gap)
print('CLEARANCE',a[a[:,1].argmin()],a[a[:,2].argmin()],a[a[:,2]<-.00002][:5])
assert a[:,1:].min()>-.00002
(root/'Collision.json').write_text(json.dumps(dict(samples=len(gap),minimum_clearance_mm=(a[:,1:].min(0)*1000).round(4).tolist(),first_door_frame=gap[np.nonzero(a[:,1]<.00002)[0][0]][0],first_floor_frame=gap[np.nonzero(a[:,2]<.00002)[0][0]][0]),indent=2)+'\n')
